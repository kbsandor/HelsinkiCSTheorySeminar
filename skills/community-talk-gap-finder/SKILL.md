---
name: community-talk-gap-finder
description: Maintain an evidence-backed list of recent algorithms.fi speaker leads by comparing community papers with past Helsinki CS Theory Seminar and Helsinki Algorithms and Theory Days talks. Use when an agent is asked to refresh, extend, or review seminar speaker leads; talk and paper titles may differ.
---

# Community talk-gap finder

Maintain `leads/speaker-leads.md`; do not add a CLI command unless explicitly requested.

Read `references/lead-list-format.md` before updating the list.

## Sources

Use the public pages configured in `config/config.example.toml` (or the operator's active config), including:

- the algorithms.fi publications list and current people roster;
- the Helsinki CS Theory Seminar archive, including talk abstracts and paper links;
- Helsinki Algorithms and Theory Days schedules and linked slides.

Record the URLs and access date in the lead-list snapshot. Treat the publication page as a selected community list, not a complete bibliography.

## Update workflow

1. Collect publications in the configured freshness window. Keep their title, authors, venue/year, and stable DOI or arXiv URL.
2. Collect talks from the seminar archive and Theory Days. Preserve speaker, date, title, abstract, links, and slide or paper references when available.
3. Resolve author initials against the algorithms.fi people roster conservatively. Do not guess when two people can match.
4. Match stable identifiers and explicit paper links first.
5. Review every remaining plausible match semantically. Compare authors, speaker, abstract claims, problem, result, chronology, and linked slides—not just title strings. A renamed, preliminary, tutorial, or umbrella talk may cover the same work.
6. Classify each item as `candidate`, `needs-review`, or `covered`. Put only `candidate` and `needs-review` rows in the active lead tables; keep brief non-title coverage decisions in the evidence log.
7. Preserve prior human notes and dispositions. Update the snapshot date and summarize additions, removals, and status changes.

## Decision standard

- `covered`: stable identifier match, explicit reference, or strong semantic evidence that the underlying result was presented.
- `candidate`: no plausible coverage after identifier and semantic review.
- `needs-review`: evidence is genuinely ambiguous or source material is insufficient.

Title similarity is only a retrieval aid. Never classify a paper as covered or uncovered from title similarity alone. When a broad tutorial may include a paper, inspect its slides or supporting material; if that is unavailable, use `needs-review`.

Return a compact change summary plus the updated file. This is research support, not authorization to contact speakers or mutate the seminar schedule.
