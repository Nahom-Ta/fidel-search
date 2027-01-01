# Fidel Search

Research prototype for Ethiopic-aware search. The first experiment compares raw SQLite FTS5 token matching with explicit Amharic homophone normalization and Ethiopic word separators. It is deliberately small and runs offline with Python 3.11+.

## Try local document search

```sh
python -X utf8 -m fidel_search --db demo.sqlite --numerals add bench/demo-documents.jsonl
python -X utf8 -m fidel_search --db demo.sqlite --numerals search "ሐብታሙ"
python -X utf8 -m fidel_search --db demo.sqlite --numerals search "2016"
```

The persistent SQLite index accepts JSONL records with string `id` and `text` fields. Adding an existing ID replaces its text; the `remove` command deletes its entries. Results preserve original text and indicate whether they matched exactly or through normalization. Keep the same language and numeral settings when reopening a database. The current CLI performs phrase matching, and Amharic folding is provisional pending language review.

For experimental offline Amharic cross-script matching, create a separate index with `--romanized` and keep that flag when reopening it:

```sh
python -X utf8 -m fidel_search --db romanized.sqlite --romanized add bench/demo-documents.jsonl
python -X utf8 -m fidel_search --db romanized.sqlite --romanized search selam
```

The result includes `ሰላም፡ዓለም` with match type `romanized`. Exact and normalized matches take priority. Romanization covers basic syllable series, and its informal spelling keys require human review. See [the normalization specification](spec/normalization.md).

### Local browser and HTTP clients

Open an existing database using the same index options used to create it:

```sh
python -X utf8 -m fidel_search --db romanized.sqlite --romanized serve
```

Visit <http://127.0.0.1:8765/> in a browser. The browser interface and JSON API use the existing local index in read-only mode; they require no external services or downloaded frontend dependencies. A client can request the same results directly:

```sh
curl 'http://127.0.0.1:8765/api/search?q=selam&limit=5'
```

The API returns `{"results": [{"id": "greeting", "text": "ሰላም፡ዓለም", "match": "romanized"}]}` for the demo above. It accepts a nonempty UTF-8 query up to 1024 characters and an optional limit from 1 to 100. The default limit is 10. Use `--port` to select another local port. The service binds only to IPv4 loopback and is intended for single-user local development. Stop it with Ctrl+C.

To install the development package from a checkout, run `python -m pip install .` and use the `fidel-search` command in place of `python -m fidel_search`. This package is currently a development build and has not been released on PyPI.

```sh
python -m unittest discover -s tests -v
python -m fidel_search.benchmark
cargo test --workspace
cargo run -p fidel-cli -- --language am "ሐብታሙ"
cargo run -p fidel-cli -- --numerals "፳፫፻፵፭"
cargo run -p fidel-cli -- --analyze --numerals "ሐ፡፪።"
```

The Rust library and Python experiment share the same conformance vectors. The benchmark compares raw search, normalized search, and exact-spelling-first ranking backed by normalized matches.

The Rust CLI's `--analyze` flag emits JSON containing the original text, the normalized text and lossless segments. Segment offsets are half-open UTF-8 byte ranges in the original input, allowing consumers to recover each original slice exactly. The CLI reads standard input when text arguments are omitted.

## Experimental engine adapter

The local `fidel-charabia` crate wraps Charabia 0.10.0 tokenization and applies the provisional Amharic homophone rules only when the caller explicitly selects the Amharic language and enables lossy normalization. It retains original byte and character offsets, token classification and character mapping. Run its tests with:

```sh
cargo test --manifest-path adapters/charabia/Cargo.toml --locked
```

The adapter is a development integration in this repository. It requires an explicit language profile supplied by the application and awaits linguistic review before production use.

The experimental [Lucene adapter](adapters/lucene/README.md) offers an explicitly configured Java analyzer and shared token filter, tested against a standalone Lucene 9.12.3 index. The [OpenSearch plugin](adapters/opensearch/README.md) uses the same filter implementation.

An optional native Python extension exposes the Rust core for Python 3.11 and newer. Build and install it from a source checkout with `python -m pip install ./bindings/python`, then use `fidel_search_native.normalize`, `fidel_search_native.normalize_numerals`, `fidel_search_native.segment`, or `fidel_search_native.romanize`. The standalone Python package is available independently. The native extension is a development package and has not been published to PyPI.

An experimental [WebAssembly binding](bindings/wasm/README.md) exposes the same Rust text operations to Node.js and browser applications, with JavaScript-compatible UTF-16 segmentation offsets and offline operation after the module is loaded.

To compare paired results with source-grouped uncertainty estimates:

```sh
python -X utf8 -m fidel_search.benchmark --output bench/results/smoke-report.json
python -X utf8 -m bench.compare bench/results/smoke-report.json
```

Custom fixtures can supply binary relevance lists or graded judgments using `grades` mappings where 0 is irrelevant, 1 is partially relevant, and 2 is highly relevant. See [evaluation methodology](bench/METHODOLOGY.md).

The optional `--numerals` flag converts supported Ethiopic numeral runs to decimal values, such as `፳፫፻፵፭` to `2345`. Unsupported or malformed runs are preserved.

Run the engine smoke experiment with Docker:

```sh
docker compose -f bench/compose.yml up -d postgres
python -X utf8 -m bench.engine_smoke postgres
docker compose -f bench/compose.yml stop postgres
```

The PostgreSQL 15 configuration uses `simple` full-text search and disposable data. The Meilisearch runner has also been tested on the official Windows v1.15.2 binary. Both can be started independently using their Compose service names. OpenSearch and the specialized PostgreSQL 18 Charabia extension are pending experiments.

```sh
python -X utf8 -m bench.engine_smoke meili
python -X utf8 -m bench.engine_smoke meili --disable-typo-tolerance
python -X utf8 -m bench.engine_smoke meili --fixture bench/adversarial-smoke.json
```

Meilisearch's default typo tolerance already succeeds on the basic smoke cases. The artificial multi-variant case demonstrates a failure of generic typo tolerance that explicit normalization resolves, but real-world advantage has not yet been established.

The included corpus is synthetic and the expected matches are provisional, not a human-judged relevance collection. See [Phase 0](docs/phase0-report.md) for the outstanding validation work and [normalization rules](spec/normalization.md) for the current hypotheses.

The [benchmark review protocol](bench/REVIEW.md) provides reproducible candidate generation and independent reviewer agreement measurement. Generated variants always remain pending until human review.

## License

MIT or Apache-2.0, at your option. Reference repositories are separately licensed and are not bundled here.
