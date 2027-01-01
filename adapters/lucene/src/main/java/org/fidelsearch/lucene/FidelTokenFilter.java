package org.fidelsearch.lucene;

import java.io.IOException;
import org.apache.lucene.analysis.TokenFilter;
import org.apache.lucene.analysis.TokenStream;
import org.apache.lucene.analysis.tokenattributes.CharTermAttribute;

/** Applies explicit Amharic letter folding to a Lucene token stream. */
public final class FidelTokenFilter extends TokenFilter {
    private final CharTermAttribute term = addAttribute(CharTermAttribute.class);

    public FidelTokenFilter(TokenStream input) {
        super(input);
    }

    @Override
    public boolean incrementToken() throws IOException {
        if (!input.incrementToken()) {
            return false;
        }
        char[] buffer = term.buffer();
        for (int index = 0; index < term.length(); index++) {
            // Every provisional folded character is in the BMP and maps to one BMP character.
            buffer[index] = (char) EthiopicNormalization.foldAmharicLetter(buffer[index]);
        }
        return true;
    }
}
