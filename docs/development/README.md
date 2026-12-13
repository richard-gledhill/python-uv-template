# Development docs

Everything about *building* this project lives here. This folder is excluded from the MkDocs site
(`exclude_docs` in `mkdocs.yml`), so nothing in it is published. Anything users should read belongs in
the MkDocs part of `docs/`, one level up.

| Path | What goes there |
|---|---|
| [`constraints.md`](constraints.md) | The measured, tool-enforced quality bar. Project-wide and long-lived. Read before writing code; never weaken it to make a change pass. Protected: the guard hook blocks agent edits, so the owner changes it. |
| [`conventions.md`](conventions.md) | The judgement-based style guide. Read before writing code. Protected: the guard hook blocks agent edits, so the owner changes it. |
| [`requirements/`](requirements/README.md) | PRDs, product briefs and user stories. Human-owned and long-lived; the guard hook blocks agent edits to existing docs. |
| [`plan/`](plan/README.md) | The current piece of work: `SPEC.md`, `plan.md` and `todo.md`, plus an `archive/` of finished work. |
| [`rfcs/`](rfcs/README.md) | Requests for change. In local mode (the default), `RFC-NNN-title.md` files reviewed as pull requests. In tracker mode, a pointer only: RFCs are items in the project's tracker. |
| [`adr/`](adr/README.md) | Architecture decision records, `ADR-NNN-title.md`, sequential, never deleted. |
| [`architecture/`](architecture/README.md) | Overview, diagrams, data model. |
| [`testing/`](testing/README.md) | Test strategy and plans. |
| [`operations/`](operations/README.md) | Runbooks, rollback plans, postmortems. |

`requirements/`, `rfcs/` and `adr/` each hold a `_template-*.md` to copy when starting a new document. The leading
`_` sorts it first; it is not part of any numbered sequence.

## Document abbreviations

| Abbreviation | Document | Where |
|---|---|---|
| `PRD` | Product requirements document for one feature or product area | `requirements/<feature>-prd.md` |
| `SRS` | Software requirements specification: project-wide requirements | `requirements/` |
| `SDD` | Software design description: the architecture and its components | `architecture/` |
| `DDR` | Design decision record: the decision log kept before ADR files start | `adr/` |
| `RFC` | Request for change, discussed before it is built | `rfcs/RFC-NNN-title.md`, or a tracker item |
| `ADR` | Architecture decision record, one file per decision | `adr/ADR-NNN-title.md` |
| `SPEC` | Technical spec for the current work | `plan/SPEC.md` |

## Abbreviations and IDs

Numbers are never reused or renumbered. A superseded item keeps its ID and stays citable. Each series is defined in one document; other documents cite it. A project uses only the series it needs. Leave unused ones here so the prefixes stay reserved.

### Requirements (SRS or PRD, `requirements/`)

| ID | Meaning | Format |
|---|---|---|
| `FR` | Functional requirement: group per capability area, then item | `FR2`, `FR2.5` |
| `NFR` | Non-functional requirement, one per quality attribute (performance, security, cost, recovery …) | `NFR3` |
| `T` | Assumption confirmed in the owner's review | `T1` |
| `R` | Requirement local to one PRD; cite as `<feature>-prd R2` | `R1` |

### Design (SDD, `architecture/`)

| ID | Meaning | Format |
|---|---|---|
| `AD` | Architecture decision inside the SDD, with its own status | `AD-01` |
| `C` | Component (module, script, workflow, bot, site …) | `C-01` |
| `I` | Interface or data format (schema, file format, registry, report) | `I-01` |
| `W` | Workflow (set-up, contribute, validate, release …) | `W-01` |
| `V` | Verification item: a behaviour proven in a spike before build | `V-01` |

### Decisions (`adr/`)

| ID | Meaning | Format |
|---|---|---|
| `ADR` | Decision recorded as its own file | `ADR-001` |
| `QA` | Owner decision from Q&A review, in a DDR (decision log) | `QA-01` |
| `DR` | Design decision applied without an owner question, in a DDR | `DR-01` |
| `RFC` | Proposal; the issue number if a tracker is used, otherwise a file | `#123` or `RFC-001` |

