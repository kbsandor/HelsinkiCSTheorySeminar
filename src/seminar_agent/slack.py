from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from typing import Any


class SlackError(RuntimeError):
    pass


@dataclass(frozen=True, slots=True)
class SlackCheck:
    workspace: str
    actor: str
    list_accessible: bool
    item_count: int
    columns: tuple[str, ...]


class SlackClient:
    def __init__(self, token: str, *, timeout: float = 20.0):
        self._token = token
        self._timeout = timeout

    def _call(self, method: str, payload: dict[str, Any] | None = None, *, http_method: str = "POST") -> dict[str, Any]:
        arguments = payload or {}
        url = f"https://slack.com/api/{method}"
        body: bytes | None
        if http_method == "GET":
            url += "?" + urllib.parse.urlencode(arguments)
            body = None
        else:
            body = json.dumps(arguments).encode("utf-8")
        request = urllib.request.Request(
            url,
            data=body,
            method=http_method,
            headers={
                "Authorization": f"Bearer {self._token}",
                "Content-Type": "application/json; charset=utf-8",
                "User-Agent": "HelsinkiCSTheorySeminarAgent/0.1",
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=self._timeout) as response:
                result = json.loads(response.read())
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            raise SlackError(f"Slack API request failed for {method}: {exc}") from exc
        if not result.get("ok"):
            error = result.get("error", "unknown_error")
            needed = result.get("needed")
            suffix = f"; needed scope: {needed}" if needed else ""
            raise SlackError(f"Slack {method} returned {error}{suffix}")
        return result

    def auth_test(self) -> dict[str, Any]:
        return self._call("auth.test")

    def list_items(self, list_id: str) -> list[dict[str, Any]]:
        items: list[dict[str, Any]] = []
        cursor = ""
        while True:
            payload: dict[str, Any] = {"list_id": list_id, "limit": 100}
            if cursor:
                payload["cursor"] = cursor
            response = self._call("slackLists.items.list", payload)
            items.extend(response.get("items", []))
            cursor = response.get("response_metadata", {}).get("next_cursor", "")
            if not cursor:
                return items

    def list_schema(self, list_id: str) -> list[dict[str, Any]]:
        response = self._call("files.info", {"file": list_id}, http_method="GET")
        schema = response.get("file", {}).get("list_metadata", {}).get("schema")
        if not isinstance(schema, list):
            raise SlackError("Slack files.info did not return List schema; confirm files:read and List access")
        return schema

    def check_readonly(self, list_id: str) -> SlackCheck:
        identity = self.auth_test()
        schema = self.list_schema(list_id)
        items = self.list_items(list_id)
        columns = tuple(str(column.get("name", "")) for column in schema if column.get("name"))
        required = {"Date", "Time", "Location", "Speaker", "Status"}
        missing = sorted(required - set(columns))
        if missing:
            raise SlackError("Slack List is missing required columns: " + ", ".join(missing))
        return SlackCheck(
            workspace=str(identity.get("team", identity.get("team_id", "unknown"))),
            actor=str(identity.get("user", identity.get("user_id", "unknown"))),
            list_accessible=True,
            item_count=len(items),
            columns=columns,
        )


def flatten_item(item: dict[str, Any], schema: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    names: dict[str, str] = {}
    for column in schema or []:
        name = str(column.get("name", ""))
        for identifier in (column.get("id"), column.get("key")):
            if identifier and name:
                names[str(identifier)] = name
    result: dict[str, Any] = {"slack_item_id": item.get("id")}
    for field in item.get("fields", []):
        identifier = str(field.get("column_id") or field.get("key") or "")
        key = names.get(identifier, identifier)
        if not key:
            continue
        for typed in ("date", "select", "user", "channel", "email", "phone", "number", "checkbox"):
            if typed in field:
                value = field[typed]
                result[key] = value[0] if isinstance(value, list) and len(value) == 1 else value
                break
        else:
            result[key] = field.get("text", field.get("value"))
    return result
