// News image entry for Friday 4 December 2026 (make.fun news-image-20261204).
// The image is rendered offline and shipped in this repository as entry.png;
// this program copies it to the output file, byte for byte, with no network
// and no clock, so two runs always write identical bytes.
import { copyFileSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { createHash } from "node:crypto";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const repoRoot = dirname(fileURLToPath(import.meta.url));
const source = join(repoRoot, "entry.png");
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const target = join(outDir, "entry.png");

mkdirSync(outDir, { recursive: true });
copyFileSync(source, target);

const written = statSync(target).size;
const expected = statSync(source).size;
if (written !== expected) {
  throw new Error(`entry.png size mismatch: wrote ${written}, expected ${expected}`);
}
const hash = (path: string): string =>
  createHash("sha256").update(readFileSync(path)).digest("hex");
if (hash(target) !== hash(source)) {
  throw new Error("entry.png copy failed integrity check");
}
console.log(`wrote ${target} (${written} bytes, sha256 ${hash(target).slice(0, 12)}…)`);
