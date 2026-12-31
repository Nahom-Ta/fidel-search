package org.fidelsearch.opensearch;

import java.text.Normalizer;

/** Experimental Java port of the shared Fidel normalization rules. */
public final class EthiopicNormalization {
    private EthiopicNormalization() {}

    /** The language profile must be chosen by the application. */
    public enum Language {
        AMHARIC,
        TIGRINYA
    }

    /** Fold one Amharic character while preserving its vowel order. */
    public static int foldAmharicLetter(int codePoint) {
        if (codePoint >= 0x1210 && codePoint <= 0x1216) {
            return codePoint - 0x10;
        }
        if (codePoint >= 0x1280 && codePoint <= 0x1286) {
            return codePoint - 0x80;
        }
        if (codePoint >= 0x1220 && codePoint <= 0x1226) {
            return codePoint + 0x10;
        }
        if (codePoint >= 0x1340 && codePoint <= 0x1346) {
            return codePoint - 8;
        }
        return codePoint;
    }

    /** Apply the existing NFC, Ethiopic word-space and explicit language rules. */
    public static String normalize(String text, Language language, boolean foldHomophones) {
        String composed = Normalizer.normalize(text, Normalizer.Form.NFC);
        StringBuilder result = new StringBuilder(composed.length());
        composed.codePoints().forEach(codePoint -> {
            int output = codePoint;
            if (codePoint == 0x1361) {
                output = ' ';
            } else if (language == Language.AMHARIC && foldHomophones) {
                output = foldAmharicLetter(codePoint);
            }
            result.appendCodePoint(output);
        });
        return result.toString();
    }
}
