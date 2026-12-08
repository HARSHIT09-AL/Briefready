
import re


def detect_contradictions(original_request: str) -> list[str]:
    """Detect a few common conflicting requirements using explicit wording."""

    text = original_request.lower()
    warnings = []

    rules = [
        {
            "name": "Login functionality",
            "positive": [
                r"\b(?:must|need|needs|required|require|include|with|should)\b.{0,40}\blogin\b",
                r"\blogin\b.{0,25}\b(?:required|necessary|enabled)\b",
            ],
            "negative": [
                r"\b(?:no|without|not|never|don't|do not|doesn't need)\b.{0,25}\blogin\b",
                r"\blogin\b.{0,25}\b(?:not required|unnecessary|not needed)\b",
            ],
        },
        {
            "name": "Online payment",
            "positive": [
                r"\b(?:must|need|needs|required|require|include|with|should|accept|support|enable)\b.{0,45}\b(?:online payment|payments|payment gateway|checkout)\b",
                r"\b(?:online payment|payment gateway)\b.{0,25}\b(?:required|enabled|supported)\b",
            ],
            "negative": [
                r"\b(?:no|without|not|never|don't|do not)\b.{0,30}\b(?:online payment|online payments|payment gateway|digital payment)\b",
                r"\bcash only\b",
                r"\b(?:payment|online payment)\b.{0,25}\b(?:not required|not needed|unnecessary)\b",
            ],
        },
        {
            "name": "Mobile support",
            "positive": [
                r"\b(?:must|need|needs|required|require|include|with|should|support|supports)\b.{0,40}\b(?:mobile|mobile support|responsive)\b",
                r"\bmobile[- ]friendly\b",
                r"\bresponsive design\b",
            ],
            "negative": [
                r"\bdesktop only\b",
                r"\b(?:no|without|not|never|don't|do not)\b.{0,25}\bmobile support\b",
                r"\bmobile support\b.{0,25}\b(?:not required|not needed)\b",
            ],
        },
    ]

    for rule in rules:
        has_positive = any(
            re.search(pattern, text)
            for pattern in rule["positive"]
        )
        has_negative = any(
            re.search(pattern, text)
            for pattern in rule["negative"]
        )

        if has_positive and has_negative:
            warnings.append(
                f"The request appears to both require and reject "
                f"{rule['name'].lower()}. Please clarify which requirement "
                f"the client actually wants."
            )

    return warnings


def calculate_completeness(brief: dict, original_request: str) -> dict:
    """Calculate a transparent six-item project-information completeness score."""

    confirmed = brief.get("confirmed_scope") or []
    unclear = brief.get("unclear_requirements") or []
    missing = brief.get("missing_information") or []

    missing_text = " ".join(str(item).lower() for item in missing)

    timeline = str(brief.get("timeline") or "").strip().lower()
    timeline_complete = bool(
        timeline
        and not any(term in timeline for term in (
            "to be confirmed",
            "to be decided",
            "tbd",
            "not provided",
            "unknown",
        ))
    )

    checks = [
        {
            "name": "Project description",
            "complete": len(original_request.strip()) >= 10,
            "detail": "A client request has been provided.",
        },
        {
            "name": "Project scope",
            "complete": bool(confirmed) and not bool(unclear),
            "detail": "Requirements should be identified and sufficiently clear.",
        },
        {
            "name": "Project timeline",
            "complete": timeline_complete,
            "detail": "A specific timeline should be agreed.",
        },
        {
            "name": "Project budget",
            "complete": "budget" not in missing_text,
            "detail": "The client should provide a budget.",
        },
        {
            "name": "Target audience",
            "complete": "target audience" not in missing_text,
            "detail": "The intended users or customers should be identified.",
        },
        {
            "name": "Design direction",
            "complete": "design reference" not in missing_text,
            "detail": "Design preferences or references should be clarified.",
        },
    ]

    completed = sum(1 for item in checks if item["complete"])
    score = round((completed / len(checks)) * 100)

    return {
        "score": score,
        "completed": completed,
        "total": len(checks),
        "checks": checks,
    }
