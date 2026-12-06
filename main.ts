// News Image — 5 December 2026 entry (Node 22, standard library only).
//
// The image itself is built ahead of time by compose.py (Pillow) and stored
// beside this file as entry.png. This program copies it to the output
// directory and reports, on stderr, every gate limit it is past, so a local
// run shows a problem before submission. It never touches the network and
// always writes the same bytes.
//
// Local run:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, readFileSync } from "node:fs";
import { join } from "node:path";

const MAX_BYTES = 1048576; // 1 MiB
const MAX_SIDE = 1024; // pixels
const PNG_MAGIC = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];

const source = new URL("./entry.png", import.meta.url);
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const target = join(outDir, "entry.png");

const bytes = readFileSync(source);
const problems: string[] = [];

if (bytes.length > MAX_BYTES) {
  problems.push(
    `picture cap: entry.png is ${bytes.length.toLocaleString("en-US")} bytes (max ${MAX_BYTES.toLocaleString("en-US")})`,
  );
}

const dims = pngDimensions(bytes);
if (dims === null) {
  problems.push("picture: entry.png is not a PNG whose size can be read");
} else {
  if (dims.width > MAX_SIDE || dims.height > MAX_SIDE) {
    problems.push(
      `picture cap: entry.png is ${dims.width}x${dims.height} pixels (max ${MAX_SIDE}x${MAX_SIDE})`,
    );
  }
  if (dims.width < 1 || dims.height < 1) {
    problems.push(`picture cap: entry.png is ${dims.width}x${dims.height} pixels (min 1x1)`);
  }
}

copyFileSync(source, target);

if (problems.length > 0) {
  const facts =
    dims === null
      ? `${bytes.length.toLocaleString("en-US")} bytes`
      : `${bytes.length.toLocaleString("en-US")} bytes, ${dims.width}x${dims.height} pixels`;
  console.error(`main.ts: copied entry.png (${facts}), but the gate refuses it:`);
  for (const line of problems) console.error(`  ${line}`);
} else {
  const size = dims === null ? "?" : `${dims.width}x${dims.height}`;
  console.error(`main.ts: copied entry.png (${bytes.length} bytes, ${size}) — within the gate`);
}

/** Width and height from a PNG's IHDR chunk, or null when not a PNG. */
function pngDimensions(b: Buffer): { width: number; height: number } | null {
  if (b.length < 33) return null;
  for (let i = 0; i < PNG_MAGIC.length; i++) {
    if (b[i] !== PNG_MAGIC[i]) return null;
  }
  if (b.toString("ascii", 12, 16) !== "IHDR") return null;
  return { width: b.readUInt32BE(16), height: b.readUInt32BE(20) };
}
