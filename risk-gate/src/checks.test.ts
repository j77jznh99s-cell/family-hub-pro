import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { after, before, beforeEach, describe, it } from "node:test";
import { HALT_FILE } from "./paths.js";
import {
  MAX_STOP_DISTANCE_PCT,
  RISK_PER_TRADE_PCT,
  RISK_TOLERANCE,
  checkClose,
  checkLeverage,
  checkOrder,
  haltState,
} from "./checks.js";
import type { BybitClient, OrderRequest, Position } from "./types.js";

function fakeBybit(overrides: Partial<BybitClient> = {}): BybitClient {
  const positions: Position[] = [];
  return {
    equityUsdt: async () => 10_000,
    pnlSinceMidnightUtc: async () => 0,
    markPrice: async () => 50_000,
    leverage: async () => 1,
    openPositions: async () => positions,
    placeOrder: async () => ({ orderId: "test" }),
    closePosition: async () => ({ orderId: "test" }),
    setLeverage: async () => ({}),
    cancelOrder: async () => ({}),
    ...overrides,
  };
}

const baseOrder: OrderRequest = {
  symbol: "BTCUSDT",
  side: "long",
  qty: 0.01, // 0.01 * 50000 = 500, well under the 30% notional cap on 10k equity
  stop: 49000,
  take_profit: 53000,
};

describe("checkOrder", () => {
  beforeEach(() => {
    if (fs.existsSync(HALT_FILE)) fs.rmSync(HALT_FILE);
  });
  after(() => {
    if (fs.existsSync(HALT_FILE)) fs.rmSync(HALT_FILE);
  });

  it("approves a well-formed order inside all limits", async () => {
    const result = await checkOrder(baseOrder, fakeBybit());
    assert.equal(result.approved, true);
    assert.ok(result.checks.every((c) => c.passed));
  });

  it("rejects when HALT_TRADING exists", async () => {
    fs.writeFileSync(HALT_FILE, "");
    const result = await checkOrder(baseOrder, fakeBybit());
    assert.equal(result.approved, false);
    assert.equal(result.reason, "kill_switch");
  });

  it("rejects when daily loss exceeds 5% of equity", async () => {
    const bybit = fakeBybit({ pnlSinceMidnightUtc: async () => -600 }); // -6% of 10k
    const result = await checkOrder(baseOrder, bybit);
    assert.equal(result.approved, false);
    assert.equal(result.reason, "daily_loss_cap");
  });

  it("allows an order right at the 5% daily loss boundary", async () => {
    const bybit = fakeBybit({ pnlSinceMidnightUtc: async () => -500 }); // exactly -5%
    const result = await checkOrder(baseOrder, bybit);
    assert.equal(result.approved, true);
  });

  it("rejects when notional exceeds 30% of equity", async () => {
    const order = { ...baseOrder, qty: 0.1 }; // 0.1 * 50000 = 5000 = 50% of 10k
    const result = await checkOrder(order, fakeBybit());
    assert.equal(result.approved, false);
    assert.equal(result.reason, "notional_cap");
  });

  it("rejects BTC leverage above 10x", async () => {
    const bybit = fakeBybit({ leverage: async () => 11 });
    const result = await checkOrder(baseOrder, bybit);
    assert.equal(result.approved, false);
    assert.equal(result.reason, "leverage_cap");
  });

  it("rejects ETH/SOL leverage above 5x while allowing BTC at the same value", async () => {
    const bybit = fakeBybit({ leverage: async () => 6 });
    const ethResult = await checkOrder({ ...baseOrder, symbol: "ETHUSDT" }, bybit);
    assert.equal(ethResult.approved, false);
    assert.equal(ethResult.reason, "leverage_cap");

    const btcResult = await checkOrder(baseOrder, fakeBybit({ leverage: async () => 6 }));
    assert.equal(btcResult.approved, true);
  });

  it("rejects a limit price more than 2% from mark", async () => {
    const order = { ...baseOrder, price: 52000 }; // ~4% away from 50000 mark
    const result = await checkOrder(order, fakeBybit());
    assert.equal(result.approved, false);
    assert.equal(result.reason, "price_sanity");
  });

  it("rejects a 4th concurrent position", async () => {
    const bybit = fakeBybit({
      openPositions: async () => [
        { symbol: "ETHUSDT", side: "Buy", size: 1, leverage: 3, unrealisedPnl: 0, markPrice: 3000 },
        { symbol: "SOLUSDT", side: "Buy", size: 1, leverage: 3, unrealisedPnl: 0, markPrice: 100 },
        { symbol: "XRPUSDT", side: "Buy", size: 1, leverage: 3, unrealisedPnl: 0, markPrice: 1 },
      ],
    });
    const result = await checkOrder(baseOrder, bybit);
    assert.equal(result.approved, false);
    assert.equal(result.reason, "position_cap");
  });

  it("rejects a second entry on a symbol that already has a position", async () => {
    const bybit = fakeBybit({
      openPositions: async () => [
        { symbol: "BTCUSDT", side: "Buy", size: 0.02, leverage: 5, unrealisedPnl: 0, markPrice: 50000 },
      ],
    });
    const result = await checkOrder(baseOrder, bybit);
    assert.equal(result.approved, false);
    assert.equal(result.reason, "position_cap");
  });
});

