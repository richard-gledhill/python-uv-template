---
title: <Feature or product area>
status: Draft            # Draft | Accepted | Done | Superseded
owner: <name>
created: YYYY-MM-DD
updated: YYYY-MM-DD
superseded-by:           # <other-prd>.md, if Superseded
links:                   # tracker epic or issue, related RFCs and ADRs
  - <#issue or URL>
---

<!-- Save as docs/development/requirements/<feature>-prd.md.
     Human-owned. Agents: don't edit an existing PRD without asking. -->

# <Feature or product area>

## Problem
<What is wrong or missing today, for whom, and how we know (data, feedback, incidents). 2–4 sentences.>

## Users and use cases
- <User type>: <what they need to do and why>
- <User type>: <…>

## Goals
- <Outcome we want, phrased as a user or business result>

## Non-goals
- <Explicitly out of scope>

## Requirements
Numbers are local to this PRD. Cite them as `<feature>-prd R2`. Never reuse or renumber them.

| ID | Requirement | Priority |
|----|-------------|----------|
| R1 | <The system must …> | Must |
| R2 | <The system should …> | Should |
| R3 | <…> | Could |

**Non-functional (NFR):** <performance, security, accessibility, cost or compliance limits that apply to this feature only. Project-wide limits live in `docs/development/constraints.md`.>

## Success metrics
- <Metric>: <baseline> → <target> by <date>

## Constraints and assumptions
- <Deadline, budget, platform, dependency, or an assumption that could prove false>

## Open questions
- [ ] <Question> (owner: <name>, needed by: <date>)

## Delivery
<Filled in as work ships: SPEC/plan archive folder(s) (`plan/archive/YYYY-MM-<feature>/`), release version, and anything deferred.>
