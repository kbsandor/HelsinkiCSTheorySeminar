# Helsinki CS Theory Seminar Agentic Setup

## 1. Purpose

This document specifies a modular agentic setup for organizing the Helsinki CS Theory Seminar. It records the final architecture agreed upon in the design discussion, not the intermediate alternatives considered along the way.

The system should automate routine seminar administration while leaving substantive judgment and personal communication under the organizer's control. It should also be easy to hand over to a future organizer without rewriting the core logic.

The principal goals are:

1. Maintain an accurate public seminar webpage.
2. Maintain a lightweight, editable schedule in Slack.
3. Archive past talks automatically.
4. Collect titles, abstracts, and logistical information from speakers by email.
5. Send seminar announcements, standards-compliant calendar invitations, and Slack reminders.
6. Provide a private organizer dashboard showing incomplete or urgent tasks.
7. Help discover suitable speakers and fresh local research.
8. Record consequential automated actions in a compact audit log.
9. Keep the implementation modular, scheduler-independent, and easy to hand over.

---

## 2. Core design principles

### 2.1 Slack is the source of truth for future slots

A shared Slack Canvas in the relevant channel is the canonical source for upcoming seminar slots and their public scheduling information.

The Canvas contains only future-facing, non-sensitive information. It is a rolling schedule, not a permanent archive. Once a talk has taken place, the corresponding entry is removed from the Canvas, while the public webpage retains the historical record.

The system must not copy seminar times, rooms, speakers, Zoom links, or similar event data into configuration files when those values already exist in Slack.

### 2.2 The webpage is the public record

The seminar webpage is the authoritative public history of past talks and the public presentation of announced future talks.

Future-talk information is generated from the Slack schedule and enriched with speaker-provided title and abstract information. Past talks remain on the webpage after they are removed from the Slack Canvas.

### 2.3 Configuration contains connections and policies, not seminar data

The configuration should remain small. It should describe:

- how to connect to external systems;
- where authoritative sources are located;
- which delivery backend is used;
- when automated actions are due;
- where templates, logs, and private state live.

It should not duplicate data already available from Slack, email, the seminar webpage, or other authoritative sources.

### 2.4 Email delivery is a replaceable backend

The seminar logic must not depend on a particular mailbox provider.

The initial practical options are:

- automated delivery from Gmail, provided the seminar mailing list accepts it;
- generation of ready-to-send `.eml` messages for manual sending through Thunderbird or a webmail interface;
- a future institutional or service-account backend if one becomes available.

The system should generate standards-compliant iCalendar invitations independently of the mail backend.

### 2.5 One deployed scheduled operator, several modular skills

The repository contains separate skills for distinct responsibilities. A single scheduled operations skill may invoke the relevant modules when it runs. This minimizes the number of separately deployed copies while preserving modularity.

On-demand research skills, such as speaker-publication lookup, do not need to be deployed to the scheduler.

### 2.6 Repository is the maintained source; scheduler copy is a deployment

The Git repository is the source of truth for skill definitions, templates, schemas, and documentation.

The online scheduler contains a deployed copy of the scheduled skill. Initially, synchronization may be manual: after a meaningful repository update, copy the new scheduled-skill instructions into the online scheduler. An API-based deployment mechanism is optional future work and is not required for the initial setup.

### 2.7 Automation must remain auditable and reversible

Consequential actions must be logged. Website and Canvas edits should be based on explicit diffs, and the implementation should support dry-run operation.

Ambiguous messages or uncertain matches must be surfaced for human review rather than silently interpreted as confirmed facts.

---

## 3. System overview

The setup has five kinds of components.

### 3.1 Authoritative sources

- **Slack Canvas:** future slots and public scheduling information.
- **Seminar webpage:** public current programme and historical archive.
- **Speaker email threads:** speaker-supplied title, abstract, confirmation, and logistical details.
- **External publication sources:** algorithms.fi, arXiv, publication pages, and bibliographic services.
- **Coverage sources:** Helsinki CS Theory Seminar archive and CS Theory Days talk lists.

### 3.2 Private operational state

A small private state store tracks workflow metadata that does not belong in the public Canvas, for example:

