from pathlib import Path

from journal.config import ENTRIES_DIR, TEMPLATE_FILE
from journal.entries import create_entry


def main():
    entry = create_entry(
        ENTRIES_DIR,
        TEMPLATE_FILE,
    )

    print(f"Created: {entry}")


if __name__ == "__main__":
    main()
