
# Intelligence in Production — Deep Dive #001

## When Better Retrieval Doesn't Mean Better Answers

An empirical investigation into the relationship between retrieval performance, answer quality, and evidence selection in production RAG systems.

---

## 1. Project Identity

- Organization: Intelligence in Production
- Repository: `rag-retrieval-answer-gap`
- Author: Dung Pham
- Category: AI Engineering / Applied Data Science
- Project type: Reproducible applied research and production engineering
- Domain: Financial document question answering

### Mission

Investigate a real production failure mode using publicly available corporate documents, published research, controlled experiments, and reproducible infrastructure.

Do not build another generic RAG chatbot.

The project must demonstrate:

- Scientific experimental design
- Production AI architecture
- Retrieval and generation evaluation
- Root cause analysis
- Engineering trade-offs
- Evidence-based decision-making
- Reproducibility

---

## 2. Business Problem

Enterprise organizations increasingly deploy RAG systems to answer questions about financial reports, internal documentation, operational records, and company policies.

Engineering teams frequently optimize retrieval metrics such as Recall@K, Precision@K, and NDCG.

However, improvements in retrieval performance do not necessarily translate into better end-to-end answer quality.

Additional retrieved documents may introduce:

- Distracting information
- Outdated information
- Conflicting evidence
- Redundant passages
- Incorrect company or reporting-period information
- Excessive context length
- Misleading numerical information

The business consequence is an AI system that looks better on component-level metrics but may perform worse on actual user tasks.

### Core Engineering Question

How should an enterprise RAG system select and evaluate retrieved evidence to maximize answer correctness rather than retrieval performance alone?

---

## 3. Research Questions

### RQ1 — Retrieval and generation alignment

Does increasing retrieval depth improve evidence recall without necessarily improving answer correctness?

### RQ2 — Failure modes

Under what conditions does additional retrieved context negatively affect generation?

Investigate:

- Hard distractors
- Incorrect financial years
- Incorrect companies
- Redundant information
- Context ordering
- Context length
- Missing supporting evidence

### RQ3 — Mitigation

Can an evidence-aware context selection layer improve answer quality compared with conventional top-K retrieval and reranking?

### RQ4 — Production trade-offs

What are the trade-offs between:

- Retrieval quality
- Answer correctness
- Faithfulness
- Latency
- Token consumption
- Infrastructure and inference cost
- Abstention rate

### RQ5 — Deployment decision

Under what conditions should a production team deploy each approach?

---

## 4. Research Hypotheses

Treat every hypothesis as unverified until experimentally evaluated.

- H1: Increasing K improves or preserves evidence recall for a fixed ranked retrieval list.
- H2: Answer correctness does not necessarily improve monotonically as K increases.
- H3: Semantically similar but incorrect evidence can be more harmful than unrelated passages.
- H4: Evidence matching the wrong company or reporting period increases factual errors.
- H5: Evidence-aware context selection can improve answer correctness at an equal or lower context-token budget.
- H6: Improvements may depend on the generator model and question type.

Negative or inconclusive results are valid findings.

Never manufacture results to confirm a hypothesis.

---

## 5. Literature Review

Before implementation, review and document the following research.

### Primary references

1. FinanceBench: A New Benchmark for Financial Question Answering
   - https://arxiv.org/abs/2311.11944
   - https://github.com/FinancialDiets/FinanceBench

2. The Power of Noise: Redefining Retrieval for RAG Systems
   - https://arxiv.org/abs/2401.14887

3. Lost in the Middle: How Language Models Use Long Contexts
   - https://aclanthology.org/2024.tacl-1.9/

4. More Documents, Same Length
   - https://arxiv.org/abs/2503.04388

5. The Distracting Effect: Understanding Irrelevant Passages in RAG
   - https://arxiv.org/abs/2505.06914

6. Evaluating the Retrieval Robustness of Large Language Models
   - https://arxiv.org/abs/2505.21870

### Literature review deliverable

Create `docs/literature-review.md`.

For each paper, document:

- Research question
- Methodology
- Dataset
- Models tested
- Reported results
- Limitations
- Relevance to our investigation
- What our project investigates differently

Verify all reported numerical findings against the original paper.

Search for more recent and contradictory findings.

Do not claim academic novelty without sufficient evidence.

