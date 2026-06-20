# 数据契约

[English](data_contract.md) | 中文

本文档概述公开 demo 中的 CSV 数据契约。示例文件使用“高校政策年份元数据”作为示例数据域，但这里展示的数据契约模式面向通用数据采集 workflow。

## schools.csv

输入学校或机构目标。

必需字段：

```text
school_id
school_name
official_homepage_url
official_domain
```

## search_tasks.csv

为示例数据域生成的搜索任务。

关键字段：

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

mock 搜索结果。

关键字段：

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

过滤后的候选链接，可用于构建 evidence。

新增字段：

```text
quality_score
quality_flags
keep_for_evidence
drop_reason
review_status
ready_to_promote
```

## evidence.csv

从候选链接生成的证据记录。

关键字段：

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

用于年份和时间线元数据提取的任务表。

关键字段：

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

元数据提取结果。

关键字段：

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

适合展示、审核或导入的紧凑视图。公开 demo 侧重记录标题、来源链接和年份元数据，不强调完整领域规则结构化。

关键字段：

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
