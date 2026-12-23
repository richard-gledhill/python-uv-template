"""Turn a fresh copy of python-uv-template into your own project.

Run it once, from the root of a clean clone of a repository made from the template, with `make init` or
`uv run --no-project python init_project.py`. It asks for each value, suggesting a default from the Git remote and
config. To run it without questions, give them all on the command line:

    uv run --no-project python init_project.py my-project --author "Jane Doe" --owner janedoe [--email ADDRESS]
        [--publish]

or `make init ARGS='my-project --author "Jane Doe" --owner janedoe'`. It renames the package, replaces the template's
owner, author and URLs, writes a short README, resets the version and changelog, removes the template-only files
(including itself and `make init`), runs `uv lock`, and lists what is left to do by hand. Review the result with
`git status` and `git diff`, and undo it with `git restore . && git clean -fd`.

It uses only the standard library, so it runs before `uv sync`.
"""

import argparse
import datetime
import json
import keyword
import re
import shutil
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TEMPLATE_NAME = "python-uv-template"
TEMPLATE_IMPORT = "python_uv_template"
TEMPLATE_OWNER = "richard-gledhill"
NAME_PATTERN = re.compile(r"^[a-z][a-z0-9]*(-[a-z0-9]+)*$")
# Folders of the repository: a package with one of these names would clash with them.
REPO_FOLDERS = {"docs", "src", "tests"}
OWNER_PATTERN = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?$")
DESCRIPTION = "<placeholder: one-sentence description of the project>"
# Rewritten or removed whole, so their template text isn't replaced line by line.
SKIP_REPLACE = {"CHANGELOG.md", "README.md", "uv.lock", "init_project.py"}
# Fill-in text the owner still has to replace; spelled in two parts so this file doesn't match its own check.
PLACEHOLDER = "<placeholder" + ":"
README = """\
# {name}

[![Release](https://img.shields.io/github/v/release/{owner}/{name})](https://github.com/{owner}/{name}/releases)
[![Build status](https://img.shields.io/github/actions/workflow/status/{owner}/{name}/main.yml?branch=main)](https://github.com/{owner}/{name}/actions/workflows/main.yml?query=branch%3Amain)
[![License](https://img.shields.io/github/license/{owner}/{name})](https://github.com/{owner}/{name}/blob/main/LICENSE)

{description}

- **Repository**: <https://github.com/{owner}/{name}/>
- **Documentation**: <https://{owner}.github.io/{name}/>

## Getting started

You need Python 3.12 or later, [uv](https://docs.astral.sh/uv/getting-started/installation/), Git and `make`.

### 1. Clone the repository

```bash
git clone https://github.com/{owner}/{name}.git
cd {name}
```

### 2. Set up your environment

Install the environment and the pre-commit hooks:

```bash
make install
```

### 3. Check everything works

```bash
make check   # lock file, formatting, linting, type and dependency checks
make test    # tests with coverage
make docs    # serve the documentation at http://localhost:8000
```

You're ready to make changes. CI runs on every pull request and push to `main`. The
[How to use](https://{owner}.github.io/{name}/how-to-use/) guide covers the day-to-day commands, testing and releasing
in full (source: `docs/how-to-use.md`).

## Contributing

Contributions are welcome. See [CONTRIBUTING.md](https://github.com/{owner}/{name}/blob/main/CONTRIBUTING.md) for how
to report bugs, suggest features and submit pull requests.

## License

Released under the MIT License. See [LICENSE](https://github.com/{owner}/{name}/blob/main/LICENSE) for the full text.
"""
MANUAL_STEPS = """\
Still to do by hand:
  1. Replace the placeholder text listed above in README.md, AGENTS.md, CONTEXT.md, pyproject.toml, zensical.toml
     and docs/development/conventions.md, and the placeholder code in src/ and tests/. A test fails until every
     placeholder is filled in. In the "Tracking work" section of AGENTS.md, fill in the GitHub Project number or
     delete the section, and create the issue labels it names (issue, bugfix, rfc).
  2. Update docs/how-to-use.md for your project.
  3. Run make install, make check, make test and make docs-test.
  4. Review the changes (git status, git diff), commit them all and push.
  5. Set up the GitHub repository settings: see "Set up the GitHub repository" in docs/how-to-use.md.
"""


class InitError(Exception):
    """The project can't be initialised as asked."""


