# Requirements

What the product should do and why: PRDs, product briefs and user stories. Written and owned by people, and
long-lived: a requirement outlasts the plans that build it.

- Name each doc `<feature>-prd.md`, for example `auth-flow-prd.md`, and start it from
  [`PRD-template.md`](PRD-template.md).
- Exceptions include the roadmap and backlog if they exist.
  - `<placeholder: roadmap>.md`: a list of future features and ideas outside the current scope.
  - `<placeholder: backlog>.md`: a list of features outside the current scope, and code removed from it. See
    Docs in [`conventions.md`](../conventions.md).
- Keep the doc's status in the `status:` field of its front matter: `Draft`, `Accepted`, `Done` or `Superseded`.
  Update it when the work ships (`Done`) or a newer doc replaces it (`Superseded`, with the replacement in
  `superseded-by:` under `links:`).
- Move an abandoned doc to `archive/` rather than deleting it.

The technical spec for the work goes in [`../plan/SPEC.md`](../plan/README.md), which links back to its requirement
here.

Agents don't edit an existing doc here without asking, and create a new one only when asked. To have the guard hook
enforce this, add `docs/development/requirements/` to `protected_dirs` in `.claude/hooks/guard_docs.toml` (empty by
default): it then blocks agent edits to existing files in this folder, and still allows creating new ones.
