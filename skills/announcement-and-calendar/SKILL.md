---
name: announcement-and-calendar
description: Generate reviewed seminar announcement drafts and stable standards-compliant iCalendar invitations, updates, or cancellations.
---

# Announcement and calendar

Load one validated talk record and the configured template. Reuse the stable calendar UID; increment `SEQUENCE` for meaningful updates. Use `REQUEST` for invitations and updates, and `CANCEL` with the same UID for cancellation.

Generate local `.eml` and `.ics` files. Follow `docs/thunderbird-eml.md`, verify recipients and sender identity, and discuss sending in chat. Do not send automatically.
