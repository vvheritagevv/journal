from pathlib import Path

from journal.models import JournalEntry
from journal.markdown import get_title
from journal.metadata import get_tags


def find_entries(entries_dir: Path) -> list[Path]:
    return sorted(
        entries_dir.rglob("*.md"),
        reverse=True,
    )


def parse_entry(path: Path) -> JournalEntry:
    parts = path.stem

    time = f"{parts[:2]}:{parts[2:4]}"

    date = (
        path.parent.parent.parent.name
        + "-"
        + path.parent.parent.name
        + "-"
        + path.parent.name
    )

    title = "Untitled"

    for line in path.read_text().splitlines():
        if line.startswith("# "):
            title = line[2:]
            break

    return JournalEntry(
        path=path,
        date=date,
        time=time,
        title=title,
    )


def get_entries(entries_dir: Path) -> list[JournalEntry]:
    return [
        parse_entry(path)
        for path in find_entries(entries_dir)
    ]

def display_entries(entries: list[JournalEntry]) -> None:
    if not entries:
        print("No journal entries found.")
        return

    print("Journal Entries")
    print("=" * 15)
    print()



    for index, entry in enumerate(entries, start=1):

        tags = get_tags(entry.path)

        tag_text = ""
        if tags:
            tag_text = " [" + ", ".join(tags) +"]"

        print(
            f"{index:>2}. "
            f"{entry.date} "
            f"{entry.time}  "
            f"{entry.title}"
            f"{tag_text}"
        )
