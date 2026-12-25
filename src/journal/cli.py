import argparse
from pathlib import Path

from journal.config import (
    FREEWRITE_TEMPLATE_FILE,
    TEMPLATE_FILE,
    get_entries_dir,
)
from journal.editor import open_editor
from journal.entries import create_entry, find_today
from journal.listing import display_entries, filter_by_journal
from journal.models import JournalEntry
from journal.search import search_entries
from journal.selection import pick_entry
from journal.storage import get_all_entries


def _create_and_open(
    journal_type: str,
    template: Path,
    title: str | None,
    tags: list[str] | None = None,
) -> None:
    entry, cursor_line = create_entry(get_entries_dir(journal_type), template, title, tags)
    print(f"Created: {entry}")
    open_editor(entry, cursor_line)


def _pick_and_open(entries: list[JournalEntry]) -> None:
    entry = pick_entry(entries)
    if entry:
        open_editor(entry.path)


def new_entry(args) -> None:
    _create_and_open("daily", TEMPLATE_FILE, args.title)


def today(args) -> None:
    existing = find_today(get_entries_dir("daily"))
    if existing:
        print(f"Opening: {existing}")
        open_editor(existing)
    else:
        _create_and_open("daily", TEMPLATE_FILE, args.title)


def freewrite(args) -> None:
    # Without a topic the title stays "Freewriting" and the list shows the opening words.
    _create_and_open("freewrite", FREEWRITE_TEMPLATE_FILE, args.topic or "Freewriting", args.tag)


def _load(args) -> list[JournalEntry]:
    return filter_by_journal(get_all_entries(), args.type)


def list_entries(args) -> None:
    display_entries(_load(args), limit=None if args.all else args.limit)


def open_entry(args) -> None:
    _pick_and_open(_load(args))


def search(args) -> None:
    results = search_entries(_load(args), args.term)
    if not results:
        print("No matches found.")
        return
    _pick_and_open(results)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="journal",
        description="Personal Markdown journal",
    )
    subparsers = parser.add_subparsers(dest="command")

    # Shared by list/open/search: restrict to one journal.
    type_filter = argparse.ArgumentParser(add_help=False)
    type_group = type_filter.add_mutually_exclusive_group()
    type_group.add_argument("--type", metavar="JOURNAL", help="Only this journal (e.g. daily, freewrite, fw)")
    type_group.add_argument("-f", "--freewrite", dest="type", action="store_const", const="freewrite",
                            help="Only freewrite entries")

    new_parser = subparsers.add_parser("new", help="Create a new journal entry")
    new_parser.add_argument("title", nargs="?", default=None, help="Optional journal title")
    new_parser.set_defaults(func=new_entry)

    today_parser = subparsers.add_parser("today", help="Open today's entry, creating it if needed")
    today_parser.add_argument("title", nargs="?", default=None, help="Title if a new entry is created")
    today_parser.set_defaults(func=today)

    list_parser = subparsers.add_parser("list", parents=[type_filter], help="List journal entries")
    list_parser.add_argument("-n", "--limit", type=int, default=10, help="Number of entries to show (default 10)")
    list_parser.add_argument("-a", "--all", action="store_true", help="Show all entries")
    list_parser.set_defaults(func=list_entries)

    fw_parser = subparsers.add_parser("freewrite", aliases=["fw"], help="Create a free writing entry")
    fw_parser.add_argument("topic", nargs="?", default=None, help="Optional topic, used as the title")
    fw_parser.add_argument("-t", "--tag", action="append", default=None, help="Add a tag (repeatable)")
    fw_parser.set_defaults(func=freewrite)

    subparsers.add_parser("open", parents=[type_filter], help="Open a journal entry").set_defaults(func=open_entry)

    search_parser = subparsers.add_parser("search", parents=[type_filter], help="Search journal entries")
    search_parser.add_argument("term", help="Search term")
    search_parser.set_defaults(func=search)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if hasattr(args, "func"):
        args.func(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
