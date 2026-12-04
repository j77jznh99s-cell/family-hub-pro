import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { after, describe, it } from "node:test";
import { haltState } from "./halt.js";

// Audit finding 9: fail closed. Temp files only; never the real halt file.
describe("haltState (scripts, audit finding 9)", () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "halt-scripts-"));
  after(() => fs.rmSync(dir, { recursive: true, force: true }));
  const errno = (code) => Object.assign(new Error(code), { code });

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
    assert.match(s.error, /EACCES/);
  });

  it("a real path that can't be stat'd (ENOTDIR): halted", () => {
    const file = path.join(dir, "plain-file");
    fs.writeFileSync(file, "");
    const s = haltState(path.join(file, "HALT_TRADING"));
    assert.equal(s.halted, true);
    assert.match(s.error, /ENOTDIR/);
  });
});
