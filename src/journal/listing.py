from pathlib import Path


def find_entries(entries_dir: Path) ->list[Path]:
    return sorted(
            entries_dir.rglob("*.md"),
            reverse=True,
            )

def display_entries(entries: list[Path]):
    if not entries:
        print("No journal entries found.")
        return
    print("Journal Entries\n")

    for entry in entries:
        print(entry)

