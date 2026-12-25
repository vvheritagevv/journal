import shutil
import subprocess
from pathlib import Path

from journal.listing import display_entries, format_entry
from journal.models import JournalEntry
from journal.search import search_entries


def pick_entry(entries: list[JournalEntry], query: list[str] | None = None) -> JournalEntry | None:
    """Let the user choose an entry: fzf if installed, otherwise a numbered list.

    With fzf, the query is typed into the finder to start with; without it,
    the query filters the list like `journal search`.
    """
    if not entries:
        print("No journal entries found.")
        return None

    if shutil.which("fzf"):
        return fzf_select(entries, " ".join(query) if query else None)

    if query:
        entries = search_entries(entries, query)
        if not entries:
            print("No matches found.")
            return None

    display_entries(entries)
    return select_entry(entries)


def fzf_select(entries: list[JournalEntry], query: str | None = None) -> JournalEntry | None:
    by_path = {str(entry.path): entry for entry in entries}

    # Each line is "<path>\t<display>"; fzf shows and matches only the display part,
    # and the preview reads the hidden path field ({1}).
    lines = "\n".join(f"{entry.path}\t{format_entry(entry)}" for entry in entries)

    if shutil.which("bat"):
        preview = "bat --color=always --style=plain {1}"
    else:
        preview = "cat {1}"

    command = [
            "fzf",
            "--delimiter=\t",
            "--with-nth=2..",
            "--tiebreak=index",  # keep newest-first order among equal matches
            "--reverse",
            "--height=80%",
            "--prompt=journal> ",
            "--preview", preview,
            "--preview-window=right,60%,wrap",
    ]
    if query:
        command.append(f"--query={query}")

    result = subprocess.run(
        command,
        input=lines,
        stdout=subprocess.PIPE,
        text=True,
    )

    # 1 = no match, 130 = Esc/Ctrl-C
    if result.returncode != 0 or not result.stdout.strip():
        return None

    path = result.stdout.strip().split("\t", 1)[0]
    return by_path.get(path)


def select_entry(entries: list[JournalEntry]) -> JournalEntry | None:
    if not entries:
        return None

    try:
        choice = input("\nSelect entry: ")
    except (EOFError, KeyboardInterrupt):
        print()
        return None

    try:
        index = int(choice) - 1
    except ValueError:
        print("Please enter a number.")
        return None

    if index < 0 or index >= len(entries):
        print("Invalid selection.")
        return None

    return entries[index]