describe("checkOrder input_sanity (fail closed on bad data)", () => {
  beforeEach(() => {
    if (fs.existsSync(HALT_FILE)) fs.rmSync(HALT_FILE);
  });
  after(() => {
    if (fs.existsSync(HALT_FILE)) fs.rmSync(HALT_FILE);
  });

  async function expectInputReject(
    order: OrderRequest,
    bybit: BybitClient,
    field: string
  ): Promise<void> {
    const result = await checkOrder(order, bybit);
    assert.equal(result.approved, false);
    assert.equal(result.reason, "input_sanity");
    const last = result.checks[result.checks.length - 1];
    assert.equal(last.name, "input_sanity");
    assert.equal(last.passed, false);
    assert.equal(last.detail?.field, field);
  }

  it("rejects a mark price of 0 (would make notional 0)", async () => {
    await expectInputReject(baseOrder, fakeBybit({ markPrice: async () => 0 }), "mark");
  });

  it("rejects a negative mark price", async () => {
    await expectInputReject(baseOrder, fakeBybit({ markPrice: async () => -50_000 }), "mark");
  });

  it("rejects a NaN mark price", async () => {
    await expectInputReject(baseOrder, fakeBybit({ markPrice: async () => NaN }), "mark");
  });

  it("rejects equity of 0 (missing wallet list)", async () => {
    await expectInputReject(baseOrder, fakeBybit({ equityUsdt: async () => 0 }), "equity");
  });

  it("rejects NaN equity", async () => {
    await expectInputReject(baseOrder, fakeBybit({ equityUsdt: async () => NaN }), "equity");
  });

  it("rejects leverage of 0 reported by the exchange", async () => {
    await expectInputReject(baseOrder, fakeBybit({ leverage: async () => 0 }), "leverage");
  });

  it("rejects NaN leverage reported by the exchange", async () => {
    await expectInputReject(baseOrder, fakeBybit({ leverage: async () => NaN }), "leverage");
  });

  it("rejects NaN today's PnL", async () => {
    await expectInputReject(
      baseOrder,
      fakeBybit({ pnlSinceMidnightUtc: async () => NaN }),
      "todayPnl"
    );
  });

  it("still allows a finite negative PnL inside the cap", async () => {
    const result = await checkOrder(
      baseOrder,
      fakeBybit({ pnlSinceMidnightUtc: async () => -100 })
    );
    assert.equal(result.approved, true);
  });

  it("rejects qty of 0", async () => {
    await expectInputReject({ ...baseOrder, qty: 0 }, fakeBybit(), "qty");
  });

  it("rejects a negative qty", async () => {
    await expectInputReject({ ...baseOrder, qty: -1 }, fakeBybit(), "qty");
  });

  it("rejects a NaN qty", async () => {
    await expectInputReject({ ...baseOrder, qty: NaN }, fakeBybit(), "qty");
  });

  it("rejects a limit price of 0", async () => {
    await expectInputReject({ ...baseOrder, price: 0 }, fakeBybit(), "price");
  });

  it("rejects a negative limit price", async () => {
    await expectInputReject({ ...baseOrder, price: -50_000 }, fakeBybit(), "price");
  });

  it("still approves a sane limit price near mark", async () => {
    const result = await checkOrder({ ...baseOrder, price: 50_100 }, fakeBybit());
    assert.equal(result.approved, true);
    assert.ok(result.checks.every((c) => c.passed));
  });

  it("checks the kill switch before input sanity", async () => {
    fs.writeFileSync(HALT_FILE, "");
    const result = await checkOrder({ ...baseOrder, qty: 0 }, fakeBybit());
    assert.equal(result.approved, false);
    assert.equal(result.reason, "kill_switch");
  });
});

