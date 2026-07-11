import argparse

from journal.config import ENTRIES_DIR, TEMPLATE_FILE
from journal.entries import create_entry
from journal.editor import open_editor
from journal.listing import get_entries, display_entries
from journal.search import search_entries

def new_entry():
    entry = create_entry(
        ENTRIES_DIR,
        TEMPLATE_FILE,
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

    choice = input("\nSelect entry: ")

    try:
        index = int(choice) - 1
    except ValueError:
        print("Please enter a number.")
        return

    if index < 0 or index >= len(entries):
        print("Invalid selection.")
        return

    open_editor(entries[index].path)

def search(term):


    entries = get_entries(ENTRIES_DIR)

    results = search_entries(entries, term)

    if not results:
        print("No matches found.")
        return

    display_entries(results)

def main():
    parser = argparse.ArgumentParser(
        prog="journal",
        description="Personal Markdown journal",
    )

    subparsers = parser.add_subparsers(
        dest="command"
    )

    subparsers.add_parser(
        "new",
        help="Create a new journal entry",
    )
    subparsers.add_parser(
        "list",
        help="List journal entries",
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
        new_entry()
    
    elif args.command == "list":
        list_entries()

    elif args.command == "open":
        open_entry()
    elif args.command == "search":
        search(args.term)

    else:
        parser.print_help()

if __name__ == "__main__":
    main()
