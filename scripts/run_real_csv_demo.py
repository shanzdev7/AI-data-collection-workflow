from __future__ import annotations

import argparse
import sys
from pathlib import Path


DEMO_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = DEMO_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from policy_workflow_demo.csv_io import ensure_overwrite_allowed, read_csv_rows, write_csv_rows
from policy_workflow_demo.real_extractor import detect_year, extract_real_policy
from policy_workflow_demo.schema import (
    EVIDENCE_FIELDS,
    EXTRACTION_TASK_FIELDS,
    FINAL_VIEW_FIELDS,
    POLICY_EXTRACTION_FIELDS,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the demo extractor on a real local CSV.")
    parser.add_argument("--input-csv", required=True, help="Real base8 or base7 CSV from the private workflow.")
    parser.add_argument("--output-dir", default="examples/real_output", help="Output dir relative to github_demo.")
    parser.add_argument("--limit", type=int, default=25, help="Maximum rows to process.")
    parser.add_argument("--category", default="", help="Optional category filter: A, B, or C.")
    parser.add_argument("--min-year", type=int, default=2024)
    parser.add_argument("--overwrite", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    input_csv = Path(args.input_csv)
    output_dir = Path(args.output_dir)
    if not input_csv.is_absolute():
        input_csv = (DEMO_ROOT / input_csv).resolve()
    if not output_dir.is_absolute():
        output_dir = DEMO_ROOT / output_dir
    output_dir.mkdir(parents=True, exist_ok=True)

    rows = read_csv_rows(input_csv)
    normalized = normalize_rows(rows, args.category, args.min_year, args.limit)
    if not normalized:
        raise SystemExit("No usable rows found. Check --category, --min-year, or input CSV fields.")

    evidence = [row["evidence"] for row in normalized]
    tasks = [row["task"] for row in normalized]
    policies = []
    for index, task in enumerate(tasks, start=1):
        extracted = extract_real_policy(task)
        policies.append(
            {
                "policy_id": f"real_policy_{index:05d}",
                "extraction_task_id": task["extraction_task_id"],
                "topic_id": task["topic_id"],
                "category": task["category"],
                "school_id": task["school_id"],
                "school_name": task["school_name"],
                "source_url": task["source_url"],
                **extracted,
            }
        )

    final_rows = [
        {
            "school_name": row["school_name"],
            "category": row["category"],
            "topic_id": row["topic_id"],
            "policy_year": row["policy_year"],
            "policy_title": row["policy_title"],
            "policy_summary": row["policy_summary"],
            "source_url": row["source_url"],
            "confidence": row["extraction_confidence"],
        }
        for row in policies
    ]

    write_checked(output_dir / "real_evidence.csv", evidence, EVIDENCE_FIELDS, args.overwrite)
    write_checked(output_dir / "real_extraction_tasks.csv", tasks, EXTRACTION_TASK_FIELDS, args.overwrite)
    write_checked(output_dir / "real_policy_extractions.csv", policies, POLICY_EXTRACTION_FIELDS, args.overwrite)
    write_checked(output_dir / "real_final_policy_view.csv", final_rows, FINAL_VIEW_FIELDS, args.overwrite)

    print("Real CSV demo completed.")
    print(f"Input rows: {len(rows)}")
    print(f"Processed rows: {len(tasks)}")
    print(f"Final view: {output_dir / 'real_final_policy_view.csv'}")


def write_checked(path: Path, rows: list[dict[str, object]], fields: list[str], overwrite: bool) -> None:
    ensure_overwrite_allowed(path, overwrite)
    write_csv_rows(path, rows, fields)


def normalize_rows(
    rows: list[dict[str, str]],
    category_filter: str,
    min_year: int,
    limit: int,
) -> list[dict[str, dict[str, str]]]:
    output: list[dict[str, dict[str, str]]] = []
    for source_index, row in enumerate(rows, start=1):
        category = row.get("category_code") or row.get("category") or ""
        if category_filter and category != category_filter:
            continue

        text = row.get("evidence_text_excerpt") or row.get("content_text") or row.get("source_excerpt") or ""
        title = row.get("content_title") or row.get("policy_title") or row.get("source_title") or ""
        year = (
            row.get("verified_policy_year")
            or row.get("policy_year")
            or row.get("detected_year")
            or detect_year(title, text)
        )
        if year and int(year) < min_year:
            continue
        if not text and not title:
            continue

        evidence_id = row.get("base7_evidence_id") or row.get("evidence_id") or f"real_ev_{source_index:05d}"
        task_id = row.get("base8_task_id") or f"real_xtask_{source_index:05d}"
        school_id = row.get("school_id") or ""
        school_name = row.get("school_name") or ""
        topic_id = row.get("topic_id") or "unknown_topic"
        source_url = row.get("verified_source_url") or row.get("source_url") or ""

        evidence = {
            "evidence_id": evidence_id,
            "candidate_id": row.get("base4_candidate_id") or "",
            "school_id": school_id,
            "school_name": school_name,
            "topic_id": topic_id,
            "category": category,
            "source_url": source_url,
            "source_title": row.get("source_title") or title,
            "content_title": title,
            "content_year": year,
            "content_text": text,
            "parse_status": row.get("parse_status") or "ok",
        }
        task = {
            "extraction_task_id": task_id,
            "evidence_id": evidence_id,
            "school_id": school_id,
            "school_name": school_name,
            "topic_id": topic_id,
            "category": category,
            "source_url": source_url,
            "content_title": title,
            "content_year": year,
            "text_excerpt": text[:4000],
        }
        output.append({"evidence": evidence, "task": task})
        if limit and len(output) >= limit:
            break
    return output


if __name__ == "__main__":
    main()