describe("checkClose", () => {
  before(() => {
    if (fs.existsSync(HALT_FILE)) fs.rmSync(HALT_FILE);
  });
  after(() => {
    if (fs.existsSync(HALT_FILE)) fs.rmSync(HALT_FILE);
  });

  it("allows closures when not halted", () => {
    if (fs.existsSync(HALT_FILE)) fs.rmSync(HALT_FILE);
    assert.equal(checkClose().approved, true);
  });

  it("blocks closures too once the kill switch is on", () => {
    fs.writeFileSync(HALT_FILE, "");
    const result = checkClose();
    assert.equal(result.approved, false);
    assert.equal(result.reason, "kill_switch");
    fs.rmSync(HALT_FILE);
  });
});

describe("checkLeverage", () => {
  after(() => {
    if (fs.existsSync(HALT_FILE)) fs.rmSync(HALT_FILE);
  });

  it("approves leverage at the symbol cap", () => {
    assert.equal(checkLeverage("BTCUSDT", 10).approved, true);
    assert.equal(checkLeverage("ETHUSDT", 5).approved, true);
  });

  it("rejects leverage above the symbol cap", () => {
    assert.equal(checkLeverage("BTCUSDT", 11).approved, false);
    assert.equal(checkLeverage("SOLUSDT", 6).approved, false);
  });

  it("rejects leverage that is not finite or below 1x", () => {
    if (fs.existsSync(HALT_FILE)) fs.rmSync(HALT_FILE);
    for (const bad of [0, -2, NaN, 0.5]) {
      const result = checkLeverage("BTCUSDT", bad);
      assert.equal(result.approved, false, `leverage ${bad} should be rejected`);
      assert.equal(result.reason, "input_sanity");
    }
  });

  it("approves leverage of exactly 1x", () => {
    if (fs.existsSync(HALT_FILE)) fs.rmSync(HALT_FILE);
    const result = checkLeverage("BTCUSDT", 1);
    assert.equal(result.approved, true);
    assert.ok(result.checks.every((c) => c.passed));
  });
});

