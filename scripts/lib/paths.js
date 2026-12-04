import path from "node:path";
import { fileURLToPath } from "node:url";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

// scripts/lib -> scripts -> project root
export const BOT_DIR = path.resolve(__dirname, "..", "..");

/**
 * Same env names the risk gate reads (risk-gate/src/paths.ts), so /halt and
 * /resume act on the file the gate actually checks. Set them to the same
 * absolute paths in the scripts' environment; unset -> old in-folder path.
 * A relative value throws rather than pointing at the wrong file.
 */
function fromEnv(name, fallback) {
  const raw = process.env[name];
  if (raw === undefined || raw.trim() === "") return fallback;
  if (!path.isAbsolute(raw)) throw new Error(`${name} must be an absolute path, got ${JSON.stringify(raw)}`);
  return path.resolve(raw);
}

export const HALT_FILE = fromEnv("RISK_GATE_HALT_FILE", path.join(BOT_DIR, "HALT_TRADING"));
export const RISK_GATE_ENTRY = fromEnv(
  "RISK_GATE_ENTRY",
  path.join(BOT_DIR, "risk-gate", "dist", "index.js")
);

export const MEMORY_DIR = path.join(BOT_DIR, "memory");
export const DECISION_FILE = path.join(MEMORY_DIR, "decision.json");
export const TRADES_FILE = path.join(MEMORY_DIR, "trades.jsonl");
export const LEARNINGS_FILE = path.join(MEMORY_DIR, "learnings.md");

export const LOG_DIR = path.join(BOT_DIR, "logs");
export const AUDIT_LOG = fromEnv("RISK_GATE_AUDIT_LOG", path.join(LOG_DIR, "audit.jsonl"));
export const POSITION_LOG = path.join(LOG_DIR, "position.log");
export const FUNDING_LOG = path.join(LOG_DIR, "funding.log");

// Internal bookkeeping for these scripts only (not part of the documented
// memory/ schema, so it lives in its own hidden directory).
export const STATE_DIR = path.join(BOT_DIR, "scripts", ".state");
export const POSITION_SNAPSHOT_FILE = path.join(STATE_DIR, "positions.json");
export const POSITION_FAILURES_FILE = path.join(STATE_DIR, "position_failures.json");
export const TELEGRAM_OFFSET_FILE = path.join(STATE_DIR, "telegram_offset.json");

/** Pairs traded by STRATEGY.md. Keep this in sync with that file's "Pairs" line. */
export const PAIRS = ["BTCUSDT", "ETHUSDT", "SOLUSDT"];
