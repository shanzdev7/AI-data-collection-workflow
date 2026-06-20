# College Policy Workflow

[中文](README.zh-CN.md) | English

This is a small, public-safe demonstration of a college policy collection workflow.
It is designed to show the architecture and data contracts without exposing
production data, private prompts, search providers, or operational rules.

The demo uses mock search and mock year-metadata extraction so it can run
locally without API keys.

The private production workflow uses LangGraph-style staged orchestration for
early discovery steps. This public demo keeps the runtime dependency-free so
that reviewers can clone it and run the workflow immediately with standard
Python.

It also includes an optional real-CSV mode for private local evaluation. That
mode reads an existing `base7` or `base8` CSV from a private workflow and runs a
small local year/timeline metadata extractor over real policy text. Real input
and output files should not be committed to a public repository.

## What It Demonstrates

- Configuration-driven workflow execution
- LangGraph-inspired staged orchestration model
- CSV-based data contracts between pipeline stages
- Evidence-first processing with review status fields
- Lightweight quality filtering and deduplication
- Mock policy-year metadata extraction into a final policy view

## What Is Not Included

- Real university or institutional data
- Real search provider integrations
- Production filtering heuristics
- Private LLM prompts
- Attachments, logs, raw HTML, or generated production batches

## Quick Start

Run from this directory:

```bash
python scripts/run_demo.py --config configs/workflow_demo.json --overwrite
```

Outputs will be written to:

```text
examples/output/
```

## Optional Real CSV Mode

If you have private workflow output locally, run:

```bash
python scripts/run_real_csv_demo.py \
  --input-csv ../data/verified/batch_002/base8_A_advancement_policy_extraction_tasks.csv \
  --category A \
  --limit 20 \
  --overwrite
```

This writes local-only outputs to:

```text
examples/real_output/
```

The real-CSV mode supports CSVs that look like `base8` extraction task files or
`base7` verified evidence files. It is intentionally local and deterministic:
no search API, no LLM API, and no network access.

Do not publish `examples/real_output/` if it contains real policy data.

## Project Layout

```text
github_demo/
  configs/
    workflow_demo.json
  docs/
    architecture.md
    data_contract.md
  examples/
    input/
      schools.csv
    output/
      .gitkeep
  scripts/
    run_demo.py
  src/
    policy_workflow_demo/
      csv_io.py
      mock_services.py
      quality_rules.py
      schema.py
      step_runner.py
      real_extractor.py
```

## Workflow

```text
schools.csv
  -> search_tasks.csv
  -> link_candidates.csv
  -> link_candidates_clean.csv
  -> evidence.csv
  -> extraction_tasks.csv
  -> policy_extractions.csv
  -> final_policy_view.csv
```

## Public Positioning

Use this repository as a technical proof of concept. It shows that the system
is built around traceable workflow stages and stable data contracts, while the
production datasets, provider adapters, full extraction rules, and downstream
enrichment remain private.