Position this project as an original engineering implementation and empirical case study.

---

## 6. Dataset Strategy

### Primary dataset: FinanceBench

Source:

https://github.com/FinancialDiets/FinanceBench

Use the publicly available sample of 150 human-annotated questions.

The dataset provides:

- Real corporate financial reports
- Questions
- Human-annotated reference answers
- Supporting evidence
- Document identifiers
- Evidence page information

### Why FinanceBench?

It provides a realistic enterprise question-answering scenario with objectively verifiable answers.

Unlike synthetic questions, financial questions often require:

- Correct company identification
- Correct financial period identification
- Accurate numerical extraction
- Financial table interpretation
- Multi-step reasoning
- Evidence provenance

### Dataset management

Implement an automated data acquisition pipeline.

Requirements:

1. Verify dataset licensing and redistribution permissions.
2. Pin the upstream dataset commit.
3. Download the required dataset records and source documents.
4. Validate the dataset schema.
5. Generate file checksums.
6. Produce a dataset manifest.
7. Record preprocessing failures.
8. Preserve original question identifiers.
9. Keep raw source documents immutable.
10. Avoid committing large files where unnecessary.

### Data leakage prevention

Reference answers and annotated evidence must only be used for evaluation, controlled oracle experiments, and explicitly designated development work.

They must never be passed to the production retriever or context selector during ordinary inference.

Partition the dataset into development and held-out evaluation subsets, preferably grouped by company to limit leakage between related documents.

Target approximately:

- Development: 40 questions
- Held-out evaluation: 110 questions

Adjust the exact counts if company grouping requires it.

Freeze and publish the split manifest before tuning.

---

## 7. System Architecture

```mermaid
flowchart TD
    A[Corporate Financial Reports] --> B[Document Ingestion]
    B --> C[Parsing and Chunking]
    C --> D[Embedding Pipeline]
    D --> E[Vector Index]

    Q[User Question] --> F[Query Processing]
    F --> G[Candidate Retrieval]
    E --> G

    G --> H[Standard Top-K]
    G --> I[Cross-Encoder Reranking]
    G --> J[Evidence-Aware Context Selector]

    H --> K[Context Construction]
    I --> K
    J --> K

    K --> L[LLM Generation]
    L --> M[Answer and Citations]

    G --> N[Retrieval Evaluation]
    M --> O[Answer Evaluation]

    N --> P[Experiment Results]
    O --> P

    P --> R[Failure Analysis and Production Recommendations]
```

### Architecture principles

- Modular components
- Configuration-driven experiments
- Reproducible execution
- Model-independent interfaces
- Observable pipeline stages
- Structured experiment artifacts
- Separation of retrieval and generation evaluation

---

## 8. Technology Stack

### Recommended initial stack

| Component | Technology |
|---|---|
| Language | Python |
| Package management | uv |
| API service | FastAPI |
| Document parsing | PyMuPDF or Docling |
| Sparse retrieval | BM25 |
| Dense embeddings | Open-source sentence-transformer |
| Vector database | Qdrant |
| Reranking | Open-source cross-encoder |
| Generation | Configurable LLM provider |
| Data validation | Pydantic |
| Experiment configuration | YAML |
| Analysis | Pandas, NumPy, SciPy |
| Visualization | Matplotlib, Seaborn |
| Testing | Pytest |
| Linting | Ruff |
| Containerization | Docker Compose |
| Experiment artifacts | JSONL, CSV, Parquet |
| Observability | Structured logging |
| CI | GitHub Actions |

### Technology constraints

- Verify package compatibility before implementation.
- Pin package and model versions.
- Support an OpenAI-compatible generation endpoint.
- Support a local model where practical.
- Never hardcode credentials.
- Provide a CPU-compatible retrieval and testing workflow.
- Do not provision paid infrastructure without explicit approval.
- Prefer minimal infrastructure over unnecessary complexity.

Do not introduce Kubernetes, Kafka, Ray, or distributed orchestration unless a demonstrated requirement exists.

---

## 9. Repository Structure

