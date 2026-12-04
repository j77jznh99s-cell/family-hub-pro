import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { describe, it } from "node:test";
import { fileURLToPath } from "node:url";
import { FALLBACK_ENV_ALLOWLIST, HARDENED_ENV_ALLOWLIST, gateLaunch } from "./gate-launch.js";
import { READ_KEY_ENV, READ_SECRET_ENV, readCredentials } from "./bybit.js";

// Audit finding 5. Pure config tests with fake values: nothing here starts the
// gate, talks to Bybit or Telegram, or reads a real secret.
const FAKE = {
  PATH: "/usr/bin:/bin",
  HOME: "/home/u",
  TELEGRAM_BOT_TOKEN: "fake-telegram-token",
  TELEGRAM_CHAT_ID: "123",
  BYBIT_READ_API_KEY: "fake-read-key",
  BYBIT_READ_API_SECRET: "fake-read-secret",
  BYBIT_API_KEY: "fake-trade-key",
  BYBIT_API_SECRET: "fake-trade-secret",
  RISK_GATE_HALT_FILE: "/var/lib/risk-gate/HALT_TRADING",
  RISK_GATE_AUDIT_LOG: "/var/lib/risk-gate/audit.jsonl",
  RISK_GATE_LOCK_FILE: "/var/lib/risk-gate/risk-gate.lock",
  SOME_OTHER_SECRET: "x",
};

function assertNoLeaks(env) {
  for (const k of Object.keys(env)) assert.ok(!/TELEGRAM/.test(k), `${k} must not reach the gate`);
  assert.ok(!(READ_KEY_ENV in env) && !(READ_SECRET_ENV in env), "read-only key must not reach the gate");
  assert.ok(!("SOME_OTHER_SECRET" in env) && !("HOME" in env));
  const values = Object.values(env);
  assert.ok(!values.includes("fake-telegram-token") && !values.includes("fake-read-secret"));
}

describe("gateLaunch hardened (RISK_GATE_START_CMD set)", () => {
  const env = { ...FAKE, BYBIT_TESTNET: "false", RISK_GATE_START_CMD: "/opt/risk-gate/bin/start-gate.sh" };

  it("starts the gate via sudo -n -u riskgate start-gate.sh", () => {
    const l = gateLaunch(env, "/unused");
    assert.equal(l.mode, "hardened");
    assert.equal(l.command, "sudo");
    assert.deepEqual(l.args, ["-n", "-u", "riskgate", "/opt/risk-gate/bin/start-gate.sh"]);
  });

  it("passes only allow-listed keys: PATH, never the trading or read key or Telegram token", () => {
    const l = gateLaunch(env, "/unused");
    assert.deepEqual(Object.keys(l.env), ["PATH"]);
    for (const k of Object.keys(l.env)) assert.ok(HARDENED_ENV_ALLOWLIST.includes(k));
    assertNoLeaks(l.env);
    assert.ok(!("BYBIT_API_KEY" in l.env) && !("BYBIT_API_SECRET" in l.env));
  });

  it("warns when the trading key is sitting in the Telegram process", () => {
    assert.match(gateLaunch(env, "/unused").warnings.join(" "), /trading key/);
    const clean = { ...env };
    delete clean.BYBIT_API_KEY;
    delete clean.BYBIT_API_SECRET;
    assert.deepEqual(gateLaunch(clean, "/unused").warnings, []);
  });

  it("honours RISK_GATE_USER and rejects bad values", () => {
    assert.equal(gateLaunch({ ...env, RISK_GATE_USER: "gate2" }, "/unused").args[2], "gate2");
    assert.throws(() => gateLaunch({ ...env, RISK_GATE_USER: "-root" }, "/unused"), /RISK_GATE_USER/);
    assert.throws(() => gateLaunch({ ...env, RISK_GATE_USER: "a b" }, "/unused"), /RISK_GATE_USER/);
    assert.throws(() => gateLaunch({ ...env, RISK_GATE_START_CMD: "bin/start-gate.sh" }, "/unused"), /absolute/);
  });
});

describe("gateLaunch fallback (RISK_GATE_START_CMD unset)", () => {
  it("testnet: in-folder gate, allow-listed env with a warning", () => {
    const l = gateLaunch({ ...FAKE, BYBIT_TESTNET: "true" }, "/bot/risk-gate/dist/index.js", "/usr/bin/node");
    assert.equal(l.mode, "fallback");
    assert.equal(l.command, "/usr/bin/node");
    assert.deepEqual(l.args, ["/bot/risk-gate/dist/index.js"]);
    for (const k of Object.keys(l.env)) assert.ok(FALLBACK_ENV_ALLOWLIST.includes(k), `${k} not allow-listed`);
    assertNoLeaks(l.env);
    assert.equal(l.env.BYBIT_TESTNET, "true");
    assert.equal(l.env.RISK_GATE_HALT_FILE, FAKE.RISK_GATE_HALT_FILE);
    assert.match(l.warnings.join(" "), /RISK_GATE_START_CMD is not set/);
  });

  it("mainnet (or BYBIT_TESTNET unset): refuses to start the gate", () => {
    assert.throws(() => gateLaunch({ ...FAKE, BYBIT_TESTNET: "false" }, "/x"), /hardened install/);
    assert.throws(() => gateLaunch({ ...FAKE }, "/x"), /hardened install/);
    assert.throws(() => gateLaunch({ ...FAKE, BYBIT_TESTNET: "false", RISK_GATE_START_CMD: " " }, "/x"), /hardened install/);
  });
});

describe("telegram-commands.js never passes process.env to the gate", () => {
  it("source uses gateLaunch's env, not process.env, for the transport", () => {
    const src = fs.readFileSync(
      path.join(path.dirname(fileURLToPath(import.meta.url)), "..", "telegram-commands.js"),
      "utf8"
    );
    assert.ok(!/env:\s*process\.env/.test(src));
    assert.match(src, /env:\s*launch\.env/);
  });
});

describe("scripts/ read-only key names (audit finding 5)", () => {
  it("scripts read BYBIT_READ_API_KEY / BYBIT_READ_API_SECRET", () => {
    assert.equal(READ_KEY_ENV, "BYBIT_READ_API_KEY");
    assert.equal(READ_SECRET_ENV, "BYBIT_READ_API_SECRET");
    assert.deepEqual(readCredentials({ BYBIT_READ_API_KEY: "k", BYBIT_READ_API_SECRET: "s" }), {
      key: "k",
      secret: "s",
    });
  });

  it("scripts ignore the gate's trading key names", () => {
    assert.throws(
      () => readCredentials({ BYBIT_API_KEY: "trade", BYBIT_API_SECRET: "trade" }),
      /BYBIT_READ_API_KEY/
    );
  });
});
