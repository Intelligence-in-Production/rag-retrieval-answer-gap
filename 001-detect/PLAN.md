# HOW DO YOU KNOW YOUR RAG SYSTEM IS FAILING IN PRODUCTION?

**Intelligence in Production · Deep Dive #001 · Detect** · [Run the demo](README.md) · [Progress](PROGRESS.md) · [Next · Act](../002-act/PLAN.md)

A financial assistant receives a FY2022 question, retrieves two pages from 2018 and answers confidently. Every service returned success. **What would tell your team to look at this request before a customer complains?**

Write for an engineer who owns a service and a product owner who knows what a bad answer costs. By the end they should be able to defend every signal on a small dashboard, explain what it misses and route a verified incident to the right person.

| Decision | #001 · Detect | #002 · Act |
| --- | --- | --- |
| What changes? | Checks, thresholds, sampling and review capacity | A pipeline component or configuration |
| What stays fixed? | The same requests, evidence and responses for every monitor comparison | The same cases, scoring rules and acceptance criteria |
| What counts as progress? | More important failures found in time, at a sustainable review load | More correct, supported answers without unacceptable regressions or cost |
| Where do we stop? | A verified symptom and replayable case | A tested change, a rollback or a reason to defer |

## 1. Define business objectives

Start with the decision the user will make. Ask a domain owner to finish this sentence before opening a monitoring tool.

> For **[task and population]**, an acceptable result is **[observable outcome]**. If **[harm]** occurs, **[owner]** must respond within **[time]**. We can review **[capacity]** cases per shift.

Our example covers analysts asking about 3M annual filings. A useful answer addresses the requested period and supports material claims with the filing. A refusal can be appropriate when evidence is inadequate and still leave the analyst’s task unresolved. Record both outcomes. Confirm tolerances and staffing with the owner before rollout.

## 2. Identify failure modes

Walk through a recent complaint, a refusal and a task that looked successful. Ask what could have gone wrong even if the server returned 200. Separate the user-visible failure from its suspected cause. Include a correct control for each scenario.

- The analyst reports a number for the wrong year. A valid comparison may also cite several years.
- A derived figure has the wrong sign or scale. A correct result may use different units.
- The assistant invents a cause for a change. A correct calculation can accompany a false explanation.
- The analyst gets no useful answer. A refusal can also protect them from acting on weak evidence.

## 3. Prioritize business risks

For each failure record consequence, observed frequency **with its denominator**, uncertainty, time until harm and available mitigation. Mark missing evidence as unknown. Use support incidents, expert review and product outcomes. A handful of benchmark cases cannot establish frequency.

1. Keep mandatory controls such as access checks and severe incident escalation outside any metric budget. Block or contain confirmed violations immediately.
2. Have the owner name failures that must be detected within the response window. Require a tested path for each, including a fallback if the evaluator is unavailable.
3. Order remaining risks by likely harm and recoverability. If credible estimates exist, compare exposure × probability of failure × impact over the same interval. Keep high-consequence unknowns on the audit list. Avoid multiplying arbitrary ordinal scores.

## 4. Map failures to candidate metrics

Write one row per decision. A **check** flags a request. A **metric** aggregates eligible checks. An **alert** asks a specific owner to act. Log other fields for drill-down. The rows below are candidates for this financial assistant.

| Risk | Signal and denominator | Owner and first action | Blind spot |
|---|---|---|---|
| Wrong period | Requests with no matching filing year / single-year requests with parseable filing IDs | Analyst reviews the cited periods, starting with substantive answers | A filing can cover other years |
| Wrong amount | Recalculation mismatches / answers with validated structured operands and units | Finance reviewer reconciles the amount with the source | Matching arithmetic can use the wrong inputs |
| Unsupported explanation | Answers with an unsupported material claim / independently checked substantive answers | Reviewer identifies the unsupported claim and source | A faithful answer can repeat stale information |
| Unresolved question | Explicit abstentions / completed requests | Product owner samples refusals for answerability | A safe refusal is different from an avoidable one |
| No response | Exceptions or empty responses / attempts | On-call engineer checks service health and retries | Missing telemetry can conceal attempts |

## 5. Identify monitoring blind spots