```text
rag-retrieval-answer-gap/
├── README.md
├── AGENTS.md
├── PLAN.md
├── LICENSE
├── pyproject.toml
├── uv.lock
├── Makefile
├── compose.yaml
├── .env.example
├── .gitignore
│
├── configs/
│   ├── ingestion.yaml
│   ├── retrieval.yaml
│   ├── generation.yaml
│   ├── evaluation.yaml
│   └── experiments/
│
├── data/
│   ├── README.md
│   └── manifests/
│
├── infra/
│   └── qdrant/
│
├── src/
│   └── rag_gap/
│       ├── ingestion/
│       ├── parsing/
│       ├── chunking/
│       ├── embeddings/
│       ├── retrieval/
│       ├── reranking/
│       ├── context_selection/
│       ├── generation/
│       ├── evaluation/
│       ├── experiments/
│       └── observability/
│
├── scripts/
│   ├── download_data.py
│   ├── build_index.py
│   ├── run_experiment.py
│   └── generate_report.py
│
├── experiments/
│   ├── 01_baseline/
│   ├── 02_retrieval_depth/
│   ├── 03_context_distraction/
│   ├── 04_context_position/
│   ├── 05_reranking/
│   └── 06_evidence_selection/
│
├── tests/
│   ├── unit/
│   ├── integration/
│   └── regression/
│
├── notebooks/
│   └── exploratory_analysis.ipynb
│
├── docs/
│   ├── literature-review.md
│   ├── architecture.md
│   ├── experimental-protocol.md
│   ├── dataset-card.md
│   ├── evaluation-methodology.md
│   ├── failure-taxonomy.md
│   ├── production-recommendations.md
│   └── limitations.md
│
├── results/
│   ├── raw/
│   ├── summary/
│   ├── figures/
│   └── REPORT.md
│
├── publications/
│   ├── article.md
│   └── linkedin.md
│
└── .github/
    └── workflows/
        └── ci.yml
```

---

## 10. Execution Roadmap

### Phase 0 — Research and experimental protocol

Tasks:

- Review the research literature.
- Verify dataset availability and licensing.
- Inspect representative dataset records.
- Define exact evaluation metrics.
- Define hypotheses and confounding variables.
- Determine available compute and inference budget.
- Freeze the initial experimental protocol.

Deliverables:

- `docs/literature-review.md`
- `docs/experimental-protocol.md`
- `docs/dataset-card.md`

Acceptance criteria:

- Every hypothesis is testable.
- Every metric has a documented definition.
- No proposed result is presented as an observed finding.
- Experiment scope fits available resources.

### Phase 1 — Repository and infrastructure setup

Tasks:

- Initialize repository and Python package.
- Configure uv and dependency locking.
- Implement Docker Compose for Qdrant.
- Configure environment variables.
- Add structured logging.
- Configure unit tests and CI.
- Create Makefile commands.

Expected commands:

```bash
make setup
make infra-up
make download
make test
make infra-down
```

Acceptance criteria:

- A fresh clone can initialize the environment.
- Infrastructure starts successfully.
- Tests pass.
- No credentials are stored in source control.

### Phase 2 — Data acquisition and ingestion

Tasks:

- Download FinanceBench records and reports.
- Validate document availability.
- Inspect PDF parsing quality.
- Preserve table information where possible.
- Extract text with page-level provenance.
- Normalize document metadata.
- Record company, document type, and fiscal year.
- Generate immutable chunk identifiers.
- Create dataset and split manifests.

Chunk metadata should include:

```json
{
  "chunk_id": "unique-chunk-id",
  "document_id": "source-document-id",
  "company": "company-name",
  "fiscal_year": 2018,
  "page_number": 59,
  "text": "extracted-document-content",
  "source": "document-reference"
}
```

Acceptance criteria:

- Documents and chunks are traceable to source pages.
- Annotated evidence can be mapped to parsed chunks.
- Document parsing and evidence-mapping failures are reported.
- Raw documents are not silently modified.

### Phase 3 — Baseline RAG implementation

Implement:

1. BM25 retrieval.
2. Dense vector retrieval.
3. Configurable Top-K retrieval.
4. Context construction.
5. LLM generation.
6. Citations referencing retrieved chunks.
7. Structured per-question inference logs.

Establish three initial controls:

- Closed-book LLM: no retrieved context.
- Oracle RAG: annotated supporting evidence only.
- Standard RAG: retrieved evidence.

The oracle is an evidence-ceiling diagnostic, not an achievable production retriever.

