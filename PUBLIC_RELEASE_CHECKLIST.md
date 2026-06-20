# Public Release Checklist

Use this checklist before copying `github_demo/` into a public GitHub repository.

## Remove Private Material

- [ ] No `.env` file
- [ ] No API keys or provider credentials
- [ ] No real institutional, customer, user, company, or private project data
- [ ] No production prompt files
- [ ] No raw HTML, attachments, logs, or generated batch folders
- [ ] No internal provider names beyond generic mock services
- [ ] No `examples/real_output/` folder with real extracted records

## Keep the Demo Small

- [ ] Keep only the mock input under `examples/input/`
- [ ] Regenerate `examples/output/` locally when needed
- [ ] Do not commit generated output CSV files unless they are intentionally small snapshots
- [ ] Keep rules in `quality_rules.py` illustrative rather than production-grade

## Suggested Repository Settings

- [ ] Add a clear README title and short project description
- [ ] Add repository topics such as `workflow`, `etl`, `data-pipeline`, `langgraph`
- [ ] Choose a license only if you are comfortable with reuse
- [ ] Enable GitHub Pages only for documentation or a static landing page

## Safe Public Message

Recommended positioning:

```text
A public-safe demo of a traceable data collection workflow. The repository
shows architecture, data contracts, and mock execution while keeping production
data, prompts, provider integrations, and operational rules private.
```
