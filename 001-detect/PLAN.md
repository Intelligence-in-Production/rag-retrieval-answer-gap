# HOW DO YOU KNOW YOUR RAG SYSTEM IS FAILING IN PRODUCTION?

*Measuring quality without a gold dataset*

**Deep Dive #001 · Intelligence in Production · Prerequisite to [Where to Start When Your RAG System Fails](../002-act/PLAN.md)**

Write for the engineer on call and the product owner deciding whether to roll back a release. Target 2,500–3,000 words, one worked example and a reusable monitoring checklist. This post ends with a defensible estimate and a set of cases to investigate. The next post tests causes and fixes.

## The argument

A gold dataset is a collection of questions with trusted answers or evidence prepared in advance. A team can start monitoring without one. It can directly observe some failures, screen for others and estimate the rate of substantive errors by checking a probability sample against independent sources. If nobody can verify the answers and no authoritative outcomes exist, **the factual error rate is unknown**. Report the narrower measurements that are available.

Keep three questions visible throughout the article.

1. **Did this request fail?** Show the violated rule or independent evidence. A detector alert alone is a lead.
2. **How often does this happen?** Define the population, count the denominator and audit a representative sample, including apparent successes.
3. **Did the release make it worse?** Compare like traffic, quantify uncertainty and use a concurrent control when feasible.

## 1. Open with a green dashboard and a wrong year · 250 words

Replay the [3M development case](../002-act/results/REPORT.md). The question asks about FY2022. The two selected pages came from the 2018 filing. The request completed. Show readers only the query, source metadata and answer first. Ask what they can prove before revealing the annotation.

- The trace establishes a period mismatch. A filing date alone is a weak detector because filings can discuss other years. Check the period covered by the cited passage and the role of each year in the question.
- Assess whether the answer follows from the supplied text. Then independently inspect the FY2022 filing to decide whether it answers the question correctly.
- Reveal the existing manual review. Explain why the other four abstentions deserve a separate count. An abstention may be a sensible response to inadequate context while leaving an answerable task unresolved.

Label this a benchmark replay. The five examples were already inspected and cannot validate a new detector or estimate live prevalence.

## 2. Define failure before building a dashboard · 350 words

Use a financial research assistant as the running example. Agree with the product owner which sources count, the effective date, allowable rounding, required citations, permissible refusals and consequences of a material mistake. A policy assistant would require its own contract.

**Primary unit** — One eligible user task starting in the reporting week. Link retries and follow-ups by task ID. Freeze the task boundary, eligibility rules and outcome window before analysis. Keep timed-out and abandoned tasks in scope. Measure service reliability per request separately.

**Primary outcome** — Share of eligible tasks with a material failure. Reviewers assign one outcome per task under a written priority rule. Record secondary issues separately.

| Outcome | Decision rule |
|---|---|
| Material failure | A consequential wrong or missing claim, an unsupported answer where evidence is required, an avoidable refusal, or failure to deliver within the agreed task deadline |
| Acceptable | A correct, sufficiently complete and supported response, or an appropriate abstention or escalation under policy |
| Unresolved | Source missing, ambiguous intent, incomplete trace or pending outcome prevents judgment |

Record severity separately. A wrong dollar amount used in a filing may require immediate containment. An omitted optional detail may warrant routine review. Distinguish potentially harmful output from confirmed downstream harm.

**Figure 1.** A two-by-two grid crossing support in the prompt with correctness against an independent source. Include a faithful answer based on a stale policy and a correct guess with no supporting citation. This explains why one grounding score cannot represent both properties.

## 3. Instrument the production system · 550 words

Capture task and request IDs, timestamps, release, model, prompt template, retriever and index versions, corpus snapshot, source effective dates, ranked passage IDs, passages actually sent after truncation, cited spans, response type, errors, latency, tokens and linked outcomes. Record evaluator version, sampling probability and review status. Track the fraction of eligible tasks with complete traces.

Use redacted samples and access-controlled, versioned source references for review. Minimize raw text retention, enforce tenant boundaries and deletion schedules, and exclude credentials. Treat retrieved text as untrusted data when judging. Do not send private traces to an external evaluator without authorization.

**Figure 2.** Show three dashboard sections side by side. Display counts, denominators, missingness and trends by release, intent, language and risk level. Keep the following measures separate.

