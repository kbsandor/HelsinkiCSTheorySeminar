from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from .dashboard import recommended_action, urgency
from .models import Talk


@dataclass(frozen=True, slots=True)
class ProposedAction:
    talk_id: str
    priority: int
    summary: str


def build_plan(talks: list[Talk], *, today: date | None = None) -> list[ProposedAction]:
    now = today or date.today()
    return [
        ProposedAction(talk.talk_id, urgency(talk, now)[0], recommended_action(talk, now))
        for talk in sorted(talks, key=lambda item: urgency(item, now))
    ]


def render_plan(actions: list[ProposedAction]) -> str:
    lines = ["# Proposed next seminar actions", ""]
    if not actions:
        return "\n".join(lines + ["No talks found.", ""])
    for number, action in enumerate(actions, 1):
        lines.append(f"{number}. **{action.talk_id}** — {action.summary}")
    lines.extend(["", "Discuss the relevant item in chat before any external change.", ""])
    return "\n".join(lines)
