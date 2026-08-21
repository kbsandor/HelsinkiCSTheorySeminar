from __future__ import annotations

from datetime import date

from .models import Talk


def urgency(talk: Talk, today: date) -> tuple[int, int]:
    days = (talk.date - today).days
    if talk.status == "cancelled":
        return (6, days)
    if days < 0 and talk.status != "completed":
        return (0, days)
    if talk.workflow.get("unresolved_items"):
        return (0, days)
    if talk.status in {"confirmed", "invited"} and talk.missing_public_fields():
        return (1, days)
    if days <= 7 and talk.status != "announced":
        return (2, days)
    if talk.status in {"open", "invited"}:
        return (3, days)
    return (4, days)


def recommended_action(talk: Talk, today: date) -> str:
    days = (talk.date - today).days
    if talk.status == "cancelled":
        return "Review cancellation handling; no automatic external action."
    if days < 0 and talk.status != "completed":
        return "Discuss archiving the talk and removing its Slack List row."
    unresolved = talk.workflow.get("unresolved_items", [])
    if unresolved:
        return "Resolve: " + "; ".join(str(item) for item in unresolved)
    missing = talk.missing_public_fields()
    if missing:
        return "Discuss requesting or filling: " + ", ".join(missing)
    if days <= 7 and talk.status != "announced":
        return "Review the generated announcement and calendar invitation."
    if talk.status == "announced":
        return "No action now; check the reminder closer to the talk."
    return "Review schedule status."


def render_dashboard(talks: list[Talk], *, today: date | None = None) -> str:
    now = today or date.today()
    ordered = sorted(talks, key=lambda talk: urgency(talk, now))
    lines = [
        "# Helsinki CS Theory Seminar — organizer dashboard",
        "",
        f"Generated for **{now.isoformat()}**. This file is private operational state.",
        "",
        "| Date | Speaker | Status | Missing | Days | Recommended next discussion |",
        "|---|---|---|---|---:|---|",
    ]
    for talk in ordered:
        missing = ", ".join(talk.missing_public_fields()) or "—"
        days = (talk.date - now).days
        action = recommended_action(talk, now).replace("|", "\\|")
        lines.append(
            f"| {talk.date.isoformat()} | {talk.speaker or 'TBA'} | {talk.status} | {missing} | {days} | {action} |"
        )
    lines.extend(["", "No external action is taken from this report without discussion in chat.", ""])
    return "\n".join(lines)
