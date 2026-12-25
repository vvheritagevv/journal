import argparse
from pathlib import Path

from journal.config import (
    FREEWRITE_TEMPLATE_FILE,
    TEMPLATE_FILE,
    get_entries_dir,
)
from journal.editor import open_editor
from journal.entries import create_entry
from journal.listing import display_entries
from journal.models import JournalEntry
from journal.search import search_entries
from journal.selection import select_entry
from journal.storage import get_all_entries


def _create_and_open(journal_type: str, template: Path, title: str | None) -> None:
    entry, cursor_line = create_entry(get_entries_dir(journal_type), template, title)
    print(f"Created: {entry}")
    open_editor(entry, cursor_line)


def _pick_and_open(entries: list[JournalEntry]) -> None:
    display_entries(entries)
    entry = select_entry(entries)
    if entry:
        open_editor(entry.path)


def new_entry(args) -> None:
    _create_and_open("daily", TEMPLATE_FILE, args.title)


def freewrite(args) -> None:
    _create_and_open("freewrite", FREEWRITE_TEMPLATE_FILE, "Freewriting")


def list_entries(args) -> None:
    display_entries(get_all_entries())


def open_entry(args) -> None:
    _pick_and_open(get_all_entries())


def search(args) -> None:
    results = search_entries(get_all_entries(), args.term)
    if not results:
        print("No matches found.")
        return
    _pick_and_open(results)


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="journal",
        description="Personal Markdown journal",
    )
    subparsers = parser.add_subparsers(dest="command")

    new_parser = subparsers.add_parser("new", help="Create a new journal entry")
    new_parser.add_argument("title", nargs="?", default=None, help="Optional journal title")
    new_parser.set_defaults(func=new_entry)

    subparsers.add_parser("list", help="List journal entries").set_defaults(func=list_entries)
    subparsers.add_parser("freewrite", help="Create a free writing entry").set_defaults(func=freewrite)
    subparsers.add_parser("open", help="Open a journal entry").set_defaults(func=open_entry)

    search_parser = subparsers.add_parser("search", help="Search journal entries")
    search_parser.add_argument("term", help="Search term")
    search_parser.set_defaults(func=search)

    args = parser.parse_args()

    if hasattr(args, "func"):
        args.func(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