- stable internal talk identifier;
- stable calendar-event UID;
- announcement state;
- last incoming and outgoing message identifiers;
- last-contact timestamps;
- unresolved extraction or matching questions;
- reminder state;
- audit-log references.

This store is a cache and workflow ledger, not a competing source of seminar facts.

### 3.3 Public outputs

- updated seminar webpage;
- announcements to the seminar mailing list;
- iCalendar invitations and updates;
- Slack reminders;
- clean future schedule in the Slack Canvas.

### 3.4 Private outputs

- organizer dashboard;
- publication-discovery digests;
- candidate speaker or candidate talk reports;
- audit log;
- dry-run diffs and error reports.

### 3.5 Human decisions

The organizer remains responsible for:

- deciding whom to invite;
- choosing among possible dates when judgment is required;
- sending or approving the first personal invitation, unless explicitly delegated;
- resolving ambiguous confirmations or cancellations;
- approving unusual or sensitive outgoing messages;
- handling last-minute changes that require discretion.

---

## 4. Slack Canvas specification

## 4.1 Role of the Canvas

The Canvas is the shared, editable operational schedule for future seminar talks. Community members or organizers may edit it directly, and the agent may update it when confirmed information arrives by email.

The Canvas should contain only information suitable for everyone who can view the channel. It must not expose missing-abstract reminders, unanswered emails, private notes, or judgments about speakers.

## 4.2 Recommended structure

A structured table is preferable to free-form prose. Suggested columns are:

| Field | Purpose |
|---|---|
| Date | Seminar date |
| Time | Local start time, including timezone if needed |
| Location | Physical room or venue |
| Online link | Zoom or other remote-attendance link, if public |
| Speaker | Speaker's name |
| Affiliation | Current affiliation |
| Status | Open, invited, confirmed, announced, cancelled, or another small controlled vocabulary |
| Title | May be blank until supplied |
| Public note | Optional non-sensitive note |

An internal stable identifier should not need to be visible to ordinary Canvas users. If Slack permits hidden metadata, it may be stored there; otherwise the private state store should map a row to an internal talk ID using date, speaker, and a stored Slack object identifier.

## 4.3 Lifecycle

1. A future slot is added to the Canvas.
2. The scheduled operator reads and validates it.
3. Once a speaker is known, the webpage may display the speaker even if the title and abstract are not yet available.
4. Email correspondence supplies missing information.
5. The agent updates the Canvas and webpage as appropriate.
6. Announcements and reminders are sent according to policy.
7. After the talk, the webpage entry remains in the archive.
8. The expired Canvas row is removed automatically.

## 4.4 Safe editing rules

The Canvas editor must:

- preserve unrelated human-authored content;
- modify only the structured schedule region;
- avoid deleting future slots merely because parsing failed;
- treat unexpected formats as validation errors;
- create a diff or change summary before applying edits;
- log every applied edit;
- support a dry-run mode.

---

## 5. Public webpage integration

## 5.1 Hosting

The webpage lives on the server currently referred to as:

```text
maggy.cs.aalto.fi
```

The exact SSH user, repository or deployment method, and server directory remain installation-time placeholders.

## 5.2 Update strategy

The agent should avoid editing arbitrary HTML by guesswork. The preferred implementation is one of the following:

1. generate the current and archive sections from a structured data file;
2. update a clearly delimited generated region in an existing page;
3. render the page from a template and a seminar data file.

The chosen method must preserve manually maintained content outside the generated region.

## 5.3 Future talks

For future talks, the webpage should display all public information currently available. A speaker name may be published before the title or abstract arrives.

The page should remain internally consistent with the Slack Canvas. It should not invent placeholder abstracts or silently omit a confirmed speaker because some optional field is missing.

## 5.4 Archive behavior

After the seminar date passes:

- the talk remains on the webpage;
- its stable talk record is marked completed;
- it counts as covered for future talk-gap analysis;
- the corresponding future slot is removed from the Slack Canvas.

## 5.5 Deployment safety

Every deployment should:

- validate generated markup;
- retain a backup or version-controlled previous state;
- record the changed talk entries;
- abort rather than publish malformed output;
- be idempotent, so rerunning the same input produces no further change.

---

## 6. Email and speaker correspondence

