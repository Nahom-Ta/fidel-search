import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const node = require("./pkg/node/fidel_search_wasm.js");
const web = await import("./pkg/web/fidel_search_wasm.js");
await web.default({ module_or_path: readFileSync(new URL("./pkg/web/fidel_search_wasm_bg.wasm", import.meta.url)) });

function vectors(name) {
  return readFileSync(new URL(`../../spec/vectors/${name}.tsv`, import.meta.url), "utf8")
    .replace(/\r\n/g, "\n").replace(/\n$/, "").split("\n").slice(1).map((line) => line.split("\t"));
}

for (const binding of [node, web]) {
  for (const [language, fold, input, expected] of vectors("normalization")) {
    assert.equal(binding.normalize(input, language, fold === "true"), expected);
  }
  for (const [input, expected] of vectors("numerals")) {
    assert.equal(binding.normalizeNumerals(input), expected);
  }
  for (const [input, scholarly, informal] of vectors("romanization")) {
    assert.equal(binding.romanize(input, "ala_lc"), scholarly);
    assert.equal(binding.romanize(input, "informal"), informal);
  }
  for (const [input, expected] of vectors("segmentation")) {
    const parts = JSON.parse(binding.segmentJson(input));
    assert.equal(parts.map(({ kind, text }) => `${kind}:${[...text].length}`).join(","), expected);
    assert.equal(parts.map(({ text }) => text).join(""), input);
  }
  const original = "😀ሰላም፡𞤀። \t";
  const segments = JSON.parse(binding.segmentJson(original));
  assert.equal(segments.map(({ text }) => text).join(""), original);
  let offset = 0;
  for (const part of segments) {
    assert.equal(part.startUtf16, offset);
    assert.equal(original.slice(part.startUtf16, part.endUtf16), part.text);
    offset = part.endUtf16;
  }
  assert.equal(offset, original.length);
  assert.deepEqual(JSON.parse(binding.segmentJson("")), []);
  assert.throws(() => binding.normalize("ሰላም", "xx", true), /Unsupported language/);
  assert.throws(() => binding.romanize("ሰላም", "invalid"), /Unsupported romanization style/);
}

console.log("Node and browser-target WebAssembly conformance passed");
