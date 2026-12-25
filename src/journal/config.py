"""User configuration, read from ~/.config/journal/config.toml (all settings optional)."""

import os
import sys
import tomllib
from dataclasses import dataclass, field
from functools import cache
from importlib.resources import files
from importlib.resources.abc import Traversable
from pathlib import Path

CONFIG_DIR = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / "journal"
CONFIG_FILE = CONFIG_DIR / "config.toml"

# Templates ship inside the package. A file of the same name in
# ~/.config/journal/templates/ overrides the built-in one.
BUILTIN_TEMPLATES = files("journal") / "templates"
USER_TEMPLATES = CONFIG_DIR / "templates"

DEFAULT_CONFIG_TEXT = """\
# Journal configuration. Every setting is optional; uncomment to change it.

# Where journals are stored. Each journal is a subfolder (daily, freewrite, ...).
# journal_root = "~/Journals"

# Editor command. Overrides $VISUAL and $EDITOR. Arguments are allowed.
# editor = "nvim"

# Template for `journal new` and `journal today`: a name looked up in
# ~/.config/journal/templates/ and then the built-in templates, or a file path.
# default_template = "daily"

# How many entries `journal list` shows (0 = all).
# list_limit = 10
"""


class ConfigError(Exception):
    pass


@dataclass(frozen=True)
class Config:
    journal_root: Path = field(default_factory=lambda: Path.home() / "Journals")
    editor: str | None = None
    default_template: str = "daily"
    list_limit: int = 10


def _require(data: dict, key: str, kind: type, source: Path):
    value = data[key]
    # bool is a subclass of int; don't accept `list_limit = true`.
    if not isinstance(value, kind) or isinstance(value, bool):
        kind_name = {str: "text string", int: "whole number"}.get(kind, kind.__name__)
        raise ConfigError(f"{source}: '{key}' must be a {kind_name}, got {value!r}")
    return value


def parse_config(data: dict, source: Path = CONFIG_FILE) -> Config:
    known = {"journal_root", "editor", "default_template", "list_limit"}
    for key in sorted(set(data) - known):
        print(f"journal: ignoring unknown setting '{key}' in {source}", file=sys.stderr)

    settings = {}

    if "journal_root" in data:
        settings["journal_root"] = Path(_require(data, "journal_root", str, source)).expanduser()

    if "editor" in data:
        settings["editor"] = _require(data, "editor", str, source).strip() or None

    if "default_template" in data:
        template = _require(data, "default_template", str, source).strip()
        if not template:
            raise ConfigError(f"{source}: 'default_template' must not be empty")
        settings["default_template"] = template

    if "list_limit" in data:
        limit = _require(data, "list_limit", int, source)
        if limit < 0:
            raise ConfigError(f"{source}: 'list_limit' must be 0 or more, got {limit}")
        settings["list_limit"] = limit

    return Config(**settings)


def load_config(path: Path = CONFIG_FILE) -> Config:
    if not path.is_file():
        return Config()

    try:
        data = tomllib.loads(path.read_text())
    except tomllib.TOMLDecodeError as error:
        raise ConfigError(f"{path}: {error}") from None

    return parse_config(data, path)


@cache
def get_config() -> Config:
    return load_config()


def get_template(name: str) -> Path | Traversable:
    """Resolve a template name ("daily", "freewrite.md") or path to a file."""
    if "/" in name or name.startswith("~"):
        path = Path(name).expanduser()
        if not path.is_file():
            raise ConfigError(f"template file not found: {path}")
        return path

    filename = name if name.endswith(".md") else f"{name}.md"
    for candidate in (USER_TEMPLATES / filename, BUILTIN_TEMPLATES / filename):
        if candidate.is_file():
            return candidate

    raise ConfigError(
        f"template '{name}' not found in {USER_TEMPLATES} or the built-in templates"
    )


def get_entries_dir(journal_type: str) -> Path:
    return get_config().journal_root / journal_type


def init_config(path: Path = CONFIG_FILE) -> bool:
    """Write a commented starter config. Returns False if one already exists."""
    if path.exists():
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(DEFAULT_CONFIG_TEXT)
    return True