## 6.1 General approach

Speakers should normally provide their title and abstract by replying to email rather than through a separate form.

The system may read relevant seminar correspondence, extract structured information, and prepare or send follow-up messages according to the configured backend and policy.

## 6.2 Initial invitation

The first invitation is normally a personal, human-initiated message. The system may provide a template or draft, but the organizer decides whom to invite and may send the invitation manually.

## 6.3 Confirmation handling

When a speaker replies:

- a clear acceptance may update the Canvas status to `confirmed`;
- a clear refusal may mark the invitation declined and leave the slot available;
- a date change may update the proposed slot only if the mapping is unambiguous;
- ambiguous or conditional replies must be placed on the private dashboard for review.

The original email remains the authoritative evidence. The agent should store message identifiers and a compact structured interpretation, not an unnecessary duplicate of the entire mailbox.

## 6.4 Talk-information request

After confirmation, the system may send or draft a standard request for:

- talk title;
- abstract;
- affiliation, if not already known;
- any speaker-specific logistical information;
- confirmation of in-person or remote participation;
- any standard setup instructions required by the seminar.

The Zoom link and physical location should be included when appropriate. These values should be read from the Slack schedule or another authoritative Slack metadata section, not duplicated in configuration.

## 6.5 Extracting title and abstract

The extraction logic should:

- preserve mathematical notation as well as practical email formats permit;
- distinguish the talk title from the email subject line;
- avoid treating quoted previous messages as new content;
- retain the speaker's wording;
- flag uncertain parsing for review;
- update the webpage only when the extraction is sufficiently reliable.

## 6.6 Email backend interface

All delivery implementations expose the same conceptual operations:

```text
create_draft(message)
send_message(message)
create_calendar_message(event, method)
find_relevant_threads(speaker, talk)
read_thread(thread_id)
```

Supported or anticipated backends are:

- `gmail`: automated draft creation or sending;
- `eml`: generate a ready-to-open `.eml` file for Thunderbird or webmail-assisted sending;
- `institutional`: future institutional backend, if access becomes practical;
- `manual`: generate copyable text and attachments without mailbox integration.

Credentials and tokens must be stored outside the repository.

---

## 7. Calendar invitations

## 7.1 Format

Calendar invitations should be generated as standards-compliant iCalendar data, normally attached as `.ics` and, where supported, sent as `text/calendar`.

They should work in Outlook, Gmail, Thunderbird, and other mainstream calendar clients.

## 7.2 Stable identity

Each seminar event receives a stable iCalendar `UID`. Updating the title, room, Zoom link, or abstract must update the same event rather than create duplicates.

The system should maintain:

- stable `UID`;
- `SEQUENCE` number;
- creation and modification timestamps;
- event timezone;
- cancellation state.

## 7.3 Invitation policy

The configuration supports these announcement modes:

- send as soon as the slot and speaker are known;
- send only when title and abstract are available;
- send a fixed number of days before the talk;
- send at the earliest of a deadline and information completion.

The initial policy can be selected during installation. The architecture should allow an early invitation with partial information followed by an update using the same `UID`.

## 7.4 Cancellations and rescheduling

A cancelled event should produce an iCalendar cancellation using the existing `UID`. A rescheduled event should update the same event when it is recognizably the same talk; otherwise it should be reviewed by the organizer.

---

## 8. Announcements and Slack reminders

## 8.1 Mailing-list announcement

The announcement should be generated from the structured talk record and include, as available:

- speaker;
- affiliation;
- title;
- abstract;
- date and time;
- physical location;
- Zoom link;
- calendar invitation.

The mailing-list address and permitted sender identity are deployment settings.

## 8.2 Announcement timing

Timing is policy-driven. The system supports early announcement as soon as sufficient information is available, a fixed pre-talk offset, or a combination of the two.

The private dashboard must show the announcement deadline and whether the announcement has already been sent.

## 8.3 Slack reminder

A short Slack reminder should be posted shortly before the talk and include the time, physical location, and Zoom link when relevant.

The default architecture uses one near-talk reminder, with an offset configurable in minutes. An optional earlier reminder, such as one or two days before, may be enabled without changing the skill logic.

## 8.4 Duplicate prevention

