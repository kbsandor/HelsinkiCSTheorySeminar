from __future__ import annotations

import difflib
import html
import urllib.request
from pathlib import Path

from .models import Talk


DEFAULT_START = "<!-- SEMINAR_AGENT:START -->"
DEFAULT_END = "<!-- SEMINAR_AGENT:END -->"


def fetch(url: str, *, timeout: float = 20.0) -> str:
    request = urllib.request.Request(url, headers={"User-Agent": "HelsinkiCSTheorySeminarAgent/0.1"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        charset = response.headers.get_content_charset() or "utf-8"
        return response.read().decode(charset, errors="replace")


def render_future_fragment(talks: list[Talk]) -> str:
    future = sorted((talk for talk in talks if talk.status not in {"completed", "cancelled"}), key=lambda talk: talk.starts_at)
    lines = [DEFAULT_START, '<section id="seminar-agent-future">', "  <h2>Upcoming talks</h2>", "  <dl>"]
    for talk in future:
        title = html.escape(talk.title or "Title forthcoming")
        speaker = html.escape(talk.speaker or "Speaker TBA")
        affiliation = f" ({html.escape(talk.affiliation)})" if talk.affiliation else ""
        lines.extend([
            f'    <dt data-talk-id="{html.escape(talk.talk_id)}">{talk.date.isoformat()} {talk.start_time.strftime("%H:%M")}</dt>',
            f"    <dd><strong>{speaker}{affiliation}</strong>: {title}<br>{html.escape(talk.location or 'Location TBA')}</dd>",
        ])
    lines.extend(["  </dl>", "</section>", DEFAULT_END])
    return "\n".join(lines)


def replace_generated_region(source: str, fragment: str, *, start: str = DEFAULT_START, end: str = DEFAULT_END) -> str:
    start_index = source.find(start)
    end_index = source.find(end)
    if start_index < 0 or end_index < 0 or end_index < start_index:
        raise ValueError("generated markers are absent or malformed; install them manually before automated replacement")
    end_index += len(end)
    return source[:start_index] + fragment + source[end_index:]


def unified_diff(source: str, proposed: str, *, source_name: str = "seminar.html") -> str:
    return "".join(difflib.unified_diff(
        source.splitlines(keepends=True),
        proposed.splitlines(keepends=True),
        fromfile=source_name,
        tofile=f"{source_name}.proposed",
    ))


def write_snapshot(content: str, path: str | Path) -> Path:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    return target