def main(argv: list[str] | None = None) -> int:
    parser = _parser()
    args = parser.parse_args(argv)
    missing = [
        label for label, value in (("name", args.name), ("--author", args.author), ("--owner", args.owner)) if not value
    ]
    if missing and not _interactive():
        parser.error(
            f"the following arguments are required: {', '.join(missing)} (or run it in a terminal to be asked for them)"
        )
    try:
        # Check the repository first, so nobody answers the questions only to be refused.
        _check_repo(ROOT)
        if missing and not _ask(args, ROOT):
            print("Nothing changed.")
            return 1
        _check_names(args.name, args.owner)
    except InitError as error:
        print(f"init_project.py: {error}", file=sys.stderr)
        return 1
    except EOFError:
        # Windows reports NUL as a terminal, so input can end without anyone to answer.
        print(f"\ninit_project.py: no answers to read: give {', '.join(missing)} on the command line.", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nNothing changed.")
        return 1
    try:
        initialise(ROOT, args.name, args.author, args.owner, email=args.email, publish=bool(args.publish))
    except InitError as error:
        print(
            f"init_project.py: {error}\nUndo the partial changes with: git restore . && git clean -fd", file=sys.stderr
        )
        return 1
    print(f"Initialised {args.name}.\n")
    patterns = ["python[-_]uv[-_]template", "template[-]mode", f"{PLACEHOLDER[:-1]}[:]"]
    leftovers = _git(ROOT, "grep", "-n", "-i", *(arg for p in patterns for arg in ("-e", p)), check=False)
    if leftovers:
        print(f"Left to fill in or remove:\n{leftovers}\n")
    print(MANUAL_STEPS)
    return 0


def initialise(root: Path, name: str, author: str, owner: str, *, email: str | None, publish: bool) -> None:
    """Make the copy of the template at `root` into the project `name`, owned by GitHub user `owner`."""
    import_name = name.replace("-", "_")
    shutil.rmtree(root / "tests" / "template")
    for path in _text_files(root):
        text = path.read_text(encoding="utf-8")
        new = _replace_names(text, name, import_name, owner)
        if new != text:
            path.write_text(new, encoding="utf-8", newline="\n")
    # After the loop: Git lists the package's files under their old paths.
    (root / "src" / TEMPLATE_IMPORT).rename(root / "src" / import_name)
    _edit_pyproject(root / "pyproject.toml", author, email, publish=publish)
    _edit_zensical(root / "zensical.toml", author, owner)
    _edit_agents(root / "AGENTS.md", name, owner)
    _remove_section(root / "docs" / "how-to-use.md", "## Start a new project from the template")
    _sub(root / "docs" / "how-to-use.md", r"^\| `make init` \|.*\n", "", flags=re.MULTILINE)
    year = datetime.datetime.now(tz=datetime.UTC).year
    _sub(root / "LICENSE", r"Copyright \(c\) \d{4} .*", f"Copyright (c) {year} {author}")
    changelog = (root / "CHANGELOG.md").read_text(encoding="utf-8")
    (root / "CHANGELOG.md").write_text(changelog.split("\n## ", 1)[0].rstrip() + "\n", encoding="utf-8", newline="\n")
    readme = README.format(name=name, owner=owner, description=DESCRIPTION)
    (root / "README.md").write_text(readme, encoding="utf-8", newline="\n")
    _sub(root / "Makefile", r"\.PHONY: init\ninit:.*?\n\n", "", flags=re.DOTALL)
    (root / "init_project.py").unlink(missing_ok=True)
    _uv_lock(root)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Turn a fresh copy of python-uv-template into your own project. Asks for any value not given."
    )
    parser.add_argument(
        "name", nargs="?", help="the project and repository name, e.g. my-project (the package is my_project)"
    )
    parser.add_argument("--author", help='your name, e.g. "Jane Doe"')
    parser.add_argument("--owner", help="the GitHub user or organisation that owns the repository")
    parser.add_argument("--email", help="your email address for pyproject.toml (optional)")
    parser.add_argument(
        "--publish", action="store_const", const=True, help="remove the classifier that blocks uploads to PyPI"
    )
    return parser


def _interactive() -> bool:
    return sys.stdin.isatty()