Build a matrix of individual cases against checks. Mark **hit**, **miss**, **false alarm**, **correct silence** or **unevaluable** using an independent verdict. A detector that cannot parse the year has no verdict. Show eligible / attempted counts and the share with complete traces.

Keep one random review stream for requests that no check flagged, including unevaluated cases. Allow reviewers to add new failure types. Escalate an uncovered mandatory risk to the owner before deployment. Never call a green proxy dashboard proof of accuracy.

## 6. Select actionable metrics

**Practical selection rule.** Reject any primary signal without an owner, response, eligible population or reliable data source. First cover every mandatory scenario within its deadline. Then compare combinations on the same replay. Count a task flagged twice as one review. Prefer a combination that catches more distinct priority failures within the staffing and compute budgets. Break ties by fewer reviews and fewer checks. Remove each selected check once to show what would be lost without it.

Keep the mature business outcome, if independently observable, and representative audit results visible alongside screens. Reserve audit capacity separately. Do not page on a noisy proxy when a daily review queue suffices.

### Worked decision with a fixed review budget

Run `python3 001-detect/select_metrics.py --budget 3` from the root. The [small replay](select_metrics.py) uses eight **synthetic fixtures** with structured operands. The owner in this example requires detection of wrong-year and arithmetic failures, including the case with both. Remaining failures count equally. Each queued case costs one review. The program tries all subsets of five inexpensive checks.

| Reviews available per batch | Selected checks | Incremental value and cost |
| --- | --- | --- |
| 2 | No feasible set | Three distinct mandatory cases require review |
| 3 | Missing requested year and arithmetic mismatch | Three mandatory cases caught. The broader “any other period” rule adds a false alarm on valid history |
| 5 | Add explicit refusal | Finds one more failure and queues one appropriate refusal |

Even with unlimited reviews of flagged cases the invented explanation stays invisible. If the owner makes that risk mandatory, these checks alone are insufficient. Add independent claim review or validate another detector. The toy optimizer demonstrates the decision rule. Its case counts do not estimate production recall.

### What we actually put on the MLflow dashboard

The [real replay](README.md) uses five FinanceBench development questions, 412 pages, BM25 and local Qwen. It provides filing IDs and free-text answers. It lacks verified structured operands and observed customer outcomes. The toy arithmetic check therefore stays off this dashboard.

- **Review first** counts substantive answers with a filing-year gap. One click opens the request, selected page IDs and next check. This is a queue, not an error count.
- **Filing-year gaps** shows the eligible denominator and flags possible period errors even when the assistant abstains.
- **Abstentions** tracks the explicit refusal contract. Review in the context of year coverage.
- **Request failures** keeps operational errors separate from abstentions. Latency and run metadata help triage.

This shortlist is provisional. The metric definitions live in [signals.py](signals.py). No evaluator sees reference answers or annotated evidence. Validate these signals on fresh cases before using them to gate releases.

## 7. Validate through controlled failures

Freeze the pipeline outputs and hide labels from all checks. On a development copy, change one observable property at a time, record the expected flag and run every candidate against identical input. Keep held-out questions untouched.

| Controlled case | Expected behavior |
| --- | --- |
| Supply FY2018 pages only for a FY2022 task with a substantive answer | Queue once for period review |
| Add a FY2022 page alongside FY2018 history | Suppress the missing-year flag. Leave correctness for review |
| Replace the answer with the explicit refusal token | Count a refusal, keep the gap, remove the substantive-answer alert |
| Remove year metadata or supply a comparison question | Reduce check coverage and exclude from the gap denominator |
| Return a timeout or blank answer | Count a failed attempt and exclude it from the refusal denominator |
| Insert an unsupported explanation with correct year and arithmetic | Record a missed failure and route to independent audit |

Use fresh, blinded reviews to compare rules, optional semantic judges and their union at equal review capacity. Count true alerts, false alarms, missed failures by severity, time to detection, unavailable checks and cost. Keep evidence support labels distinct from overall correctness. Use RAGAs, FActScore or ALCE [1–3] only for the dimensions they assess. Rehearse a known spike against a stable control to test alert routing and delay.

## 8. Continuously audit and refine

