import path from "node:path";
import { fileURLToPath } from "node:url";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

/** risk-gate/dist -> risk-gate */
export const RISK_GATE_DIR = path.resolve(__dirname, "..");
/** risk-gate -> project root, resolved from the running file's own location.
 *  Only used for the fallback paths below. */
export const BOT_DIR = path.resolve(RISK_GATE_DIR, "..");

/**
 * Where the gate keeps the files it trusts (audit finding 1). Set these in
 * the gate's launch environment to absolute paths OUTSIDE the bot folder, in
 * a directory the model (Codex user) can't write:
 *   RISK_GATE_HALT_FILE  kill switch; its existence blocks every write
 *   RISK_GATE_AUDIT_LOG  append-only audit log (JSON lines)
 *   RISK_GATE_LOCK_FILE  cross-process trade lock (see lock.ts)
 * Unset -> the old in-folder path, plus a startup warning. A set but relative
 * value is an error: the gate refuses to start rather than guess.
 */
export const PATH_ENV = {
  haltFile: "RISK_GATE_HALT_FILE",
  auditLog: "RISK_GATE_AUDIT_LOG",
  lockFile: "RISK_GATE_LOCK_FILE",
} as const;

export interface GatePaths {
  haltFile: string;
  auditLog: string;
  lockFile: string;
  /** Operator warnings to print once at startup (stderr). */
  warnings: string[];
}

function isInside(child: string, parent: string): boolean {
  const rel = path.relative(parent, child);
  return rel === "" || (!rel.startsWith("..") && !path.isAbsolute(rel));
}

/** Pure resolver; exported for tests. Throws on a relative configured path. */
export function resolveGatePaths(
  env: Record<string, string | undefined>,
  botDir: string
): GatePaths {
  const fallback = {
    haltFile: path.join(botDir, "HALT_TRADING"),
    auditLog: path.join(botDir, "logs", "audit.jsonl"),
    lockFile: path.join(botDir, "logs", "risk-gate.lock"),
  };
  const warnings: string[] = [];
  const out = {} as Omit<GatePaths, "warnings">;
  for (const key of Object.keys(PATH_ENV) as (keyof typeof PATH_ENV)[]) {
    const name = PATH_ENV[key];
    const raw = env[name];
    if (raw === undefined || raw.trim() === "") {
      out[key] = fallback[key];
      warnings.push(
        `${name} is not set; using ${fallback[key]} inside the bot folder, which the model can write. ` +
          `Set it to an absolute path outside the bot folder (see README "Hardened install").`
      );
      continue;
    }
    if (!path.isAbsolute(raw)) {
      throw new Error(`${name} must be an absolute path, got ${JSON.stringify(raw)}`);
    }
    const resolved = path.resolve(raw);
    if (isInside(resolved, botDir)) {
      warnings.push(`${name}=${resolved} is inside the bot folder (${botDir}), which the model can write.`);
    }
    out[key] = resolved;
  }
  return { ...out, warnings };
}

const resolved = resolveGatePaths(process.env, BOT_DIR);

export const PATH_WARNINGS: readonly string[] = resolved.warnings;
export const HALT_FILE = resolved.haltFile;
export const AUDIT_LOG = resolved.auditLog;
export const LOG_DIR = path.dirname(AUDIT_LOG);
/** Cross-process trade lock taken around check + submit (see lock.ts). */
export const LOCK_FILE = resolved.lockFile;