def _ask(args: argparse.Namespace, root: Path) -> bool:
    """Ask for each value not given on the command line, then confirm. False if the user doesn't go ahead."""
    print("Set up this copy of the template as your project. Press Enter to accept the default in [brackets].\n")
    remote_owner, remote_name = _remote(root)
    if not args.name:
        args.name = _prompt(
            "Project name (lowercase, hyphens)",
            _as_name(remote_name) or _as_name(root.name),
            lambda value: _name_problem(value) is None,
            "Use lowercase letters, digits and single hyphens, e.g. my-project, but not a Python keyword, a "
            "standard-library module, docs, src or tests.",
        )
    if not args.author:
        args.author = _prompt("Author", _git(root, "config", "user.name", check=False), bool, "Enter a name.")
    if not args.owner:
        args.owner = _prompt(
            "GitHub user or organisation",
            remote_owner,
            lambda value: bool(OWNER_PATTERN.match(value)),
            "Use letters, digits and hyphens, as in a GitHub URL.",
        )
    if args.email is None:
        args.email = input("Email for pyproject.toml (optional, Enter to leave out): ").strip() or None
    if args.publish is None:
        args.publish = _yes("Will the package be published to PyPI?", default=False)
    print(
        f"\n  name:    {args.name} (package {args.name.replace('-', '_')})\n  author:  {args.author}\n"
        f"  owner:   {args.owner}\n  email:   {args.email or '(none)'}\n  publish: {'yes' if args.publish else 'no'}\n"
    )
    return _yes("Go ahead?", default=True)


def _prompt(question: str, default: str | None, valid: Callable[[str], bool], hint: str) -> str:
    while True:
        answer = input(f"{question}{f' [{default}]' if default else ''}: ").strip() or (default or "")
        if answer and valid(answer):
            return answer
        print(f"  {hint}")


def _yes(question: str, *, default: bool) -> bool:
    while True:
        answer = input(f"{question} [{'Y/n' if default else 'y/N'}]: ").strip().lower()
        if not answer:
            return default
        if answer in {"y", "yes", "n", "no"}:
            return answer.startswith("y")
        print("  Answer y or n.")


def _remote(root: Path) -> tuple[str | None, str | None]:
    """The owner and repository name in the `origin` remote's GitHub URL, if there is one."""
    url = _git(root, "remote", "get-url", "origin", check=False)
    found = re.search(r"github\.com[:/]([^/]+)/([^/]+?)(?:\.git)?/?$", url)
    return (found.group(1), found.group(2)) if found else (None, None)


def _as_name(text: str | None) -> str | None:
    """`text` as a valid project name (my_Project -> my-project), or None if it can't be one."""
    if not text:
        return None
    name = re.sub(r"[-_. ]+", "-", text.lower()).strip("-")
    return name if _name_problem(name) is None else None


def _name_problem(name: str) -> str | None:
    """Why `name` can't be the project's name, or None if it can."""
    if not NAME_PATTERN.match(name):
        return "use lowercase letters, digits and single hyphens, e.g. my-project."
    import_name = name.replace("-", "_")
    if keyword.iskeyword(import_name):
        return f"{import_name} is a Python keyword, so the package couldn't be imported."
    if import_name in sys.stdlib_module_names:
        return f"{import_name} is a standard-library module, which the package would clash with."
    if import_name in REPO_FOLDERS:
        return f"{import_name} is one of the repository's own folders, which the package would clash with."
    return None


def _check_names(name: str, owner: str) -> None:
    problem = _name_problem(name)
    if problem:
        msg = f"{name!r} isn't a valid name: {problem}"
        raise InitError(msg)
    if not OWNER_PATTERN.match(owner):
        msg = f"{owner!r} isn't a valid GitHub user or organisation name."
        raise InitError(msg)


def _check_repo(root: Path) -> None:
    agents = root / "AGENTS.md"
    if not agents.is_file() or "## Template mode" not in agents.read_text(encoding="utf-8"):
        msg = "this project is already initialised: AGENTS.md has no Template mode section."
        raise InitError(msg)
    if _git(root, "rev-parse", "--is-inside-work-tree", check=False) != "true":
        msg = "run it in a Git repository, so its changes can be reviewed and undone."
        raise InitError(msg)
    if _git(root, "status", "--porcelain"):
        msg = "commit or stash your changes first, so this script's changes can be reviewed and undone on their own."
        raise InitError(msg)


def _replace_names(text: str, name: str, import_name: str, owner: str) -> str:
    """The template's name, owner and author replaced with the project's own."""
    text = text.replace(f"{TEMPLATE_OWNER}/{TEMPLATE_NAME}", f"{owner}/{name}")
    text = text.replace(f"{TEMPLATE_OWNER}.github.io/{TEMPLATE_NAME}", f"{owner}.github.io/{name}")
    # The author is set field by field (pyproject.toml, zensical.toml, LICENSE), escaped for each file.
    return text.replace(TEMPLATE_NAME, name).replace(TEMPLATE_IMPORT, import_name)


