from __future__ import annotations

import re
import tomllib
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


STATUSES = {"open", "invited", "confirmed", "announced", "completed", "cancelled"}


class TalkError(ValueError):
    pass


@dataclass(slots=True)
class Talk:
    talk_id: str
    status: str
    date: date
    start_time: time
    timezone: str = "Europe/Helsinki"
    duration_minutes: int = 60
    slack_item_id: str | None = None
    location: str = ""
    online_url: str = ""
    speaker: str = ""
    affiliation: str = ""
    title: str = ""
    abstract: str = ""
    speaker_url: str = ""
    calendar_uid: str = ""
    calendar_sequence: int = 0
    workflow: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_mapping(cls, data: dict[str, Any]) -> "Talk":
        missing = [key for key in ("talk_id", "status", "date", "start_time") if not data.get(key)]
        if missing:
            raise TalkError(f"missing required talk fields: {', '.join(missing)}")
        status = str(data["status"])
        if status not in STATUSES:
            raise TalkError(f"unsupported status: {status}")
        try:
            talk_date = date.fromisoformat(str(data["date"]))
            talk_time = time.fromisoformat(str(data["start_time"]))
        except ValueError as exc:
            raise TalkError(f"invalid date or start_time for {data.get('talk_id')}: {exc}") from exc
        timezone = str(data.get("timezone", "Europe/Helsinki"))
        try:
            ZoneInfo(timezone)
        except ZoneInfoNotFoundError as exc:
            raise TalkError(f"unknown timezone: {timezone}") from exc
        sequence = int(data.get("calendar_sequence", 0))
        if sequence < 0:
            raise TalkError("calendar_sequence cannot be negative")
        return cls(
            talk_id=str(data["talk_id"]),
            status=status,
            date=talk_date,
            start_time=talk_time,
            timezone=timezone,
            duration_minutes=int(data.get("duration_minutes", 60)),
            slack_item_id=_optional(data.get("slack_item_id")),
            location=str(data.get("location", "")),
            online_url=str(data.get("online_url", "")),
            speaker=str(data.get("speaker", "")),
            affiliation=str(data.get("affiliation", "")),
            title=str(data.get("title", "")),
            abstract=str(data.get("abstract", "")),
            speaker_url=str(data.get("speaker_url", "")),
            calendar_uid=str(data.get("calendar_uid", "")),
            calendar_sequence=sequence,
            workflow=dict(data.get("workflow", {})),
        )

    @property
    def starts_at(self) -> datetime:
        return datetime.combine(self.date, self.start_time, ZoneInfo(self.timezone))

    @property
    def ends_at(self) -> datetime:
        return self.starts_at + timedelta(minutes=self.duration_minutes)

    @property
    def uid(self) -> str:
        return self.calendar_uid or f"{_slug(self.talk_id)}@theory-seminar.cs.aalto.fi"

    def missing_public_fields(self) -> list[str]:
        fields = ("speaker", "title", "abstract", "location")
        return [name for name in fields if not getattr(self, name)]


def _optional(value: Any) -> str | None:
    return None if value in (None, "") else str(value)


def _slug(value: str) -> str:
    return re.sub(r"[^a-z0-9.-]+", "-", value.lower()).strip("-")


def load_talks(path: str | Path) -> list[Talk]:
    source = Path(path)
    with source.open("rb") as handle:
        raw = tomllib.load(handle)
    rows = raw.get("talks")
    if not isinstance(rows, list):
        if all(key in raw for key in ("talk_id", "status", "date", "start_time")):
            rows = [raw]
        else:
            raise TalkError(f"{source} must contain [[talks]] entries or one talk record")
    talks = [Talk.from_mapping(row) for row in rows]
    identifiers = [talk.talk_id for talk in talks]
    if len(identifiers) != len(set(identifiers)):
        raise TalkError("talk_id values must be unique")
    return talks
