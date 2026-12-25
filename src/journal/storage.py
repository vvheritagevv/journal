from pathlib import Path

from journal.config import get_config
from journal.listing import get_entries
from journal.models import JournalEntry


def get_journal_dirs(root: Path | None = None) -> list[Path]:
    root = root or get_config().journal_root
    if not root.exists():
        return []

    return [
        path
        for path in root.iterdir()
        if path.is_dir() and not path.name.startswith(".")
    ]


def get_all_entries(root: Path | None = None) -> list[JournalEntry]:
    entries = [
        entry
        for journal_dir in get_journal_dirs(root)
        for entry in get_entries(journal_dir)
    ]

    # Newest first across all journals (stem is HHMMSS, so seconds break ties).
    entries.sort(key=lambda e: (e.date, e.path.stem), reverse=True)
    return entries
