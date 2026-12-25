from collections import Counter
from pathlib import Path

from journal.markdown import display_title
from journal.metadata import get_tags
from journal.models import JournalEntry


def find_entries(entries_dir: Path) -> list[Path]:
    return list(entries_dir.rglob("*.md"))


def parse_entry(path: Path) -> JournalEntry:
    # Read each file exactly once; everything else works from this text.
    text = path.read_text()
    stem = path.stem
    # Layout: <journal>/<YYYY>/<MM>/<DD>/<HHMMSS>.md
    day, month, year, journal = path.parents[0], path.parents[1], path.parents[2], path.parents[3]

    return JournalEntry(
        path=path,
        date=f"{year.name}-{month.name}-{day.name}",
        time=f"{stem[:2]}:{stem[2:4]}",
        title=display_title(text),
        tags=get_tags(text),
        text=text,
        journal=journal.name,
    )


def get_entries(entries_dir: Path) -> list[JournalEntry]:
    return [parse_entry(path) for path in find_entries(entries_dir)]


# Short labels for the list; other journal names are shown as-is.
JOURNAL_LABELS = {"daily": "daily", "freewrite": "fw"}
JOURNAL_ALIASES = {label: name for name, label in JOURNAL_LABELS.items()}


def format_entry(entry: JournalEntry) -> str:
    label = JOURNAL_LABELS.get(entry.journal, entry.journal)
    tag_text = f" [{', '.join(entry.tags)}]" if entry.tags else ""
    return f"{entry.date} {entry.time}  {label:<5}  {entry.title}{tag_text}"


def filter_by_journal(entries: list[JournalEntry], journal: str | None) -> list[JournalEntry]:
    """Keep entries from one journal; accepts full names or labels ("fw")."""
    if not journal:
        return entries
    name = JOURNAL_ALIASES.get(journal, journal)
    return [entry for entry in entries if entry.journal == name]


def filter_by_tags(entries: list[JournalEntry], tags: list[str] | None) -> list[JournalEntry]:
    """Keep entries that have every one of the given tags (case-insensitive)."""
    if not tags:
        return entries
    wanted = {tag.lower() for tag in tags}
    return [entry for entry in entries if wanted <= {tag.lower() for tag in entry.tags}]


def tag_counts(entries: list[JournalEntry]) -> list[tuple[str, int]]:
    """Every tag with the number of entries using it, most used first."""
    counts = Counter(tag.lower() for entry in entries for tag in set(entry.tags))
    return sorted(counts.items(), key=lambda item: (-item[1], item[0]))


def display_entries(entries: list[JournalEntry], limit: int | None = None) -> None:
    if not entries:
        print("No journal entries found.")
        return

    shown = entries[:limit] if limit else entries

    print("Journal Entries")
    print("=" * 15)
    print()

    for index, entry in enumerate(shown, start=1):
        print(f"{index:>2}. {format_entry(entry)}")

    if len(shown) < len(entries):
        print(f"\nShowing {len(shown)} of {len(entries)}. Use -n N or --all to see more.")
