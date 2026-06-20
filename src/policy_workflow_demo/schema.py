from __future__ import annotations

SCHOOL_FIELDS = ["school_id", "school_name", "official_homepage_url", "official_domain"]

SEARCH_TASK_FIELDS = [
    "task_id",
    "school_id",
    "school_name",
    "topic_id",
    "category",
    "query",
    "site_domain",
]

LINK_CANDIDATE_FIELDS = [
    "candidate_id",
    "task_id",
    "school_id",
    "school_name",
    "topic_id",
    "category",
    "site_domain",
    "result_title",
    "result_url",
    "result_domain",
    "result_snippet",
    "result_rank",
]

LINK_CANDIDATE_CLEAN_FIELDS = LINK_CANDIDATE_FIELDS + [
    "quality_score",
    "quality_flags",
    "keep_for_evidence",
    "drop_reason",
    "review_status",
    "ready_to_promote",
]

EVIDENCE_FIELDS = [
    "evidence_id",
    "candidate_id",
    "school_id",
    "school_name",
    "topic_id",
    "category",
    "source_url",
    "source_title",
    "content_title",
    "content_year",
    "content_text",
    "parse_status",
]

EXTRACTION_TASK_FIELDS = [
    "extraction_task_id",
    "evidence_id",
    "school_id",
    "school_name",
    "topic_id",
    "category",
    "source_url",
    "content_title",
    "content_year",
    "text_excerpt",
]

POLICY_EXTRACTION_FIELDS = [
    "policy_id",
    "extraction_task_id",
    "topic_id",
    "category",
    "school_id",
    "school_name",
    "policy_year",
    "policy_title",
    "policy_summary",
    "source_url",
    "extraction_status",
    "extraction_confidence",
    "extraction_result_json",
]

FINAL_VIEW_FIELDS = [
    "school_name",
    "category",
    "topic_id",
    "policy_year",
    "policy_title",
    "policy_summary",
    "source_url",
    "confidence",
]


def require_fields(rows: list[dict[str, str]], required_fields: list[str], source_name: str) -> None:
    if not rows:
        raise ValueError(f"{source_name} has no rows.")
    missing = [field for field in required_fields if field not in rows[0]]
    if missing:
        raise ValueError(f"{source_name} is missing required fields: {', '.join(missing)}")
