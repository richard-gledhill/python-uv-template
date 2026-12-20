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
├── pyproject.toml
├── tox.ini
└── zensical.toml
```

## Using this template

Create a repository from this template on GitHub with **Use this template → Create a new repository**, then clone
it. The new repository gets the workflows but not the GitHub settings they rely on. Set these up once, in the new
repository's settings:

1. **Ruleset** (Settings → Rules → Rulesets → New branch ruleset), targeting the default branch:
    - Restrict deletions, block force pushes, and require a pull request before merging.
    - Require the status check `ci-ok` only. It passes when every other job in `main.yml` passed or was skipped, so
      renaming a job or changing the Python matrix needs no ruleset change. Leave `check-branch-name` out; it is
      advisory.
    - Leave "Require branches to be up to date before merging" off. With it on, each merged Dependabot pull request
      puts the others out of date, and each needs a rebase and a full CI run before it can merge. CI runs again on
      every push to `main`, so a clash between two merged changes still shows up straight away.
    - Leave the bypass list empty, or set any bypass to "For pull requests only".
2. **GitHub Pages** (Settings → Pages): set Source to **GitHub Actions**, or the docs deploy on release fails.
3. **Actions** (Settings → Actions → General): keep "Require approval for first-time contributors" on, and review any
   `.github/` change by hand. A pull request runs its own copy of the workflow, so it can change what `changes` and
   `ci-ok` check.
4. **Optional** (Settings → General → Pull Requests): turn on "Allow auto-merge", so a pull request merges by itself
   once its required checks pass.

Then clean up the template itself:

1. Remove the `Private :: Do Not Upload` classifier from `pyproject.toml` if the package will be published to PyPI.
2. Delete the "Template mode" notes in this README and `AGENTS.md`, and the `tests/template/` folder, which checks
   this template's own wording. The `AGENTS.md` section also holds this template's own owner and repository, and the
   rules that apply only while this repository is a template, such as recording RFC decisions in issues.
3. Rename the package: rename its folder in `src/`, then replace the template's import name (with underscores) and
   distribution name (with hyphens) everywhere they appear, including `pyproject.toml`, `zensical.toml`,
   `docs/modules.md`, the tests and this README. Run `uv lock` to update `uv.lock`.
4. Replace the template's owner, name and URLs with your own:
    - `pyproject.toml`: `authors` and `[project.urls]`.
    - `zensical.toml`: `site_name`, `site_author`, `repo_url`, `site_url`, `repo_name`, `copyright` and
      `extra.social`.
    - This README: the title, badges, links and the project structure tree.
    - `CONTRIBUTING.md`: the title and the issue and repository links.
    - `LICENSE`: the copyright holder.
    - `docs/how-to-use.md`: the GitHub links.
5. Start the version history afresh: run `uv version 0.1.0` to reset `version` in `pyproject.toml` (and `uv.lock`),
   and reset `CHANGELOG.md` to its header by deleting everything from the first `##` heading down. Your first
   release is then `v0.1.0`, and the release workflow regenerates the changelog from your commits.
6. Remove the Buy Me a Coffee link from the Contributing section of this README.
7. In the "Tracking work" section of `AGENTS.md`, fill in the owner, project number and repository placeholders,
   or delete the section if you track work somewhere else (or just its GitHub Project part if no project is linked).
8. Replace the rest of the `<placeholder …>` text in `AGENTS.md`, `CONTEXT.md` and `docs/development/conventions.md`,
   and the placeholder code in `src/` and `tests/`. Other `<...>` text, such as `<type>/<short-description>` or
   `test_<subject>_<scenario>_<result>`, describes a format and stays. A test fails while any placeholder is left.
9. Update `docs/how-to-use.md` for your project: add how to install and use its commands or public API, and
   change the rest to match your tooling.
10. Check that nothing still names the template or its owner, links to the deleted "Template mode" section, or
    waits to be filled in. This should print nothing:

    ```bash
    git grep -n -i -e 'python[-_]uv[-_]template' -e 'gled[h]ill' -e 'template[-]mode' -e '<placeholder[:]'
    ```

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
inspired by Matt Pocock's /codebase-design skill.

## License

Released under the MIT License. See [LICENSE](https://github.com/richard-gledhill/python-uv-template/blob/main/LICENSE) for the full text.
