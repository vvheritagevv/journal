import argparse

from journal.config import ENTRIES_DIR, TEMPLATE_FILE
from journal.entries import create_entry
from journal.editor import open_editor


def new_entry():
    entry = create_entry(
        ENTRIES_DIR,
        TEMPLATE_FILE,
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

    subparsers.add_parser(
        "new",
        help="Create a new journal entry",
    )

    args = parser.parse_args()

    if args.command == "new":
        new_entry()
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
