import argparse
import sys
from pathlib import Path

from journal import __version__
from journal.config import (
    CONFIG_FILE,
    ConfigError,
    get_config,
    get_entries_dir,
    get_template,
    init_config,
)
from journal.editor import open_editor, resolve_editor
from journal.entries import create_entry, find_today
from journal.listing import display_entries, filter_by_journal, filter_by_tags, tag_counts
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


def _pick_and_open(entries: list[JournalEntry], query: list[str] | None = None) -> None:
    entry = pick_entry(entries, query)
    if entry:
        open_editor(entry.path)


def new_entry(args) -> None:
    _create_and_open("daily", get_template(get_config().default_template), args.title, args.tag)


def today(args) -> None:
    existing = find_today(get_entries_dir("daily"))
    if existing:
        print(f"Opening: {existing}")
        open_editor(existing)
    else:
        _create_and_open("daily", get_template(get_config().default_template), args.title, args.tag)


def freewrite(args) -> None:
    # Without a topic the title stays "Freewriting" and the list shows the opening words.
    _create_and_open("freewrite", get_template("freewrite"), args.topic or "Freewriting", args.tag)


def _load(args) -> list[JournalEntry]:
    entries = filter_by_journal(get_all_entries(), args.type)
    return filter_by_tags(entries, getattr(args, "filter_tags", None))


def list_entries(args) -> None:
    limit = args.limit if args.limit is not None else get_config().list_limit
    display_entries(_load(args), limit=None if args.all else limit)


def open_entry(args) -> None:
    _pick_and_open(_load(args), args.query)


def search(args) -> None:
    results = search_entries(_load(args), args.terms)
    if not results:
        print("No matches found.")
        return
    _pick_and_open(results)


def list_tags(args) -> None:
    counts = tag_counts(_load(args))
    if not counts:
        print("No tags found.")
        return
    width = max(len(tag) for tag, _ in counts)
    for tag, count in counts:
        print(f"{tag:<{width}}  {count:>3}")


def show_config(args) -> None:
    if args.init:
        if init_config():
            print(f"Created {CONFIG_FILE}")
        else:
            print(f"{CONFIG_FILE} already exists; not overwriting it.")
        return

    config = get_config()
    status = "" if CONFIG_FILE.is_file() else "  (not found, using defaults)"
    editor, editor_source = resolve_editor()

    print(f"Config file: {CONFIG_FILE}{status}")
    print()
    print(f"journal_root     = {config.journal_root}")
    print(f"editor           = {editor}  ({editor_source})")
    print(f"default_template = {config.default_template}  ({get_template(config.default_template)})")
    print(f"list_limit       = {config.list_limit}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="journal",
        description="Personal Markdown journal",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    subparsers = parser.add_subparsers(dest="command")

    # Shared by list/open/search: restrict to one journal.
    type_filter = argparse.ArgumentParser(add_help=False)
    type_group = type_filter.add_mutually_exclusive_group()
    type_group.add_argument("--type", metavar="JOURNAL", help="Only this journal (e.g. daily, freewrite, fw)")
    type_group.add_argument("-f", "--freewrite", dest="type", action="store_const", const="freewrite",
                            help="Only freewrite entries")

    # Shared by list/open/search: restrict to entries with these tags.
    tag_filter = argparse.ArgumentParser(add_help=False)
    tag_filter.add_argument("-t", "--tag", dest="filter_tags", action="append", metavar="TAG",
                            help="Only entries with this tag (repeatable; all must match)")

    def add_tags_option(subparser):
        subparser.add_argument("-t", "--tag", action="append", default=None, help="Add a tag (repeatable)")

    new_parser = subparsers.add_parser("new", help="Create a new journal entry")
    new_parser.add_argument("title", nargs="?", default=None, help="Optional journal title")
    add_tags_option(new_parser)
    new_parser.set_defaults(func=new_entry)

    today_parser = subparsers.add_parser("today", help="Open today's entry, creating it if needed")
    today_parser.add_argument("title", nargs="?", default=None, help="Title if a new entry is created")
    add_tags_option(today_parser)
    today_parser.set_defaults(func=today)

    list_parser = subparsers.add_parser("list", parents=[type_filter, tag_filter], help="List journal entries")
    list_parser.add_argument("-n", "--limit", type=int, default=None,
                             help="Number of entries to show (default: list_limit from config, 10)")
    list_parser.add_argument("-a", "--all", action="store_true", help="Show all entries")
    list_parser.set_defaults(func=list_entries)

    fw_parser = subparsers.add_parser("freewrite", aliases=["fw"], help="Create a free writing entry")
    fw_parser.add_argument("topic", nargs="?", default=None, help="Optional topic, used as the title")
    add_tags_option(fw_parser)
    fw_parser.set_defaults(func=freewrite)

    open_parser = subparsers.add_parser("open", parents=[type_filter, tag_filter], help="Open a journal entry")
    open_parser.add_argument("query", nargs="*", help="Words to start the picker with")
    open_parser.set_defaults(func=open_entry)

    search_parser = subparsers.add_parser("search", parents=[type_filter, tag_filter], help="Search journal entries")
    search_parser.add_argument("terms", nargs="+", metavar="TERM",
                               help="Words or quoted phrases; entries must contain all of them")
    search_parser.set_defaults(func=search)

    tags_parser = subparsers.add_parser("tags", parents=[type_filter], help="List tags with entry counts")
    tags_parser.set_defaults(func=list_tags)

    config_parser = subparsers.add_parser("config", help="Show settings, or create a config file")
    config_parser.add_argument("--init", action="store_true", help="Write a commented starter config.toml")
    config_parser.set_defaults(func=show_config)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if not hasattr(args, "func"):
        parser.print_help()
        return

    try:
        args.func(args)
    except ConfigError as error:
        print(f"journal: {error}", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
