def get_title(text: str) -> str:
    """Return the first Markdown H1 heading."""
    for line in text.splitlines():
        if line.startswith("# "):
            return line[2:].strip() or "Untitled"

    return "Untitled"
