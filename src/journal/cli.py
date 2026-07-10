from pathlib import Path

from journal.entries import create_entry


def main():
    entry = create_entry(
        Path("entries"),
        Path("templates/daily.md"),
    )

    print(f"Created: {entry}")


if __name__ == "__main__":
    main()
