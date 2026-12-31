# Experimental WebAssembly binding

Use Fidel's Rust text operations directly in Node.js or a browser. The generated WebAssembly module performs normalization, numeral conversion, romanization and lossless segmentation locally. It is intended for applications that supply their own search index. Language and romanization style must be selected explicitly.

## Build

From the repository root, use Rust 1.86 or later, Node.js 22 or later, the `wasm32-unknown-unknown` target and the `wasm-bindgen` CLI version 0.2.129. The [upstream CLI release](https://github.com/wasm-bindgen/wasm-bindgen/releases/tag/0.2.129) provides platform-specific binaries. For example, the Windows x86-64 MSVC archive has SHA-256 `79e348c169d0c10c0b287647f1e753d0985353ca96800bc29be8f4261baf13e6`, and the Linux x86-64 musl archive has SHA-256 `82d12bb940e2d4e72e0d5605387fc1b8ca179044e012b620f0ce4e7440e8320e`. The upstream library and CLI are dual-licensed MIT or Apache-2.0. See the [build tool's deployment guide](https://wasm-bindgen.github.io/wasm-bindgen/reference/deployment.html).

```sh
rustup target add wasm32-unknown-unknown
cargo build --manifest-path bindings/wasm/Cargo.toml --target wasm32-unknown-unknown --release --locked
wasm-bindgen --target nodejs --out-dir bindings/wasm/pkg/node bindings/wasm/target/wasm32-unknown-unknown/release/fidel_search_wasm.wasm
wasm-bindgen --target web --out-dir bindings/wasm/pkg/web bindings/wasm/target/wasm32-unknown-unknown/release/fidel_search_wasm.wasm
node bindings/wasm/test.mjs
```

The conformance test runs both generated targets against the shared Rust/Python vectors. It initializes the browser-target module from its local bytes in Node. Generated artifacts include JavaScript, WebAssembly and TypeScript declarations.

## Node.js

```js
const fidel = require('./bindings/wasm/pkg/node/fidel_search_wasm.js');
console.log(fidel.normalize('ሐ፡ሠ', 'am', true)); // ሀ ሰ
console.log(fidel.normalizeNumerals('፳፫፻፵፭')); // 2345
console.log(fidel.romanize('ሰላም', 'informal')); // selam
console.log(JSON.parse(fidel.segmentJson('😀ሰላም፡ዓለም')));
```

## Browser

Serve the generated `pkg/web` directory from your application with the WebAssembly file available alongside the JavaScript module. No bundler is required.

```js
import init, { normalize, romanize } from './pkg/web/fidel_search_wasm.js';
await init();
console.log(normalize('ሐ፡ሠ', 'am', true));
console.log(romanize('ሰላም', 'informal'));
```

`segmentJson` returns a JSON array of objects with `kind`, `text`, `startUtf16` and `endUtf16`. Offsets use half-open UTF-16 code-unit ranges, so ordinary JavaScript `String.slice` recovers each segment for valid Unicode strings. The normalization and romanization profiles remain experimental. See the [normalization specification](../../spec/normalization.md) for coverage and review limitations.