Every outgoing announcement or reminder must have a deterministic action key, for example:

```text
announcement:<talk-id>:<version>
slack-reminder:<talk-id>:<offset>
calendar-request:<talk-id>:<sequence>
```

Before sending, the system checks the audit ledger to prevent duplicates.

---

## 9. Private organizer dashboard

## 9.1 Purpose

The private dashboard contains operational information that should not appear in the shared Slack Canvas. It should answer the organizer's main question:

> What currently needs my attention?

## 9.2 Per-talk fields

For each upcoming talk, show:

- speaker;
- talk date;
- current workflow status;
- missing information;
- date and direction of the last relevant email;
- number of days since the last relevant email;
- days until the announcement deadline;
- days until the talk;
- whether a calendar invitation has been sent;
- whether the webpage is current;
- whether a Slack reminder is scheduled or sent;
- unresolved parsing or matching issues;
- recommended next action.

## 9.3 Ordering

Sort primarily by urgency. A useful ordering is:

1. blocked or failed actions;
2. overdue announcements;
3. talks with missing essential information;
4. unanswered correspondence approaching a deadline;
5. upcoming talks with all information complete;
6. distant future talks.

## 9.4 Delivery format

The dashboard may initially be a generated private Markdown or HTML report. It may later be exposed through a private Slack channel, a private Canvas, or another interface. The interface is replaceable; the dashboard schema is stable.

---

## 10. Skill catalogue

## 10.1 `seminar-operations`

**Type:** scheduled orchestrator

**Purpose:** run routine seminar administration from authoritative sources.

**Responsibilities:**

- read and validate the Slack Canvas;
- reconcile future slots with private state;
- ingest relevant speaker correspondence;
- update confirmed statuses and public talk data;
- update the webpage;
- archive completed talks;
- remove expired future slots from the Canvas;
- send or draft due information requests;
- send or draft announcements and calendar invitations;
- post due Slack reminders;
- regenerate the private dashboard;
- append audit records;
- report failures and ambiguous cases.

This is the primary skill copied into the online scheduler.

## 10.2 `schedule-sync`

**Type:** reusable operations module

**Purpose:** reconcile Slack, private talk state, and the public webpage.

**Input:** Slack Canvas, webpage state, current date and time.

**Output:** validated talk records, proposed Canvas edits, proposed webpage changes, archive transitions.

**Key requirement:** idempotent and safe in dry-run mode.

## 10.3 `speaker-correspondence`

**Type:** reusable operations module

**Purpose:** interpret seminar-related email threads and maintain speaker-facing workflow state.

**Input:** talk record, relevant email threads.

**Output:** confirmation state, extracted title and abstract, proposed follow-up, ambiguity flags.

## 10.4 `announcement-and-calendar`

**Type:** reusable delivery module

**Purpose:** render and deliver seminar announcements, calendar requests, updates, and cancellations.

**Input:** complete or partially complete talk record, notification policy, template set.

**Output:** email message, `.ics` content, delivery result, audit key.

## 10.5 `slack-reminder`

**Type:** reusable delivery module

**Purpose:** send timed channel reminders with location and online link.

**Input:** talk record, reminder policy.

**Output:** rendered Slack message and action record.

## 10.6 `speaker-research-check`

**Type:** on-demand research skill

**Purpose:** determine whether a named person has a fresh publication suitable for a Helsinki CS Theory Seminar talk.

**Input:** name; affiliation is optional and used only for disambiguation.

**Search policy:**

1. Search the most recent 12 months.
2. If nothing suitable is found, expand to at most 24 months.
3. Return only the best one or two candidates.
4. For each candidate, identify the aspect relevant to a theoretical computer science audience.
5. It is explicitly acceptable to return `No sufficiently relevant recent work found.`

The skill should not force a weak connection. Pure mathematics without a meaningful algorithms, complexity, theoretical machine learning, optimization, quantum-information, or comparable TCS angle should not be recommended merely to fill the output.

## 10.7 `community-talk-gap-finder`

**Type:** on-demand or periodic research skill

**Purpose:** identify recent community papers listed on algorithms.fi that have not yet been presented in either the Helsinki CS Theory Seminar or CS Theory Days.

