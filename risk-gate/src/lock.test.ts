import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { afterEach, beforeEach, describe, it } from "node:test";
import { setTimeout as sleep } from "node:timers/promises";
import { runGated, type GatedSpec } from "./gate.js";
import { AsyncMutex, acquireFileLock, createTradeLock, LockUnavailableError, type ExclusiveFn } from "./lock.js";
import type { GateResult, OrderRequest, Position } from "./types.js";

// Audit finding 3: check + submit must be one step. Uses a fake exchange and
// a temp lock path only; nothing here touches the network, HALT_TRADING or
// the real audit log.

let dir: string;
let lockPath: string;

beforeEach(() => {
  dir = fs.mkdtempSync(path.join(os.tmpdir(), "risk-gate-lock-"));
  lockPath = path.join(dir, "risk-gate.lock");
});
afterEach(() => {
  fs.rmSync(dir, { recursive: true, force: true });
});

/** Fake exchange whose open positions change only when an order is submitted. */
function fakeExchange() {
  const positions: Position[] = [];
  let submitted = 0;
  return {
    get submitted() {
      return submitted;
    },
    async openPositions(): Promise<Position[]> {
      await sleep(10); // network latency: lets a second call interleave
      return [...positions];
    },
    async placeOrder(req: OrderRequest): Promise<unknown> {
      await sleep(10);
      submitted++;
      positions.push({
        symbol: req.symbol,
        side: req.side === "long" ? "Buy" : "Sell",
        size: req.qty,
        leverage: 5,
        unrealisedPnl: 0,
        markPrice: 50_000,
      });
      return { orderId: `o${submitted}` };
    },
  };
}

const order: OrderRequest = { symbol: "BTCUSDT", side: "long", qty: 0.01, stop: 49_000, take_profit: 53_000 };

function placeSpec(ex: ReturnType<typeof fakeExchange>, exclusive?: ExclusiveFn): GatedSpec {
  return {
    tool: "place_order",
    request: order,
    // The one-position-per-symbol part of position_cap, reading live state.
    check: async (): Promise<GateResult> => {
      const open = await ex.openPositions();
      const ok = !open.some((p) => p.symbol === order.symbol);
      return { approved: ok, reason: ok ? "ok" : "position_cap", checks: [{ name: "position_cap", passed: ok }] };
    },
    submit: () => ex.placeOrder(order),
    exclusive,
    audit: () => undefined,
    warn: () => undefined,
    messages: {
      rejected: (r) => `REJECTED (${r})`,
      checkError: (m) => `check error ${m}`,
      success: () => "APPROVED",
      failure: (m) => `failed ${m}`,
    },
  };
}

describe("trade lock (audit finding 3)", () => {
  it("control: without the lock, two concurrent orders both get submitted", async () => {
    const ex = fakeExchange();
    await Promise.all([runGated(placeSpec(ex)), runGated(placeSpec(ex))]);
    assert.equal(ex.submitted, 2, "the race this lock exists to stop");
  });

  it("with the lock, only one of two concurrent orders is submitted", async () => {
    const ex = fakeExchange();
    const lock = createTradeLock(lockPath);
    const results = await Promise.all([runGated(placeSpec(ex, lock)), runGated(placeSpec(ex, lock))]);
    assert.equal(ex.submitted, 1);
    const texts = results.map((r) => r.content[0].text).sort();
    assert.deepEqual(texts, ["APPROVED", "REJECTED (position_cap)"]);
    assert.equal(fs.existsSync(lockPath), false, "lock file released");
  });

  it("a second gate process (separate lock instance) is rejected while the lock is held", async () => {
    const ex = fakeExchange();
    const processA = createTradeLock(lockPath);
    const processB = createTradeLock(lockPath);
    const audits: unknown[] = [];
    const specB = { ...placeSpec(ex, processB), audit: (e: unknown) => audits.push(e) };
    const [a, b] = await Promise.all([runGated(placeSpec(ex, processA)), (async () => {
      await sleep(2); // let A take the file lock first
      return runGated(specB);
    })()]);
    assert.equal(a.content[0].text, "APPROVED");
    assert.equal(b.content[0].text, "REJECTED (trade_lock)");
    assert.equal(ex.submitted, 1);
    assert.equal(audits.length, 1);
    assert.equal((audits[0] as { result: string }).result, "rejected");
  });

  it("fails closed when the lock file can't be created", async () => {
    const ex = fakeExchange();
    const blocker = path.join(dir, "not-a-dir");
    fs.writeFileSync(blocker, "");
    const lock = createTradeLock(path.join(blocker, "risk-gate.lock"));
    const r = await runGated(placeSpec(ex, lock));
    assert.equal(r.content[0].text, "REJECTED (trade_lock)");
    assert.equal(ex.submitted, 0);
  });

  it("rejects while a live process holds a fresh lock", () => {
    fs.writeFileSync(lockPath, JSON.stringify({ pid: process.pid, token: "other", ts: new Date().toISOString() }));
    assert.throws(() => acquireFileLock(lockPath), LockUnavailableError);
    assert.ok(fs.existsSync(lockPath), "someone else's lock is left alone");
  });

  it("rejects while a fresh lock file is half-written (unreadable owner)", () => {
    fs.writeFileSync(lockPath, "");
    assert.throws(() => acquireFileLock(lockPath), LockUnavailableError);
  });

  it("takes over a lock left by a process that has exited", () => {
    const dead = spawnSync(process.execPath, ["-e", ""]).pid;
    fs.writeFileSync(lockPath, JSON.stringify({ pid: dead, token: "old", ts: new Date().toISOString() }));
    const warnings: string[] = [];
    const release = acquireFileLock(lockPath, { warn: (m) => warnings.push(m) });
    assert.equal(JSON.parse(fs.readFileSync(lockPath, "utf8")).pid, process.pid);
    assert.equal(warnings.length, 1);
    release();
    assert.equal(fs.existsSync(lockPath), false);
  });

  it("takes over a lock older than the stale limit even if its PID is alive", () => {
    fs.writeFileSync(lockPath, JSON.stringify({ pid: process.pid, token: "old", ts: "x" }));
    const release = acquireFileLock(lockPath, { staleMs: 1000, now: () => Date.now() + 5000 });
    release();
    assert.equal(fs.existsSync(lockPath), false);
  });

  it("release never removes a lock that now belongs to someone else", () => {
    const release = acquireFileLock(lockPath);
    fs.writeFileSync(lockPath, JSON.stringify({ pid: process.pid, token: "someone-else" }));
    release();
    assert.ok(fs.existsSync(lockPath));
  });

  it("AsyncMutex runs callers one at a time, in order", async () => {
    const m = new AsyncMutex();
    const log: string[] = [];
    const job = (id: string) => m.runExclusive(async () => {
      log.push(`start ${id}`);
      await sleep(5);
      log.push(`end ${id}`);
    });
    await Promise.all([job("a"), job("b")]);
    assert.deepEqual(log, ["start a", "end a", "start b", "end b"]);
  });

  it("AsyncMutex keeps working after a caller throws", async () => {
    const m = new AsyncMutex();
    await assert.rejects(m.runExclusive(async () => { throw new Error("boom"); }));
    assert.equal(await m.runExclusive(async () => 7), 7);
  });
});
