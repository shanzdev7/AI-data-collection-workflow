# College Policy Workflow

[中文](README.zh-CN.md) | English

College Policy Workflow is an AI-assisted data workflow for collecting,
verifying, and organizing large-scale college advancement policy information
from official university sources. It is designed to turn scattered policy
signals across school websites, department pages, notices, and attachments into
traceable evidence records and reviewable data views.

The long-term goal is to provide students, advisors, education companies, and
research institutions with a reliable policy data source for graduate
recommendation, summer programs, evaluation rules, major transfer, and other
college advancement pathways. Instead of relying on manually copied fragments or
unverified summaries, the workflow keeps every record tied to source URLs,
evidence text, review fields, and reproducible processing steps.

This repository is a public demo of that workflow. It shows how policy signals
move from target schools to search tasks, candidate links, reviewed evidence,
policy-year metadata, and a final CSV view.

The demo runs locally with standard Python. It uses mock search and mock
year-metadata extraction, so reviewers can reproduce the workflow without API
keys, network access, private prompts, or production data.

The workflow architecture is built around a LangGraph-based staged state-graph
model for policy discovery, routing, evidence processing, and review gates.
This public demo keeps the runnable implementation dependency-free for easy

review while preserving the same staged workflow structure.

The private production workflow uses **LangGraph**-style staged **orchestration** for
early discovery steps. This public version keeps the runner dependency-free for
easy review.


## Dashboard Preview

The image below is a sanitized dashboard-style screenshot based on the public
demo run.

![Interactive workflow dashboard preview](assets/dashboard-preview.png)

## Reproducible Demo Results

Run the interactive dashboard:

```bash
python scripts/dashboard_demo.py
```

Then open:

```text
http://127.0.0.1:8765
```

You can run individual workflow steps, run the full workflow, refresh status,
and preview generated CSV files in the browser.

Or run the command-line workflow directly:

```bash
python scripts/run_demo.py --config configs/workflow_demo.json --overwrite
```

Expected outputs:

| Stage | Output | Rows |
|---|---:|---:|
| Input targets | `examples/input/schools.csv` | 3 |
| Search task generation | `examples/output/search_tasks.csv` | 15 |
| Mock search | `examples/output/link_candidates.csv` | 45 |
| Candidate filtering | `examples/output/link_candidates_clean.csv` | 45 |
| Evidence building | `examples/output/evidence.csv` | 9 |
| Metadata tasks | `examples/output/extraction_tasks.csv` | 9 |
| Policy metadata extraction | `examples/output/policy_extractions.csv` | 9 |
| Final view | `examples/output/final_policy_view.csv` | 9 |

The final view contains policy title, category, topic, detected policy year,
source URL, and confidence metadata.

## What This Demonstrates

- Configuration-driven workflow execution
- LangGraph-based staged workflow architecture
- CSV-based data contracts between pipeline stages
- Evidence-first processing with review status fields
- Candidate quality filtering and deduplication
- Policy-year and timeline metadata extraction
- A small, reproducible final view suitable for review or downstream import

## Optional Real CSV Mode

If you have private workflow output locally, you can run the same public
metadata extractor against a real `base7` or `base8` CSV:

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

The real-CSV mode is deterministic and local: no search API, no LLM API, and no
network access. Do not publish `examples/real_output/` if it contains real
policy data.

## Project Layout

```text
github_demo/
  assets/
    dashboard-preview.png
  configs/
    workflow_demo.json
  docs/
    architecture.md
    architecture.zh-CN.md
    data_contract.md
    data_contract.zh-CN.md
  examples/
    input/
      schools.csv
    output/
      .gitkeep
  scripts/
    dashboard_demo.py
    run_demo.py
    run_real_csv_demo.py
  src/
    policy_workflow_demo/
      csv_io.py
      mock_services.py
      quality_rules.py
      real_extractor.py
      schema.py
      step_runner.py
```

## What Is Not Included

- Real university or institutional data
- Real search provider integrations
- Production filtering heuristics
- Private LLM prompts
- Raw HTML, attachments, logs, or generated production batches



## Contact

If you are interested in public web data, institutional knowledge bases, policy intelligence, education data products, or building custom data collection workflows, feel free to reach out:

- Email: contact@jadebeyond.com
- Website: https://jadebeyond.com
