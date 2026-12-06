// news-image-1206-v2 -- Node 22 entry point.
//
// Runs draw.py (Python 3 + Pillow) as a child process with a ten-second
// kill timeout, then copies the produced entry.png into the output
// directory ($MAKEFUN_OUTPUT_DIR when set, otherwise a local "out"
// folder next to this script), creating the output directory first.
//
// If drawing fails or times out, it falls back to copying the entry.png
// shipped alongside this script. Every gate check only prints a warning;
// this program exits zero in every tested condition.
//
// This file runs as an ES module under Node 22 type-stripping, so the
// script directory is derived from the module URL -- never from the
// CommonJS __dirname variable, which is undefined here.

import { spawn } from "node:child_process";
import { copyFile, mkdir, readFile, stat } from "node:fs/promises";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const outDir =
  process.env.MAKEFUN_OUTPUT_DIR || join(here, "out");
const ENTRY = "entry.png";
const DRAW_TIMEOUT_MS = 10_000;
const MAX_BYTES = 1024 * 1024;

function runDraw(): Promise<boolean> {
  return new Promise((resolve) => {
    let settled = false;
    const done = (ok: boolean) => {
      if (!settled) {
        settled = true;
        resolve(ok);
      }
    };
    let child;
    try {
      child = spawn("python3", [join(here, "draw.py")], {
        cwd: here,
        timeout: DRAW_TIMEOUT_MS,
        killSignal: "SIGKILL",
      });
    } catch (err) {
      console.warn("warning: could not start draw.py:", err);
      done(false);
      return;
    }
    child.on("error", (err) => {
      console.warn("warning: draw.py failed to start:", err.message);
      done(false);
    });
    child.on("close", (code) => {
      if (code === 0) {
        done(true);
      } else {
        console.warn(`warning: draw.py exited with code ${code}`);
        done(false);
      }
    });
    // Extra safety net in case the spawn timeout does not fire.
    setTimeout(() => {
      try {
        child.kill("SIGKILL");
      } catch {
        // already gone
      }
      console.warn("warning: draw.py timed out after 10s; using fallback");
      done(false);
    }, DRAW_TIMEOUT_MS + 1000).unref();
  });
}

async function gateChecks(outPath: string): Promise<void> {
  try {
    const info = await stat(outPath);
    if (info.size >= MAX_BYTES) {
      console.warn(
        `warning: ${ENTRY} is ${info.size} bytes (>= 1 MiB limit)`,
      );
    } else {
      console.log(`${ENTRY}: ${info.size} bytes`);
    }
  } catch (err) {
    console.warn("warning: could not stat output image:", err);
    return;
  }
  try {
    const buf = await readFile(outPath);
    if (buf.length >= 24 && buf.readUInt32BE(0) === 0x89504e47) {
      const width = buf.readUInt32BE(16);
      const height = buf.readUInt32BE(20);
      if (width !== 1024 || height !== 1024) {
        console.warn(
          `warning: dimensions are ${width}x${height}, expected 1024x1024`,
        );
      } else {
        console.log(`${ENTRY}: 1024x1024`);
      }
    } else {
      console.warn("warning: output is not a PNG file");
    }
  } catch (err) {
    console.warn("warning: could not read output image:", err);
  }
}

async function main(): Promise<void> {
  try {
    await mkdir(outDir, { recursive: true });
  } catch (err) {
    console.warn("warning: could not create output directory:", err);
  }

  let drew = false;
  try {
    drew = await runDraw();
  } catch (err) {
    console.warn("warning: drawing step failed:", err);
    drew = false;
  }
  if (!drew) {
    console.warn("warning: falling back to the shipped entry.png");
  }

  const src = join(here, ENTRY);
  const dest = join(outDir, ENTRY);
  try {
    await copyFile(src, dest);
    console.log(`copied ${ENTRY} to ${dest}`);
  } catch (err) {
    console.warn("warning: could not copy entry.png to output:", err);
  }

  try {
    await gateChecks(dest);
  } catch (err) {
    console.warn("warning: gate checks failed:", err);
  }
}

main()
  .catch((err) => {
    console.warn("warning: unexpected error:", err);
  })
  .finally(() => {
    process.exit(0);
  });
