# Fidel Search

Research prototype for Ethiopic-aware search. The first experiment compares raw SQLite FTS5 token matching with explicit Amharic homophone normalization and Ethiopic word separators. It is deliberately small and runs offline with Python 3.11+.

```sh
python -m unittest discover -s tests -v
python -m fidel_search.benchmark
cargo test --workspace
cargo run -p fidel-cli -- --language am "ሐብታሙ"
```

The Rust library and Python experiment share the same conformance vectors. The benchmark compares raw search, normalized search, and exact-spelling-first ranking backed by normalized matches.

The included corpus is synthetic and the expected matches are provisional, not a human-judged relevance collection. See [Phase 0](docs/phase0-report.md) for the outstanding validation work and [normalization rules](spec/normalization.md) for the current hypotheses.

## License

MIT or Apache-2.0, at your option. Reference repositories are separately licensed and are not bundled here.
