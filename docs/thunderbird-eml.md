# Using generated `.eml` files in Thunderbird

`seminar-agent render-mail` writes both a complete `.eml` message and a separate `.ics` file. The `.eml` already contains the calendar invitation as a `text/calendar` attachment.

## Review and send

1. Generate the draft into a private directory, for example:

   ```bash
   seminar-agent render-mail \
     --talk state/private/one-talk.toml \
     --config config/config.toml \
     --output-dir outgoing-mail
   ```

2. In Thunderbird, use **File → Open → Saved Message…** and select the `.eml` file. Dragging the file into an appropriate **Local Folders** folder is another convenient way to retain it.
3. Inspect the sender, mailing-list address, subject, body, date, room, Zoom link, and attached invitation.
4. Choose **Message → Edit as New Message** to open an editable compose window.
5. Verify that the `.ics` attachment is still present and that the correct sending identity is selected.
6. Send only after the draft has been discussed and approved in chat.

## Important checks

- First send a sample to yourself. Confirm that Thunderbird, Outlook, and Gmail interpret it as an invitation rather than an ordinary attachment.
- Confirm that the seminar mailing list accepts the chosen sender identity and preserves calendar MIME parts.
- Do not double-click and immediately send: `.eml` headers are pre-populated from configuration and must be reviewed.
- For updates, keep the same calendar `UID` and increment `calendar_sequence` in the talk record.
- For cancellation, generate a `METHOD:CANCEL` calendar message using the same UID; the pilot intentionally leaves this as a reviewed future action.
