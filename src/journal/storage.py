from pathlib import Path

from journal.config import DEFAULT_JOURNAL_ROOT
from journal.listing import get_entries
from journal.models import JournalEntry


def get_journal_dirs() -> list[Path]:
    if not DEFAULT_JOURNAL_ROOT.exists():
        return []

    return [
        path
        for path in DEFAULT_JOURNAL_ROOT.iterdir()
        if path.is_dir() and not path.name.startswith(".")
    ]


def get_all_entries() -> list[JournalEntry]:
    entries = [
        entry
        for journal_dir in get_journal_dirs()
        for entry in get_entries(journal_dir)
    ]

    # Newest first across all journals (stem is HHMMSS, so seconds break ties).
    entries.sort(key=lambda e: (e.date, e.path.stem), reverse=True)
    return entries