| When | Decision |
| --- | --- |
| Per request | Record request and task IDs, time, versioned pipeline, ranked and supplied IDs, outcome, latency and detector version. Enforce permissions independently. |
| Per shift | Inspect the review queue. Check coverage, evaluator health, intent mix and denominator before declaring a regression. Contain severe verified harm immediately. |
| Weekly | Audit flagged, unflagged and unevaluated tasks. Publish uncertainty, reviewer disagreement, missed harms and workload. Retire redundant signals only after checking lost coverage. |
| After changes | Replay regression cases, recalibrate on separate data and compare like traffic. Revisit thresholds, owners and review limits when the workload changes. |

Set thresholds with the service owner using a baseline window, minimum eligible count, sustained breach duration and maximum tolerable harm. Dry-run the rule against historical traffic to estimate pages per shift. Route a proxy shift to investigation. If the monitor fails, restore it and keep independent audits running. If the service fails, use the incident playbook.

Protect private text through minimization, restricted access, retention limits and redacted references. Keep release identifiers, source snapshots and review inclusion probabilities available. Without independent evidence the factual error rate remains unknown.

## Handoff to Act

**Stop here once a reviewer can reproduce and describe the failure.** For the [3M development example](../002-act/results/REPORT.md), send this record to [#002 · First replay](../002-act/PLAN.md#first-replay).

| Incident field | Example |
| --- | --- |
| Task and expectation | `financebench_id_01226` · Explain the FY2022 operating-margin change using the relevant filing |
| Observed output | The model dismissed the metric. Manual review found the explanation incorrect |
| Trigger and replay | Selected `3M_2018_10K:18` and `3M_2018_10K:27`. Save run ID, prompt hash, model, index and configuration with the restricted trace |
| Impact and uncertainty | One reviewed development case. Live exposure, severity and prevalence unknown |
| Acceptance check | A supported FY2022 explanation covering the material drivers. A refusal or merely retrieving the right year does not resolve this question |
| Owner and next decision | RAG engineer reproduces the discrepancy. The cause is open |

For live incidents add the affected segment, release window, severity, mitigation and review deadline. If an obvious outage has a safe recovery procedure, use it immediately. Reserve #002 for ambiguity. After a change, reuse the same checks and independent audit to verify recovery.

## Appendix · Estimate missed failures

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

## Evidence and publication checklist

The papers motivate specific methods. The dashboard, sampling example, operational responses and editorial sequence are proposed engineering choices. None of these sources validates a universal production alarm threshold.

1. [Es et al., RAGAs, EACL 2024](https://aclanthology.org/2024.eacl-demo.16/) — Reference-free scoring of different RAG dimensions. Use for screening.
2. [Min et al., FActScore, EMNLP 2023](https://aclanthology.org/2023.emnlp-main.741/) — Atomic fact verification against a knowledge source. Its biography setting differs from financial review.
3. [Gao et al., ALCE, EMNLP 2023](https://aclanthology.org/2023.emnlp-main.398/) — Citation evaluation alongside correctness. A resolvable link alone says little about support.
4. [Saad-Falcon et al., ARES, NAACL 2024](https://aclanthology.org/2024.naacl-long.20/) — Automated judges for context relevance, answer faithfulness and answer relevance with human annotations for inference.
5. [Angelopoulos et al., Prediction-Powered Inference](https://arxiv.org/abs/2301.09633) and [authors’ implementation](https://github.com/aangelopoulos/ppi_py) — Combining predictions with labeled observations for population estimates.
6. Cochran, *Sampling Techniques*, 3rd edition, chapter 5, stratified random sampling — Basis for the worked estimator and finite population correction.

Before publication, check full methods and limitations against the papers and sampling text. This planning pass checked the four ACL abstracts through the [ACL Anthology repository](https://github.com/acl-org/acl-anthology/tree/master/data/xml) and the PPI project documentation. Direct paper access was restricted.


The risk review draws on [FMEA](https://asq.org/quality-resources/fmea), the link from goals to signals on [HEART](https://research.google/pubs/measuring-the-user-experience-on-a-large-scale-user-centered-metrics-for-web-applications/), and action-oriented alerting on [Google SRE](https://sre.google/sre-book/monitoring-distributed-systems/). Verify these references before publication. The budget rule is our worked example.

**Publication checklist.** Demonstrate the local dashboard, include one caught case and one miss, publish the selection worksheet and replay commands, and show the completed handoff. Clearly distinguish synthetic fixtures, benchmark runs and any future authorized production audit.