Deliverables:

- Working retrieval pipeline
- Working generation pipeline
- Initial baseline results
- Example question traces

Acceptance criteria:

- The complete pipeline can answer real FinanceBench questions.
- Gold answers are not exposed to ordinary inference.
- Each output can be traced to its retrieved context.

### Phase 4 — Retrieval depth experiment

This is the primary experiment.

Use the same ranked candidate list and evaluate:

- K = 1
- K = 3
- K = 5
- K = 10
- K = 20

Control:

- Question set
- Embedding model
- Document index
- Ranking algorithm
- LLM version
- Prompt template
- Generation parameters
- Output token limit

Prevent accidental context truncation.

If a configuration exceeds the context budget, record it explicitly rather than silently dropping evidence.

Applies to the same questions in every experiment.

Measure:

- Evidence Recall@K
- Evidence Hit@K
- Precision@K, subject to annotation completeness
- Answer correctness
- Faithfulness
- Citation accuracy
- Context token count
- End-to-end latency
- Inference cost where measurable

Primary analysis:

- Compare evidence recall and answer correctness against K.
- Identify questions that change from correct to incorrect.
- Identify questions that change from incorrect to correct.
- Identify questions with retrieved evidence but incorrect answers.

Do not assume answer quality will decrease.

### Phase 5 — Controlled failure-mode experiments

Use a controlled oracle-evidence setup to isolate context-related failures.

#### Experiment A: Hard distractors

Start with annotated supporting evidence.

Add:

- 1 distractor
- 3 distractors
- 5 distractors
- 10 distractors

Use highly ranked passages that do not support the correct answer.

Manually audit a sample to reduce false-negative evidence labels.

#### Experiment B: Random distractors

Repeat with random passages.

Compare against hard distractors to distinguish semantic interference from ordinary context noise.

#### Experiment C: Temporal interference

Introduce passages from other reporting periods for the same company.

Use questions where the requested year is unambiguous.

#### Experiment D: Entity interference

Introduce similar evidence from different companies.

Test whether the model mistakenly attributes figures to the wrong company.

#### Experiment E: Context position

Place identical gold evidence:

- At the beginning
- In the middle
- At the end

Keep the remaining evidence and total context length constant.

#### Experiment F: Context length

Compare different context lengths while controlling evidence content and position as far as practical.

Record remaining confounding variables.

Acceptance criteria:

- Every experiment isolates a clearly defined condition.
- Distractor construction is reproducible.
- Oracle experiments are explicitly distinguished from production retrieval.
- Results are reported even when the expected effect does not occur.

### Phase 6 — Conventional mitigation baseline

Implement a cross-encoder reranker.

Pipeline:

1. Retrieve a fixed candidate pool.
2. Score candidates against the question.
3. Select the highest-scoring passages.
4. Construct context under a defined token budget.
5. Generate an answer.

Compare against standard Top-K retrieval.

This establishes a strong conventional baseline before introducing our proposed implementation.

### Phase 7 — Evidence-aware context selection

Develop our engineering contribution.

Working name:

Evidence-Aware Context Selector (EACS)

EACS operates between candidate retrieval and generation.

Pipeline:

```mermaid
flowchart TD
    A[Candidate Passages] --> B[Entity Matching]
    B --> C[Temporal Matching]
    C --> D[Relevance Scoring]
    D --> E[Redundancy Removal]
    E --> F[Evidence Diversity]
    F --> G[Context Token Budget]
    G --> H[Evidence Sufficiency Check]
    H --> I[Selected Evidence]
    H --> J[Abstain or Request Clarification]
```

Implement independent, configurable controls:

#### Entity-aware selection

Identify the company referenced in the question.

Prefer evidence associated with that company.

#### Temporal-aware selection

Identify requested reporting periods.

Prefer evidence matching those periods.

Do not impose a single-year filter on questions requiring comparisons across years.

#### Relevance scoring

Use retrieval and reranking scores.

#### Redundancy removal

Detect duplicate and near-duplicate evidence.

#### Evidence diversity

Select complementary evidence when multiple passages are required.

#### Token budgeting

Select passages within a fixed context budget.

Avoid partial truncation of essential evidence.

#### Evidence sufficiency

Develop conservative abstention rules when sufficient supporting evidence cannot be identified.

