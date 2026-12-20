# How to use

This guide is for anyone working on the project. Follow [Set up your environment](#set-up-your-environment) once,
then use [Day-to-day work](#day-to-day-work) when you need to do something specific,
[Reference](#reference) to look something up, and [How it fits together](#how-it-fits-together) for the background.

## Requirements

- Python 3.12 or later. `.python-version` pins development to 3.12, the minimum supported version, so `uv sync` and
  `uv run` use it (uv downloads it if it isn't installed).
- [uv](https://docs.astral.sh/uv/getting-started/installation/)
- [Git](https://git-scm.com/)
- `make` to run the shortcuts in this guide. Windows doesn't ship it; install it with `winget install ezwinports.make`
  (or `choco install make`, `scoop install make`), then open a new terminal. Without it, run the commands each target
  wraps (see the `Makefile`).

## Start a new project from the template

This section is for turning a copy of the template into your own project. The init script removes it.

### 1. Create the repository

On GitHub, create a repository from the template with **Use this template → Create a new repository**, then clone
it and change into it.

### 2. Run the init script

With a clean working tree, run the script in one of two ways.

**Answer its questions.** Run it with no options:

```bash
uv run --no-project python init_project.py
```

or `make init`. It asks for each value in the table below, suggesting a default in `[brackets]`: press Enter to
accept it. It then shows what it will do and asks before changing anything.

**Give every value on the command line**, for example in a script. It asks nothing:

```bash
uv run --no-project python init_project.py my-project --author "Jane Doe" --owner janedoe
```

or `make init ARGS='my-project --author "Jane Doe" --owner janedoe'`. Without a terminal, it stops if the name,
`--author` or `--owner` is missing. You can also give some values and be asked for the rest.

| Option | What it sets | Default when asked |
|---|---|---|
| `my-project` | The project, repository and distribution name. The package is `my_project`. | The repository name in the `origin` remote, or the folder name |
| `--author` | The author in `pyproject.toml`, the docs site and `LICENSE`. | Your Git `user.name` |
| `--owner` | The GitHub user or organisation, for the repository, badge and docs URLs. | The owner in the `origin` remote |
| `--email` | Optional: the author's email in `pyproject.toml`. | None, so no email is added |
| `--publish` | Optional: remove the `Private :: Do Not Upload` classifier, if the package will go to PyPI. | No |

The script refuses to run outside a Git repository, with uncommitted changes, or a second time. If it stops partway,
`git restore . && git clean -fd` undoes it.

### 3. Fill in the placeholders

The script ends by listing the `<placeholder …>` text left in `README.md`, `AGENTS.md`, `CONTEXT.md`,
`docs/development/conventions.md`, `pyproject.toml` and `zensical.toml`. Replace each one, and replace the
placeholder code in `src/` and `tests/`. Other `<...>` text, such as `<type>/<short-description>`, describes a format
and stays. A test fails while any placeholder is left.

In the "Tracking work" section of `AGENTS.md`, fill in the GitHub Project number, or delete the section (or just its
GitHub Project part) if you track work elsewhere. Then update this guide for your project.

### 4. Check it, commit and push

Follow [Set up your environment](#set-up-your-environment) from step 2. Once the checks pass, review what changed
with `git status` and `git diff`. Everything listed is the script's and your clean-up, so commit it all and push:

```bash
git add --all
git commit -m "chore: set up the project from the template"
git push
```

Then [set up the GitHub repository](#set-up-the-github-repository).

### Doing it by hand

To set up the project without the script:

1. Rename `src/python_uv_template/` to your package name, and replace `python_uv_template` and `python-uv-template`
   everywhere they appear. Run `uv lock` to update `uv.lock`.
2. Replace the template's owner, author and URLs: `authors` and `[project.urls]` in `pyproject.toml`; `site_author`,
   the URLs, `copyright` and `extra.social` in `zensical.toml`; the links in `CONTRIBUTING.md` and this guide; the
   copyright holder in `LICENSE`. Set `description` in `pyproject.toml` and `site_description` in `zensical.toml`.
3. Delete the "Template mode" section of `AGENTS.md`, which holds the rules that apply only while the repository is
   the template, and fill in the owner and repository in its "Tracking work" section.
4. Delete `tests/template/`, which checks the template's own wording, this section of the guide and the `make init`
   row of the [Make targets](#make-targets) table.
5. Run `uv version 0.1.0`, and reset `CHANGELOG.md` to its header by deleting everything from the first `##` heading
   down. Your first release is then `v0.1.0`, and the release workflow regenerates the changelog.
6. Replace `README.md` with your project's own: a description, how to get started, and links to this guide,
   `CONTRIBUTING.md` and `LICENSE`.
7. Remove the `Private :: Do Not Upload` classifier from `pyproject.toml` if the package will be published to PyPI.
8. Delete `init_project.py` and the `init` target in the `Makefile`.

Then carry on from [3. Fill in the placeholders](#3-fill-in-the-placeholders). To check nothing is left, this should
print nothing once the placeholders are filled in:

```bash
git grep -n -i -e 'python[-_]uv[-_]template' -e 'gled[h]ill' -e 'template[-]mode' -e '<placeholder[:]'
```

## Set up your environment

1. Clone the repository and change into it.
2. Install the environment and the pre-commit hooks:

    ```bash
    make install
    ```

3. Check that everything works:

    ```bash
    make check
    make test
    make docs-test
    ```

All three should finish without errors (see [Check your changes](#check-your-changes) if `make check` fixes files).
You're ready to make changes.

## Set up the GitHub repository

The repository's owner does this once, after the first push: the ruleset then requires a pull request for every
change to `main`. The workflows come with the repository, but not the GitHub settings they rely on. Set these in the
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

## Day-to-day work

### Check your changes

```bash
make check
```

This checks that `uv.lock` matches `pyproject.toml`, runs the pre-commit hooks (formatting, linting and file
hygiene), then mypy and deptry.

- If pre-commit fixes files, review the changes and run `make check` again.
- `make check` only sees files Git tracks. Run `git add -N <file>` on a new file first, or it goes unchecked.
- If `uv lock --locked` fails after you changed dependencies, run `uv lock` and commit `uv.lock` with your change.

### Run the tests

```bash
make test
```

This runs pytest, including doctests, and prints a coverage report. It fails if branch coverage is under 90%
(`fail_under` in `pyproject.toml`); CI and tox run the same command. To run a single test or a narrower selection:

```bash
uv run python -m pytest tests/test_foo.py -k some_case
```

To run the tests across every supported Python version (3.12 to 3.15), run `uv run tox`.

### Preview the documentation

```bash
make docs        # build and serve the site at http://localhost:8000
make docs-test   # check the site before you push
```

Pages live in `docs/` and are listed in the `nav` of `zensical.toml`. Everything under `docs/development/` stays out of
the published site. `make docs-test` fails if a Markdown file under `docs/` would be published without being in the
nav (`tests/docs/`), then builds the site in strict mode, failing on any warning.

### Build the package

```bash
make build
```

This builds the sdist and wheel into `dist/`.

## Release a new version

The version is written only in `pyproject.toml`.

1. On a branch, bump it with `uv version --bump patch` (or `minor`, `major`), commit `pyproject.toml` and `uv.lock`,
   and merge it through a pull request.
2. Publish a GitHub release from `main` with a new tag `v<version>`, e.g. `v0.0.2`.

Publishing the release runs `.github/workflows/on-release-main.yml`. It fails if the tag isn't `v` followed by the
`pyproject.toml` version, then generates the changelog and deploys the docs to GitHub Pages.

## Reference

### Make targets

Run `make` with no arguments to list them.

| Target | What it does |
|---|---|
| `make install` | Create the environment with `uv sync` and install the pre-commit hooks. |
| `make check` | Check the lock file, run the pre-commit hooks, mypy and deptry. |
| `make test` | Run pytest, including doctests, with a coverage report. |
| `make docs` | Build and serve the documentation locally. |
| `make docs-test` | Check only listed pages are published, and build the documentation in strict mode. |
| `make build` | Build the sdist and wheel into `dist/`. |
| `make clean-build` | Delete `dist/`. |
| `make init` | Only in the template: run `init_project.py` (see [Start a new project from the template](#start-a-new-project-from-the-template)). |

## How it fits together

### Continuous integration

The GitHub Actions workflow in `.github/workflows/main.yml` runs on every pull request and push to `main`. It tests on
the oldest and newest supported Python (3.12 and 3.15). Pull requests that touch only root Markdown files or `docs/`
skip the matrix and mypy and run the tests once. Draft pull requests run nothing until they're marked ready for
review. A final `ci-ok` job reports the overall result for the [branch ruleset](#set-up-the-github-repository).

### AI coding agents

The project ships rules and guard rails for AI coding agents such as Claude Code.

- [`AGENTS.md`](https://github.com/richard-gledhill/python-uv-template/blob/main/AGENTS.md) is the entry point: what
  the project is, where development docs go, how work is tracked, the commands, the architecture and how to verify a
  change. `CLAUDE.md` imports it, so Claude Code reads the same rules as other agents.
- [`CONTEXT.md`](https://github.com/richard-gledhill/python-uv-template/blob/main/CONTEXT.md) defines the project's
  domain language. Agents use its terms in code, docs and commits.
- [`docs/development/conventions.md`](https://github.com/richard-gledhill/python-uv-template/blob/main/docs/development/conventions.md)
  is the style guide for judgement calls that tools can't check: design, module layout, test names, docs and git.
- [`docs/development/constraints.md`](https://github.com/richard-gledhill/python-uv-template/blob/main/docs/development/constraints.md)
  is the bar that tools check: what `make check` and `make test` run, the mypy settings, coverage and what must never
  be silenced. Agents must not weaken it to make a change pass.
- The guard hook, `.claude/hooks/guard_docs.py`, runs before each Claude Code file write (it is registered in
  `.claude/settings.json`). It blocks a spec, plan or task list written outside `docs/development/` and tells the
  agent where it belongs, and it blocks agent edits to `conventions.md` and `constraints.md`, so only you change them.
  Its redirects are set in `.claude/hooks/guard_docs.toml`, with a preset for each supported agent skill set; list a
  directory in its `protected_dirs` to protect that directory's existing files too. It doesn't see edits made
  through shell commands.