| Evidence | Metric and denominator | What to do with it |
|---|---|---|
| Direct | Errors or timeouts / attempted requests, plus p95 latency and deadline misses | Check service health and isolate release or dependency failures |
| Direct | Empty retrievals / searches, truncated prompts / assembled prompts, unresolved citations / citations emitted | Investigate pipeline changes. Empty retrieval can be correct for an out-of-scope request |
| Direct | Documents past the freshness deadline / documents due for refresh | Verify ingestion and business-effective dates. A stale index does not prove an answer was wrong |
| Screen | Tasks with likely entity or period conflicts / tasks with identifiable constraints | Inspect conflicting passages. Track extraction coverage and false positives on comparison questions |
| Screen | Answers flagged for at least one unsupported material claim / substantive answers evaluated | Review cited spans. Separately report claims lacking a citation / claims requiring one |
| Screen | Low context relevance or low answer relevance / evaluated requests for each check | Separate off-topic passages from answers that evade the question |
| Behavior | Abstentions / completed responses, reformulations or escalations / eligible sessions, negative ratings / rated tasks | Also show rating coverage. Silence, follow-ups and abandonment have multiple explanations |
| Outcome | Verified task completions / eligible tasks with a mature observation window | Prefer independently recorded results such as reconciled amounts. Show linkage coverage. A click alone cannot establish success |
| Audit | Weighted material failure rate, severe error rate and unresolved share / eligible tasks | Attach intervals and sample sizes. Inspect missed failures among unflagged tasks |

Do not report live Recall@K without a defensible set of relevant passages. A retrieval score is specific to the retriever and corpus. Track shifts within versions and verify them against reviews. Use synthetic probes for known invariants such as a newly indexed document becoming searchable. Keep probe results separate from customer outcomes.

## 4. Build a detector and try to break it · 400 words

Start with deterministic checks, then add a judge only where semantic comparison is needed. Draw on RAGAs [1], FActScore [2] and ALCE [3].

1. Compare requested entities, dates, units and permissions with evidence metadata. Check citation resolution and recompute explicit arithmetic where inputs are available.
2. Break substantive answers into checkable claims. Compare each with the supplied passages and separately with its cited span. Require a quoted supporting span or an explicit unsupported, contradicted or uncertain label. Verify that quoted spans exist.
3. Assess whether the answer addresses every requested part. Route abstentions to an answerability review. An empty claim list cannot earn a perfect support score.
4. Freeze judge version, rubric and threshold. Blind human reviewers to the automated verdict. Tune on an earlier sample and evaluate on a later untouched sample. Include correct answers, refusals, long answers, missing evidence and wrong-year distractors.
5. Report flag precision, failure recall, false-positive rate, evaluator failures and review volume by risk group. Measure agreement for the same target. A claim-support judge needs human support labels. Test its ability to find overall task failures separately.

Show the trade-off between failures caught and reviews available per day. Recheck after model, corpus, rubric or traffic changes. When the judge is unavailable, report missing coverage and continue random audits.

## 5. Estimate the failures the dashboard misses · 600 words

Maintain two review streams. Use a random audit for estimation and a targeted queue for urgent incidents, rare harms and discovery. Keep convenience samples out of prevalence estimates. A stratified random audit can deliberately sample more alerts if inclusion probabilities are recorded.

**Audit procedure**

- Freeze the weekly task list. Divide it into mutually exclusive strata such as flagged, unflagged and unevaluated. Sample randomly within each, with nonzero inclusion probability throughout. Retain population and sample counts.
- Review the original question and authorized sources as they stood at request time. Verify company, period, unit, calculations, omissions and policy. Record evidence and severity without requiring a canonical answer string.
- Have two reviewers independently assess a random overlap and high-risk disputes. Report disagreement by class, adjudicate conflicts and retain unresolved cases. Keep examples used to tune the judge separate from its final audit.
- Estimate each stratum's failure fraction and weight it by its population share. For unresolved cases, show lower and upper estimates counting them first as successes and then as failures. Report sampling uncertainty separately.

**Figure 3. Hypothetical arithmetic, never present as observed traffic.** Assume every task is screened and every sampled case resolved.

| Weekly group | Tasks | Randomly reviewed | Confirmed failures | Estimated failures |
|---|---:|---:|---:|---:|
| Flagged | 1,000 | 100 | 30 | 300 |
| Unflagged | 9,000 | 300 | 6 | 180 |

The alert rate is 10%. The reviewed sample has 36 failures among 400 reviews, or 9%. The traffic-weighted estimate is **0.10 × 30% + 0.90 × 2% = 4.8%**. The detector's estimated precision is 30% and its estimated failure recall is 300 / 480 = 62.5%. Reviewing alerts alone would miss an estimated 180 failures. Six observed misses leave substantial uncertainty.

