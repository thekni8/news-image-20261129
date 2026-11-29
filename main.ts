// Entry runner for news-image-20261129.
// The artwork ships beside this file as entry.png; the job here is
// only to place a copy where the harness expects to collect it.
// The copy is byte-for-byte, so repeated runs stay identical.

import { copyFileSync, mkdirSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

const here = fileURLToPath(new URL(".", import.meta.url));
const source = join(here, "entry.png");

const requested = process.env.MAKEFUN_OUTPUT_DIR?.trim();
const outDir = requested ? requested : "/output";
const destination = join(outDir, "entry.png");

mkdirSync(outDir, { recursive: true });
copyFileSync(source, destination);
