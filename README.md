# python-uv-template

[![Release](https://img.shields.io/github/v/release/richard-gledhill/python-uv-template)](https://img.shields.io/github/v/release/richard-gledhill/python-uv-template)
[![Build status](https://img.shields.io/github/actions/workflow/status/richard-gledhill/python-uv-template/main.yml?branch=main)](https://github.com/richard-gledhill/python-uv-template/actions/workflows/main.yml?query=branch%3Amain)
[![Commit activity](https://img.shields.io/github/commit-activity/m/richard-gledhill/python-uv-template)](https://img.shields.io/github/commit-activity/m/richard-gledhill/python-uv-template)
[![License](https://img.shields.io/github/license/richard-gledhill/python-uv-template)](https://img.shields.io/github/license/richard-gledhill/python-uv-template)

A template for new Python projects managed with [uv](https://docs.astral.sh/uv/). It is a self-contained project: its
issues, pull requests, documentation and tooling all live in this repository.

The Python package (`python_uv_template`) is only a placeholder. The value of the repository is its tooling,
its documentation layout, and the `AGENTS.md` and `CONTEXT.md` templates for AI coding agents.

> **Template mode.** This repository stays a template: `docs/development/` holds only generic scaffolding, with no
> project-specific requirements, plans, ADRs or RFCs. Changes and decisions are recorded in the GitHub issues. If you
> use this repository as a template for a real project, modify or delete this note and also delete the "Template
> mode" section in `AGENTS.md`.

- **Github repository**: <https://github.com/richard-gledhill/python-uv-template/>
- **Documentation**: <https://richard-gledhill.github.io/python-uv-template/>

___

- [Features](#features)
- [Getting started](#getting-started)
- [Project Structure](#project-structure)
- [Using this template](#using-this-template)
- [Contributing](#contributing)
- [License](#license)

___

## Features

**Python and packaging**
- Dependency and environment management with uv, with a committed `uv.lock`.
- Python 3.12 to 3.15, with `.python-version` pinning development to 3.12.
- A `py.typed` marker, and an sdist that contains only the package sources; `make build` uses `uv build`.
- The `Private :: Do Not Upload` classifier, and no PyPI link in the docs, as the package isn't published.

**Code quality and testing**
- Formatting and linting with ruff, type checking with mypy and unused-dependency checks with deptry, all run through
  pre-commit.
- Tests with pytest, run across Python versions with tox. `tox` syncs each environment from `uv.lock` with tox-uv's
  lock runner.
- `make test` runs doctests with branch coverage reported in the terminal, and fails if coverage is under 90%
  (`fail_under` in `pyproject.toml`). CI and tox run the same command.
- Tests for the development docs layout and the Claude Code hook, and a check, run by `make docs-test`, that fails
  when a Markdown file under `docs/` would be published without being in the nav.

**CI and releases**
- GitHub Actions workflows for checks, tests, docs and releases. `main.yml` runs on every change and ends in a `ci-ok`
  job, the one check to require. Docs-only pull requests skip the test matrix and run the tests once, a new push
  cancels a pull request's run in progress, and draft pull requests wait until they're ready for review.
- The setup action points uv at the matrix Python (`UV_PYTHON`) and can leave out a dependency group.
- Branch and commit names based on [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/)
  (e.g. `feat/config-command`, `fix(parser): handle empty input`), with an advisory branch-name check on pull
  requests. Rules are in
  [conventions.md](https://github.com/richard-gledhill/python-uv-template/blob/main/docs/development/conventions.md).
- Releases fail if the tag isn't `v` + the `pyproject.toml` version, and generate the changelog from commit subjects
  for the docs site. Steps are under
  [Release a new version](https://richard-gledhill.github.io/python-uv-template/how-to-use/#release-a-new-version).
- Dependabot updates GitHub Actions (grouped into one pull request) and uv dependencies, including `uv.lock`, monthly,
  waiting 7 days after a release. Zensical, still at 0.x, gets its own pull request. Its `dependabot/` branches are exempt from the branch-name check.
- Newer major versions of the GitHub Actions used.

**Docs**
- A documentation site built with [Zensical](https://zensical.org/) (the successor to Material for MkDocs) and
  mkdocstrings. Zensical doesn't fully support mkdocstrings cross-references yet. The docs tools are in their own `docs` dependency
  group: `uv sync` installs it with `dev` by default, and CI jobs install only the group they need.
- Extra site pages: How to use, Changelog, Contributing and License (the last three include the root files).
- Development docs under `docs/development/` (constraints, requirements, plan, ADRs, RFCs, architecture, testing and
  operations), excluded from the published site.

**AI coding agents**
- `AGENTS.md`, `CONTEXT.md` and `CLAUDE.md` templates, with `CLAUDE.md` importing `AGENTS.md`.
- A Claude Code hook (`.claude/hooks/guard_docs.py`) that keeps specs, plans and task lists under `docs/development/`
  and blocks agent edits to `conventions.md` and `constraints.md`. Its redirects, and any other directories whose
  existing files it protects, are set in `.claude/hooks/guard_docs.toml`, with presets for Addy Osmani's, Matt
  Pocock's and Google's Elephant-Goldfish agent skills. Claude Code entries are in `.gitignore`.

## Getting started

Requirements, setup, the day-to-day `make` commands, testing and releasing are in the
[How to use](https://richard-gledhill.github.io/python-uv-template/how-to-use/) guide on the documentation site
(source: `docs/how-to-use.md`).

## Project Structure

```
├── .claude/              # Claude Code settings and the guard_docs.py hook
├── .github/              # GitHub Actions workflows and the Python setup action
├── docs/
│   ├── index.md          # documentation site content (published)
│   ├── modules.md
│   └── development/      # development docs, not published
├── src/
│   └── python_uv_template/
├── tests/
├── AGENTS.md             # rules for AI coding agents
├── CLAUDE.md             # imports AGENTS.md
├── CONTEXT.md            # domain language
├── CONTRIBUTING.md
├── LICENSE
├── Makefile
├── SECURITY.md           # how to report a vulnerability
├── pyproject.toml
├── tox.ini
└── zensical.toml
```

## Using this template

Create a repository from this template on GitHub (**Use this template → Create a new repository**) and clone it.
Then, from its root, run the init script and answer its questions:

```bash
uv run --no-project python init_project.py
```

Or give every value on the command line, and it asks nothing:

```bash
uv run --no-project python init_project.py my-project --author "Jane Doe" --owner janedoe
```

It turns the copy into your project and lists what is left to do. Follow
[Start a new project from the template](https://richard-gledhill.github.io/python-uv-template/how-to-use/#start-a-new-project-from-the-template)
in the How to use guide to finish setting it up.

## Contributing

Contributions are welcome. See [CONTRIBUTING.md](https://github.com/richard-gledhill/python-uv-template/blob/main/CONTRIBUTING.md) for how to report bugs, suggest features and submit
pull requests.

Work is tracked as GitHub issues in this repository, labelled `issue`, `bugfix` or `rfc` (a request for change,
discussed before it is built).

And if you are so inclined or use this for commercial work you can
[!["Buy Me A Coffee"](https://www.buymeacoffee.com/assets/img/custom_images/orange_img.png)](https://www.buymeacoffee.com/richardgledhill)

## Acknowledgements

The template started from a project generated by
[osprey-oss/cookiecutter-uv](https://github.com/osprey-oss/cookiecutter-uv) (upstream commit `d7123d2`), using the
`src` layout, MkDocs, mypy, deptry and GitHub Actions, with no PyPI publishing, Codecov, Dockerfile or devcontainer.

Deep module instructions in
[conventions.md](https://github.com/richard-gledhill/python-uv-template/blob/main/docs/development/conventions.md)
inspired by Matt Pocock's codebase-design skill.

## License

Released under the MIT License. See [LICENSE](https://github.com/richard-gledhill/python-uv-template/blob/main/LICENSE) for the full text.