For independent simple random samples within strata, estimate variance by summing W² × (1 − n/N) × s²/n across strata, where W is traffic share and s² is sample variance of the binary outcome. Here the approximate standard error is 0.84 percentage points and a rough normal 95% interval is 3.2–6.4%. Use design-aware intervals for sparse events and account for repeated users or clustered sampling. Never interpret zero observed severe errors as zero risk.

Plan review volume around precision. Under simple random sampling, 457 independent resolved reviews target ±2 percentage points at 95% confidence if prevalence is near 5%. Recalculate for clustering, desired subgroup estimates and unresolved reviews. This is an illustration, not a required quota.

**Optional methods box.** ARES [4] uses human annotations with prediction-powered inference [5]. Explain how an average prediction can be corrected using measured prediction errors on representative labels. Compare interval width with the basic audit at equal review cost. Use a method compatible with the sample design. Never assume that automation improves precision.

## 6. Decide when to act · 400 words

Set a tolerable failure rate and severity policy with the owner before viewing release results. Define the smallest change worth acting on, minimum volume, evaluation window and response owner. Avoid universal thresholds.

| Trigger | Action |
|---|---|
| Verified severe violation | Escalate immediately, contain the affected route, preserve redacted evidence and check exposure |
| Sustained increase in a screening signal | Check telemetry, evaluator version and traffic mix. Increase targeted review before attributing a quality regression |
| Audited failure rate exceeds the agreed limit with sufficient evidence | Pause expansion, compare affected tasks with a control and test rollback or fallback |
| Low volume, missing traces or wide intervals | Report uncertainty, restore coverage and increase sampling. Keep high-risk safeguards active |

For a release, randomize eligible users to concurrent versions where safe. Compare task failure rates with a confidence interval on the difference, plus severity, latency and cost. Predefine the decision time or use sequentially valid monitoring. For observational comparisons, match weekdays and standardize intent mix. Show raw and adjusted rates. State that concurrent corpus changes or customer shifts can still confound attribution.

Close with a concrete handoff. Capture a reproducible case, expected behavior, independent source, affected segment, estimated prevalence, uncertainty and release history. The follow-up deep dive asks which intervention repairs that failure.

## Evidence and publication checklist

The papers motivate specific methods. The dashboard, sampling example, operational responses and editorial sequence are proposed engineering choices. None of these sources validates a universal production alarm threshold.

1. [Es et al., RAGAs, EACL 2024](https://aclanthology.org/2024.eacl-demo.16/) — Reference-free scoring of different RAG dimensions. Use for screening.
2. [Min et al., FActScore, EMNLP 2023](https://aclanthology.org/2023.emnlp-main.741/) — Atomic fact verification against a knowledge source. Its biography setting differs from financial review.
3. [Gao et al., ALCE, EMNLP 2023](https://aclanthology.org/2023.emnlp-main.398/) — Citation evaluation alongside correctness. A resolvable link alone says little about support.
4. [Saad-Falcon et al., ARES, NAACL 2024](https://aclanthology.org/2024.naacl-long.20/) — Automated judges for context relevance, answer faithfulness and answer relevance with human annotations for inference.
5. [Angelopoulos et al., Prediction-Powered Inference](https://arxiv.org/abs/2301.09633) and [authors’ implementation](https://github.com/aangelopoulos/ppi_py) — Combining predictions with labeled observations for population estimates.
6. Cochran, *Sampling Techniques*, 3rd edition, chapter 5, stratified random sampling — Basis for the worked estimator and finite population correction.

Before publication, check full methods and limitations against the papers and sampling text. This planning pass checked the four ACL abstracts through the [ACL Anthology repository](https://github.com/acl-org/acl-anthology/tree/master/data/xml) and the PPI project documentation. Direct paper access was restricted.

**Validation plan for the article**

- Replay the known case with labels hidden from the detector. Show exactly which flags fire. Do not present this as a blind evaluation.
- On fresh development examples, compare rules alone, a semantic judge alone and their combination against blinded reviews at the same review budget. Publish missed cases and false alarms. Preserve the existing held-out split.
- If authorized production traffic becomes available, run a prospective audit including unflagged tasks. Report sampling design, reviewer agreement, unresolved fraction, uncertainty, review cost and quality by risk group. Without that access, publish a methods article and label all simulated traffic explicitly.
- Deliver a one-page metric dictionary, reviewer form, weighted calculation and incident decision table. Keep private traces out of publication.