Test abstention behavior using a separate controlled insufficient-evidence evaluation.

Important:

EACS is an original project implementation, not a claim of a novel research algorithm.

Select components based on observed failure modes rather than implementing all components regardless of their value.

### Phase 8 — Ablation studies

Compare:

- EACS full implementation
- EACS without entity matching
- EACS without temporal matching
- EACS without deduplication
- EACS without evidence diversity
- EACS without sufficiency checks

Only run ablations for implemented components.

Purpose:

Determine which components contribute to measured improvements and whether added complexity is justified.

Use development results for component selection.

Evaluate the frozen implementation on the held-out split.

### Phase 9 — End-to-end comparison

Compare the following systems:

1. Closed-book LLM
2. Oracle evidence
3. BM25 RAG
4. Dense Top-K RAG
5. Dense retrieval with reranking
6. Evidence-aware context selection

Use:

- Identical held-out question set
- Identical generator
- Identical decoding parameters
- Comparable context budgets for production systems
- Identical evaluation rules

Where practical, repeat the main comparison with a second generator model.

Document whether conclusions generalize across models.

### Phase 10 — Production demonstration

Create a minimal FastAPI service exposing:

```text
POST /v1/answer
GET  /health
GET  /ready
```

The answer endpoint should return:

- Generated answer
- Evidence citations
- Retrieved chunk identifiers
- Selected chunk identifiers
- Context token count
- Pipeline-stage latency
- Abstention status
- Request identifier

Provide Docker Compose deployment instructions.

Implement:

- Input validation
- Request timeouts
- Error handling
- Structured logging
- Basic health checks
- Secret management through environment variables

Do not position the demo as fully production-certified.

Document what additional controls would be necessary for actual enterprise deployment.

---

## 11. Evaluation Framework

### Retrieval metrics

#### Evidence Recall@K

Fraction of annotated supporting evidence recovered among the first K retrieved passages.

Use a documented page- or evidence-span-matching strategy.

#### Evidence Hit@K

Fraction of questions where at least one annotated supporting passage is retrieved.

Do not confuse this with full evidence recall for multi-evidence questions.

#### Precision@K

Fraction of retrieved passages classified as relevant.

FinanceBench annotations may not enumerate every relevant passage. Treat unannotated passages as unknown unless audited.

#### Ranking quality

Use MRR or NDCG where relevance labels support valid calculation.

### Generation metrics

#### Answer correctness

Compare generated answers with annotated reference answers.

Support:

- Numerical comparison
- Units and scale normalization
- Percentage and currency normalization
- Textual answer evaluation
- Negation and sign handling
- Refusal detection

Use explicit tolerances for numerical comparisons.

#### Faithfulness

Measure whether generated claims are supported by the supplied evidence.

A faithful answer can still be factually wrong if the source evidence is wrong.

Keep faithfulness and correctness distinct.

#### Citation accuracy

Measure whether cited passages support the claims attributed to them.

#### Abstention

Measure:

- Answer coverage
- Accuracy on answered questions
- Incorrect answers
- Incorrect refusals
- Performance on insufficient-evidence cases

### Operational metrics

- Retrieval latency
- Reranking latency
- Generation latency
- End-to-end p50 and p95 latency
- Input and output tokens
- Estimated inference cost
- Error and timeout rate

### Evaluation safeguards

- Do not rely exclusively on an LLM-as-judge.
- Use deterministic scoring where appropriate.
- Publish the judge prompt and model version if a judge is used.
- Manually review a stratified sample.
- Include ambiguous and disputed cases.
- Record evaluation failures.
- Keep reference answers isolated from the inference pipeline.

---

## 12. Statistical Analysis

Use paired comparisons because systems answer the same questions.

Report:

- Sample size
- Accuracy and evidence recall
- Absolute percentage-point improvement
- Relative improvement, clearly labeled
- Bootstrap confidence intervals
- Correct-to-incorrect transitions
- Incorrect-to-correct transitions
- Results by question type
- Results by company, where sample size permits

Consider McNemar's test for paired binary correctness comparisons.

Report uncertainty and avoid overinterpreting small subgroups.

Account for multiple comparisons when making statistical significance claims.

Never discard failed requests solely to improve reported accuracy.

---

## 13. Experiment Artifact Schema

