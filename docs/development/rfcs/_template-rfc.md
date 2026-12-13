---
title: RFC-NNN <Title>
status: Draft            # Draft | In review | Accepted | Rejected | Withdrawn | Implemented
author: <name>
reviewers: <names>
created: YYYY-MM-DD
decision-by: YYYY-MM-DD
links:
  prd: <requirements/<feature>-prd.md, if any>
  issue: <#issue>
  adrs: <ADR-NNN produced by this RFC>
---

<!-- Local mode (the default): save as docs/development/rfcs/RFC-NNN-<title>.md, continuing the existing
     sequence, and open a pull request to review it.
     Tracker mode (see rfcs/README.md): paste these sections into a tracker item marked as an RFC, and use its ID. -->

# RFC-NNN <Title>

## Summary
<One paragraph: what you propose and why. A reader who stops here should still get the point.>

## Context
<Current state, the problem or requirement being solved (cite `<feature>-prd R2`), and constraints.>

## Proposal
<The design: components, data flow, interfaces, data model changes. Add a diagram if it helps.
Include enough detail that someone else could build it.>

## Alternatives considered
| Option | Pros | Cons | Why not |
|--------|------|------|---------|
| <A (proposed)> | | | — |
| <B> | | | |
| Do nothing | | | |

## Risks and trade-offs
- <Risk>: likelihood/impact, then mitigation

## Security, privacy and cost
<Threats introduced, data handled, running cost. Write "No change" if that's the case.>

## Testing and rollout
- **Test plan:** <unit/integration/e2e; what proves it works. Reference testing/ rather than restating it.>
- **Rollout:** <feature flag, staged rollout, migration steps>
- **Rollback:** <how to undo it, and what triggers a rollback>
- **Observability:** <metrics, logs, alerts>

## Open questions
- [ ] <Question> (owner: <name>, due: <date>)

## Decision
<Filled in at close: Accepted / Rejected, date, by whom, and the ADR(s) that record it (linked both ways).>
