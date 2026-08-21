---
name: slack-reminder
description: Prepare a Helsinki seminar Slack reminder from a validated talk record and configured timing policy.
---

# Slack reminder

Render the reminder from the current talk record. Include start time, physical location, and public online link when present. Check the audit key `slack-reminder:<talk-id>:<offset>` before proposing delivery.

During the pilot, return the proposed message and destination for discussion. Do not post it. A future live implementation requires `chat:write`, app membership in the channel, and explicit authorization for the specific reminder.
