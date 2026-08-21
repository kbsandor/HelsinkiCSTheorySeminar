# Lead-list format

The checked-in lead list is a review queue, not a contact database.

## Required snapshot metadata

- `Updated`: date of the source review.
- `Publication window`: years or dates included.
- `Sources`: direct URLs and access date.
- `Method`: a one-sentence reminder that semantic coverage review was performed.

## Active lead fields

Each row should contain:

- `Status`: `candidate` or `needs-review`.
- `Potential speaker`: a full name resolved from the current algorithms.fi roster, or `speaker resolution needed`.
- `Publication`: linked title plus venue/year where known.
- `Evidence`: why it appears new, or exactly what makes coverage uncertain.

Use the publication's DOI or arXiv URL as its durable identity. One row may name multiple plausible local speakers, but do not infer a preferred speaker merely from author order.

## Evidence log

Record non-obvious `covered` decisions when a talk title differs from the paper title. Include the paper, the talk and date/event, and the evidence used, such as matching authors and result description. This prevents the same false lead from returning on the next refresh.

## Preservation rules

- Preserve human notes, `defer`, `invited`, `declined`, and other manual dispositions verbatim.
- Do not add private email addresses or other non-public personal data.
- Do not remove a lead solely because it aged out; move it to an archive section if historical context is still useful.
- If a source disappeared or could not be checked, keep the prior status and mark the source check incomplete.
