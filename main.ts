// News image entry for Friday 4 December 2026 (make.fun news-image-20261204).
// The front page is rendered offline and shipped in this repository as
// entry.png. This program copies that file to the output directory byte
// for byte, with no network and no clock, so two runs always write
// identical bytes. The output directory comes from MAKEFUN_OUTPUT_DIR,
// else the first argument, else ./out. All paths are resolved from this
// script's own directory, never from the working directory.
import { copyFileSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { createHash } from "node:crypto";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, "entry.png");
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? process.argv[2] ?? "out";
const target = join(outDir, "entry.png");

mkdirSync(outDir, { recursive: true });
copyFileSync(source, target);

const digest = (path) =>
  createHash("sha256").update(readFileSync(path)).digest("hex");
const got = statSync(target).size;
const want = statSync(source).size;
if (got !== want || digest(target) !== digest(source)) {
  throw new Error(`entry.png copy failed: wrote ${got} bytes, expected ${want}`);
}
console.log(`wrote ${target} (${got} bytes, sha256 ${digest(target).slice(0, 12)}…)`);
