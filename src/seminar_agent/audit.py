from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def append_audit(path: str | Path, *, component: str, action: str, result: str, summary: str,
                 talk_id: str | None = None, deduplication_key: str | None = None,
                 extra: dict[str, Any] | None = None) -> dict[str, Any]:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    try:
        target.parent.chmod(0o700)
    except PermissionError:
        pass
    record: dict[str, Any] = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "component": component,
        "action": action,
        "talk_id": talk_id,
        "result": result,
        "summary": summary,
        "deduplication_key": deduplication_key,
    }
    if extra:
        record.update(extra)
    fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
    with os.fdopen(fd, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")
    return record
