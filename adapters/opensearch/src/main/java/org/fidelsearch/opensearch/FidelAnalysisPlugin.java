package org.fidelsearch.opensearch;

import java.util.Map;
import org.opensearch.index.analysis.TokenFilterFactory;
import org.opensearch.indices.analysis.AnalysisModule.AnalysisProvider;
import org.opensearch.plugins.AnalysisPlugin;
import org.opensearch.plugins.Plugin;

/** Registers the Fidel experimental token filter with OpenSearch. */
public final class FidelAnalysisPlugin extends Plugin implements AnalysisPlugin {
    @Override
    public Map<String, AnalysisProvider<TokenFilterFactory>> getTokenFilters() {
        return Map.of("fidel_normalization", AnalysisPlugin.requiresAnalysisSettings(FidelTokenFilterFactory::new));
    }
}
