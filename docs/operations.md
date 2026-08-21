# Operations

## Daily pilot routine

1. Refresh the private talk-state fixture from the Slack List using the read-only connector.
2. Run `validate-talks`.
3. Generate the organizer dashboard.
4. Run `plan` and discuss the relevant proposed action in chat.
5. If an announcement is due, generate `.eml` and `.ics`, inspect them in Thunderbird, and test as appropriate.
6. If a webpage change is due, generate and review a local diff.
7. Record reviewed drafts and results in the audit ledger without copying full private email content.

## Conversational approval

The system intentionally has no generic `apply` command. A planned action is presented in chat with its affected talk, destination, and proposed change. The organizer decides what happens next. A later live connector must request authorization at the moment of the external mutation.

## Failure rules

Stop and discuss the issue if:

- a Slack row does not match the configured column contract;
- two talks plausibly match the same correspondence;
- a webpage lacks generated-region markers;
- a proposed diff touches unrelated HTML;
- a calendar UID cannot be resolved;
- authentication or permissions fail;
- a cancellation affects an already-announced event.

Independent talk records should continue to appear in the dashboard even when another talk is blocked.