Save one structured record per question, configuration, and run.

```json
{
  "experiment_id": "retrieval-depth-k5",
  "run_id": "unique-run-id",
  "question_id": "financebench-question-id",
  "dataset_split": "test",
  "retrieval_method": "dense",
  "top_k": 5,
  "retrieved_chunk_ids": [],
  "selected_chunk_ids": [],
  "generated_answer": "",
  "reference_answer": "",
  "evidence_recall": null,
  "answer_correct": null,
  "faithfulness_score": null,
  "input_tokens": null,
  "output_tokens": null,
  "latency_ms": null,
  "error": null
}
```

Additionally record:

- Git commit
- Dataset version
- Model versions
- Experiment configuration
- Random seed
- Hardware/environment information
- Timestamp
- Evaluation version

Null results must remain null until measured.

Do not populate results with invented placeholder numbers.

---

## 14. Required Visualizations

Generate publication-quality figures automatically.

### Figure 1: Retrieval and answer quality versus K

- X-axis: retrieval depth
- Y-axis: metric percentage
- Series: evidence recall and answer correctness
- Include uncertainty where appropriate

### Figure 2: Accuracy under increasing distractor counts

Compare hard distractors against random distractors.

### Figure 3: Evidence position analysis

Compare accuracy when evidence appears at the beginning, middle, or end.

### Figure 4: Failure taxonomy

Show counts of manually reviewed failure categories.

### Figure 5: Latency-quality trade-off

Compare end-to-end latency against answer correctness across systems.

### Figure 6: Context efficiency

Compare answer correctness against input token consumption.

### Figure 7: EACS ablation results

Show the incremental contribution of implemented components.

### Figure 8: End-to-end system comparison

Compare conventional baselines and the proposed implementation.

No chart may contain invented measurements or conceal unfavorable results.

---

## 15. Failure Taxonomy

Develop an auditable error classification process.

| Failure | Description |
|---|---|
| Retrieval miss | Supporting evidence was not retrieved |
| Parsing failure | Important text or table content was extracted incorrectly |
| Context selection failure | Supporting evidence was retrieved but excluded |
| Temporal mismatch | Evidence comes from an incorrect reporting period |
| Entity mismatch | Evidence refers to an incorrect company |
| Context distraction | Supporting evidence is available but distracting evidence influences generation |
| Numerical reasoning failure | Correct evidence is available but the calculation is incorrect |
| Unsupported generation | Answer includes claims unsupported by context |
| Citation failure | Citation does not support the associated claim |
| Incorrect abstention | Sufficient evidence exists but the model refuses |
| Evaluation ambiguity | Reference or scoring rule cannot reliably determine correctness |
| Infrastructure failure | Request failed due to service or runtime errors |

Document classification rules.

Allow multiple failure labels if justified.

Separate observed symptoms from inferred causes.

Review representative failures manually.

---

## 16. Developer Workflow

Provide convenient commands:

```bash
make setup
make infra-up
make download
make ingest
make index
make test
make lint
make smoke
make benchmark
make report
make serve
make infra-down
```

Expected execution:

```bash
git clone <repository-url>
cd rag-retrieval-answer-gap

cp .env.example .env

make setup
make infra-up
make download
make ingest
make index
make smoke
make benchmark
make report
```

Benchmark modes:

- Smoke: small development subset
- Development: full development subset
- Evaluation: frozen held-out subset

Include caching and checkpointing so interrupted experiments can resume.

Do not silently skip failed cases.

Support a dry-run mode that estimates inference requests and token usage before paid API execution.

---

## 17. Testing Requirements

### Unit tests

- Dataset validation
- Chunk identifier generation
- Metadata extraction
- Evidence matching
- Retrieval metric calculation
- Numerical answer normalization
- Context budgeting
- Deduplication
- Entity and temporal matching

### Integration tests

- Document ingestion to vector indexing
- Retrieval to generation
- Generation to evaluation
- Docker Compose service health
- Experiment execution and artifact generation

### Regression tests

- Correct handling of reporting periods
- Correct handling of company names
- Multi-evidence questions
- Numerical signs and units
- Empty retrieval results
- Invalid model responses
- Context overflow
- Missing source documents

CI must not require a GPU or paid API credentials.

Use explicitly labeled test fixtures and mock providers for automated CI.

