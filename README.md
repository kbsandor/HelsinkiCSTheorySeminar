# Helsinki CS Theory Seminar automation

This repository is the maintained source for a safe, modular seminar-operations system. The first version is deliberately **dry-run and draft first**:

- a Slack List is the canonical schedule for future talks, linked from the seminar channel Canvas;
- the public webpage remains the historical record;
- outgoing announcements are generated as Thunderbird-ready `.eml` files with `.ics` invitations;
- the private dashboard and audit ledger stay local;
- the CLI reports the next proposed external action for discussion in chat;
- no command in this version sends mail, edits Slack, or deploys the website.

The full architecture is recorded in `seminar_agent_spec.md`. The Canvas decision in that original document is superseded by [ADR 0001](docs/adr/0001-slack-list-as-schedule.md), because Slack Lists expose structured row APIs while Canvas does not expose a comparable full-table read API.

## Quick start

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e .
seminar-agent validate-config config/config.example.toml
seminar-agent plan --talks tests/fixtures/talks.toml
seminar-agent dashboard --talks tests/fixtures/talks.toml --output /tmp/seminar-dashboard.md
seminar-agent render-mail --talk tests/fixtures/talk.toml --output-dir /tmp/seminar-mail
python -m unittest discover -s tests -v
```

Use `PYTHONPATH=src python -m seminar_agent.cli ...` if you do not want an editable install.

## Installation path

1. Read [docs/installation.md](docs/installation.md).
2. Create the Slack List and link it from the channel Canvas.
3. Request the least-privilege Slack app approval described there.
4. Copy `config/config.example.toml` to `config/config.toml` and fill in identifiers—not secrets.
5. Store the Slack token only in the `SEMINAR_SLACK_TOKEN` environment variable.
6. Run `seminar-agent slack-check` and review the result.
7. Run the website diff and mail-generation pilot.
8. Discuss each proposed external action in chat before it is performed.

Thunderbird instructions are in [docs/thunderbird-eml.md](docs/thunderbird-eml.md).

## Speaker leads

The public-information review queue is in [leads/speaker-leads.md](leads/speaker-leads.md). An agent can refresh it with the `community-talk-gap-finder` skill. That workflow compares stable paper identifiers and then reviews authors, abstracts, results, and talk materials, because a seminar talk may use a different or preliminary title. It does not contact speakers or alter the schedule.

## Safety boundary

The pilot has no live mutation commands. `website-diff` writes a local patch, `render-mail` writes drafts, and `slack-check` performs read-only API checks. Private state, tokens, generated mail, website snapshots, and audit logs are ignored by Git.
