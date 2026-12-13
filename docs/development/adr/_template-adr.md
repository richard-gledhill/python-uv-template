---
status: Proposed         # Proposed | Accepted | Deprecated | Superseded by ADR-NNN
date: YYYY-MM-DD
deciders: <names>
consulted: <names>       # optional
informed: <names>        # optional
links:
  rfc: <RFC-NNN or #issue>   # optional
  supersedes: <ADR-NNN>      # optional
---

<!-- Save as docs/development/adr/ADR-NNN-<title>.md, continuing the existing sequence (see .adr-dir).
     Never delete or renumber an ADR. To change a decision, write a new ADR and set this one to
     "Superseded by ADR-NNN". -->

# ADR-NNN <Short title phrased as the decision, e.g. "Use PostgreSQL for primary storage">

## Context and problem
<The forces at play and the question being decided. 2–5 sentences.>

## Decision drivers
- <Requirement, constraint or quality attribute that matters most>
- <…>

## Options considered
1. <Option A>
2. <Option B>
3. <Option C>

## Decision
Chosen: **<Option A>**, because <the reason, tied to the drivers>.

## Consequences
- Good: <benefit>
- Bad: <cost or new constraint we accept>
- Neutral: <follow-up work, things to watch>

## Confirmation
<How we'll know the decision is being followed or still holds: a test, lint rule, review check or metric.
Also when to revisit it, if relevant.>

## Options in detail (optional)
### <Option B>
- Pro: <…>
- Con: <…>
