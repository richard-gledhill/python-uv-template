"""Checks of this template's own wording and history.

A project made from the template deletes this folder (see the clean-up list in README.md): its AGENTS.md, README.md
and CLAUDE.md are its own to change.
"""

from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent.parent
DEV_DOCS = ROOT / "docs" / "development"
# Spelled in two parts so this file doesn't match its own no-reference check.
OLD_PLAN_DIR = "build" + "-plan"
# site/ and .cache/ are the docs build output and Zensical's build cache.
SKIP_DIRS = {".git", ".venv", "site", ".cache", ".idea", ".mypy_cache", ".pytest_cache", ".ruff_cache", "__pycache__"}
# Generated from past commit subjects, so it keeps the old name.
SKIP_FILES = {"CHANGELOG.md"}
TEMPLATES = ["requirements/PRD-template.md", "rfcs/RFC-000-template.md", "adr/ADR-000-template.md"]


@pytest.mark.parametrize("template", TEMPLATES)
def test_dev_docs_template_has_no_jinja_markers(template: str) -> None:
    # A cookiecutter copy would render these markers instead of leaving the template unchanged.
    text = (DEV_DOCS / template).read_text(encoding="utf-8")
    assert "{{" not in text
    assert "{%" not in text


def test_dev_docs_agent_files_not_shipped() -> None:
    # Created later by the agent workflows, not shipped.
    assert not (DEV_DOCS / "plan" / "plan.md").exists()
    assert not (DEV_DOCS / "plan" / "todo.md").exists()


@pytest.mark.parametrize("old_path", ["SPEC.md", "tasks", OLD_PLAN_DIR])
def test_dev_docs_old_layout_absent(old_path: str) -> None:
    assert not (DEV_DOCS / old_path).exists()


def test_claude_md_imports_agents_and_conventions() -> None:
    lines = (ROOT / "CLAUDE.md").read_text(encoding="utf-8").split()
    assert lines == ["@AGENTS.md", "@docs/development/conventions.md"]


def test_agents_md_points_at_conventions_without_copying_them() -> None:
    text = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    assert "Read [`docs/development/conventions.md`](docs/development/conventions.md) before writing code." in text
    assert "reference `docs/development/conventions.md` instead of restating code style" in text
    assert "Don't change `conventions.md` or `constraints.md`" in text
    # The conventions live in one place; a summary copy in AGENTS.md would drift.
    assert "**Module layout**" not in text
    assert "**Module layout**" in (DEV_DOCS / "conventions.md").read_text(encoding="utf-8")


def test_contributing_links_to_conventions() -> None:
    assert "docs/development/conventions.md" in (ROOT / "CONTRIBUTING.md").read_text(encoding="utf-8")


def test_agents_md_documents_dev_docs_paths() -> None:
    text = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    assert "## Development docs location" in text
    assert "`docs/development/plan/SPEC.md`" in text
    assert "`docs/development/plan/archive/<YYYY-MM-feature>/`" in text
    assert "live in `docs/development/requirements/`" in text
    assert "In local mode (the default), each RFC is a `docs/development/rfcs/RFC-NNN-title.md` file" in text
    assert "In tracker mode, the tracker is the single source of truth: don't create or copy RFCs into" in text
    assert "`docs/development/constraints.md`" in text
    assert "You may edit and add the published docs pages" in text


def test_dev_docs_readme_has_ids_section_agents_md_cites() -> None:
    agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    readme = (DEV_DOCS / "README.md").read_text(encoding="utf-8")
    assert 'see "Abbreviations and IDs" in docs/development/README.md' in agents
    assert "## Abbreviations and IDs" in readme
    assert "### IDs" in readme


def test_agents_md_ties_repo_to_its_own_issue_tracking() -> None:
    text = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    assert "## Tracking work" in text
    assert "`issue`, `bugfix` or `rfc`" in text
    if "## Template mode" in text:  # a project made from the template deletes this section
        assert "This repository has no GitHub Project" in text
    assert "### When a GitHub Project is linked to the repository" in text
    assert "set its Status to `Backlog`" in text
    assert "**Backlog vs sprint.**" in text
    assert "Don't set `Done` by hand" in text


def test_readme_does_not_link_to_a_template_fork() -> None:
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "fork" not in text.lower()


def test_repo_has_no_old_plan_dir_references() -> None:
    offenders = []
    for path in ROOT.rglob("*"):
        rel = path.relative_to(ROOT)
        if not path.is_file() or SKIP_DIRS.intersection(rel.parts) or rel.name in SKIP_FILES:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue  # binary file
        if OLD_PLAN_DIR in text.lower():
            offenders.append(rel.as_posix())
    assert offenders == []
