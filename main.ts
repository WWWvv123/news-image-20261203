#!/usr/bin/env node
// news-image-20261203 — copy entry.png into MAKEFUN_OUTPUT_DIR and self-check.
//
// Usage:
//   MAKEFUN_OUTPUT_DIR=out node main.ts
//
// The output is byte-identical to entry.png, so running this twice
// (or into two different directories) always produces identical files.

import { copyFileSync, existsSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const MAX_BYTES = 1048576; // 1 MiB
const EXPECTED_WIDTH = 1024;
const EXPECTED_HEIGHT = 1024;

// PNG signature (8 bytes) + IHDR chunk: width and height are big-endian
// uint32 values at byte offsets 16 and 20.
const PNG_SIGNATURE = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);

function fail(message) {
  console.error(`error: ${message}`);
  process.exit(1);
}

function pngDimensions(buffer) {
  if (buffer.length < 33) {
    return null;
  }
  if (!buffer.subarray(0, 8).equals(PNG_SIGNATURE)) {
    return null;
  }
  if (buffer.toString("ascii", 12, 16) !== "IHDR") {
    return null;
  }
  return {
    width: buffer.readUInt32BE(16),
    height: buffer.readUInt32BE(20),
  };
}

function main() {
  const scriptDir = dirname(fileURLToPath(import.meta.url));
  const sourcePath = resolve(scriptDir, "entry.png");

  const outputDir = process.env.MAKEFUN_OUTPUT_DIR;
  if (!outputDir) {
    fail("MAKEFUN_OUTPUT_DIR is not set (example: MAKEFUN_OUTPUT_DIR=out node main.ts)");
  }

  if (!existsSync(sourcePath)) {
    fail(`entry.png not found at ${sourcePath}`);
  }

  const outputPath = join(resolve(outputDir), "entry.png");
  mkdirSync(dirname(outputPath), { recursive: true });
  copyFileSync(sourcePath, outputPath);

  // ---- self-checks on the copied file ---------------------------------
  if (!existsSync(outputPath)) {
    fail(`output was not created at ${outputPath}`);
  }
  const size = statSync(outputPath).size;
  if (size > MAX_BYTES) {
    fail(`output is ${size} bytes, over the ${MAX_BYTES} byte limit`);
  }
  const bytes = readFileSync(outputPath);
  const dims = pngDimensions(bytes);
  if (dims === null) {
    fail("output is not a valid PNG file");
  }
  if (dims.width !== EXPECTED_WIDTH || dims.height !== EXPECTED_HEIGHT) {
    fail(
      `output is ${dims.width}x${dims.height}, expected ` +
        `${EXPECTED_WIDTH}x${EXPECTED_HEIGHT}`,
    );
  }

  console.log(
    `ok: wrote ${outputPath} (${dims.width}x${dims.height}, ${size} bytes)`,
  );
}

main();
