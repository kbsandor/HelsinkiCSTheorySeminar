# Handoff

A successor should be able to take over without rewriting the workflow.

1. Copy the repository and verify the current commit.
2. Review `config/config.toml` identifiers and obtain credentials through the institution's approved secret-transfer process.
3. Confirm Slack app ownership, installed scopes, channel membership, List access, and Canvas link.
4. Confirm the exact website server path, deployment procedure, and recovery method.
5. Confirm the permitted email sender and mailing-list policy.
6. Review timing policies and templates.
7. Run tests and all read-only checks.
8. Generate one dashboard, webpage diff, `.eml`, and `.ics` sample.
9. Compare scheduler deployment instructions with the repository's current `seminar-operations` skill.
10. Rotate or revoke credentials when responsibility changes.

Private state and audit logs are not committed. Transfer them separately only when necessary and permitted.
