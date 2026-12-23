"""Claude Code PreToolUse hook: keep development docs under docs/development/.

Reads the tool call as JSON on stdin. Exit 2 (with a message on stderr) blocks the write and tells the
agent what to do instead; exit 0 allows it. It fails closed: a payload that isn't JSON or has no
tool_input.file_path is blocked too, since Claude Code lets a write through on any other exit code, and so is
every write while guard_docs.toml is missing or invalid.
Where files are redirected, and which folders are protected, is set in guard_docs.toml next to this file, with a
preset for each agent skill set. Edits to the published docs content and zensical.toml are allowed.
conventions.md and constraints.md ship with the project and are always protected: only the owner changes them.
Shell-command edits (mv, sed) are not seen by this hook.
"""

import json
import os
import sys
import tomllib
from pathlib import Path
from typing import NoReturn

CONFIG = Path(__file__).with_name("guard_docs.toml")
PROTECTED = ("docs/development/conventions.md", "docs/development/constraints.md")


def block(message: str) -> NoReturn:
    print(f"Blocked: {message}", file=sys.stderr)
    sys.exit(2)


def load_config() -> tuple[dict[str, str], dict[str, str], tuple[str, ...]]:
    """The redirects, prefix redirects and protected directories from guard_docs.toml, lowercased."""
    try:
        with CONFIG.open("rb") as f:
            config = tomllib.load(f)
        redirects = {k.lower(): v for k, v in config.get("redirects", {}).items()}
        prefix_redirects = {k.lower(): v for k, v in config.get("prefix_redirects", {}).items()}
        protected_dirs = tuple(d.lower() for d in config.get("protected_dirs", []))
    except (OSError, ValueError, AttributeError, TypeError) as error:  # missing, not TOML, or the wrong shape
        block(f"the guard_docs.py hook can't read {CONFIG.name} ({error}). Fix the file, or ask the user to.")
    return redirects, prefix_redirects, protected_dirs


try:
    data = json.load(sys.stdin)
except ValueError as error:  # json.JSONDecodeError and UnicodeDecodeError are both ValueErrors
    data, reason = None, f"stdin is not valid JSON ({error})"
else:
    reason = "the payload has no tool_input.file_path string"
tool_input = data.get("tool_input") if isinstance(data, dict) else None
path = tool_input.get("file_path") if isinstance(tool_input, dict) else None
if not isinstance(path, str) or not path:
    # Fail closed: only exit code 2 blocks the write, so an unreadable payload must not let it through.
    block(f"the guard_docs.py hook can't check this write: {reason}.")

root = Path(os.environ.get("CLAUDE_PROJECT_DIR", data.get("cwd", "."))).resolve()
resolved = (root / path).resolve()
try:
    written = resolved.relative_to(root).as_posix()
except ValueError:
    sys.exit(0)  # outside the repo
rel = written.lower()

redirects, prefix_redirects, protected_dirs = load_config()

if (rel in PROTECTED and resolved.exists()) or (rel.startswith(protected_dirs) and resolved.is_file()):
    block(
        f"{rel} is protected (see AGENTS.md). Don't edit it to match your code. "
        "Describe the change you think is needed in your summary and ask the user to make or approve it."
    )

target = redirects.get(rel) or next(
    # Name the whole file, in the case it was written in, not just the folder.
    (t + written[len(prefix) :] for prefix, t in prefix_redirects.items() if rel.startswith(prefix)),
    None,
)
if target:
    block(f"{rel} is not a development docs path (see AGENTS.md). Write {target} instead.")
