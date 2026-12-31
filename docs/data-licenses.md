# Dataset and model license inventory

This inventory records declared terms of upstream artifacts. A model-card license does not automatically establish the provenance or permitted use of all its training data. No external corpus or model weight is bundled in Fidel Search at this stage.

| Artifact | Declared license | Decision |
|---|---|---|
| [Amharic Passage Retrieval Dataset V2](https://huggingface.co/datasets/rasyosef/Amharic-Passage-Retrieval-Dataset-V2) | CC BY-NC-SA 4.0 | Exclude from our distributable, commercial-compatible evaluation corpus. Consider separately licensed noncommercial research only if needed. |
| [XL-Sum](https://github.com/csebuetnlp/xl-sum) | CC BY-NC-SA 4.0; see [dataset metadata](https://huggingface.co/datasets/GEM/xlsum/blob/main/xlsum.json) | Exclude from the distributable corpus. |
| [Amharic Passage Retrieval Dataset (original)](https://huggingface.co/datasets/rasyosef/amharic-passage-retrieval-dataset) | CC BY 4.0 declared | Potential baseline; source article rights and attribution must be checked separately. |
| [AmharicQA](https://huggingface.co/datasets/israel/AmharicQA) | No dataset card or visible license | Do not import until terms are verified. |
| [Embedding Amharic Base](https://huggingface.co/rasyosef/embedding-amharic-base/tree/e5c5fba7042580e1912d8f10a3abebde104ceed4) | MIT declared | Card lists the NC-licensed V2 dataset and Amharic RoBERTa base. Additional provenance review required for redistribution. |
| [Reranker Amharic Base](https://huggingface.co/rasyosef/reranker-amharic-base/tree/ae846c26d7c29542fc6522a20979f632345d9e8e) | MIT declared | Same reported V2 dataset and base model. |
| [ColBERT Amharic Base](https://huggingface.co/rasyosef/colbert-amharic-base/tree/6ea63e664d0a4aaf5f7733cbdc4f3e05077f84be) | MIT declared | Same reported V2 dataset and base model. |
| [SPLADE Amharic Base](https://huggingface.co/rasyosef/splade-amharic-base/tree/afac73e9ada1599a5ebc9d58c48471b685af8f1a) | MIT declared | Same reported V2 dataset and base model. |
| [ColBERT Amharic Medium](https://huggingface.co/rasyosef/colbert-amharic-medium/blob/main/README.md) | MIT declared | Related candidate; requested base checkpoint still needs its own verification. |
| [Harrier 270M Amharic](https://huggingface.co/kiyam/Harrier-270M-Amharic/tree/55d79864ac38fd8916d537eb9bc6ac99fbeb6602) | MIT declared | Base declares MIT. Fine-tuning news retrieval dataset has no declared license in its card metadata. |
| [Amharic RoBERTa base](https://huggingface.co/rasyosef/roberta-base-amharic/tree/b1a3d2c267262e2b82c83be9d4e59db762a5e931) | No card license declaration | Lists OSCAR, mC4 and an Amharic sentence corpus. Establish applicable terms before redistributing derived weights. |
| [Harrier OSS base 270M](https://huggingface.co/microsoft/harrier-oss-v1-270m/tree/31de22b673913c7d658c0f03f792d77c2dcf8ebd) | MIT declared | Candidate for independent baseline evaluation. |
| [BGE-M3](https://huggingface.co/BAAI/bge-m3/tree/5617a9f61b028005a4858fdac845db406aefb181) | MIT declared | Candidate for independent baseline evaluation. |
| [Arctic Embed L v2.0](https://huggingface.co/Snowflake/snowflake-arctic-embed-l-v2.0/tree/ac6544c8a46e00af67e330e85a9028c66b8cfd9a) | Apache-2.0 declared | Candidate for independent baseline evaluation. |
| [Multilingual E5 Large Instruct](https://huggingface.co/intfloat/multilingual-e5-large-instruct/tree/274baa43b0e13e37fafa6428dbc7938e62e5c439) | MIT declared | Candidate for independent baseline evaluation. |
| [2AIRTC mirror](https://huggingface.co/datasets/rasyosef/2AIRTC-Amharic-Adhoc-Information-Retrieval-Test-Collection/tree/0c6f04ec637495cd7d592d5d6b7f3fabfb81ccb5) | No card license declaration or license file found | Existing relevance-judged Amharic collection. The original download site was inaccessible. Confirm corpus terms before import. |
| [Amharic news category classification](https://huggingface.co/datasets/rasyosef/amharic-news-category-classification/tree/f89c06534946e2f43961309a0752d0818b26641e) | CC BY 4.0 declared | Verify original news-source rights and attribution. |
| [Harrier fine-tuning news dataset](https://huggingface.co/datasets/yosefw/amharic-news-retrieval-dataset-v2-with-negatives-V2/tree/6cbbbc400ebfcf9badb9f213e9a5816f20a4417b) | No card license declaration | Verify before import. |
| [Amharic Wikipedia mirror](https://huggingface.co/datasets/yosefw/amharic-wikipedia/tree/ea6cbdc9059a6376ad6cf5676c4479d62761106c) | No card license declaration | Prefer the existing revision-pinned Wikimedia importer. |
| [Family Code QA collection](https://huggingface.co/datasets/beimnet777/Family-code-of-Ethiopia-QA-TEST/tree/a06f0ef316a6e404154076b8de0001a8c40ef279) | No card license declaration | Verify before import. |

These are repository metadata declarations. The four Amharic retrieval checkpoints report training on the NC-licensed V2 dataset even though their model cards declare MIT. This creates a provenance question that requires clarification before bundling weights or making commercial-use claims. No model weights were downloaded during this review.

## Corpus strategy

Use documents written for this project or from a demonstrably compatible source, such as Wikimedia text with article-level attribution and applicable share-alike terms. Keep the corpus and its license notice separate from the software license. A human-judged held-out set must be authored independently from AI-generated draft queries. The original source for every corpus record should be recorded with its URL, revision, license identifier and attribution.

Wikimedia's [developer app guidelines](https://foundation.wikimedia.org/wiki/Legal:Wikimedia_Developer_App_Guidelines/en) describe Wikipedia text reuse under CC BY-SA 4.0, with attribution and disclosure of modifications. The research importer records these fields for each article revision. Imported text remains in the ignored local results directory. Before redistributing a corpus, inspect the selected article content for third-party material and preserve its applicable license.