def _edit_pyproject(path: Path, author: str, email: str | None, *, publish: bool) -> None:
    # JSON strings are valid TOML basic strings, so quotes in a name are escaped correctly.
    person = (
        f"{{ name = {json.dumps(author)}, email = {json.dumps(email)} }}"
        if email
        else f"{{ name = {json.dumps(author)} }}"
    )
    _sub(path, r"^authors = \[.*\]$", f"authors = [{person}]", flags=re.MULTILINE)
    _sub(path, r'^version = ".*"$', 'version = "0.1.0"', flags=re.MULTILINE)
    _sub(path, r'^description = ".*"$', f'description = "{DESCRIPTION}"', flags=re.MULTILINE)
    if publish:
        _sub(path, r'\n    # PyPI rejects any upload with this classifier\..*\n    "Private :: Do Not Upload",', "")


def _edit_zensical(path: Path, author: str, owner: str) -> None:
    _sub(path, r'^site_description = ".*"$', f'site_description = "{DESCRIPTION}"', flags=re.MULTILINE)
    _sub(path, r"^site_author = .*$", f"site_author = {json.dumps(author)}", flags=re.MULTILINE)
    html = f'Maintained by <a href="https://github.com/{owner}">{author}</a>.'
    _sub(path, r"^copyright = .*$", f"copyright = {json.dumps(html)}", flags=re.MULTILINE)


def _edit_agents(path: Path, name: str, owner: str) -> None:
    _remove_section(path, "## Template mode")
    _edit(path, "<placeholder: owner>", owner, count=-1)
    _edit(path, "<placeholder: repository>", name, count=-1)


def _remove_section(path: Path, heading: str) -> None:
    """Remove the Markdown section that starts at `heading`, up to the next heading of the same level."""
    level = heading.split(" ", 1)[0]
    _sub(path, rf"^{re.escape(heading)}\n.*?(?=^{level} |\Z)", "", flags=re.MULTILINE | re.DOTALL)
    # A section at the end leaves the blank line before it behind.
    path.write_text(path.read_text(encoding="utf-8").rstrip("\n") + "\n", encoding="utf-8", newline="\n")


def _edit(path: Path, old: str, new: str, *, count: int = 1) -> None:
    text = path.read_text(encoding="utf-8")
    if old not in text:
        msg = f"{path.name} doesn't contain {old!r}: has it been edited since it came from the template?"
        raise InitError(msg)
    path.write_text(text.replace(old, new, count), encoding="utf-8", newline="\n")


def _sub(path: Path, pattern: str, replacement: str, *, flags: int = 0) -> None:
    text = path.read_text(encoding="utf-8")
    new, found = re.subn(pattern, lambda _: replacement, text, count=1, flags=flags)
    if not found:
        msg = f"{path.name} doesn't match {pattern!r}: has it been edited since it came from the template?"
        raise InitError(msg)
    path.write_text(new, encoding="utf-8", newline="\n")


def _text_files(root: Path) -> list[Path]:
    """The files Git tracks, other than binary files and the ones rewritten whole."""
    paths = [root / rel for rel in _git(root, "ls-files").splitlines() if rel not in SKIP_REPLACE]
    text_paths = []
    for path in paths:
        if not path.is_file():
            continue  # deleted above
        try:
            path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        text_paths.append(path)
    return text_paths


def _git(root: Path, *args: str, check: bool = True) -> str:
    try:
        result = subprocess.run(  # noqa: S603 - fixed git commands, no shell
            ["git", *args],  # noqa: S607 - git is found on PATH, as when run by hand
            cwd=root,
            capture_output=True,
            text=True,
            check=check,
        )
    except (OSError, subprocess.CalledProcessError) as error:
        msg = f"git {' '.join(args)} failed: {error}"
        raise InitError(msg) from error
    return result.stdout.strip()


def _uv_lock(root: Path) -> None:
    try:
        subprocess.run(["uv", "lock"], cwd=root, check=True)  # noqa: S607 - fixed command, uv found on PATH
    except (OSError, subprocess.CalledProcessError) as error:
        msg = f"uv lock failed ({error}). Everything else is done: run uv lock yourself."
        raise InitError(msg) from error


if __name__ == "__main__":
    sys.exit(main())
