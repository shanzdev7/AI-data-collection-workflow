from __future__ import annotations


NEGATIVE_TITLE_TERMS = [
    "publicity",
    "result list",
    "login",
    "download form",
]

POLICY_TITLE_TERMS = [
    "policy",
    "rules",
    "guidelines",
    "recognition",
]


def is_official_domain(result_domain: str, official_domain: str) -> bool:
    result_domain = (result_domain or "").lower().strip()
    official_domain = (official_domain or "").lower().strip()
    return result_domain == official_domain or result_domain.endswith("." + official_domain)


def score_candidate(row: dict[str, str]) -> dict[str, str]:
    title = (row.get("result_title") or "").lower()
    official = is_official_domain(row.get("result_domain", ""), row.get("site_domain", ""))

    score = 20
    flags: list[str] = []

    if official:
        score += 45
    else:
        flags.append("outside_official_domain")

    if any(term in title for term in POLICY_TITLE_TERMS):
        score += 25

    if any(term in title for term in NEGATIVE_TITLE_TERMS):
        score -= 50
        flags.append("negative_title_term")

    if int(row.get("result_rank") or 99) <= 2:
        score += 5

    keep = score >= 70 and "negative_title_term" not in flags and official
    return {
        "quality_score": str(max(0, min(score, 100))),
        "quality_flags": ";".join(flags),
        "keep_for_evidence": "yes" if keep else "no",
        "drop_reason": "" if keep else ";".join(flags) or "low_quality_score",
        "review_status": "auto_approved" if keep else "auto_dropped",
        "ready_to_promote": "yes" if keep else "no",
    }

