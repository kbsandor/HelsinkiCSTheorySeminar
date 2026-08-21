# ADR 0001: Use a Slack List as the future schedule

- Status: accepted
- Date: 2026-08-21

## Context

The design discussion selected a Slack Canvas as the canonical schedule. During implementation, the official Slack API was checked. Canvas supports creation, section lookup, and editing, but it does not offer a straightforward structured-row read API for a human-edited table. Slack Lists expose explicit list-item read and write methods.

## Decision

Use a Slack List as the canonical schedule for future talks. Link or embed the List from the seminar channel Canvas so organizers retain a friendly shared surface. The public webpage remains the historical record. Private workflow state remains local.

## Consequences

- Human edits can be retrieved as structured rows with stable record and column identifiers.
- The pilot requires `lists:read`; later synchronization requires `lists:write`.
- Canvas access is needed only to maintain the explanatory link or surrounding channel documentation.
- The connector must reject unknown or missing columns rather than guessing.
