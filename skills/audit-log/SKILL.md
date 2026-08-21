---
name: audit-log
description: Record concise Helsinki seminar draft, review, external-action, and failure events without copying private message content.
---

# Audit log

Append JSON Lines records with timestamp, component, action, talk ID, result, summary, and deterministic key when applicable. Keep recipients and message IDs only when operationally necessary; never copy full correspondence or credentials.

Record local draft generation as `planned`, ambiguity as `needs_review`, and externally verified outcomes only after they occur. Preserve owner-only file permissions.
