"""Checks that only pages meant for users end up on the published docs site.

Zensical publishes every Markdown file under docs/ that isn't excluded, even one missing from the nav, and its strict
mode doesn't flag that. Agent skills write ADRs, design docs and notes under docs/ by default (docs/adr/,
docs/designs/, docs/agents/), so these would be published without anyone noticing. `make docs-test` runs this folder
before building the site.
"""

import fnmatch
import re
import tomllib
from collections.abc import Iterator
from pathlib import Path, PurePosixPath

import pytest

ROOT = Path(__file__).parent.parent.parent
SNIPPET = re.compile(r'^-{2}8<-{2}\s+"([^"]+)"', re.MULTILINE)
EXPLANATION = (
    "These Markdown files would be published on the docs site, but they aren't in the nav of zensical.toml or "
    "included in a page. Development docs (ADRs, design docs, plans, agent notes) belong under docs/development/, "
    "which isn't published. A page for users belongs in the nav. To publish a page on purpose without a nav entry, "
    "list it in not_in_nav."
)


# region Test helpers
def unpublished_pages(root: Path) -> list[str]:
    """Markdown files under the docs folder that are published without being in the nav or included in a page."""
    with (root / "zensical.toml").open("rb") as f:
        project = tomllib.load(f)["project"]
    docs = root / project.get("docs_dir", "docs")
    nav = set(_nav_pages(project.get("nav", [])))
    included = {
        (root / match).resolve()
        for page in nav
        if (docs / page).is_file()
        for match in SNIPPET.findall((docs / page).read_text(encoding="utf-8"))
    }
    skip = [*_patterns(project.get("exclude_docs", "")), *_patterns(project.get("not_in_nav", ""))]
    return sorted(
        rel
        for path in docs.rglob("*.md")
        if (rel := path.relative_to(docs).as_posix()) not in nav
        and path.resolve() not in included
        and not _hidden(rel)
        and not any(_matches(rel, pattern) for pattern in skip)
    )


def _nav_pages(nav: object) -> Iterator[str]:
    """Every page path in a nav: a list of paths, {title: path} tables and nested sections."""
    if isinstance(nav, str):
        if not re.match(r"^[a-z][a-z0-9+.-]*://", nav):  # a URL, not a page
            yield nav
    elif isinstance(nav, list):
        for item in nav:
            yield from _nav_pages(item)
    elif isinstance(nav, dict):
        for value in nav.values():
            yield from _nav_pages(value)


def _patterns(setting: str) -> list[str]:
    return [line.strip() for line in setting.splitlines() if line.strip() and not line.strip().startswith("#")]


def _hidden(rel: str) -> bool:
    """Zensical skips dotfiles, dot folders and the top-level templates/ folder."""
    parts = PurePosixPath(rel).parts
    return any(part.startswith(".") for part in parts) or parts[0] == "templates"


def _matches(rel: str, pattern: str) -> bool:
    """A gitignore-style match: `name/` is a folder, a leading `/` anchors to the docs folder."""
    anchored = pattern.startswith("/")
    pattern = pattern.strip("/") if pattern.endswith("/") else pattern.lstrip("/")
    parts = PurePosixPath(rel).parts
    if anchored or "/" in pattern:
        return fnmatch.fnmatch(rel, pattern) or fnmatch.fnmatch(rel, f"{pattern}/*")
    # An unanchored name matches a file or folder at any depth.
    return any(fnmatch.fnmatch(part, pattern) for part in parts)


def make_site(root: Path, pages: list[str]) -> None:
    """A minimal project: index.md and guide.md in the nav, a snippet page, and docs/development/ excluded."""
    (root / "zensical.toml").write_text(
        "[project]\n"
        'nav = [{ "Home" = "index.md" }, { "Guide" = [{ "Start" = "guide.md" }] }, { "Repo" = "https://x.org/" }]\n'
        'exclude_docs = """\ndevelopment/\n"""\n'
        'not_in_nav = """\n/hidden.md\n"""\n',
        encoding="utf-8",
    )
    (root / "docs" / "includes").mkdir(parents=True)
    (root / "docs" / "index.md").write_text('--8<-- "docs/includes/part.md"\n', encoding="utf-8")
    for page in ["guide.md", "includes/part.md", "hidden.md", "development/adr/ADR-001-x.md", *pages]:
        (root / "docs" / page).parent.mkdir(parents=True, exist_ok=True)
        (root / "docs" / page).write_text("# Page\n", encoding="utf-8")


# endregion


# region Public API
def test_docs_pages_all_listed_in_nav() -> None:
    offenders = unpublished_pages(ROOT)
    assert offenders == [], f"{EXPLANATION}\n  " + "\n  ".join(f"docs/{page}" for page in offenders)


@pytest.mark.parametrize("page", ["adr/0001-example.md", "designs/example.md", "agents/notes.md", "extra.md"])
def test_unpublished_pages_unlisted_page_found(tmp_path: Path, page: str) -> None:
    make_site(tmp_path, [page])
    assert unpublished_pages(tmp_path) == [page]


def test_unpublished_pages_listed_included_excluded_pass(tmp_path: Path) -> None:
    # Nav pages (nested too), a snippet-included page, excluded and not_in_nav pages, and dotfiles all pass.
    make_site(tmp_path, [".notes/x.md", "templates/x.md"])
    assert unpublished_pages(tmp_path) == []


# endregion
