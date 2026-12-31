# Intelligence in Production · RAG series plan

The series follows one question about 3M’s FY2022 operating margin from an observable warning sign to a controlled test of a possible fix.

## #001 · HOW DO YOU KNOW YOUR RAG SYSTEM IS FAILING IN PRODUCTION?

[Detection research and editorial plan](001-detect/PLAN.md) · [Worked example](001-detect/README.md)

1. Define an eligible task, material failure, appropriate abstention and unresolved outcome.
2. Instrument the pipeline and replay benchmark cases with reference labels hidden.
3. Evaluate rule-based checks, semantic judges and their combination against independent reviews.
4. Simulate sampling strategies and release regressions. Measure missed failures, uncertainty and review effort.
5. Deliver a metric dictionary, review rubric, weighted estimate and escalation criteria. Label simulations explicitly and check primary sources before publication.

**Handoff to #002.** Document the question, expected behavior, source, observed output, severity and release history. Report the affected population and uncertainty where known. Keep a suspected cause separate from a verified failure.

## #002 · WHERE TO START WHEN YOUR RAG SYSTEM FAILS

[Diagnosis and intervention plan](002-act/PLAN.md) · [Reproduction guide](002-act/README.md)

1. Audit the baseline and classify failures.
2. Replay questions with verified evidence to test the generator.
3. Inspect parsing and chunk boundaries.
4. Compare retrieval strategies and reranking.
5. Test context selection, ordering and compression.
6. Compare generation, calculation and verification interventions.

**Deliverable.** Show which changes repair specific failures, which introduce regressions and what each costs. Reapply the monitoring criteria from #001 to the proposed change.

## Shared evidence rules

Preserve the original baseline and company split. Keep reference labels out of ordinary retrieval and generation. Separate benchmark results, hypothetical traffic and independently verified production outcomes. Record decisions in [PROGRESS.md](PROGRESS.md).
