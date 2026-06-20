from __future__ import annotations

import json
import re


def detect_year(*values: str) -> str:
    for value in values:
        text = str(value or "")
        match = re.search(r"(20[0-3][0-9])", text)
        if match:
            return match.group(1)
    return ""


def compact_text(value: str, max_chars: int = 320) -> str:
    text = re.sub(r"\s+", " ", str(value or "")).strip()
    return text[:max_chars]


def extract_real_policy(task: dict[str, str]) -> dict[str, str]:
    topic_id = task.get("topic_id", "")
    text = task.get("text_excerpt", "")
    year = task.get("content_year") or detect_year(task.get("content_title", ""), text)
    timeline_clause = find_sentence(text, ["截止", "时间", "报送", "公示", "发布", "申请", "报名"])
    fields: dict[str, object] = {
        "topic_id": topic_id,
        "policy_year": year,
        "metadata_scope": "policy_year_and_timeline_trace",
        "timeline_or_date_clause": timeline_clause,
        "source_clause": compact_text(text, 500),
    }
    filled = int(bool(year)) + int(bool(timeline_clause))
    confidence = 0.70 + filled * 0.08
    status = "ok" if year else "metadata_only"

    return {
        "policy_year": year,
        "policy_title": task.get("content_title", ""),
        "policy_summary": make_summary(task, fields, status),
        "extraction_status": status,
        "extraction_confidence": f"{confidence:.2f}",
        "extraction_result_json": json.dumps(fields, ensure_ascii=False, sort_keys=True),
    }


def find_sentence(text: str, keywords: list[str]) -> str:
    clean = re.sub(r"\s+", " ", str(text or "")).strip()
    if not clean:
        return ""
    parts = re.split(r"(?<=[。；;])|\n", clean)
    for keyword in keywords:
        for part in parts:
            if keyword in part:
                return compact_text(part, 180)
    return ""


def make_summary(task: dict[str, str], fields: dict[str, object], status: str) -> str:
    title = task.get("content_title") or "policy source"
    if status == "metadata_only":
        return f"Metadata-only policy candidate: {title}"
    year = fields.get("policy_year") or "unknown year"
    has_timeline = "timeline clue found" if fields.get("timeline_or_date_clause") else "no timeline clue"
    return f"Detected policy metadata for {title}: year={year}, {has_timeline}."
