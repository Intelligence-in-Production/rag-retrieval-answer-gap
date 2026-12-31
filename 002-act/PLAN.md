# WHERE TO START WHEN YOUR RAG SYSTEM FAILS

**Intelligence in Production · Deep Dive #002 · Act** · Dung Pham · [Reproduction guide](README.md) · [Progress](PROGRESS.md)

An analyst asked about FY2022. The model received two 2018 pages and dismissed the metric. Would you fix the PDF parser, search, context assembly or the generator? Run the cheapest check that distinguishes the leading explanations.

**Start with the [incident record from #001](../001-detect/PLAN.md#handoff-to-act).** Detect selected and tested the monitoring signals. Act keeps those definitions fixed, changes one part of the RAG pipeline and checks whether users get a better answer. There is no need to inspect every metric.

| Decision | #001 · Detect | #002 · Act |
| --- | --- | --- |
| Input | Risks, traffic and review capacity | Verified failure, expected behavior and reproducible trace |
| What changes? | Checks and alert rules on fixed responses | Pipeline behavior on paired requests |
| Success | Important failures found in time at a sustainable review load | Correct, supported answers with acceptable regressions, latency and cost |
| Output | Incident record and acceptance check | Evidence for a fix, rollback or decision to defer |

## First replay

**Start the article in the dashboard.** Select the FinanceBench batch, choose **Review first** and open request **#01226**. Take its source batch ID into the local replay. The MLflow run ID identifies the monitoring record. The batch ID identifies the JSONL file used by the ranking audit.

1. If the alert has no independently verified failure, return it to Detect for review. If a known outage has a safe recovery procedure, contain it immediately. Use this playbook for unclear causes.
2. Save the original run and confirm its code, model, corpus snapshot, prompt, configuration and access scope. Rebuild the ranking with `make report RUN=<batch-id>` on the matching checkout and cache. Preserve the raw record even if reproduction fails.
3. Write the acceptance check before changing anything. For `financebench_id_01226`, require a supported explanation of the FY2022 margin drivers. A different year, unsupported dismissal or refusal fails this task. Confirm the drivers against the filing. Use the benchmark annotation for offline review only.
4. Pull one similar successful case if available and one legitimate comparison across years as controls. If the sample has no successes, say so and obtain controls from fresh development data. Keep the original five untouched.

**What the [baseline](results/REPORT.md) establishes.** BM25 selected `3M_2018_10K:18` and `3M_2018_10K:27`. The annotated FY2022 page ranked 23rd. A cutoff of 20 still misses it. Other pages may contain support. We have yet to show that supplying the right evidence changes the answer.

## Follow the evidence

Use only the row that matches the trace. Save the first observed break and check for downstream failures after repairing it.

| Question | Quick check | Where to go next |
| --- | --- | --- |
| Does an authorized source contain the answer? | Verify the filing, reporting period and access scope | If missing, repair source coverage or clarify scope. Preserve access controls |
| Did the key facts survive ingestion? | Compare the page image with extracted text, including headers, units and footnotes | If incomplete, try the parser or chunking test |
| Did search surface the facts? | Locate usable supporting passages in the ranked candidates | If absent, check indexing and filters. If ranked low, run a retrieval comparison |
| Did the model receive those facts? | Compare candidate IDs, selected text and final tokenized prompt | If dropped, isolate selection, ordering or truncation |
| Can the model use sufficient evidence? | Replay with verified passages while holding the question and model fixed | If still wrong, check the grading rule, numerical reasoning and generation |

### Three routes through the story

**Missing evidence.** The system refuses a question the filing answers. Establish where the value first disappears. If the PDF shows the number but the extracted row lost its fiscal-year header, test one extraction change. Stop if the content was already intact and follow its rank instead.

**Misleading evidence.** For the opening example, first check the FY2022 source and run the verified-passage replay. If it succeeds, add the FY2018 distractor back while holding the FY2022 evidence fixed. Compare with an equally long unrelated passage at the same position. If both conditions work, investigate whether the original prompt simply lacked support. Protect questions that genuinely require multiple periods.

**Evidence misuse.** The correct table reaches the prompt but the answer has the wrong sign. Verify scale, units and the scoring rule. Compare extracted operands with the filing before adding a calculator. A tool that computes the wrong inputs correctly cannot fix extraction.

The second and third tests are planned diagnostics. Do not describe them as observed incidents. The deeper question is what would have happened to the same task if one component had behaved differently.

## Six experiments, chosen by symptom

Experiments 1 and 2 establish what can be reproduced and what the generator can do. Pick the relevant branch from 3–6. The article should show one decision in depth, including a failed attempt if one occurred. Keep broader comparisons as supporting material.

| Experiment | Change one thing | Hold fixed and decide |
| --- | --- | --- |
| 1. Baseline audit | Replay the original request and inspect intermediate artifacts | Use the original versions. If the trace diverges, resolve environment or data drift before attributing a cause |
| 2. Verified evidence | Replace retrieved passages with independently checked sufficient source text. Include a separate closed-book control | Keep instructions, question, model and decoding fixed. Recovery directs attention to evidence delivery. It cannot identify which upstream stage failed |
| 3. Ingestion | Compare parsing methods first, then page chunks versus statement-aware chunks | Freeze retrieval and generation settings. Verify source facts survive and more answers become correct |
| 4. Retrieval | Compare BM25, dense and hybrid retrieval on identical chunks. Separately rerank an identical candidate pool or change K | Keep the context budget and generator fixed. Check answer flips as well as annotated hits |
| 5. Context construction | Try period or entity selection, deduplication, compression and ordering individually | Freeze candidates and token ceiling. Inspect evidence retention and regressions on comparison questions |
| 6. Generation | Try calculator access, claim verification or a second model individually | Use identical source evidence. Count corrections, new unsupported claims, refusals and additional calls |

**Do not ship the diagnostic shortcut.** Human-selected evidence tests capability. A deployable change must work from ordinary inputs without reference answers, gold page IDs or privileged document filters.

## Decide whether to ship

Use a short decision record per candidate. Agree on the minimum useful improvement, maximum latency and cost increases, critical regressions and rollback owner before reading comparison results.

| Decision field | Evidence to include |
| --- | --- |
| Intervention | Suspected mechanism, exact change, unchanged settings and what would disprove the explanation |
| Task outcomes | Count fixed, newly broken, still wrong and still correct tasks on the same inputs. Report net change as (fixes − regressions) / all paired tasks |
| Safety and quality | Review newly unsupported claims, harmful errors and unnecessary refusals separately. Keep timeouts and overflows in the denominator |
| Operating cost | Compare median and p95 latency, token counts, extra calls, infrastructure and maintenance. Record observed costs separately from estimates |
| Decision | Reject a cosmetic metric improvement. Defer when evidence is insufficient. Advance only if the original failure improves and agreed guardrails hold |

**Example of a misleading win.** A stricter year filter could suppress the wrong-year alert by returning no pages. An empty result also removes the request from the filing-year check. Recheck coverage, abstentions and the original answer rubric before declaring recovery.

### Return to Detect

For an approved release, start with limited exposure and a concurrent control where feasible. Keep the #001 monitor version, denominators, audit sample design and outcomes fixed. Compare equivalent traffic over the agreed window. Review unflagged tasks too. Roll back on the agreed safety or performance breach. If the change works, preserve the failing case as a regression test and check the next release. Send newly discovered blind spots back to #001.

## Implementation and evidence checklist

- **Ready now.** The [CPU workflow](README.md#reproduce-the-run) covers five development questions, two 3M reports, 412 nonempty pages, BM25 at K=2 and local Qwen3 0.6B. Four abstentions and one incorrect explanation are the reviewed baseline. There is no measured treatment effect yet.
- **Next task.** Audit the source and extracted text for #01226. Build an isolated verified-evidence replay. Save original and counterfactual outcomes with a next decision. Extend to the other four development cases before scaling.
- **Reproducibility.** Preserve the [dataset split](docs/dataset-card.md), pinned checksums and [original report](results/REPORT.md). Run commands from the root. Keep restricted source data, answers, traces and credentials local. Obtain approval before paid inference, provisioning or publication.
- **Comparisons.** Follow the [existing protocol](docs/experimental-protocol.md) for H1–H6, matched distractors, K sweeps, token limits, grading and paired uncertainty. Freeze additional comparisons before held-out evaluation. The 150-question sample has 40 development and 110 held-out questions. Only the two baseline PDFs are prepared. Do not generalize from five questions or tune on held-out outcomes.
- **Artifacts.** Record one entry per attempted question, configuration and run. Keep versions, split, IDs, prompt hash, retrieved and selected IDs, model settings, costs, latency, errors and evaluation outcomes. Preserve nulls for unmeasured values. Separate reference material from generation and link each comparison to the baseline.
- **Regression checks.** Cover fiscal periods, entities, units, signs, multi-page evidence, missing documents, empty retrieval, overflow and invalid responses. Keep CI CPU-only and independent of paid credentials. Label synthetic fixtures. Use real inference for benchmark results.
- **Article deliverables.** Show a redacted trace, the diagnostic table, a paired before/after result and a ship or defer decision. Cite verified [prior work](docs/literature-review.md) alongside the test it motivates. Keep [progress](PROGRESS.md) current and record negative or inconclusive results.