Once ADR files start, the DDR's `QA` and `DR` series are frozen, and new decisions are ADRs only. A decided RFC becomes an ADR, linked both ways.

### Review references (DDR "Gap ref" column)

| ID | Meaning |
|---|---|
| `A1`, `G1` … | Gap analysis or gap review item; one letter per review or area |
| `H1`, `M1`, `L1` | Engineering review finding, by severity (high, medium, low) |
| `TQ1`, `DQ1` … | Owner Q&A round on one topic; the first letter names the topic |
| `O1` … | Outstanding item settled in one pass (change log) |

The DDR preamble lists each review with its date.

### Plan (`plan/`, restart in each phase)

| ID | Meaning | Format |
|---|---|---|
| `P` | Build phase; "Set-up" precedes P0 | `P0`, `P1` |
| `PR n` | Pull request grouping within a phase's plan, not a GitHub number | `PR 1` |
| `S` | Session run outside the main repo (e.g. a sandbox rehearsal) | `S1` |
| `OD` | Open decision, with a default that applies if the owner doesn't answer | `OD-1` |
| `PP` | Proposed change to a fixed document (SRS, SDD, DDR, ADR) awaiting approval | `PP-1` |
| Step | Ordered step in `plan.md`, with a check and an Outcomes row in `todo.md` | `Step 3` |
| **NEEDS YOU** | `todo.md` marker for something only the owner can supply | — |

Archived phases keep their IDs in `plan/archive/YYYY-MM-<phase>/`.

### Finding codes (if the project has its own validation checks)

`<PFX>nnn`, where `<PFX>` is a short project prefix and the hundreds digit names the check (for example `0xx` change rules, `1xx` format conformance, `2xx` metadata schema, `3xx` body structure, `4xx` links and paths, `5xx` generated-file freshness, `6xx` identifiers, `7xx` publishing rules, `8xx` configurable warnings, `9xx` review completeness). The registry lives in code and is mirrored in `architecture/finding-codes.md` with the fixture that proves each code. A retired code is never reused.

### Evidence labels

| Label | Meaning |
|---|---|
| **[Doc]** | Verified against primary documentation |
| **[Test]** | Verified by a test build or run |
| **[Inf]** | Inferred, not verified |

### Lookalikes to read carefully

- `PR 3` is a plan grouping; a GitHub pull request is written `#17`.
- `P2` is a build phase, not a priority.
- `QA-12` is an owner decision, not quality assurance; `DR-05` is a design decision, not disaster recovery.
- `G` (review gap) and `T` (assumption) may be reused by other files, e.g. `G1` in `testing/known-gaps.md`. Read the prefix together with the file name.
- `FR` or `NFR` in a test or finding name traces back to the requirement it proves.

## From requirement to shipped work

1. **Requirement**: a person writes `requirements/<feature>-prd.md` with `status: Draft`, and marks it `Accepted`
   when it is ready to build.
2. **RFC**: a design question that needs discussion is raised as an `rfcs/RFC-NNN-title.md` file in a pull request,
   or as a tracker item if the project uses tracker mode (see [`rfcs/`](rfcs/README.md)).
3. **ADR**: a decided RFC, or any decision that outlives the work, is recorded in `adr/` and linked both ways with
   its RFC file or tracker item.
4. **Plan**: write `plan/SPEC.md` (the `/spec` workflow creates it), linking its requirement, then `plan.md` and
   `todo.md`. Build against them.
5. **Archive**: when the work ships, move the spec, plan and todo together into `plan/archive/YYYY-MM-<feature>/` and
   set the requirement's status to `Done`. Start the next piece of work with a fresh `SPEC.md`.

`plan.md` and `todo.md` do not exist until a workflow creates them. See [AGENTS.md](../../AGENTS.md) for the paths
agents must use.
