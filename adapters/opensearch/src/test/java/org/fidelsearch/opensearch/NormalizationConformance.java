package org.fidelsearch.opensearch;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;

/** Runs the same normalization vectors used by the Rust and Python implementations. */
public final class NormalizationConformance {
    private NormalizationConformance() {}

    public static void main(String[] arguments) throws Exception {
        if (arguments.length != 1) {
            throw new IllegalArgumentException("Provide the shared normalization.tsv path");
        }
        List<String> lines = Files.readAllLines(Path.of(arguments[0]), StandardCharsets.UTF_8);
        int count = 0;
        for (String line : lines.subList(1, lines.size())) {
            String[] fields = line.split("\t", -1);
            if (fields.length != 4) {
                throw new IllegalArgumentException("Invalid shared vector: " + line);
            }
            EthiopicNormalization.Language language = switch (fields[0]) {
                case "am" -> EthiopicNormalization.Language.AMHARIC;
                case "ti" -> EthiopicNormalization.Language.TIGRINYA;
                default -> throw new IllegalArgumentException("Unsupported language: " + fields[0]);
            };
            boolean fold = Boolean.parseBoolean(fields[1]);
            String actual = EthiopicNormalization.normalize(fields[2], language, fold);
            if (!actual.equals(fields[3])) {
                throw new AssertionError("Vector " + (count + 1) + " failed");
            }
            if (!EthiopicNormalization.normalize(actual, language, fold).equals(actual)) {
                throw new AssertionError("Vector " + (count + 1) + " is not idempotent");
            }
            count++;
        }
        System.out.println("Passed " + count + " shared Java normalization vectors");
    }
}
