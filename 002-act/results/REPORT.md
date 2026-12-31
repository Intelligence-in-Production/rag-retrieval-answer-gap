# The first failure happened before generation

**Development note for Deep Dive #002.** When asked about 3M's FY2022 operating margin, the model argued that the metric was unsuitable. Both pages in its prompt came from 2018. The reference instead describes declining gross margin and specific charges. The answer sounded explanatory but missed the business event. The trace establishes a period mismatch. It cannot establish whether the model would have succeeded with the right evidence.

Run `de4770f9cc5349ebaaf9a06c8a4f48d5` used the first five development questions, 412 pages, BM25 at K=2 and local Qwen3 0.6B Q4_K_M. Rows below were manually compared to references. Page indices start at zero and ranks start at one.

| FinanceBench ID suffix | Topic | Annotated page ranks | Review |
|---|---|---|---|
| 03029 | Capital expenditure | 366 | Abstained |
| 04672 | Net PP&E | 402 | Abstained |
| 00499 | Capital intensity | 357, 385, 358 | Abstained |
| 01226 | Operating margin | 23 | Incorrect explanation |
| 01865 | Segment growth | 308 | Abstained |

All five requests finished without transport errors. Zero annotated hits, zero mean annotated recall, zero exact matches and zero correct answers under the answerable-question rubric. Four abstentions are distinct from the one substantive error. Unannotated pages may contain support. The raw JSONL keeps unautomated correctness and faithfulness fields null.

The highest annotated page ranked 23rd. Even extending the same ranking through 20 would leave annotated recall flat for this subset. We did not run generation at those depths. These five examples from one company cannot answer the headline question. A useful next development check is to inspect table extraction and compare page BM25 with statement-aware chunks. Preserve this baseline, then check for variation in recall before spending inference budget. A separate oracle-context control can test the generator's ability to use financial tables.

The local raw file records timings, token counts, configuration, prompt hashes and a source hash. It predates the first Git commit and subsequent import formatting. Reproduce the rank audit with make report and the run ID. No raw dataset material is included in this note.
