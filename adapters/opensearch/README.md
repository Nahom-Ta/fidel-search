# Experimental OpenSearch adapter

The Java normalization port shares the Rust and Python conformance vectors. The plugin sources register `fidel_normalization`, a token filter that applies provisional Amharic homophone folding when the index configuration explicitly sets `language` to `am`. The Tigrinya profile and the `fold_homophones: false` setting preserve letter distinctions. Token offsets and position attributes are retained by changing only the token text.

The Java normalization conformance test runs with JDK 17 or newer. The OpenSearch plugin targets OpenSearch 3.0.0 and JDK 21. The plugin build and live-engine integration tests remain pending.

```sh
mkdir -p adapters/opensearch/target/classes
javac -encoding UTF-8 -Xlint:all -Werror -d adapters/opensearch/target/classes adapters/opensearch/src/main/java/org/fidelsearch/opensearch/EthiopicNormalization.java adapters/opensearch/src/test/java/org/fidelsearch/opensearch/NormalizationConformance.java
java -cp adapters/opensearch/target/classes org.fidelsearch.opensearch.NormalizationConformance spec/vectors/normalization.tsv
```

The adapter CI workflow builds a local OpenSearch image with the plugin, starts the disposable benchmark service and runs `smoke.py` to check token text, original offsets, explicit language selection and search retrieval.
