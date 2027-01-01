# Experimental Lucene adapter

The standalone Java adapter provides a Lucene analyzer and token filter for explicit Amharic spelling folding. It shares the token filter and Java normalization implementation with the OpenSearch plugin. It uses Lucene's standard tokenizer and lowercase filter, retains token offsets and positions, and applies folding only when the application selects Amharic and enables it. The Tigrinya and opt-out profiles preserve Ethiopic letter distinctions.

## Build and test

Use JDK 17 or newer and Python 3.11. From the repository root:

```sh
curl -fL https://repo.maven.apache.org/maven2/org/apache/lucene/lucene-core/9.12.3/lucene-core-9.12.3.jar -o lucene-core-9.12.3.jar
python adapters/lucene/build.py lucene-core-9.12.3.jar
```

The build verifies the library SHA-512, compiles the adapter, executes shared normalization and live Lucene retrieval tests, and creates `adapters/lucene/target/fidel-lucene-0.1.0.jar`. The adapter JAR contains the Fidel classes and license text. Lucene core 9.12.3 is a separate Apache-2.0 dependency, with its own license and notices. The pinned library is documented in the [Apache Lucene release list](https://lucene.apache.org/core/downloads). No system Lucene installation or network service is needed for the tests.

## Use with an existing index

Include both JARs on your Java classpath. Use the same analyzer for indexing and query construction:

```java
import org.apache.lucene.index.IndexWriterConfig;
import org.apache.lucene.util.QueryBuilder;
import org.fidelsearch.lucene.EthiopicNormalization;
import org.fidelsearch.lucene.FidelAnalyzer;

try (var analyzer = new FidelAnalyzer(EthiopicNormalization.Language.AMHARIC, true)) {
    var config = new IndexWriterConfig(analyzer);
    // Create your IndexWriter with config, and index the original text.
    var query = new QueryBuilder(analyzer).createPhraseQuery("body", "ሀብታሙ ሰላም");
    // Pass query to your IndexSearcher.
}
```

Multi-term query normalization uses the same lowercase and optional fold. Tokenization follows Lucene's own Unicode word-break rules. The token stream does not perform NFC composition, numeral conversion, romanization, or stemming. A separate `EthiopicNormalization.normalize` utility is available for whole-string NFC and Ethiopic word-space handling. Reindex when changing analysis settings. The spelling families remain provisional and independent relevance evaluation is pending.