Real benchmark outputs must come from real inference runs.

---

## 18. Production Engineering Report

Create `results/REPORT.md`.

Required sections:

1. Executive summary
2. Business context
3. Research background
4. Dataset methodology
5. System architecture
6. Experimental design
7. Baseline results
8. Failure analysis
9. Proposed implementation
10. Comparative results
11. Statistical uncertainty
12. Latency and cost trade-offs
13. Production recommendations
14. Limitations
15. Reproduction instructions
16. References

The report must answer:

- What failed?
- Why did it fail?
- How was the failure reproduced?
- What interventions were evaluated?
- Which interventions helped?
- What did those interventions cost?
- When would we deploy them?
- When would we avoid them?
- What remains unresolved?

---

## 19. Publication Strategy

### Long-form article

Title:

When Better Retrieval Doesn't Mean Better Answers:
Investigating the RAG Evaluation Gap

Target length:

1,500–2,500 words.

Narrative:

1. Real enterprise problem
2. Why retrieval metrics are insufficient
3. Published evidence
4. Reproducible experimental setup
5. Actual measured results
6. Representative failure cases
7. Proposed mitigation
8. Engineering trade-offs
9. Production recommendations
10. GitHub reproduction link

Avoid beginner-level explanations unless required for understanding the failure mechanism.

### LinkedIn publication

Target approximately 150 words.

Structure:

- Compelling opening observation
- One verified quantitative finding
- Why it matters in production
- Engineering decision or takeaway
- Link to the technical article and repository

Do not write a definitive results-driven post before experiments finish.

### Interview preparation

Create a short interview brief covering:

- Why the problem matters
- How the experiment was designed
- Alternative architectures
- Key engineering trade-offs
- Unexpected findings
- What would be done differently in production

---

## 20. Definition of Done

The project is complete when:

- [ ] Literature review is complete.
- [ ] Real dataset is acquired and documented.
- [ ] Dataset splits and provenance are reproducible.
- [ ] Baseline retrieval and generation pipelines work.
- [ ] Retrieval depth experiments are executed.
- [ ] Controlled failure-mode experiments are executed.
- [ ] Conventional reranking baseline is evaluated.
- [ ] Evidence-aware context selector is implemented where justified.
- [ ] Held-out evaluation is completed.
- [ ] Statistical uncertainty is reported.
- [ ] Latency and context-token costs are analyzed.
- [ ] Representative failures are manually reviewed.
- [ ] Unit and integration tests pass.
- [ ] Docker Compose demonstration works.
- [ ] Experiment artifacts are available.
- [ ] Publication-quality figures are generated.
- [ ] Technical report is complete.
- [ ] Article and LinkedIn draft reflect verified results.
- [ ] A new user can reproduce the documented workflow.

---

## 21. Instructions for Codex

Act as a Staff AI Engineer and Applied ML Research Engineer.

Work incrementally through the phases in this plan.

### Operating principles

1. Inspect the repository before modifying it.
2. Maintain a `PROGRESS.md` file tracking completed work, blockers, decisions, and next steps.
3. Validate external dependencies and the dataset before implementing the full system.
4. Start with a minimal working vertical slice.
5. Prefer small, testable changes.
6. Run relevant tests after every implementation phase.
7. Record architecture decisions and their rationale.
8. Do not invent dataset records, benchmark measurements, citations, or production incidents.
9. Clearly distinguish published findings from our own experimental findings.
10. Do not claim research novelty without evidence.
11. Do not introduce unnecessary infrastructure.
12. Do not expose credentials.
13. Obtain approval before paid API benchmarks or cloud infrastructure provisioning.
14. Report blockers rather than concealing them.
15. Document unexpected and negative results.
16. Do not publish externally without author approval.

### Start with the following milestone

Execute Phase 0 and Phase 1 first.

Then implement a minimal vertical slice:

- Acquire FinanceBench.
- Parse a small number of real reports.
- Retrieve evidence for five development questions.
- Generate answers with a configured model.
- Evaluate those answers against reference answers.
- Save actual experiment artifacts.

Verify that this pipeline works before expanding to the full benchmark.

Do not attempt to complete all phases in one unverified implementation.

The objective is a credible, reproducible production engineering investigation, not the largest possible codebase.
