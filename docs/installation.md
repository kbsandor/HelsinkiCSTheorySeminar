# Installation

This guide establishes the dry-run pilot. It does not authorize live Slack edits, website deployment, or email sending.

## 1. Local setup

```bash
cd ~/HelsinkiCSTheorySeminar
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e .
cp config/config.example.toml config/config.toml
```

Fill in identifiers in `config/config.toml`. Do not put tokens, passwords, SSH private-key material, or Zoom secrets in the file.

## 2. Create the Slack schedule

Slack Lists and Canvas API access require a paid workspace.

Create a List named **Helsinki CS Theory Seminar — Schedule** with these columns and types:

| Column | Suggested Slack type | Required |
|---|---|---|
| Date | Date | yes |
| Time | Text | yes |
| Location | Text | yes |
| Online link | Link | no |
| Speaker | Text | yes, but may be blank for open slots |
| Affiliation | Text | no |
| Status | Select | yes |
| Title | Text | no |
| Public note | Text | no |

Use the status choices `open`, `invited`, `confirmed`, `announced`, and `cancelled`. Completed talks leave the List and remain on the webpage archive.

Add the List as a tab or link in the seminar channel Canvas. Keep private notes, missing-information reminders, and correspondence state out of the List.

Copy the List ID, channel ID, and Canvas ID into `config/config.toml`. Slack object IDs are opaque; copy them exactly rather than deriving them from names.

## 3. Request the Slack connection

Start with `config/slack-app-readonly-manifest.yaml`. The requested bot scopes are:

- `lists:read` — read structured schedule rows;
- `canvases:read` and `files:read` — identify and validate the linked Canvas;
- `channels:read` and `groups:read` — resolve public or private seminar-channel metadata;
- `team:read` — confirm the installation is attached to the expected workspace.

An ordinary workspace member can often create and install a custom app, but the Workspace Owner may require app approval. If you see **Request to Add** rather than **Install**, send the following to the owner or app manager:

> Please approve the custom app “Helsinki CS Theory Seminar (read-only pilot).” It reads only the dedicated seminar Slack List and linked channel metadata so we can validate an administrative dry-run. It cannot post messages or change Lists/Canvases. The token will be stored outside Git, and the app will be added only to the seminar channel. After the pilot, any write scopes will be requested separately.

Ask the owner or app manager to:

1. review and approve the manifest scopes;
2. allow installation in the relevant workspace;
3. allow the bot to join the seminar channel;
4. grant it read access to the List and linked Canvas;
5. confirm whether organizational policies impose token lifetime, IP allow-list, or app-review requirements.

After installation, add the bot to the seminar channel. Store its bot token only in the environment:

```bash
export SEMINAR_SLACK_TOKEN='xoxb-…'
seminar-agent slack-check --config config/config.toml
```

The command never prints the token. It calls Slack `auth.test`, `files.info`, and `slackLists.items.list`; derives column IDs from Slack's List schema; validates the required columns; and reports only the workspace identity, column names, and row count.

### Later write approval

Do not request write access until the read-only pilot is correct. The future manifest adds:

- `lists:write` for reviewed schedule updates;
- `canvases:write` only if the linked Canvas itself must change;
- `chat:write` for reviewed channel reminders.

Adding scopes requires reauthorization and may trigger a fresh owner/app-manager review.

## 4. Website pilot

The public page is currently:

```text
https://research.cs.aalto.fi/theory/seminar/seminar.html
```

The pilot never edits arbitrary HTML. It replaces only content between:

```html
<!-- SEMINAR_AGENT:START -->
<!-- SEMINAR_AGENT:END -->
```

The current live page must receive those markers manually, in a reviewed server-side change, before automated region replacement can work. Until then, `website-diff` fails safely.

Once a local or downloaded source contains the markers:

```bash
seminar-agent website-diff \
  --talks state/private/talks.toml \
  --source-file website-snapshots/seminar.html \
  --diff-output website-snapshots/proposed.patch
```

Before live deployment, determine the exact server path, SSH account, backup/version-control procedure, and validation command. Do not infer them from the public URL.

## 5. Mail and dashboard pilot

Follow [thunderbird-eml.md](thunderbird-eml.md) for `.eml` use. Generate the private dashboard with:

```bash
seminar-agent dashboard \
  --talks state/private/talks.toml \
  --output state/private/dashboard.md
```

The output directory should remain owner-only and is ignored by Git.

## 6. Scheduler deployment

Do not create the online schedule yet. First verify:

- Slack read access and column mapping;
- talk validation and stable IDs;
- webpage diff behavior;
- one self-addressed `.eml` and `.ics` test;
- private dashboard ordering;
- duplicate-prevention fields and audit output.

After review, copy `skills/seminar-operations/SKILL.md` into the chosen server-side scheduler and record the repository commit deployed. External actions must still be surfaced for discussion in chat until policy is deliberately changed.
