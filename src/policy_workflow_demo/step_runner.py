from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from .csv_io import ensure_overwrite_allowed, read_csv_rows, write_csv_rows
from .mock_services import mock_extract_policy, mock_fetch_evidence, mock_search
from .quality_rules import score_candidate
from .schema import (
    EVIDENCE_FIELDS,
    EXTRACTION_TASK_FIELDS,
    FINAL_VIEW_FIELDS,
    LINK_CANDIDATE_CLEAN_FIELDS,
    LINK_CANDIDATE_FIELDS,
    POLICY_EXTRACTION_FIELDS,
    SCHOOL_FIELDS,
    SEARCH_TASK_FIELDS,
    require_fields,
)


class StepRunner:
    def __init__(self, root: Path, config_path: Path, overwrite: bool = False) -> None:
        self.root = root
        self.config_path = config_path
        self.overwrite = overwrite
        self.config = json.loads(config_path.read_text(encoding="utf-8"))
        self.input_dir = self._resolve(self.config["input_dir"])
        self.output_dir = self._resolve(self.config["output_dir"])
        self.min_year = int(self.config.get("min_year", 0))
        self.summary: list[dict[str, object]] = []
        self.dispatch = {
            "generate_search_tasks": self.generate_search_tasks,
            "mock_search_candidates": self.mock_search_candidates,
            "filter_candidates": self.filter_candidates,
            "build_evidence": self.build_evidence,
            "make_extraction_tasks": self.make_extraction_tasks,
            "mock_extract_policies": self.mock_extract_policies,
            "make_final_view": self.make_final_view,
        }

    def _resolve(self, value: str) -> Path:
        path = Path(value)
        return path if path.is_absolute() else self.root / path

    def path(self, filename: str) -> Path:
        return self.output_dir / filename

    def run(self) -> None:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        for step_id in self.config["steps"]:
            self.run_step(step_id)
        self.write_summary()

    def run_step(self, step_id: str) -> dict[str, object]:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        if step_id not in self.dispatch:
            raise KeyError(f"Unknown step: {step_id}")
        started = datetime.utcnow().isoformat(timespec="seconds") + "Z"
        output_file, rows = self.dispatch[step_id]()
        summary = {
            "step_id": step_id,
            "started_at": started,
            "output_file": str(output_file.relative_to(self.root)),
            "output_rows": rows,
            "status": "ok",
        }
        self.summary.append(summary)
        return summary

    def generate_search_tasks(self) -> tuple[Path, int]:
        schools = read_csv_rows(self.input_dir / "schools.csv")
        require_fields(schools, SCHOOL_FIELDS, "schools.csv")
        output = self.path("search_tasks.csv")
        ensure_overwrite_allowed(output, self.overwrite)

        rows: list[dict[str, object]] = []
        index = 1
        for school in schools:
            for topic in self.config["topics"]:
                for template in topic["query_templates"]:
                    rows.append(
                        {
                            "task_id": f"task_{index:04d}",
                            "school_id": school["school_id"],
                            "school_name": school["school_name"],
                            "topic_id": topic["topic_id"],
                            "category": topic["category"],
                            "query": template.format(**school),
                            "site_domain": school["official_domain"],
                        }
                    )
                    index += 1
        return output, write_csv_rows(output, rows, SEARCH_TASK_FIELDS)

    def mock_search_candidates(self) -> tuple[Path, int]:
        tasks = read_csv_rows(self.path("search_tasks.csv"))
        output = self.path("link_candidates.csv")
        ensure_overwrite_allowed(output, self.overwrite)

        rows: list[dict[str, object]] = []
        index = 1
        for task in tasks:
            for result in mock_search(task):
                rows.append(
                    {
                        "candidate_id": f"cand_{index:05d}",
                        **task,
                        **result,
                    }
                )
                index += 1
        return output, write_csv_rows(output, rows, LINK_CANDIDATE_FIELDS)

    def filter_candidates(self) -> tuple[Path, int]:
        candidates = read_csv_rows(self.path("link_candidates.csv"))
        output = self.path("link_candidates_clean.csv")
        ensure_overwrite_allowed(output, self.overwrite)

        seen_urls: set[str] = set()
        rows: list[dict[str, object]] = []
        for candidate in candidates:
            scored = score_candidate(candidate)
            url = candidate.get("result_url", "")
            if url in seen_urls:
                scored.update(
                    {
                        "quality_flags": join_flags(scored["quality_flags"], "duplicate_url"),
                        "keep_for_evidence": "no",
                        "drop_reason": join_flags(scored["drop_reason"], "duplicate_url"),
                        "review_status": "auto_dropped",
                        "ready_to_promote": "no",
                    }
                )
            seen_urls.add(url)
            rows.append({**candidate, **scored})
        return output, write_csv_rows(output, rows, LINK_CANDIDATE_CLEAN_FIELDS)

    def build_evidence(self) -> tuple[Path, int]:
        candidates = read_csv_rows(self.path("link_candidates_clean.csv"))
        output = self.path("evidence.csv")
        ensure_overwrite_allowed(output, self.overwrite)

        rows: list[dict[str, object]] = []
        index = 1
        for candidate in candidates:
            if candidate.get("keep_for_evidence") != "yes":
                continue
            evidence = mock_fetch_evidence(candidate)
            rows.append(
                {
                    "evidence_id": f"ev_{index:05d}",
                    "candidate_id": candidate["candidate_id"],
                    "school_id": candidate["school_id"],
                    "school_name": candidate["school_name"],
                    "topic_id": candidate["topic_id"],
                    "category": candidate["category"],
                    **evidence,
                }
            )
            index += 1
        return output, write_csv_rows(output, rows, EVIDENCE_FIELDS)

    def make_extraction_tasks(self) -> tuple[Path, int]:
        evidence_rows = read_csv_rows(self.path("evidence.csv"))
        output = self.path("extraction_tasks.csv")
        ensure_overwrite_allowed(output, self.overwrite)

        rows: list[dict[str, object]] = []
        index = 1
        for evidence in evidence_rows:
            if int(evidence.get("content_year") or 0) < self.min_year:
                continue
            rows.append(
                {
                    "extraction_task_id": f"xtask_{index:05d}",
                    "evidence_id": evidence["evidence_id"],
                    "school_id": evidence["school_id"],
                    "school_name": evidence["school_name"],
                    "topic_id": evidence["topic_id"],
                    "category": evidence["category"],
                    "source_url": evidence["source_url"],
                    "content_title": evidence["content_title"],
                    "content_year": evidence["content_year"],
                    "text_excerpt": evidence["content_text"][:1000],
                }
            )
            index += 1
        return output, write_csv_rows(output, rows, EXTRACTION_TASK_FIELDS)

    def mock_extract_policies(self) -> tuple[Path, int]:
        tasks = read_csv_rows(self.path("extraction_tasks.csv"))
        output = self.path("policy_extractions.csv")
        ensure_overwrite_allowed(output, self.overwrite)

        rows: list[dict[str, object]] = []
        index = 1
        for task in tasks:
            extracted = mock_extract_policy(task)
            rows.append(
                {
                    "policy_id": f"policy_{index:05d}",
                    "extraction_task_id": task["extraction_task_id"],
                    "topic_id": task["topic_id"],
                    "category": task["category"],
                    "school_id": task["school_id"],
                    "school_name": task["school_name"],
                    "source_url": task["source_url"],
                    **extracted,
                }
            )
            index += 1
        return output, write_csv_rows(output, rows, POLICY_EXTRACTION_FIELDS)

    def make_final_view(self) -> tuple[Path, int]:
        policies = read_csv_rows(self.path("policy_extractions.csv"))
        output = self.path("final_policy_view.csv")
        ensure_overwrite_allowed(output, self.overwrite)

        rows = [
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
            if row.get("extraction_status") == "ok"
        ]
        rows.sort(key=lambda row: (row["school_name"], row["category"], row["topic_id"]))
        return output, write_csv_rows(output, rows, FINAL_VIEW_FIELDS)

    def write_summary(self) -> None:
        output = self.output_dir / "run_summary.json"
        ensure_overwrite_allowed(output, self.overwrite)
        payload = {
            "project_name": self.config["project_name"],
            "created_at": datetime.utcnow().isoformat(timespec="seconds") + "Z",
            "steps": self.summary,
        }
        output.write_text(json.dumps(payload, indent=2, ensure_ascii=True), encoding="utf-8")


def join_flags(left: str, right: str) -> str:
    values = [value for value in [left, right] if value]
    return ";".join(values)

