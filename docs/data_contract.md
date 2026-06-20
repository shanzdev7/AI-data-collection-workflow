# Data Contract

[中文](data_contract.zh-CN.md) | English

This document summarizes the public demo CSV contracts. The sample files use
college policy metadata as an example domain, but the contract pattern is
intended for general data collection workflows.

## schools.csv

Input school or institution targets.

Required fields:

```text
school_id
school_name
official_homepage_url
official_domain
```

## search_tasks.csv

Generated search tasks for the example data domain.

Key fields:

```text
task_id
school_id
school_name
topic_id
category
query
site_domain
```

## link_candidates.csv

Mock search results.

Key fields:

```text
candidate_id
task_id
result_title
result_url
result_domain
result_snippet
result_rank
```

## link_candidates_clean.csv

Filtered candidates ready for evidence building.

Additional fields:

```text
quality_score
quality_flags
keep_for_evidence
drop_reason
review_status
ready_to_promote
```

## evidence.csv

Evidence records derived from candidate links.

Key fields:

```text
evidence_id
candidate_id
source_url
source_title
content_title
content_year
content_text
parse_status
```

## extraction_tasks.csv

Tasks used for year and timeline metadata extraction.

Key fields:

```text
extraction_task_id
evidence_id
topic_id
category
school_id
school_name
text_excerpt
```

## policy_extractions.csv

Metadata extraction results.

Key fields:

```text
policy_id
extraction_task_id
topic_id
category
school_id
school_name
policy_year
policy_title
policy_summary
source_url
extraction_status
extraction_confidence
extraction_result_json
```

## final_policy_view.csv

A compact view suitable for demos, review, or import. In this public demo it
emphasizes record title, source URL, and detected year metadata rather than
full domain-specific structuring.

Key fields:

```text
school_name
category
topic_id
policy_year
policy_title
policy_summary
source_url
confidence
```
