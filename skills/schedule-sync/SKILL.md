---
name: schedule-sync
description: Reconcile the Helsinki seminar Slack List, normalized talk records, and the marked generated region of the public webpage.
---

# Schedule sync

Read the Slack List with `lists:read`, normalize rows against `schemas/slack-list.schema.json`, and preserve stable Slack item and talk identifiers. Reject unknown status values, malformed dates, or unexpected column mappings.

For the webpage, edit only between the configured markers. Produce a local diff and verify that manual archive content is unchanged. Never deploy a diff without a separate discussion and explicit authorization.

After a talk, propose marking its private record completed and removing its future List row while keeping the webpage archive. Do not execute either external change automatically.