**Candidate window:** normally the last 12 to 18 months.

**Coverage sources:**

- Helsinki CS Theory Seminar archive;
- CS Theory Days talk lists;
- optional future coverage sources listed in configuration.

**Matching strategy:**

- prefer DOI, arXiv identifier, or another stable publication identifier;
- otherwise compare normalized title and author information;
- flag uncertain title matches instead of declaring them uncovered;
- treat a paper as covered if the corresponding work was clearly presented, even if the talk title differs slightly.

**Output:** a compact list of uncovered candidate papers, with authors, date, source, and evidence that no matching talk was found.

## 10.8 `community-arxiv-monitor`

**Type:** periodic research skill, optionally invoked by the scheduled orchestrator

**Purpose:** find new arXiv submissions from members of the local algorithms and theory community.

**Community definition:** derive from an explicit algorithms.fi community list where available, supplemented by configured affiliation sources. Do not rely on affiliation alone when author names are ambiguous.

**Behavior:**

- check weekly or every two weeks;
- identify genuinely new papers rather than every revision;
- deduplicate against previously seen identifiers;
- summarize the paper briefly;
- assess whether it could support a seminar talk;
- add promising items to a private candidate pool;
- cross-check seminar and CS Theory Days coverage before presenting a strong recommendation.

## 10.9 `organizer-dashboard`

**Type:** report-generation module

**Purpose:** generate the private urgency-ranked operational dashboard.

## 10.10 `audit-log`

**Type:** cross-cutting module

**Purpose:** record consequential actions and failed attempts in a compact, searchable form.

---

## 11. Scheduled execution

## 11.1 Scheduler choice

The job should run on infrastructure independent of a personal workstation. A powered-off laptop must not prevent webpage updates, reminders, or archiving.

The initial recommended deployment is the online ChatGPT scheduler or an equivalent server-side scheduler.

## 11.2 Suggested cadence

A practical initial cadence is:

- **daily:** schedule reconciliation, inbox review, dashboard refresh, due-action check;
- **weekly:** publication monitoring and candidate-talk discovery;
- **time-relative:** Slack reminders and announcement deadlines, evaluated by the daily operator or a scheduler capable of exact event-relative execution.

At minimum, the webpage and expired-slot maintenance must run weekly. Daily execution is preferred because it reduces latency and handles email confirmations more naturally.

## 11.3 Single scheduled entry point

The scheduler invokes `seminar-operations`. That skill determines which submodules are due. Publication discovery may run only on the configured weekday even though the orchestrator itself runs daily.

## 11.4 Scheduler deployment workflow

Initial workflow:

1. Edit and test the skill in the Git repository.
2. Review the resulting diff.
3. Copy the updated scheduled-skill instructions into the online scheduler.
4. Record the deployed repository version or commit hash in the scheduler configuration or audit log.

No separate API key is required for this manual deployment model.

---

## 12. Minimal configuration

The configuration should be human-readable, for example YAML or TOML. Secrets must be referenced through environment variables or a secret store.

A representative structure is:

```yaml
version: 1

slack:
  workspace: "<workspace identifier>"
  channel: "<channel identifier>"
  canvas: "<canvas identifier>"
  credential_ref: "env:SEMINAR_SLACK_TOKEN"

website:
  ssh_host: "maggy.cs.aalto.fi"
  ssh_user: "<user>"
  content_path: "<exact directory or repository>"
  generated_region: "<marker or data-file location>"
  credential_ref: "env:SEMINAR_SSH_KEY"

email:
  backend: "gmail"          # gmail | eml | institutional | manual
  sender: "<sender address>"
  mailing_list: "<seminar mailing-list address>"
  credential_ref: "env:SEMINAR_EMAIL_CREDENTIAL"
  output_directory: "outgoing-mail"   # used by eml/manual backends

sources:
  algorithms_fi: "<URL>"
  seminar_archive: "<URL>"
  theory_days_archive: "<URL or list of URLs>"
  community_list: "<URL or source description>"

policies:
  timezone: "Europe/Helsinki"
  announcement_mode: "when_ready_or_deadline"
  announcement_days_before: 6
  allow_announcement_without_abstract: true
  slack_reminder_minutes_before: 20
  optional_slack_reminder_days_before: null
  speaker_search_primary_months: 12
  speaker_search_fallback_months: 24
  talk_gap_months: 18
  arxiv_monitor_weekday: "MON"
  archive_after_end: true

paths:
  templates: "templates"
  private_state: "state/private"
  dashboard: "state/dashboard.md"
  audit_log: "logs/audit.jsonl"
```

