# Experimental OpenSearch adapter

The Java normalization port shares the Rust and Python conformance vectors. The plugin sources register `fidel_normalization`, a token filter that applies provisional Amharic homophone folding when the index configuration explicitly sets `language` to `am`. The Tigrinya profile and the `fold_homophones: false` setting preserve letter distinctions. Token offsets and position attributes are retained by changing only the token text.

The token filter and Java normalization code are shared with the [standalone Lucene adapter](../lucene/README.md). The Java normalization conformance test runs with JDK 17 or newer. The OpenSearch plugin targets OpenSearch 3.0.0 and JDK 21. The [first live integration run](https://github.com/Nahom-Ta/fidel-search/actions/runs/53010682202) built, installed and tested the plugin successfully.

```sh
mkdir -p adapters/opensearch/target/classes
javac -encoding UTF-8 -Xlint:all -Werror -d adapters/opensearch/target/classes adapters/lucene/src/main/java/org/fidelsearch/lucene/EthiopicNormalization.java adapters/lucene/src/test/java/org/fidelsearch/lucene/NormalizationConformance.java
java -cp adapters/opensearch/target/classes org.fidelsearch.lucene.NormalizationConformance spec/vectors/normalization.tsv
```

The adapter CI workflow builds a local OpenSearch image with the plugin, starts the disposable benchmark service and runs `smoke.py` to check token text, original offsets, explicit language selection and search retrieval.

Build the image from the shared adapters context using `docker build -t fidel-opensearch-adapter:3.0.0 -f adapters/opensearch/Dockerfile adapters`.

With the plugin installed and the benchmark service running, compare the standard analyzer against native Fidel token folding by running `python -X utf8 -m bench.engine_smoke opensearch --opensearch-analyzer fidel`. Both conditions receive the original document and query strings. The optional article experiment prints aggregate source counts.

The [native plugin benchmark run](https://github.com/Nahom-Ta/fidel-search/actions/runs/53011009750) retrieved 79 of 79 generated variant source targets from five pinned articles, compared with zero using standard analysis. Both conditions retrieved all 47 original controls. These source-occurrence diagnostics require independent relevance evaluation before drawing broader search-quality conclusions.
