from __future__ import annotations

import json


def mock_search(task: dict[str, str]) -> list[dict[str, str]]:
    domain = task["site_domain"]
    topic_id = task["topic_id"]
    school_name = task["school_name"]

    official_title = {
        "advancement_rules": "Recommendation and summer program rules",
        "evaluation_bonus": "Evaluation bonus and journal recognition policy",
        "major_transfer": "Major transfer policy guidelines",
    }.get(topic_id, "Policy guidelines")

    return [
        {
            "result_title": f"{school_name} {official_title}",
            "result_url": f"https://{domain}/policy/{topic_id}/2025-rules.html",
            "result_domain": domain,
            "result_snippet": "Official policy page with current-year rules and source clauses.",
            "result_rank": "1",
        },
        {
            "result_title": f"{school_name} admission result publicity list",
            "result_url": f"https://{domain}/notice/{topic_id}/result-list.html",
            "result_domain": domain,
            "result_snippet": "A result announcement, not a policy source.",
            "result_rank": "2",
        },
        {
            "result_title": f"{school_name} policy mirror",
            "result_url": f"https://policy-mirror.example/{domain}/{topic_id}.html",
            "result_domain": "policy-mirror.example",
            "result_snippet": "Third-party mirror result used to demonstrate filtering.",
            "result_rank": "3",
        },
    ]


def mock_fetch_evidence(candidate: dict[str, str]) -> dict[str, str]:
    topic_id = candidate["topic_id"]
    school_name = candidate["school_name"]
    title = candidate["result_title"]

    body = {
        "advancement_rules": (
            "Eligible students must maintain good academic standing. "
            "The recommendation quota, ranking method, required materials, "
            "and timeline are published by the academic office."
        ),
        "evaluation_bonus": (
            "Recognized competitions, research outputs, journal levels, "
            "author order, and score limits are evaluated according to the policy."
        ),
        "major_transfer": (
            "Students may apply for major transfer if they meet academic eligibility, "
            "quota, assessment, and restriction requirements."
        ),
    }.get(topic_id, "Policy source text.")

    return {
        "source_url": candidate["result_url"],
        "source_title": candidate["result_title"],
        "content_title": title,
        "content_year": "2025",
        "content_text": f"{school_name}. {body}",
        "parse_status": "ok",
    }


def mock_extract_policy(task: dict[str, str]) -> dict[str, str]:
    topic_id = task["topic_id"]
    text = task["text_excerpt"]
    title = task["content_title"]

    fields = {
        "topic_id": topic_id,
        "policy_year": task["content_year"],
        "metadata_scope": "policy_year_and_source_trace",
        "source_clause": text[:180],
    }

    return {
        "policy_year": task["content_year"],
        "policy_title": title,
        "policy_summary": summarize(topic_id),
        "extraction_status": "ok",
        "extraction_confidence": "0.80",
        "extraction_result_json": json.dumps(fields, ensure_ascii=True, sort_keys=True),
    }


def summarize(topic_id: str) -> str:
    if topic_id == "advancement_rules":
        return "Detected policy-year metadata for an advancement policy source."
    if topic_id == "evaluation_bonus":
        return "Detected policy-year metadata for an evaluation policy source."
    if topic_id == "major_transfer":
        return "Detected policy-year metadata for a major-transfer policy source."
    return "Detected policy metadata."