This is a schema illustration, not a mandate to duplicate data from Slack. Event-specific time, room, Zoom link, speaker, title, and abstract are absent by design.

---

## 13. Internal talk record

The private representation may contain the following fields:

```yaml
talk_id: "stable internal identifier"
slack_object_id: "source row or block identifier"
status: "open | invited | confirmed | announced | completed | cancelled"

public:
  date: "YYYY-MM-DD"
  start_time: "HH:MM"
  timezone: "Europe/Helsinki"
  location: "..."
  online_url: "..."
  speaker: "..."
  affiliation: "..."
  title: "..."
  abstract: "..."

workflow:
  invitation_sent_at: null
  confirmed_at: null
  information_requested_at: null
  announcement_due_at: null
  announcement_sent_at: null
  slack_reminders_sent: []
  last_inbound_email_at: null
  last_outbound_email_at: null
  last_inbound_message_id: null
  last_outbound_message_id: null
  unresolved_items: []

calendar:
  uid: "stable UID"
  sequence: 0
  last_method: "REQUEST"

provenance:
  schedule_source: "slack"
  title_source_message_id: null
  abstract_source_message_id: null
  last_synced_at: null
```

Public fields mirror authoritative information and should retain provenance. Workflow and calendar fields are private operational metadata.

---

## 14. Audit log

## 14.1 Actions to record

At minimum, log:

- every sent or generated outgoing email;
- every calendar invitation, update, or cancellation;
- every webpage edit or deployment;
- every Slack Canvas edit;
- every Slack reminder;
- every state transition caused by email interpretation;
- every failed or skipped action;
- every manual override recorded through the system.

## 14.2 Suggested record format

Use append-only JSON Lines or a similarly simple format:

```json
{
  "timestamp": "2026-08-05T19:00:00Z",
  "skill": "schedule-sync",
  "action": "website_update",
  "talk_id": "2026-09-16-speaker-slug",
  "source": "slack-canvas",
  "result": "success",
  "summary": "Added confirmed speaker; title pending",
  "deduplication_key": "website:2026-09-16-speaker-slug:v3",
  "repository_version": "<commit hash>"
}
```

The audit log should avoid copying full private email content. Message IDs, recipients, action summaries, and result codes are sufficient for most operational purposes.

---

## 15. Error handling and human review

The system must stop and request review when:

- two speakers or talks plausibly match the same email;
- a reply contains a conditional or unclear acceptance;
- a publication-to-talk match is uncertain;
- the Slack Canvas format is malformed;
- a webpage update would remove unrelated content;
- the calendar UID cannot be resolved safely;
- a delivery backend reports an authentication or permission failure;
- a last-minute cancellation affects already-sent announcements.

Routine missing fields do not require stopping the whole run. They should appear in the private dashboard while other independent actions continue.

---

## 16. Repository layout

A recommended repository structure is:

```text
helsinki-cs-theory-seminar-agent/
├── README.md
├── seminar_agent_spec.md
├── config/
│   ├── config.example.yaml
│   └── schema.json
├── skills/
│   ├── seminar-operations/
│   │   └── SKILL.md
│   ├── schedule-sync/
│   │   └── SKILL.md
│   ├── speaker-correspondence/
│   │   └── SKILL.md
│   ├── announcement-and-calendar/
│   │   └── SKILL.md
│   ├── slack-reminder/
│   │   └── SKILL.md
│   ├── speaker-research-check/
│   │   └── SKILL.md
│   ├── community-talk-gap-finder/
│   │   └── SKILL.md
│   ├── community-arxiv-monitor/
│   │   └── SKILL.md
│   ├── organizer-dashboard/
│   │   └── SKILL.md
│   └── audit-log/
│       └── SKILL.md
├── templates/
│   ├── invitation.md
│   ├── information-request.md
│   ├── announcement.md
│   ├── reminder-slack.md
│   ├── cancellation.md
│   └── webpage/
├── schemas/
│   ├── talk.schema.json
│   ├── canvas.schema.json
│   └── audit.schema.json
├── scripts/
│   ├── validate-config
│   ├── dry-run
│   └── deploy-scheduler-manually.md
├── state/
│   └── .gitignore
├── logs/
│   └── .gitignore
├── tests/
│   ├── fixtures/
│   └── integration/
└── docs/
    ├── installation.md
    ├── operations.md
    └── handoff.md
```

