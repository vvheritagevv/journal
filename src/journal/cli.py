import argparse

from journal.config import (
        ENTRIES_DIR, 
        TEMPLATE_FILE,
        FREEWRITE_TEMPLATE_FILE,
        )
from journal.entries import create_entry
from journal.editor import open_editor
from journal.listing import get_entries, display_entries
from journal.search import search_entries
from journal.selection import select_entry

def new_entry(title=None):
    entry = create_entry(
        ENTRIES_DIR,
        TEMPLATE_FILE,
        title,
    )

    print(f"Created: {entry}")
    open_editor(entry)

def list_entries():
    entries = get_entries(ENTRIES_DIR)
    display_entries(entries)

def open_entry():
    entries = get_entries(ENTRIES_DIR)

    if not entries:
        print("No journal entries found.")
        return

    display_entries(entries)

    entry = select_entry(entries)

    if entry:
        open_editor(entry.path)

def search(term):


    entries = get_entries(ENTRIES_DIR)

    results = search_entries(entries, term)

    if not results:
        print("No matches found.")
        return

    display_entries(results)
    entry = select_entry(results)

    if entry:
        open_editor(entry.path)

def freewrite():
    entry = create_entry(
            ENTRIES_DIR,
            FREEWRITE_TEMPLATE_FILE,
            "Freewriting",
            )
    print(f"Created: {entry}")
    open_editor(entry)

def main():
    parser = argparse.ArgumentParser(
        prog="journal",
        description="Personal Markdown journal",
    )

    subparsers = parser.add_subparsers(
        dest="command"
    )

    new_parser = subparsers.add_parser(
            "new",
            help="Create a new journal entry",
            )

    new_parser.add_argument(
            "title",
            nargs="?",
            default=None,
            help="Optional journal title",
            )

    subparsers.add_parser(
        "list",
        help="List journal entries",
    )
    subparsers.add_parser(
            "freewrite",
            help="Create a free writing entry"
            )
    subparsers.add_parser(
            "open",
            help="Open a journal entry",
            )
    search_parser = subparsers.add_parser(
        "search",
        help="Search journal entries",
    )

    search_parser.add_argument(
        "term",
        help="Search term",
    )


    args = parser.parse_args()

    if args.command == "new":
        new_entry(args.title)
    
    elif args.command == "list":
        list_entries()
    elif args.command == "freewrite":
        freewrite()
    elif args.command == "open":
        open_entry()
    elif args.command == "search":
        search(args.term)

    else:
        parser.print_help()

if __name__ == "__main__":
    main()