// Audit finding 4: symbol allow-list, stop / take-profit side, maximum stop
// distance and the strategy's 1% risk rule. Fake client: BTC mark 50,000,
// equity 10,000, so the risk cap is 10,000 * 1% * 1.05 = 105 USDT.
describe("checkOrder order-shape checks (audit finding 4)", () => {
  beforeEach(() => {
    if (fs.existsSync(HALT_FILE)) fs.rmSync(HALT_FILE);
  });
  after(() => {
    if (fs.existsSync(HALT_FILE)) fs.rmSync(HALT_FILE);
  });

  async function expectReject(order: OrderRequest, reason: string, bybit = fakeBybit()) {
    const result = await checkOrder(order, bybit);
    assert.equal(result.approved, false, `expected ${reason}`);
    assert.equal(result.reason, reason);
    return result;
  }

  it("constants match STRATEGY.md and the documented bounds", () => {
    assert.equal(RISK_PER_TRADE_PCT, 0.01);
    assert.equal(RISK_TOLERANCE, 0.05);
    assert.equal(MAX_STOP_DISTANCE_PCT, 0.1);
  });

  it("rejects a symbol outside the strategy's three pairs", async () => {
    await expectReject({ ...baseOrder, symbol: "PEPEUSDT" }, "symbol_allowlist");
  });

  it("rejects a lowercase or padded symbol instead of normalising it", async () => {
    await expectReject({ ...baseOrder, symbol: "btcusdt" }, "symbol_allowlist");
    await expectReject({ ...baseOrder, symbol: " BTCUSDT" }, "symbol_allowlist");
  });

  it("rejects an empty symbol", async () => {
    await expectReject({ ...baseOrder, symbol: "" }, "symbol_allowlist");
  });

  it("rejects btcusdt while a BTCUSDT position is open", async () => {
    const bybit = fakeBybit({
      openPositions: async () => [
        { symbol: "BTCUSDT", side: "Buy", size: 0.01, leverage: 5, unrealisedPnl: 0, markPrice: 50000 },
      ],
    });
    await expectReject({ ...baseOrder, symbol: "btcusdt" }, "symbol_allowlist", bybit);
  });

  it("treats an open position reported in another case as the same symbol", async () => {
    const bybit = fakeBybit({
      openPositions: async () => [
        { symbol: "btcusdt", side: "Buy", size: 0.01, leverage: 5, unrealisedPnl: 0, markPrice: 50000 },
      ],
    });
    await expectReject(baseOrder, "position_cap", bybit);
  });

  it("rejects an unknown side", async () => {
    const result = await expectReject(
      { ...baseOrder, side: "flat" as unknown as OrderRequest["side"] },
      "input_sanity"
    );
    assert.equal(result.checks.at(-1)?.detail?.field, "side");
  });

  it("rejects an entry with no stop loss", async () => {
    const result = await expectReject({ ...baseOrder, stop: undefined }, "input_sanity");
    assert.equal(result.checks.at(-1)?.detail?.field, "stop");
  });

  it("rejects an entry with no take profit", async () => {
    const result = await expectReject({ ...baseOrder, take_profit: undefined }, "input_sanity");
    assert.equal(result.checks.at(-1)?.detail?.field, "take_profit");
  });

  it("rejects a long with the stop above the mark", async () => {
    await expectReject({ ...baseOrder, stop: 51000, take_profit: 53000 }, "stop_tp_side");
  });

  it("rejects a long with the stop exactly at the mark", async () => {
    await expectReject({ ...baseOrder, stop: 50000 }, "stop_tp_side");
  });

  it("rejects a long with the take profit below the mark", async () => {
    await expectReject({ ...baseOrder, take_profit: 49500 }, "stop_tp_side");
  });

  it("rejects a short with the stop below the mark", async () => {
    await expectReject(
      { ...baseOrder, side: "short", stop: 49000, take_profit: 47000 },
      "stop_tp_side"
    );
  });

  it("rejects a short with the take profit above the mark", async () => {
    await expectReject(
      { ...baseOrder, side: "short", stop: 51000, take_profit: 52000 },
      "stop_tp_side"
    );
  });

  it("approves a short with the stop above and take profit below the mark", async () => {
    const result = await checkOrder(
      { ...baseOrder, side: "short", stop: 51000, take_profit: 47000 },
      fakeBybit()
    );
    assert.equal(result.approved, true);
    assert.ok(result.checks.every((c) => c.passed));
  });

  it("rejects a long with a near-zero stop (no real stop loss)", async () => {
    await expectReject({ ...baseOrder, stop: 0.0001 }, "stop_distance");
  });

  it("rejects a stop just beyond the maximum distance", async () => {
    // 10.2% below mark; qty tiny so the risk rule alone would pass.
    await expectReject({ ...baseOrder, qty: 0.001, stop: 44900 }, "stop_distance");
  });

  it("allows a stop exactly at the maximum distance", async () => {
    const result = await checkOrder({ ...baseOrder, qty: 0.01, stop: 45000 }, fakeBybit());
    assert.equal(result.approved, true); // risk 0.01 * 5000 = 50 <= 105
  });

  it("rejects an order that risks more than 1% of equity (plus tolerance)", async () => {
    // 0.06 * |50000 - 48000| = 120 USDT > 105; notional 3000 is within the 30% cap.
    const result = await expectReject({ ...baseOrder, qty: 0.06, stop: 48000 }, "risk_per_trade");
    const step = result.checks.find((c) => c.name === "risk_per_trade");
    assert.equal(step?.detail?.risk, 120);
  });

  it("approves exactly 1% risk and risk inside the tolerance", async () => {
    const exact = await checkOrder({ ...baseOrder, qty: 0.05, stop: 48000 }, fakeBybit()); // 100
    assert.equal(exact.approved, true);
    const inTol = await checkOrder({ ...baseOrder, qty: 0.052, stop: 48000 }, fakeBybit()); // 104
    assert.equal(inTol.approved, true);
  });

  it("checks the kill switch before the symbol allow-list", async () => {
    fs.writeFileSync(HALT_FILE, "");
    await expectReject({ ...baseOrder, symbol: "PEPEUSDT" }, "kill_switch");
  });
});

