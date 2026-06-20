# AI Data Collection Workflow

[中文](README.zh-CN.md) | English

AI Data Collection Workflow is a public demo of a configurable, evidence-first
data collection pipeline. It shows how scattered public web signals can be
turned into traceable records, reviewable CSV outputs, and a local workflow
dashboard.

At its core, this is a workflow-engine-based data crawling framework demo. The
system is organized as orchestrated pipeline nodes in a staged state graph:
each node owns a clear input/output contract, writes an auditable artifact, and
passes state to the next node. This makes the collection process observable,
repeatable, and easier to adapt across data domains.

The example domain in this repository is college policy metadata. It is used as
a concrete sample scenario because it involves common data collection
challenges: official-source discovery, heterogeneous webpages, candidate link
filtering, evidence tracking, review fields, and policy-year metadata. The
workflow pattern itself is domain-independent and can be adapted to other public
web data, institutional knowledge bases, policy intelligence, market research,
or internal data operations.

This repository is intentionally scoped as a demo of workflow construction
rather than a production vertical data product. It does not include private
datasets, production provider integrations, proprietary prompts, full parsing
rules, customer data, or any company-specific business assets.

The architecture is built around a LangGraph-based staged state-graph model for
data discovery, routing, evidence processing, and review gates. This public demo
keeps the runnable implementation dependency-free for easy review while
preserving the same staged workflow structure.

## Dashboard Preview

The dashboard provides an interactive view of workflow status, input/output
files, row counts, step execution, logs, and CSV previews.

![Interactive workflow dashboard preview](assets/dashboard-preview-eng.png)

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
| Metadata extraction | `examples/output/policy_extractions.csv` | 9 |
| Final view | `examples/output/final_policy_view.csv` | 9 |

The final view contains record title, category, topic, detected year metadata,
source URL, and confidence metadata.

## What This Demonstrates

- Configurable workflow execution
- Workflow engine and orchestration concepts
- LangGraph-based staged workflow architecture
- State graph design with explicit pipeline nodes
- CSV data contracts between pipeline stages
- Evidence-first processing with review status fields
- Candidate quality filtering and deduplication
- Year and timeline metadata extraction
- Interactive local dashboard for step execution and CSV preview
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
network access. Do not publish `examples/real_output/` if it contains real data.

## Project Layout

```text
github_demo/
  assets/
    dashboard-preview-eng.png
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

- Real institutional, customer, user, or company data
- Real search provider integrations
- Production filtering heuristics
- Private LLM prompts
- Raw HTML, attachments, logs, or generated production batches
- Company-specific workflows or business assets

## Contact

If you are interested in public web data, institutional knowledge bases,
policy intelligence, market research datasets, or building custom data
collection workflows, feel free to reach out:

- Email: contact@jadebeyond.com
- Website: https://jadebeyond.com
