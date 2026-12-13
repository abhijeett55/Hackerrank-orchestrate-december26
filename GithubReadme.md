# Orchestrate December 2026
### Multi-Modal, Evidence-Based Media Buying Agent

A Python-based intelligent media buying agent that evaluates advertising campaigns using historical performance data, visual creative analysis, and deterministic financial constraints to generate reliable, evidence-backed budget allocation decisions.

## Overview

Orchestrate combines LLM-powered reasoning, Vision-Language Models (VLMs), SQLite-based evidence retrieval, and deterministic financial computation to automate campaign selection while maintaining accuracy, transparency, and strict budget compliance.

The system separates probabilistic AI reasoning from deterministic financial calculations. Historical campaign evidence is retrieved from SQLite databases, advertising creatives are analyzed using local vision models, and Python-based decision logic enforces financial and operational constraints.

## Key Features

- **Evidence-Based Decision Making:** Retrieves historical campaign performance from multiple SQLite databases.
- **Temporal Data Integrity:** Enforces `as_of` date constraints to prevent future data leakage.
- **Multi-Modal Creative Analysis:** Uses Vision-Language Models to inspect advertising images, visual elements, CTAs, and on-screen text.
- **LLM-Assisted Reasoning:** Generates contextual explanations using local Ollama models.
- **Deterministic Financial Engine:** Calculates CPA, projected outcomes, and net value using Python.
- **Budget & Constraint Enforcement:** Validates budgets, minimum outcome requirements, secondary metric thresholds, and fixed block booking limits.
- **Objective-Based Optimization:** Supports lowest CPA and highest net value objectives.
- **Execution Transparency:** Records decision traces for auditing and debugging.
- **Independent Evaluation:** Validates output schema, case completeness, and budget compliance.

## Architecture

The project follows a modular architecture that separates data retrieval, AI-assisted analysis, financial computation, and final decision-making.

```text
                  Marketing Requests
                          |
                          v
                   Main Orchestrator
                       main.py
                          |
          +---------------+---------------+
          |               |               |
          v               v               v
     Evidence          Creative       Performance
     Retrieval         Analysis          Engine
   evidence.py        creative.py    performance.py
          |               |               |
          v               v               |
      SQLite DBs      Ollama VLM           |
                      Moondream            |
                          |                |
                          v                |
                      Ollama LLM           |
                      Qwen 2.5             |
                          |                |
                          +--------+-------+
                                   |
                                   v
                          Decision Engine
                          Constraint Checks
                                   |
                     +-------------+-------------+
                     |                           |
                     v                           v
                  output.csv                 traces.jsonl
                     |
                     v
                  Evaluator
               evaluation/main.py
```

### Design Philosophy

| Component | Responsibility |
|---|---|
| Python | Financial calculations and constraint enforcement |
| SQLite | Historical evidence retrieval |
| Moondream | Visual advertising creative analysis |
| Qwen 2.5 | Contextual reasoning and rationale generation |
| Evaluator | Independent output validation |

**Core principle:** AI assists with interpretation and reasoning, while deterministic code remains responsible for financial correctness and allocation constraints.

## Project Structure

```text
orchestrate-december-2026/
|
├── code/
│   ├── main.py
│   ├── evidence.py
│   ├── performance.py
│   ├── creative.py
│   ├── inspect_db.py
│   │
│   └── evaluation/
│       └── main.py
│
├── dataset/
│   ├── ads.sqlite
│   ├── delivery_report.sqlite
│   ├── outcome_reports.sqlite
│   ├── secondary_reports.sqlite
│   ├── ad_limits.sqlite
│   ├── case_scopes.sqlite
│   └── ...
│
├── output.csv
├── traces.jsonl
├── requirements.txt
├── .gitignore
└── README.md
```

### Module Responsibilities

| File | Description |
|---|---|
| `main.py` | Core orchestrator, candidate evaluation, ranking, and allocation decisions. |
| `evidence.py` | SQLite queries, historical evidence aggregation, and temporal data filtering. |
| `performance.py` | Deterministic CPA, net value, projected outcomes, and financial calculations. |
| `creative.py` | Ollama integration for image analysis and LLM-based rationale generation. |
| `inspect_db.py` | Database schema inspection and discovery utility. |
| `evaluation/main.py` | Independent validation of generated allocation results. |

## Technology Stack

**Language & Data Processing**
- Python
- SQLite
- Pandas

**AI & Multi-Modal Processing**
- Ollama
- Moondream (Vision-Language Model)
- Qwen 2.5 1.5B (Large Language Model)

**Core Engineering**
- Deterministic financial computation
- SQL-based evidence aggregation
- Constraint-based decision engine
- Multi-modal inference
- JSONL-based execution tracing

## How It Works

### 1. Database Inspection & Evidence Retrieval

The system inspects the available SQLite databases to understand their schemas, relationships, and campaign-specific information.

The evidence retrieval module combines historical records from advertising metadata, delivery reports, outcome reports, secondary metric reports, advertisement booking limits, and case-to-market mappings.

Related datasets are joined using `delivery_id` to construct a unified evidence dataset for each marketing request.

**Temporal Data Integrity**

Every historical query respects the request's `as_of` date:

```sql
WHERE reported_on <= :as_of
  AND delivery_date <= :as_of
```

This prevents the agent from using future settlements or campaign results when making historical decisions.

### 2. Creative Analysis

The creative module uses locally hosted Ollama models to analyze advertising assets.

**Moondream – Vision Analysis**
- Inspects advertising images.
- Identifies visual elements and creative context.
- Extracts visible text and calls to action.
- Provides visual evidence for campaign evaluation.

**Qwen 2.5 – Language Reasoning**

Combines historical campaign evidence and creative analysis to generate contextual explanations for allocation decisions.

