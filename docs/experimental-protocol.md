# Protocol v1 · development only

Freeze the split and config before tuning. The smoke check uses five source-order development questions, two full reports, BM25Okapi over lowercase word tokens, one page per chunk, top two in rank order, no reranking, Qwen3 0.6B Q4_K_M, greedy decoding, seed 42 and 128 output tokens. No oracle document filter. The generator sees the question and selected pages only. Four CPU cores, 32 GiB RAM limit, one request at a time, zero paid requests. Record errors and generation limits. Do not interpret the smoke run as a test of retrieval depth.

## Planned comparisons

1. H1 is an invariant. For fixed ranks, the annotated page set recovered at K must be a subset at the next K. Any decrease signals a pipeline defect.
2. H2 compares paired correctness at adjacent K in 1, 3, 5, 10, 20. Report both directions of answer flips, especially losses despite new evidence. A negative difference challenges monotonicity for this setup.
3. H3 compares oracle evidence plus 1, 3, 5 or 10 audited hard negatives against equal counts of random negatives. Match length and position. Estimate the paired difference in errors.
4. H4 swaps in a wrong-year or wrong-company passage separately, holding gold fixed. Count new errors attributable to the conflicting value.
5. H5 compares evidence selection against raw rank and reranking at the same token ceiling. Require higher accuracy with no increase in mean input tokens.
6. H6 compares paired treatment effects across fixed generator revisions and preassigned question types. Label sparse cells exploratory.

Hold corpus, parser, question, prompt, model and decoding constant within each pair. Vary gold position separately at fixed length. Vary length separately at fixed passage count. Preserve rank prefixes. Log context overflow as a failure and report coverage, never truncate gold silently. The smoke server's 8192-token window cannot guarantee K=20. Freeze a common feasible window and chunking policy before evaluation. Review hard negatives for unannotated support. Avoid tuning on held-out answers.

## Scoring contract

For unique annotated document-page pairs G and retrieved pairs R, recall is |G ∩ R| / |G|. Hit is any overlap. Average each per question. MRR averages reciprocal first annotated rank, zero on misses. Precision requires adjudication of every returned page, with relevant count divided by returned count. Unreviewed precision stays unknown.

Smoke exact match strips edge whitespace and ignores case. Human review separately checks meaning against references. For future numeric grading normalize currency and scales to requested units, preserve negatives and percentage points, and allow half a unit of the last reported decimal. Reject incompatible units. For prose require every essential claim and no contradictions. Count refusal on answerable items as incorrect and track refusal fraction independently. Faithfulness is supported claims divided by checkable claims, citation accuracy is supported citations divided by citations. Undefined denominators remain null. Review disputed examples independently before publication.

Measure elapsed client time from retrieval through evaluation excluding index build, and server-reported prompt and completion tokens. For larger runs time retrieval, reranking and generation separately. Report median and 95th percentile, errors and timeouts per attempt, and token counts times published unit rates if applicable. Include failures in attempted counts and show sensitivity to counting them as incorrect.

Use paired question deltas with company-cluster bootstrap intervals (10,000 draws, seed 42, percentile 95%). Report discordant counts and Holm-adjusted paired tests for adjacent K. Predeclare primary contrast K=1 vs 5 before held-out execution. No significance claims from five questions or a single company. Revisit any deployment recommendation against latency, cost and manual failure review.
