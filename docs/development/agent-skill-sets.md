# Adapting to your agent skill set

The development-docs layout works with any agent skill set. Out of the box it follows the paths of Addy Osmani's
agent skills (`/spec` writes `SPEC.md`, the planning skills write `plan.md` and `todo.md`), and
[`conventions.md`](conventions.md) uses Matt Pocock's design vocabulary (`CONTEXT.md`, deep modules, the deletion
test, seams).

A skill set writes its files to its own default paths. The guard hook, `.claude/hooks/guard_docs.py`, blocks a
write to a known default path and tells the agent where the file belongs instead. Which paths it redirects is set in
`.claude/hooks/guard_docs.toml`, which holds one commented block, or preset, per skill set.

To switch skill sets:

1. In `.claude/hooks/guard_docs.toml`, uncomment the preset for each skill set you use. Comment out or delete the
   `addy-osmani` block if you don't use those skills. Presets combine, as long as no path appears twice.
2. Make the other changes listed for that preset below, in `AGENTS.md` and the folder READMEs.
3. Run `make test`. The hook's tests use their own config, so they don't change; one test checks that every preset
   in `guard_docs.toml` still loads alongside the others.

The hook's code and tests don't change.

## Addy Osmani's agent skills (default)

| Default path | Redirected to |
|---|---|
| `SPEC.md`, `docs/development/SPEC.md` | `docs/development/plan/SPEC.md` |
| `plan.md`, `tasks/plan.md` | `docs/development/plan/plan.md` |
| `todo.md`, `tasks/todo.md` | `docs/development/plan/todo.md` |
| anything else under `tasks/` or `docs/development/tasks/` | `docs/development/plan/` |
| `constraints.md` | `docs/development/constraints.md` |

Nothing else to change: `AGENTS.md` and the folder READMEs describe this layout.

## Matt Pocock's skills

| Default path | Redirected to |
|---|---|
| `GLOSSARY.md` | `CONTEXT.md` |
| `docs/adr/` | `docs/development/adr/` |
| `docs/agents/` | `docs/development/agents/` |
| `.scratch/` | not redirected: local scratch space |

- Keep `CONTEXT.md` as the glossary. If the setup skill offers to rename it to `GLOSSARY.md`, decline, or rename it
  and change the redirect and every link to `CONTEXT.md` (`AGENTS.md`, `conventions.md`).
- Add a `docs/development/agents/README.md` and a row for it in the table in [README.md](README.md).
- ADRs: if the skill names them differently from `ADR-NNN-title.md`, change the ADR line in `AGENTS.md` and the IDs
  table in [README.md](README.md) to the skill's format.
- PRDs filed as GitHub issues: change the Requirements line in `AGENTS.md` to say PRDs live in the issue tracker,
  and say the same in [`requirements/README.md`](requirements/README.md), as tracker mode does for RFCs.
- Add `.scratch/` to `.gitignore` if it isn't there.

## Google's Elephant-Goldfish skills

| Default path | Redirected to |
|---|---|
| `docs/designs/` | `docs/development/architecture/` |
| `concepts_brief.md` | `docs/development/requirements/concepts_brief.md` |

- In `AGENTS.md`, add the concepts brief to the Requirements line and design docs to the architecture docs.
- Say the same in [`requirements/README.md`](requirements/README.md) and
  [`architecture/README.md`](architecture/README.md).

## Claude Code plan mode

Plan mode writes plans to your home folder, outside the repository, so the hook never sees them and the preset has
no redirects. To keep plans in the repository, set `plansDirectory` in `.claude/settings.json`:

```json
{
  "plansDirectory": "docs/development/plan/claude"
}
```

Plan files get generated names, so give them a subfolder rather than `docs/development/plan/` itself, where they
would sit next to `SPEC.md`, `plan.md` and `todo.md`. Add the folder to the table in
[`plan/README.md`](plan/README.md).

## Protecting more folders

`protected_dirs` in `guard_docs.toml` lists folders whose existing files only the owner edits, whatever the skill
set. For example, `protected_dirs = ["docs/development/requirements/"]` stops agents editing a PRD after it is
written, while still letting them create new ones.
