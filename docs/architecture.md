# Architecture

[中文](architecture.zh-CN.md) | English

This demo models a configurable public-web data collection workflow as a staged,
auditable pipeline. College policy metadata is used as the example domain.
Each stage reads CSV input, applies a small deterministic transformation, and
writes CSV output for the next stage.

The public demo can be read as a lightweight workflow engine: it defines a set
of pipeline nodes, orders them through orchestration rules, records file-based
state transitions, and exposes the run state through a local dashboard.

The workflow architecture is based on a LangGraph staged state-graph model for
data discovery, routing, evidence processing, and review gates. This public
repository intentionally uses a small standard-library runner so the demo
remains easy to inspect and run without installing workflow dependencies.

## Layers

```text
Configuration
  workflow_demo.json

Workflow Runtime
  step_runner.py

Workflow Dashboard
  dashboard_demo.py

Pipeline Nodes
  generate_search_tasks
  mock_search_candidates
  filter_candidates
  build_evidence
  make_extraction_tasks
  mock_extract_policies
  make_final_view

Domain Rules
  quality_rules.py
  schema.py

Mock External Services
  mock_services.py

Storage Boundary
  CSV files under examples/input and examples/output
```

## Why CSV

CSV is intentionally used as the public demo boundary because it makes each
stage easy to inspect, review, and replace. In a production deployment these
contracts can be backed by a database, object storage, or a task queue.

## Human-in-the-Loop Design

The demo includes review-oriented fields such as `review_status` and
`ready_to_promote`. In production, these fields allow automated steps to stop
before trusted data is promoted into verified datasets.

## Private Production Extensions

The private system can extend this demo with:

- Real web search providers
- Webpage and attachment parsing
- LLM-assisted metadata extraction or downstream enrichment
- Cross-source deduplication
- Review dashboards
- Database import jobs
- Monitoring sources for downstream refresh workflows
