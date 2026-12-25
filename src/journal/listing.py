from pathlib import Path

from journal.markdown import get_title
from journal.metadata import get_tags
from journal.models import JournalEntry


def find_entries(entries_dir: Path) -> list[Path]:
    return list(entries_dir.rglob("*.md"))


def parse_entry(path: Path) -> JournalEntry:
    # Read each file exactly once; everything else works from this text.
    text = path.read_text()
    stem = path.stem
    day, month, year = path.parent, path.parent.parent, path.parent.parent.parent

    return JournalEntry(
        path=path,
        date=f"{year.name}-{month.name}-{day.name}",
        time=f"{stem[:2]}:{stem[2:4]}",
        title=get_title(text),
        tags=get_tags(text),
        text=text,
    )


def get_entries(entries_dir: Path) -> list[JournalEntry]:
    return [parse_entry(path) for path in find_entries(entries_dir)]


def display_entries(entries: list[JournalEntry]) -> None:
    if not entries:
        print("No journal entries found.")
        return

    print("Journal Entries")
    print("=" * 15)
    print()

    for index, entry in enumerate(entries, start=1):
        tag_text = f" [{', '.join(entry.tags)}]" if entry.tags else ""
        print(f"{index:>2}. {entry.date} {entry.time}  {entry.title}{tag_text}")
