package org.fidelsearch.lucene;

import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.TreeSet;
import org.apache.lucene.analysis.Analyzer;
import org.apache.lucene.analysis.TokenStream;
import org.apache.lucene.analysis.tokenattributes.CharTermAttribute;
import org.apache.lucene.analysis.tokenattributes.OffsetAttribute;
import org.apache.lucene.analysis.tokenattributes.PositionIncrementAttribute;
import org.apache.lucene.document.Document;
import org.apache.lucene.document.Field;
import org.apache.lucene.document.StringField;
import org.apache.lucene.document.TextField;
import org.apache.lucene.index.DirectoryReader;
import org.apache.lucene.index.IndexWriter;
import org.apache.lucene.index.IndexWriterConfig;
import org.apache.lucene.index.Term;
import org.apache.lucene.search.IndexSearcher;
import org.apache.lucene.search.PrefixQuery;
import org.apache.lucene.search.Query;
import org.apache.lucene.search.ScoreDoc;
import org.apache.lucene.store.ByteBuffersDirectory;
import org.apache.lucene.util.QueryBuilder;

/** Tests the adapter against actual Lucene indexes and token streams. */
public final class LuceneConformance {
    private LuceneConformance() {}

    private record Token(String text, int start, int end, int position) {}

    private static void check(Object actual, Object expected) {
        if (!actual.equals(expected)) {
            throw new AssertionError("Expected " + expected + ", got " + actual);
        }
    }

    private static List<Token> tokens(Analyzer analyzer, String text) throws Exception {
        List<Token> result = new ArrayList<>();
        try (TokenStream stream = analyzer.tokenStream("body", text)) {
            var term = stream.addAttribute(CharTermAttribute.class);
            var offset = stream.addAttribute(OffsetAttribute.class);
            var position = stream.addAttribute(PositionIncrementAttribute.class);
            stream.reset();
            while (stream.incrementToken()) {
                result.add(new Token(term.toString(), offset.startOffset(), offset.endOffset(), position.getPositionIncrement()));
            }
            stream.end();
        }
        return result;
    }

    private static Document document(String id, String text) {
        Document document = new Document();
        document.add(new StringField("id", id, Field.Store.YES));
        document.add(new TextField("body", text, Field.Store.YES));
        return document;
    }

    private static Set<String> hits(IndexSearcher searcher, Query query) throws Exception {
        Set<String> result = new TreeSet<>();
        for (ScoreDoc hit : searcher.search(query, 10).scoreDocs) {
            result.add(searcher.storedFields().document(hit.doc).get("id"));
        }
        return result;
    }

    private static void retrieval(Analyzer analyzer, boolean folded) throws Exception {
        try (var directory = new ByteBuffersDirectory()) {
            try (var writer = new IndexWriter(directory, new IndexWriterConfig(analyzer))) {
                writer.addDocument(document("name", "ሐብታሙ፡ሠላም"));
                writer.addDocument(document("reverse", "ሠላም፡ሐብታሙ"));
                writer.addDocument(document("other", "ቡና"));
            }
            try (var reader = DirectoryReader.open(directory)) {
                var searcher = new IndexSearcher(reader);
                var builder = new QueryBuilder(analyzer);
                check(hits(searcher, builder.createPhraseQuery("body", "ሀብታሙ ሰላም")), folded ? Set.of("name") : Set.of());
                check(hits(searcher, builder.createPhraseQuery("body", "ሐብታሙ ሠላም")), Set.of("name"));
                check(hits(searcher, builder.createBooleanQuery("body", "ቡና")), Set.of("other"));
                var prefix = new PrefixQuery(new Term("body", analyzer.normalize("body", "ሀብ")));
                check(hits(searcher, prefix), folded ? Set.of("name", "reverse") : Set.of());
            }
        }
    }

    public static void main(String[] arguments) throws Exception {
        try (var am = new FidelAnalyzer(EthiopicNormalization.Language.AMHARIC, true);
             var raw = new FidelAnalyzer(EthiopicNormalization.Language.AMHARIC, false);
             var ti = new FidelAnalyzer(EthiopicNormalization.Language.TIGRINYA, true)) {
            String input = "😀 ሐብ፡ሠላም ABC";
            check(tokens(am, input), List.of(
                new Token("😀", 0, 2, 1), new Token("ሀብ", 3, 5, 1),
                new Token("ሰላም", 6, 9, 1), new Token("abc", 10, 13, 1)));
            check(tokens(raw, input), tokens(ti, input));
            check(tokens(raw, input).get(1).text(), "ሐብ");
            check(am.normalize("body", "ሐABC").utf8ToString(), "ሀabc");
            check(ti.normalize("body", "ሐABC").utf8ToString(), "ሐabc");
            retrieval(am, true);
            retrieval(raw, false);
            retrieval(ti, false);
        }
        System.out.println("Lucene token offsets, positions, profile selection, phrase and prefix retrieval passed");
    }
}
