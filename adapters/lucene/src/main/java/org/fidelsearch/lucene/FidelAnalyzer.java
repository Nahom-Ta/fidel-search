package org.fidelsearch.lucene;

import java.util.Objects;
import org.apache.lucene.analysis.Analyzer;
import org.apache.lucene.analysis.LowerCaseFilter;
import org.apache.lucene.analysis.TokenStream;
import org.apache.lucene.analysis.standard.StandardTokenizer;

/** Experimental Lucene analyzer using explicit language-specific folding. */
public final class FidelAnalyzer extends Analyzer {
    private final boolean foldAmharic;

    public FidelAnalyzer(EthiopicNormalization.Language language, boolean foldHomophones) {
        foldAmharic = Objects.requireNonNull(language, "language") == EthiopicNormalization.Language.AMHARIC
            && foldHomophones;
    }

    private TokenStream filter(TokenStream input) {
        TokenStream lowerCase = new LowerCaseFilter(input);
        return foldAmharic ? new FidelTokenFilter(lowerCase) : lowerCase;
    }

    @Override
    protected TokenStreamComponents createComponents(String fieldName) {
        StandardTokenizer tokenizer = new StandardTokenizer();
        return new TokenStreamComponents(tokenizer, filter(tokenizer));
    }

    @Override
    protected TokenStream normalize(String fieldName, TokenStream input) {
        return filter(input);
    }
}
