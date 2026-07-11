from pathlib import Path


def get_title(path: Path) -> str:
    """Return the first Markdown H1 heading."""

    with path.open() as file:
        for line in file:
            if line.startswith("# "):
                title = line[2:].strip()

                # Ignore default date headings
                if title and not title[0].isdigit():
                    return title

    return "Untitled"
