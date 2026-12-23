"""Checks every project made from the template keeps: the development-docs layout, the docs build and the hook."""

import json
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
DEV_DOCS = ROOT / "docs" / "development"
SUBFOLDERS = ["requirements", "plan", "plan/archive", "rfcs", "adr", "architecture", "testing", "operations"]
TEMPLATES = ["requirements/PRD-template.md", "rfcs/RFC-000-template.md", "adr/ADR-000-template.md"]
# Fill-in text the project owner replaces once (see the clean-up list in README.md). Spelled in two parts so this
# file doesn't match its own check.
PLACEHOLDER = "<placeholder" + ":"
# site/ and .cache/ are the docs build output and Zensical's build cache.
SKIP_DIRS = {".git", ".venv", "site", ".cache", ".idea", ".mypy_cache", ".pytest_cache", ".ruff_cache", "__pycache__"}


def test_dev_docs_index_readme_exists() -> None:
    assert (DEV_DOCS / "README.md").is_file()


@pytest.mark.parametrize("folder", SUBFOLDERS)
def test_dev_docs_subfolder_readme_exists(folder: str) -> None:
    assert (DEV_DOCS / folder / "README.md").is_file()


@pytest.mark.parametrize("template", TEMPLATES)
def test_dev_docs_template_exists(template: str) -> None:
    assert (DEV_DOCS / template).is_file()


def test_docs_site_excludes_development_folder() -> None:
    with (ROOT / "zensical.toml").open("rb") as f:
        project = tomllib.load(f)["project"]
    assert "development/" in project["exclude_docs"].split()


def test_adr_dir_points_at_adr_folder() -> None:
    assert (ROOT / ".adr-dir").read_text(encoding="utf-8").strip() == "docs/development/adr"


def test_conventions_md_exists() -> None:
    assert (DEV_DOCS / "conventions.md").is_file()


def test_constraints_md_exists() -> None:
    assert (DEV_DOCS / "constraints.md").is_file()


def test_hook_settings_register_guard_script() -> None:
    settings = json.loads((ROOT / ".claude" / "settings.json").read_text(encoding="utf-8"))
    (entry,) = settings["hooks"]["PreToolUse"]
    assert entry["matcher"] == "Write|Edit|MultiEdit"
    assert "guard_docs.py" in entry["hooks"][0]["command"]
    assert (ROOT / ".claude" / "hooks" / "guard_docs.py").is_file()


@pytest.mark.skipif(
    "## Template mode" in (ROOT / "AGENTS.md").read_text(encoding="utf-8"),
    reason="the template itself keeps its placeholders",
)
def test_repo_has_no_unfilled_placeholders() -> None:
    offenders = []
    for path in ROOT.rglob("*"):
        rel = path.relative_to(ROOT)
        if not path.is_file() or SKIP_DIRS.intersection(rel.parts):
            continue
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except UnicodeDecodeError:
            continue  # binary file
        offenders += [f"{rel.as_posix()}:{n}" for n, line in enumerate(lines, 1) if PLACEHOLDER in line]
    # The whole list goes in the message: pytest shortens a long list it compares.
    assert not offenders, "Fill in or delete these placeholders:\n" + "\n".join(offenders)
