from pathlib import Path


def get_title(path: Path) -> str:
    """Return the first Markdown H1 heading."""

    for line in path.read_text().splitlines():
        if line.startswith("# "):
            return line[2:].strip()

    return "Untitled"
