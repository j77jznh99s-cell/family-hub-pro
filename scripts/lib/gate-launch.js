import path from "node:path";
import { RISK_GATE_ENTRY } from "./paths.js";

/**
 * How scripts/telegram-commands.js starts the risk gate for /close (audit
 * finding 5). The Telegram process must never pass its own environment
 * (Telegram token, read-only Bybit key, anything else) to the gate, so the
 * transport gets ONLY the keys listed here.
 *
 * Hardened (RISK_GATE_START_CMD set, see README 2b): runs
 *   sudo -n -u <RISK_GATE_USER|riskgate> <RISK_GATE_START_CMD>
 * exactly like Codex does. sudo resets the environment and start-gate.sh
 * reads the paths and the trading key from /etc/risk-gate/, so the trading
 * key never lives in the Telegram process. Only PATH is passed (to find sudo).
 *
 * Fallback (unset): starts the in-folder gate as this user, with a warning.
 * It needs the trading key (BYBIT_API_KEY/SECRET) in this process, so it is
 * allowed on testnet only (BYBIT_TESTNET=true); on mainnet /close refuses.
 *
 * The MCP SDK adds its own small default set (HOME, LOGNAME, PATH, SHELL,
 * TERM, USER) on top of this env; none of those carry secrets.
 */
export const HARDENED_ENV_ALLOWLIST = Object.freeze(["PATH"]);
export const FALLBACK_ENV_ALLOWLIST = Object.freeze([
  "PATH",
  "BYBIT_TESTNET",
  "RISK_GATE_HALT_FILE",
  "RISK_GATE_AUDIT_LOG",
  "RISK_GATE_LOCK_FILE",
  // The gate's trading key: fallback (testnet first look) only.
  "BYBIT_API_KEY",
  "BYBIT_API_SECRET",
]);

const USER_RE = /^[a-z_][a-z0-9_-]{0,31}$/;

function pick(env, names) {
  const out = {};
  for (const name of names) {
    const v = env[name];
    if (typeof v === "string" && v !== "") out[name] = v;
  }
  return out;
}

/**
 * Pure: returns { mode, command, args, env, warnings } for StdioClientTransport.
 * Throws when /close must not run (bad config, or mainnet without the
 * hardened launcher).
 */
export function gateLaunch(env = process.env, entry = RISK_GATE_ENTRY, nodePath = process.execPath) {
  const warnings = [];
  const startCmd = env.RISK_GATE_START_CMD;
  if (startCmd !== undefined && startCmd.trim() !== "") {
    if (!path.isAbsolute(startCmd)) {
      throw new Error(`RISK_GATE_START_CMD must be an absolute path, got ${JSON.stringify(startCmd)}`);
    }
    const user = env.RISK_GATE_USER?.trim() || "riskgate";
    if (!USER_RE.test(user)) throw new Error(`RISK_GATE_USER is not a valid user name: ${JSON.stringify(user)}`);
    if (env.BYBIT_API_KEY || env.BYBIT_API_SECRET) {
      warnings.push(
        "BYBIT_API_KEY/BYBIT_API_SECRET (the trading key) are set in the Telegram process's environment. " +
          "They are not passed to the gate and should be removed: only /etc/risk-gate/credentials.env should hold them."
      );
    }
    return {
      mode: "hardened",
      command: "sudo",
      args: ["-n", "-u", user, path.resolve(startCmd)],
      env: pick(env, HARDENED_ENV_ALLOWLIST),
      warnings,
    };
  }

  if (env.BYBIT_TESTNET !== "true") {
    throw new Error(
      "RISK_GATE_START_CMD is not set and BYBIT_TESTNET is not \"true\": /close will not start the gate " +
        "with a trading key in the Telegram process on mainnet. Do the hardened install (README 2b) and set " +
        "RISK_GATE_START_CMD=/opt/risk-gate/bin/start-gate.sh."
    );
  }
  warnings.push(
    "RISK_GATE_START_CMD is not set: /close starts the in-folder gate as this user, which needs the trading key " +
      "in this process's environment. Testnet first look only; set RISK_GATE_START_CMD after the hardened install " +
      "(README 2b)."
  );
  return {
    mode: "fallback",
    command: nodePath,
    args: [entry],
    env: pick(env, FALLBACK_ENV_ALLOWLIST),
    warnings,
  };
}