### 3. Deterministic Performance Engine

All critical financial calculations are performed using Python rather than delegated to the LLM.

**Cost Per Outcome (CPA)**

```python
CPA = spend / outcomes
```

**Net Value**

```python
net_value = (
    outcomes * contribution
    - outcomes * incentive
    - spend
)
```

Campaigns with non-positive net value are rejected.

**Secondary Metric Validation**

```python
secondary_rate = (numerator / denominator) * 100
```

Campaigns exceeding the applicable secondary metric threshold are excluded.

### 4. Constraint-Based Allocation

Before a campaign can be selected, it must pass all applicable financial and operational constraints:

- Available campaign budget.
- Minimum confirmed outcome requirements.
- Positive net value.
- Secondary metric thresholds.
- Fixed block booking prices.
- Maximum permitted booking quantities.

**Block Booking Logic**

For campaigns with fixed-price bookings, the system only allocates complete blocks:

```python
available_blocks = math.floor(
    budget / block_price
)
```

Partial block bookings are not permitted. If projected outcomes fail to meet the minimum required threshold, the system triggers a `HOLD` decision and leaves the budget unallocated.

### 5. Candidate Ranking & Decision Making

The agent evaluates every eligible advertising candidate instead of selecting the first available option.

The decision pipeline:

1. Extracts campaign-specific contribution values.
2. Retrieves historical campaign evidence.
3. Analyzes the creative asset.
4. Calculates projected outcomes and CPA.
5. Computes net value.
6. Validates secondary metric thresholds.
7. Rejects candidates that violate constraints.
8. Ranks remaining candidates according to the requested objective.
9. Generates an evidence-backed rationale.
10. Records the decision in the execution trace.

**Supported Optimization Objectives**

| Objective | Selection Strategy |
|---|---|
| Lowest CPA | Selects the valid candidate with the lowest cost per outcome. |
| Highest Net Value | Selects the valid candidate with the highest projected net value. |

If no candidate satisfies the required constraints, the system does not force an allocation.

## Installation & Setup

### Prerequisites

- Python 3.10+
- Ollama
- SQLite
- Git

### 1. Clone the Repository

```bash
git clone <repository-url>
cd orchestrate-december-2026
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

**Windows**

```bash
venv\\Scripts\\activate
```

**Linux / macOS**

```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Ollama

Install Ollama from [ollama.com](https://ollama.com/).

Pull the required models:

```bash
ollama pull moondream
ollama pull qwen2.5:1.5b
```

Ensure the Ollama service is running before executing the agent.

### 5. Prepare the Dataset

Place the provided SQLite databases and marketing request data in the expected dataset directory.

Inspect database schemas:

```bash
python code/inspect_db.py
```

## Execution

Run the main allocation engine:

```bash
python code/main.py
```

The system processes marketing requests, retrieves historical evidence, evaluates campaign creatives, applies financial constraints, and generates allocation decisions.

### Generated Artifacts

| Artifact | Purpose |
|---|---|
| `output.csv` | Final campaign allocation decisions. |
| `traces.jsonl` | Execution traces and decision transparency. |
| `code_submission.zip` | Packaged source code submission. |
| `chat_transcript.zip` | Archived decision and execution logs. |

## Evaluation & Validation

An independent evaluator validates the generated allocation output against the original marketing requests.

Run:

```bash
python code/evaluation/main.py
```

### Validation Checks

**1. Schema Validation**

Checks whether all mandatory output columns are present.

**2. Case Completeness**

Verifies that all expected marketing cases have been processed.

**3. Budget Compliance**

Ensures that allocated spending does not exceed the requested budget.

```python
assert spend <= budget_usd
```

**4. Output Integrity**

Validates the generated allocation data against the original marketing request records.

The evaluator operates independently of the decision engine to provide an additional validation layer.

## Engineering Decisions

### Why Hybrid AI Instead of Fully LLM-Based Decisions?

Financial allocation requires mathematical correctness, reproducibility, and strict constraint enforcement.

An LLM-only approach introduces risks such as incorrect arithmetic, inconsistent budget allocation, hallucinated campaign performance, and failure to respect minimum thresholds.

By separating deterministic calculations from model-assisted reasoning, the architecture preserves financial correctness while retaining the flexibility of AI-based interpretation.

### Why Local Models?

Ollama provides a convenient local inference environment for both visual and language models. This approach allows local creative analysis, reduced dependence on external inference APIs, reproducible model configuration, and greater control over inference resources.

### Why Execution Traces?

The `traces.jsonl` file provides an auditable record of campaign evaluation and decision-making. It supports debugging, evaluation, and investigation of allocation decisions.

## Key Design Principles

- **Separation of Concerns:** Independent modules for evidence, performance, creative analysis, and orchestration.
- **Deterministic Financial Logic:** Critical calculations are never delegated to generative models.
- **Evidence-First Reasoning:** Decisions are grounded in historical campaign data.
- **Temporal Consistency:** Future information is excluded using strict `as_of` filtering.
- **Fail-Safe Allocation:** Invalid or unprofitable candidates are rejected rather than forcefully funded.
- **Auditability:** Decisions are accompanied by structured execution traces.
- **Independent Validation:** Output correctness is checked outside the primary decision pipeline.

## Future Improvements

- Introduce automated test coverage for financial constraints and candidate ranking.
- Add structured model outputs and response validation.
- Implement model confidence scoring and evidence attribution.
- Add parallel creative analysis for improved throughput.
- Introduce caching for repeated database queries and model inference.
- Add configurable model selection and inference resource management.
- Develop a dashboard for campaign allocation and decision trace visualization.

## License

This project is currently distributed as a technical submission. A formal open-source license can be added when the repository is released publicly.

---

**Built with Python, SQLite, Ollama, and a hybrid AI architecture.**