import fs from "node:fs";
import { HALT_FILE } from "./paths.js";

/**
 * Kill-switch state as the scripts see it, failing CLOSED like the gate
 * (risk-gate/src/checks.ts haltState, audit finding 9). Only ENOENT means
 * "not halted"; the file existing, or any other error (permission denied,
 * not a directory, I/O error), means halted, and the reason is logged.
 * `stat` is injectable for tests.
 */
export function haltState(file = HALT_FILE, stat = fs.statSync) {
  try {
    stat(file);
    return { halted: true };
  } catch (err) {
    const code = err?.code;
    if (code === "ENOENT") return { halted: false };
    const error = `cannot check halt file ${file} (${code ?? String(err)}); treating as halted`;
    console.error(error);
    return { halted: true, error };
  }
}
