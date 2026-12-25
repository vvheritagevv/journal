from importlib.resources import files
from pathlib import Path


CONFIG_DIR = Path.home() / ".config" / "journal"
CONFIG_FILE = CONFIG_DIR / "config.toml"

DEFAULT_JOURNAL_ROOT = Path.home() / "Journals"

# Templates ship inside the package, so they're found however it's installed.
# A file of the same name in ~/.config/journal/templates/ overrides the built-in one.
BUILTIN_TEMPLATES = files("journal") / "templates"
USER_TEMPLATES = CONFIG_DIR / "templates"


def get_template(name: str):
    user_template = USER_TEMPLATES / name
    if user_template.is_file():
        return user_template
    return BUILTIN_TEMPLATES / name


TEMPLATE_FILE = get_template("daily.md")
FREEWRITE_TEMPLATE_FILE = get_template("freewrite.md")


def get_entries_dir(journal_type: str) -> Path:
    return DEFAULT_JOURNAL_ROOT / journal_type
