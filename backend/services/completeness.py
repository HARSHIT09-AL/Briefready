
def calculate_completeness(brief: dict) -> dict:
    """Calculate a transparent, rule-based project completeness score."""

    missing = {
        str(item).strip().lower()
        for item in brief.get("missing_information", [])
    }

    confirmed = brief.get("confirmed_scope", [])
    unclear = brief.get("unclear_requirements", [])

    timeline = str(brief.get("timeline", "")).strip().lower()
    responsibilities = str(
        brief.get("responsibilities", "")
    ).strip().lower()

    criteria = [
        str(item).strip()
        for item in brief.get("acceptance_criteria", [])
        if str(item).strip()
    ]

    deadline_recorded = (
        "specific project deadline" not in missing
        or "client-stated deadline" in timeline
    )

    delivery_planned = (
        bool(timeline)
        and "to be confirmed" not in timeline
        and "to be agreed" not in timeline
        and bool(responsibilities)
        and "to be confirmed" not in responsibilities
        and "to be agreed" not in responsibilities
        and bool(criteria)
        and not any(
            "to be defined" in item.lower()
            or "to be confirmed" in item.lower()
            for item in criteria
        )
    )

    checks = [
        {
            "label": "Project title",
            "complete": bool(
                str(brief.get("project_title", "")).strip()
            ),
        },
        {
            "label": "Original client request",
            "complete": len(
                str(brief.get("original_request", "")).strip()
            ) >= 10,
        },
        {
            "label": "At least one confirmed requirement",
            "complete": len(confirmed) > 0,
        },
        {
            "label": "Requirements clarified",
            "complete": len(unclear) == 0,
        },
        {
            "label": "Project deadline",
            "complete": deadline_recorded,
        },
        {
            "label": "Project budget",
            "complete": "project budget" not in missing,
        },
        {
            "label": "Target audience",
            "complete": "target audience" not in missing,
        },
        {
            "label": "Design references",
            "complete": "design references" not in missing,
        },
        {
            "label": "Delivery planning",
            "complete": delivery_planned,
        },
    ]

    completed = sum(
        1 for item in checks if item["complete"]
    )

    total = len(checks)
    score = round(completed / total * 100)

    if score >= 85:
        label = "Nearly ready"
    elif score >= 60:
        label = "Good progress"
    elif score >= 35:
        label = "Needs more details"
    else:
        label = "Early-stage brief"

    return {
        "score": score,
        "label": label,
        "completed": completed,
        "total": total,
        "checks": checks,
        "outstanding": [
            item["label"]
            for item in checks
            if not item["complete"]
        ],
    }
