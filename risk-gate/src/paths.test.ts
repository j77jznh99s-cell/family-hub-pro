import assert from "node:assert/strict";
import path from "node:path";
import { describe, it } from "node:test";
import { resolveGatePaths } from "./paths.js";

// Audit finding 1: the gate's trusted files can live outside the bot folder.
const bot = path.resolve("/srv/trading-bot");

describe("resolveGatePaths", () => {
  it("uses the env paths when they are absolute and outside the bot folder, with no warnings", () => {
    const p = resolveGatePaths(
      {
        RISK_GATE_HALT_FILE: "/var/lib/risk-gate/HALT_TRADING",
        RISK_GATE_AUDIT_LOG: "/var/lib/risk-gate/audit.jsonl",
        RISK_GATE_LOCK_FILE: "/var/lib/risk-gate/risk-gate.lock",
      },
      bot
    );
    assert.equal(p.haltFile, "/var/lib/risk-gate/HALT_TRADING");
    assert.equal(p.auditLog, "/var/lib/risk-gate/audit.jsonl");
    assert.equal(p.lockFile, "/var/lib/risk-gate/risk-gate.lock");
    assert.deepEqual(p.warnings, []);
  });

  it("falls back to the in-folder paths with one warning each when unset or blank", () => {
    const p = resolveGatePaths({ RISK_GATE_AUDIT_LOG: "  " }, bot);
    assert.equal(p.haltFile, path.join(bot, "HALT_TRADING"));
    assert.equal(p.auditLog, path.join(bot, "logs", "audit.jsonl"));
    assert.equal(p.lockFile, path.join(bot, "logs", "risk-gate.lock"));
    assert.equal(p.warnings.length, 3);
    assert.match(p.warnings[0], /RISK_GATE_HALT_FILE is not set/);
  });

  it("refuses a relative path instead of guessing", () => {
    assert.throws(
      () => resolveGatePaths({ RISK_GATE_HALT_FILE: "state/HALT_TRADING" }, bot),
      /RISK_GATE_HALT_FILE must be an absolute path/
    );
  });

  it("warns when a configured path is inside the bot folder", () => {
    const p = resolveGatePaths(
      {
        RISK_GATE_HALT_FILE: path.join(bot, "state", "HALT"),
        RISK_GATE_AUDIT_LOG: "/var/lib/risk-gate/audit.jsonl",
        RISK_GATE_LOCK_FILE: "/var/lib/risk-gate/lock",
      },
      bot
    );
    assert.equal(p.warnings.length, 1);
    assert.match(p.warnings[0], /inside the bot folder/);
  });

  it("does not treat a sibling folder with the same prefix as inside", () => {
    const p = resolveGatePaths(
      {
        RISK_GATE_HALT_FILE: "/srv/trading-bot-state/HALT",
        RISK_GATE_AUDIT_LOG: "/srv/trading-bot-state/audit.jsonl",
        RISK_GATE_LOCK_FILE: "/srv/trading-bot-state/lock",
      },
      bot
    );
    assert.deepEqual(p.warnings, []);
  });
});
