from __future__ import annotations

from datetime import datetime, timezone

from .models import Talk


def _escape(value: str) -> str:
    return value.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def _fold(line: str) -> list[str]:
    encoded = line.encode("utf-8")
    if len(encoded) <= 75:
        return [line]
    result: list[str] = []
    current = ""
    for char in line:
        candidate = current + char
        limit = 75 if not result else 74
        if len(candidate.encode("utf-8")) > limit:
            result.append(current)
            current = char
        else:
            current = candidate
    result.append(current)
    return [result[0], *[" " + part for part in result[1:]]]


def render_ics(talk: Talk, *, method: str = "REQUEST", now: datetime | None = None) -> str:
    method = method.upper()
    if method not in {"REQUEST", "CANCEL"}:
        raise ValueError("calendar method must be REQUEST or CANCEL")
    stamp = (now or datetime.now(timezone.utc)).astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    start = talk.starts_at.strftime("%Y%m%dT%H%M%S")
    end = talk.ends_at.strftime("%Y%m%dT%H%M%S")
    summary = talk.title or f"Helsinki CS Theory Seminar: {talk.speaker or 'speaker TBA'}"
    description = talk.abstract
    if talk.online_url:
        description = (description + "\n\n" if description else "") + f"Online: {talk.online_url}"
    lines = [
        "BEGIN:VCALENDAR",
        "PRODID:-//Helsinki CS Theory Seminar//Seminar Agent 0.1//EN",
        "VERSION:2.0",
        "CALSCALE:GREGORIAN",
        f"METHOD:{method}",
        "BEGIN:VEVENT",
        f"UID:{_escape(talk.uid)}",
        f"DTSTAMP:{stamp}",
        f"SEQUENCE:{talk.calendar_sequence}",
        f"DTSTART;TZID={talk.timezone}:{start}",
        f"DTEND;TZID={talk.timezone}:{end}",
        f"SUMMARY:{_escape(summary)}",
        f"DESCRIPTION:{_escape(description)}",
        f"LOCATION:{_escape(talk.location)}",
    ]
    if talk.online_url:
        lines.append(f"URL:{_escape(talk.online_url)}")
    if method == "CANCEL" or talk.status == "cancelled":
        lines.append("STATUS:CANCELLED")
    lines.extend(["END:VEVENT", "END:VCALENDAR"])
    return "\r\n".join(part for line in lines for part in _fold(line)) + "\r\n"
