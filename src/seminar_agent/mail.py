from __future__ import annotations

from email.message import EmailMessage
from email.policy import SMTP
from pathlib import Path

from .calendar import render_ics
from .models import Talk


def render_announcement(talk: Talk, template: str) -> str:
    return template.format(
        speaker=talk.speaker or "TBA",
        affiliation_clause=f" ({talk.affiliation})" if talk.affiliation else "",
        title=talk.title or "TBA",
        date_display=talk.date.strftime("%A, %-d %B %Y"),
        start_time=talk.start_time.strftime("%H:%M"),
        timezone=talk.timezone,
        location=talk.location or "TBA",
        online_url=talk.online_url or "—",
        abstract=talk.abstract or "Abstract forthcoming.",
    )


def build_announcement_message(
    talk: Talk,
    *,
    sender: str,
    recipient: str,
    template: str,
) -> EmailMessage:
    message = EmailMessage(policy=SMTP)
    message["From"] = sender
    message["To"] = recipient
    message["Subject"] = f"Helsinki CS Theory Seminar: {talk.speaker or 'speaker TBA'} — {talk.title or 'title TBA'}"
    message["X-Seminar-Talk-ID"] = talk.talk_id
    message.set_content(render_announcement(talk, template))
    message.add_attachment(
        render_ics(talk).encode("utf-8"),
        maintype="text",
        subtype="calendar",
        filename=f"{talk.talk_id}.ics",
        params={"method": "REQUEST", "charset": "UTF-8"},
    )
    return message


def write_message(message: EmailMessage, path: str | Path) -> Path:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(message.as_bytes(policy=SMTP))
    return target
