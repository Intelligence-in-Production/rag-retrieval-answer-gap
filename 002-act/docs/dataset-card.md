# FinanceBench public sample

[Source snapshot](https://github.com/FinancialDiets/FinanceBench/tree/cc39aeb4afdf33909ee1412188bf89035950c2eb) · Islam et al., [FinanceBench](https://arxiv.org/abs/2311.11944)

The upstream README describes an open sample and requests citation. GitHub reports no license and the root has no license file. Public availability alone does not establish redistribution permission. Keep questions, answers, report text, generated excerpts and raw evaluations local. Obtain rights guidance before distributing data or using it commercially. The project publishes identifiers and hashes for reproducibility. No software license has been chosen for this checkout.

The snapshot has 150 distinct IDs across 32 companies. We freeze 3M, AMD, Best Buy, Boeing, American Express and Costco for development (40), leaving 110 questions from other companies for evaluation. The choice gives an exact split by company, without balancing question types. See data/manifests/split.json. The first five development rows in source order all concern 3M. They include two numeric extraction tasks and a multi-statement interpretation. This is a deliberately narrow plumbing check.

Only the FY2018 and FY2022 3M 10-K PDFs are downloaded. SHA256SUMS pins both and the JSONL. All seven evidence annotations for the smoke questions were checked against adjacent PDF pages using full-page word overlap. The zero-based page won in each case. Page IDs combine document stem and zero-based index. Sorted text extraction preserves some layout but whitespace normalization can collapse columns. There is no OCR. A page hit alone cannot demonstrate that a table value survived parsing.
