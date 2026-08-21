---
name: seminar-operations
description: Run the dry-run-first Helsinki CS Theory Seminar administration workflow and surface the next proposed action for organizer discussion.
---

# Seminar operations

Treat the Slack List as the source of future slots, the webpage as the public archive, email threads as evidence, and local private state as workflow metadata.

1. Read `config/config.toml` and `docs/operations.md`.
2. Run only read-only synchronization and local generation unless the organizer explicitly authorizes a specific external action in the current conversation.
3. Validate talk records, refresh the private dashboard, and run `seminar-agent plan`.
4. Present the most urgent proposed action with its affected talk and destination. Discuss it with the organizer; do not invoke a generic batch apply.
5. Use the relevant module skill for website, correspondence, announcement, reminder, dashboard, or audit work.
6. Stop on ambiguous matches, malformed schedule data, missing webpage markers, unresolved calendar identity, or permission failures. Continue independent local reports.

Never put tokens, full private emails, generated drafts, or private state in Git.
