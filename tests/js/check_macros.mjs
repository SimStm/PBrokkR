// Node check for web/macros.js against tests/fixtures/macro_cases.json (run by tests/test_macros.py).
// Prints {"ok": n, "failures": [...]} as JSON; exit code 1 on any mismatch.
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const root = join(dirname(fileURLToPath(import.meta.url)), "..", "..");
const { effectiveParams } = await import(pathToFileURL(join(root, "web", "macros.js")).href);
const { cases } = JSON.parse(readFileSync(join(root, "tests", "fixtures", "macro_cases.json"), "utf8"));
const failures = [];
for (const c of cases) {
  const got = effectiveParams(c.base, c.overrides, c.macros);
  for (const key of new Set([...Object.keys(got), ...Object.keys(c.expected)])) {
    if (JSON.stringify(got[key]) !== JSON.stringify(c.expected[key])) {
      failures.push({ case: c.name, key, js: got[key], python: c.expected[key] });
    }
  }
}
console.log(JSON.stringify({ ok: cases.length - new Set(failures.map((f) => f.case)).size, failures }));
process.exit(failures.length ? 1 : 0);
