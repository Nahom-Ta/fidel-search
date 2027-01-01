package org.fidelsearch.opensearch;

import org.apache.lucene.analysis.TokenStream;
import org.fidelsearch.lucene.FidelTokenFilter;
import org.opensearch.common.settings.Settings;
import org.opensearch.env.Environment;
import org.opensearch.index.IndexSettings;
import org.opensearch.index.analysis.AbstractTokenFilterFactory;

/** Factory for the explicitly configured experimental normalization filter. */
public final class FidelTokenFilterFactory extends AbstractTokenFilterFactory {
    private final boolean foldAmharic;

    public FidelTokenFilterFactory(IndexSettings indexSettings, Environment environment, String name, Settings settings) {
        super(indexSettings, name, settings);
        String language = settings.get("language");
        if (!"am".equals(language) && !"ti".equals(language)) {
            throw new IllegalArgumentException("fidel_normalization requires language am or ti");
        }
        foldAmharic = "am".equals(language) && settings.getAsBoolean("fold_homophones", true);
    }

    @Override
    public TokenStream create(TokenStream input) {
        return foldAmharic ? new FidelTokenFilter(input) : input;
    }
}