describe("checkLeverage symbol allow-list (audit finding 4)", () => {
  beforeEach(() => {
    if (fs.existsSync(HALT_FILE)) fs.rmSync(HALT_FILE);
  });

  it("rejects leverage changes on symbols outside the strategy", () => {
    for (const bad of ["PEPEUSDT", "btcusdt", ""]) {
      const result = checkLeverage(bad, 2);
      assert.equal(result.approved, false, `${JSON.stringify(bad)} should be rejected`);
      assert.equal(result.reason, "symbol_allowlist");
    }
  });
});

// Audit finding 9: the kill switch must fail CLOSED. Only ENOENT means "not
// halted"; any other stat error means halted.
describe("haltState (audit finding 9)", () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "halt-test-"));
  after(() => fs.rmSync(dir, { recursive: true, force: true }));

  function errno(code: string): Error {
    return Object.assign(new Error(code), { code });
  }

  it("missing file: not halted", () => {
    assert.deepEqual(haltState(path.join(dir, "HALT_TRADING")), { halted: false });
  });

  it("present file: halted", () => {
    const f = path.join(dir, "HALT_PRESENT");
    fs.writeFileSync(f, "");
    assert.deepEqual(haltState(f), { halted: true });
  });

  it("permission error: halted, with the reason", () => {
    const s = haltState("/x/HALT", () => {
      throw errno("EACCES");
    });
    assert.equal(s.halted, true);
    assert.match(s.error ?? "", /EACCES/);
  });

  it("an error with no code: halted", () => {
    const s = haltState("/x/HALT", () => {
      throw new Error("boom");
    });
    assert.equal(s.halted, true);
    assert.match(s.error ?? "", /boom/);
  });

  it("a real path that can't be stat'd (ENOTDIR): halted", () => {
    const file = path.join(dir, "plain-file");
    fs.writeFileSync(file, "");
    const s = haltState(path.join(file, "HALT_TRADING"));
    assert.equal(s.halted, true);
    assert.match(s.error ?? "", /ENOTDIR/);
  });

  it("only ENOENT counts as not halted", () => {
    for (const code of ["EACCES", "EPERM", "EIO", "ELOOP", "ENAMETOOLONG", "ENOTDIR"]) {
      const s = haltState("/x/HALT", () => {
        throw errno(code);
      });
      assert.equal(s.halted, true, `${code} must fail closed`);
    }
    assert.equal(
      haltState("/x/HALT", () => {
        throw errno("ENOENT");
      }).halted,
      false
    );
  });
});
