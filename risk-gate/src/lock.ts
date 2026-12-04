import fs from "node:fs";
import path from "node:path";
import { randomUUID } from "node:crypto";

/**
 * Makes "check + submit" one step per account (audit finding 3).
 *
 * Two layers:
 *  1. An in-process async mutex, so parallel MCP tool calls in one gate
 *     process run one after another (the second sees the first's position).
 *  2. A cross-process lock file taken with O_EXCL ("wx"), so two gate
 *     processes (overlapping cycles, Telegram's /close subprocess) can't
 *     interleave. If it can't be taken, the action is REJECTED (fail closed).
 */

/** Thrown when the cross-process lock is held or can't be created. */
export class LockUnavailableError extends Error {
  constructor(message: string) {
    super(message);
    this.name = "LockUnavailableError";
  }
}

/**
 * A lock file older than this is treated as stale even if its PID is alive
 * (PIDs get reused after a crash). The lock is held only for one check +
 * submit; Node's fetch gives up on a silent server after ~300s by default
 * (undici headers/body timeouts), so 10 minutes is well past any live holder.
 */
export const LOCK_STALE_MS = 10 * 60 * 1000;

/** Minimal FIFO async mutex. */
export class AsyncMutex {
  private tail: Promise<void> = Promise.resolve();

  async runExclusive<T>(fn: () => Promise<T>): Promise<T> {
    let release!: () => void;
    const next = new Promise<void>((resolve) => (release = resolve));
    const prev = this.tail;
    this.tail = prev.then(() => next);
    await prev;
    try {
      return await fn();
    } finally {
      release();
    }
  }
}

interface LockOwner {
  pid: number;
  token: string;
  ts: string;
}

function pidAlive(pid: unknown): boolean {
  if (typeof pid !== "number" || !Number.isInteger(pid) || pid <= 0) return false;
  try {
    process.kill(pid, 0);
    return true;
  } catch (err) {
    // EPERM: the process exists but belongs to another user -> alive.
    return (err as NodeJS.ErrnoException).code !== "ESRCH";
  }
}

/** True only when we can positively show the existing lock is abandoned. */
function isStale(lockPath: string, now: number, staleMs: number): boolean {
  let stat: fs.Stats;
  let raw: string;
  try {
    stat = fs.statSync(lockPath);
    raw = fs.readFileSync(lockPath, "utf8");
  } catch (err) {
    // Vanished between our open and stat: let the caller retry.
    if ((err as NodeJS.ErrnoException).code === "ENOENT") return true;
    return false;
  }
  if (now - stat.mtimeMs > staleMs) return true;
  let owner: Partial<LockOwner> | undefined;
  try {
    owner = JSON.parse(raw);
  } catch {
    // Half-written or corrupt: only the age rule above can clear it.
    return false;
  }
  return !pidAlive(owner?.pid);
}

export interface FileLockOptions {
  staleMs?: number;
  now?: () => number;
  warn?: (message: string) => void;
}

/**
 * Takes the lock file or throws LockUnavailableError. Returns a release
 * function that removes the file only if it still holds our token.
 */
export function acquireFileLock(lockPath: string, opts: FileLockOptions = {}): () => void {
  const staleMs = opts.staleMs ?? LOCK_STALE_MS;
  const now = opts.now ?? Date.now;
  const token = randomUUID();
  const body = JSON.stringify({ pid: process.pid, token, ts: new Date(now()).toISOString() });

  for (let attempt = 0; attempt < 2; attempt++) {
    let fd: number;
    try {
      fs.mkdirSync(path.dirname(lockPath), { recursive: true });
      fd = fs.openSync(lockPath, "wx", 0o640);
    } catch (err) {
      const code = (err as NodeJS.ErrnoException).code;
      if (code === "EEXIST" && attempt === 0 && isStale(lockPath, now(), staleMs)) {
        opts.warn?.(`removing stale trade lock ${lockPath}`);
        try {
          fs.rmSync(lockPath, { force: true });
        } catch (rmErr) {
          throw new LockUnavailableError(
            `stale trade lock ${lockPath} could not be removed: ${(rmErr as Error).message}`
          );
        }
        continue;
      }
      if (code === "EEXIST") {
        throw new LockUnavailableError(
          `another gate process holds the trade lock (${lockPath})`
        );
      }
      throw new LockUnavailableError(
        `could not create trade lock ${lockPath}: ${(err as Error).message}`
      );
    }
    try {
      fs.writeSync(fd, body);
    } catch (err) {
      fs.closeSync(fd);
      fs.rmSync(lockPath, { force: true });
      throw new LockUnavailableError(`could not write trade lock ${lockPath}: ${(err as Error).message}`);
    }
    fs.closeSync(fd);
    return () => {
      try {
        const owner = JSON.parse(fs.readFileSync(lockPath, "utf8")) as Partial<LockOwner>;
        if (owner.token === token) fs.rmSync(lockPath, { force: true });
      } catch {
        // Already gone or replaced: nothing of ours to remove.
      }
    };
  }
  throw new LockUnavailableError(`could not take trade lock ${lockPath}`);
}

export type ExclusiveFn = <T>(fn: () => Promise<T>) => Promise<T>;

/**
 * One instance per gate process: in-process mutex first (so parallel calls
 * in this process queue instead of failing), then the cross-process file
 * lock (fails closed if another process holds it).
 */
export function createTradeLock(lockPath: string, opts: FileLockOptions = {}): ExclusiveFn {
  const mutex = new AsyncMutex();
  return <T>(fn: () => Promise<T>) =>
    mutex.runExclusive(async () => {
      const release = acquireFileLock(lockPath, opts);
      try {
        return await fn();
      } finally {
        release();
      }
    });
}