Private state, logs, credentials, downloaded email content, and generated outgoing messages must not be committed unless deliberately sanitized.

---

## 17. Handoff procedure

A successor should be able to take over by completing a short checklist.

### 17.1 Change identities and connections

- Slack workspace, channel, Canvas, and permissions;
- website SSH identity and exact deployment path;
- email backend and sender;
- mailing-list address or sending permission;
- scheduler ownership;
- private dashboard destination;
- secret references.

### 17.2 Review policy settings

- announcement timing;
- whether announcements may precede the abstract;
- Slack reminder offsets;
- publication freshness windows;
- publication-monitor cadence;
- template wording.

### 17.3 Validate authoritative sources

- Slack Canvas format;
- seminar webpage archive parser;
- CS Theory Days archive locations;
- algorithms.fi community and publication pages;
- Zoom and location fields in Slack.

### 17.4 Run a dry-run handoff test

The successor should run the operator without applying changes and verify:

- Canvas parsing;
- webpage diff;
- dashboard output;
- one sample `.eml` or Gmail draft;
- one sample `.ics` invitation;
- audit-log output;
- duplicate prevention.

### 17.5 Transfer scheduler deployment

The deployed scheduled skill should be copied to the successor's scheduler environment, and its recorded repository version should match the repository being handed over.

---

## 18. Installation placeholders

The following values were intentionally left unresolved and must be filled in during implementation:

1. Exact webpage directory or repository on `maggy.cs.aalto.fi`.
2. SSH authentication method and deployment command.
3. Exact Slack workspace, channel, Canvas identifier, and bot/app permissions.
4. Exact seminar mailing-list address and sender restrictions.
5. Initial email backend: Gmail automation or `.eml` generation.
6. Exact seminar webpage and CS Theory Days archive URLs.
7. algorithms.fi source pages and the best community-membership source.
8. Initial announcement policy and exact reminder offsets.
9. Private dashboard destination.
10. Scheduler ownership and manual deployment instructions.
11. Preferred website generation method: data file, delimited region, or full template.

These are deployment values, not architectural uncertainties.

---

## 19. Initial implementation sequence

The first version should be built in the following order:

1. Define the Slack Canvas schema and create the initial Canvas.
2. Implement read-only Canvas parsing and validation.
3. Implement read-only webpage parsing and a dry-run schedule diff.
4. Add private talk state and stable identifiers.
5. Implement webpage generation and archive transitions.
6. Add audit logging and duplicate-prevention keys.
7. Add `.ics` generation and `.eml` output.
8. Add Gmail delivery only if desired and permitted.
9. Add speaker-email extraction and the private dashboard.
10. Add Slack reminders.
11. Deploy `seminar-operations` to the online scheduler.
12. Add the three research-oriented skills: speaker check, talk-gap finder, and arXiv monitor.

This order yields a useful, safe read-only system early and adds write access only after diffs and audit records are reliable.

---

## 20. Definition of a successful initial version

The initial setup is successful when the organizer can:

- edit future slots in one Slack Canvas;
- run or schedule the operator without relying on a personal computer;
- see the webpage updated from the Canvas;
- see past talks archived and removed from the future Canvas;
- receive a private list of missing information and overdue actions;
- generate or send a mailing-list announcement with a working calendar invitation;
- send a timed Slack reminder;
- inspect a concise log of all consequential actions;
- ask for a named person's best one or two recent theory-relevant papers;
- obtain a list of recent algorithms.fi papers not covered by the seminar or CS Theory Days;
- receive a digest of new arXiv papers from the local community;
- hand the system to another organizer by changing connections, policies, and credentials rather than rewriting the workflow.
