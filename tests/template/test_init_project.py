"""Tests for init_project.py, run on a copy of the template in a temporary Git repository."""

import importlib.util
import shutil
import subprocess
import tomllib
from pathlib import Path
from types import ModuleType

import pytest

ROOT = Path(__file__).parent.parent.parent
ARGS = ["my-project", "--author", 'Jane "JD" Doe', "--owner", "janedoe"]


# region Test helpers
def git(root: Path, *args: str, check: bool = True) -> str:
    result = subprocess.run(  # noqa: S603 - fixed git commands in a temporary repository
        ["git", "-c", "user.name=Test", "-c", "user.email=test@example.com", *args],  # noqa: S607
        cwd=root,
        capture_output=True,
        text=True,
        check=check,
    )
    return result.stdout


def copy_template(destination: Path) -> Path:
    """A committed copy of the template's tracked files in a new Git repository."""
    tracked = subprocess.run(
        ["git", "ls-files", "-co", "--exclude-standard"],  # noqa: S607
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.splitlines()
    for rel in tracked:
        if (ROOT / rel).is_file():
            (destination / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / rel, destination / rel)
    git(destination, "init", "-q")
    git(destination, "add", "--all")
    git(destination, "commit", "-q", "-m", "template")
    return destination


def load_script(root: Path, monkeypatch: pytest.MonkeyPatch) -> ModuleType:
    """The copy's init_project.py as a module, with `uv lock` faked so the tests don't resolve dependencies."""
    spec = importlib.util.spec_from_file_location("init_project", root / "init_project.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    monkeypatch.setattr(module, "_uv_lock", lambda _root: None)
    return module


def answer_with(module: ModuleType, monkeypatch: pytest.MonkeyPatch, *answers: str) -> list[str]:
    """Run `module` as if in a terminal, typing `answers` in turn; returns the questions it asked."""
    asked: list[str] = []
    replies = iter(answers)

    def fake_input(question: str) -> str:
        asked.append(question)
        return next(replies)

    monkeypatch.setattr(module, "_interactive", lambda: True)
    monkeypatch.setattr("builtins.input", fake_input)
    return asked


def run_init(root: Path, monkeypatch: pytest.MonkeyPatch, *args: str) -> int:
    return load_script(root, monkeypatch).main([*ARGS, *args])


@pytest.fixture
def initialised(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    root = copy_template(tmp_path)
    assert run_init(root, monkeypatch, "--email", "jane@example.com") == 0
    return root


# endregion


# region Public API
def test_init_renames_package_and_replaces_template_names(initialised: Path) -> None:
    assert (initialised / "src" / "my_project").is_dir()
    assert not (initialised / "src" / "python_uv_template").exists()
    git(initialised, "add", "--all")
    patterns = ["python[-_]uv[-_]template", "gled[h]ill", "template[-]mode"]
    # uv lock is faked in these tests, so uv.lock still names the template.
    leftovers = git(
        initialised, "grep", "-n", "-i", *(a for p in patterns for a in ("-e", p)), "--", ":!uv.lock", check=False
    )
    assert leftovers == ""


def test_init_replaces_names_inside_package(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = copy_template(tmp_path)
    module = root / "src" / "python_uv_template" / "bar.py"
    module.write_text('"""Part of python-uv-template."""\n\nfrom python_uv_template.foo import foo\n', encoding="utf-8")
    git(root, "add", "--all")
    git(root, "commit", "-q", "-m", "bar")
    assert run_init(root, monkeypatch) == 0
    text = (root / "src" / "my_project" / "bar.py").read_text(encoding="utf-8")
    assert text == '"""Part of my-project."""\n\nfrom my_project.foo import foo\n'


def test_init_sets_project_metadata(initialised: Path) -> None:
    pyproject = tomllib.loads((initialised / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    assert pyproject["name"] == "my-project"
    assert pyproject["version"] == "0.1.0"
    assert pyproject["authors"] == [{"name": 'Jane "JD" Doe', "email": "jane@example.com"}]
    assert pyproject["urls"]["Repository"] == "https://github.com/janedoe/my-project"
    assert "Private :: Do Not Upload" in pyproject["classifiers"]
    site = tomllib.loads((initialised / "zensical.toml").read_text(encoding="utf-8"))["project"]
    assert site["site_author"] == 'Jane "JD" Doe'
    assert site["copyright"] == 'Maintained by <a href="https://github.com/janedoe">Jane "JD" Doe</a>.'
    assert 'Jane "JD" Doe' in (initialised / "LICENSE").read_text(encoding="utf-8")


def test_init_removes_template_only_parts(initialised: Path) -> None:
    assert not (initialised / "init_project.py").exists()
    assert not (initialised / "tests" / "template").exists()
    assert "init:" not in (initialised / "Makefile").read_text(encoding="utf-8")
    agents = (initialised / "AGENTS.md").read_text(encoding="utf-8")
    assert "## Template mode" not in agents
    assert "This repository is tied only to the `my-project` project." in agents
    how_to_use = (initialised / "docs" / "how-to-use.md").read_text(encoding="utf-8")
    assert "## Start a new project from the template" not in how_to_use
    assert "#start-a-new-project-from-the-template" not in how_to_use
    assert "init_project" not in how_to_use
    assert not how_to_use.endswith("\n\n")
    assert "## Set up the GitHub repository" in how_to_use
    assert (initialised / "CHANGELOG.md").read_text(encoding="utf-8").count("## ") == 0


def test_init_writes_project_readme(initialised: Path) -> None:
    readme = (initialised / "README.md").read_text(encoding="utf-8")
    assert readme.startswith("# my-project\n")
    assert "https://github.com/janedoe/my-project.git" in readme
    assert "https://janedoe.github.io/my-project/how-to-use/" in readme


def test_init_publish_removes_private_classifier(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = copy_template(tmp_path)
    assert run_init(root, monkeypatch, "--publish") == 0
    pyproject = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    assert "Private :: Do Not Upload" not in pyproject["classifiers"]
    assert pyproject["authors"] == [{"name": 'Jane "JD" Doe'}]


def test_init_dirty_tree_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = copy_template(tmp_path)
    (root / "notes.txt").write_text("x", encoding="utf-8")
    assert run_init(root, monkeypatch) == 1
    assert (root / "src" / "python_uv_template").is_dir()


def test_init_already_initialised_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = copy_template(tmp_path)
    script = load_script(root, monkeypatch)
    agents = root / "AGENTS.md"
    agents.write_text(agents.read_text(encoding="utf-8").replace("## Template mode", "## Mode"), encoding="utf-8")
    git(root, "commit", "-q", "-am", "initialised")
    assert script.main(ARGS) == 1


@pytest.mark.parametrize("name", ["My-Project", "my_project", "project-", "my--project"])
def test_init_invalid_name_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, name: str) -> None:
    root = copy_template(tmp_path)
    assert load_script(root, monkeypatch).main([name, *ARGS[1:]]) == 1


@pytest.mark.parametrize(
    ("name", "cause"),
    [
        ("class", "Python keyword"),
        ("json", "standard-library module"),
        ("concurrent", "standard-library module"),
        ("tests", "repository's own folders"),
        ("src", "repository's own folders"),
        ("docs", "repository's own folders"),
    ],
)
def test_init_reserved_name_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], name: str, cause: str
) -> None:
    root = copy_template(tmp_path)
    assert load_script(root, monkeypatch).main([name, *ARGS[1:]]) == 1
    error = capsys.readouterr().err
    assert f"{name!r} isn't a valid name" in error
    assert cause in error
    assert git(root, "status", "--porcelain") == ""


# endregion


# region Prompts
def test_init_prompts_defaults_from_git(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = copy_template(tmp_path)
    git(root, "remote", "add", "origin", "git@github.com:janedoe/My_Project.git")
    git(root, "config", "user.name", "Jane Doe")
    script = load_script(root, monkeypatch)
    # Enter accepts each default: name, author, owner, no email, not published, go ahead.
    asked = answer_with(script, monkeypatch, "", "", "", "", "", "")
    assert script.main([]) == 0
    assert asked[0] == "Project name (lowercase, hyphens) [my-project]: "
    assert asked[1] == "Author [Jane Doe]: "
    assert asked[2] == "GitHub user or organisation [janedoe]: "
    pyproject = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    assert pyproject["name"] == "my-project"
    assert pyproject["authors"] == [{"name": "Jane Doe"}]
    assert "Private :: Do Not Upload" in pyproject["classifiers"]


def test_init_prompts_only_missing_values(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = copy_template(tmp_path)
    script = load_script(root, monkeypatch)
    # An invalid name is asked again; email and publish are asked because they weren't given.
    asked = answer_with(script, monkeypatch, "My Project!", "my-project", "jane@example.com", "y", "y")
    assert script.main(["--author", "Jane Doe", "--owner", "janedoe"]) == 0
    assert [q.split(" [")[0].split(":")[0] for q in asked] == [
        "Project name (lowercase, hyphens)",
        "Project name (lowercase, hyphens)",
        "Email for pyproject.toml (optional, Enter to leave out)",
        "Will the package be published to PyPI?",
        "Go ahead?",
    ]
    pyproject = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    assert pyproject["authors"] == [{"name": "Jane Doe", "email": "jane@example.com"}]
    assert "Private :: Do Not Upload" not in pyproject["classifiers"]


def test_init_prompts_reserved_name_asked_again(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = copy_template(tmp_path)
    # A repository called json isn't suggested as the default either.
    git(root, "remote", "add", "origin", "https://github.com/janedoe/json.git")
    script = load_script(root, monkeypatch)
    asked = answer_with(script, monkeypatch, "json", "my-project", "Jane Doe", "", "", "", "n")
    assert script.main([]) == 1
    assert "[json]" not in asked[0]
    assert asked[1].startswith("Project name")
    assert asked[2].startswith("Author")


def test_init_prompts_declined_changes_nothing(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = copy_template(tmp_path)
    script = load_script(root, monkeypatch)
    answer_with(script, monkeypatch, "my-project", "Jane Doe", "janedoe", "", "", "n")
    assert script.main([]) == 1
    assert git(root, "status", "--porcelain") == ""


def test_init_prompts_after_repo_checks(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = copy_template(tmp_path)
    (root / "notes.txt").write_text("x", encoding="utf-8")
    script = load_script(root, monkeypatch)
    asked = answer_with(script, monkeypatch)
    assert script.main([]) == 1
    assert asked == []


def test_init_missing_values_without_terminal_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = copy_template(tmp_path)
    script = load_script(root, monkeypatch)
    monkeypatch.setattr(script, "_interactive", lambda: False)
    with pytest.raises(SystemExit) as exit_info:
        script.main(["my-project"])
    assert exit_info.value.code == 2
    assert git(root, "status", "--porcelain") == ""


def test_init_prompts_input_ends_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = copy_template(tmp_path)
    script = load_script(root, monkeypatch)
    # Windows reports NUL as a terminal, so input() can hit end of file at once.
    monkeypatch.setattr(script, "_interactive", lambda: True)
    monkeypatch.setattr("builtins.input", lambda _question: (_ for _ in ()).throw(EOFError))
    assert script.main(["my-project"]) == 1
    assert git(root, "status", "--porcelain") == ""


# endregion
