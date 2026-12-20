# Dataset and model license inventory

This inventory records declared terms of upstream artifacts. A model-card license does not automatically establish the provenance or permitted use of all its training data. No external corpus or model weight is bundled in Fidel Search at this stage.

| Artifact | Declared license | Decision |
|---|---|---|
| [Amharic Passage Retrieval Dataset V2](https://huggingface.co/datasets/rasyosef/Amharic-Passage-Retrieval-Dataset-V2) | CC BY-NC-SA 4.0 | Exclude from our distributable, commercial-compatible evaluation corpus. Consider separately licensed noncommercial research only if needed. |
| [XL-Sum](https://github.com/csebuetnlp/xl-sum) | CC BY-NC-SA 4.0; see [dataset metadata](https://huggingface.co/datasets/GEM/xlsum/blob/main/xlsum.json) | Exclude from the distributable corpus. |
| [Amharic Passage Retrieval Dataset (original)](https://huggingface.co/datasets/rasyosef/amharic-passage-retrieval-dataset) | CC BY 4.0 declared | Potential baseline; source article rights and attribution must be checked separately. |
| [AmharicQA](https://huggingface.co/datasets/israel/AmharicQA) | No dataset card or visible license | Do not import until terms are verified. |
| [Embedding Amharic Base](https://huggingface.co/rasyosef/embedding-amharic-base/blob/main/README.md) | MIT declared | Candidate for separate evaluation; verify base model and training provenance first. |
| [Reranker Amharic Base](https://huggingface.co/rasyosef/reranker-amharic-base/blame/main/README.md) | MIT declared | Candidate for separate evaluation; verify base model and training provenance first. |
| [ColBERT Amharic Medium](https://huggingface.co/rasyosef/colbert-amharic-medium/blob/main/README.md) | MIT declared | Related candidate; requested base checkpoint still needs its own verification. |
| [Harrier 270M Amharic checkpoint](https://huggingface.co/kiyam/Harrier-270M-Amharic/blob/main/checkpoint-3842/README.md) | MIT declared for checkpoint | Verify release revision, base model, and training data before redistribution. |
| `yosefw/amharic-wikipedia`, Amharic news dataset, SPLADE base, ColBERT base, other proposed models | Pending | Do not import or redistribute until respective terms and source provenance are established. |

## Corpus strategy

Use documents written for this project or from a demonstrably compatible source, such as Wikimedia text with article-level attribution and applicable share-alike terms. Keep the corpus and its license notice separate from the software license. A human-judged held-out set must be authored independently from AI-generated draft queries. The original source for every corpus record should be recorded with its URL, revision, license identifier and attribution.

Wikimedia's [developer app guidelines](https://foundation.wikimedia.org/wiki/Legal:Wikimedia_Developer_App_Guidelines/en) describe Wikipedia text reuse under CC BY-SA 4.0, with attribution and disclosure of modifications. The research importer records these fields for each article revision. Imported text remains in the ignored local results directory. Before redistributing a corpus, inspect the selected article content for third-party material and preserve its applicable license.
