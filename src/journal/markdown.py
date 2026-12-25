# Titles that templates fill in when none was given. Entries with these
# titles are listed by their opening words instead.
PLACEHOLDER_TITLES = {"", "Title", "Untitled", "Freewriting"}

SNIPPET_LENGTH = 50


def get_title(text: str) -> str:
    """Return the first Markdown H1 heading."""
    for line in text.splitlines():
        if line.startswith("# "):
            return line[2:].strip() or "Untitled"

    return "Untitled"


def get_snippet(text: str, length: int = SNIPPET_LENGTH) -> str:
    """Return the start of the first line of actual writing, or "" if there is none.

    Skips front matter, headings, HTML comments and empty checklist items.
    """
    lines = text.splitlines()

    # Skip YAML front matter.
    if lines and lines[0].strip() == "---":
        for i, line in enumerate(lines[1:], start=1):
            if line.strip() == "---":
                lines = lines[i + 1:]
                break

    for line in lines:
        stripped = line.strip()
        if (
            not stripped
            or stripped.startswith("#")
            or stripped.startswith("<!--")
            or stripped in {"-", "- []", "- [ ]"}
        ):
            continue

        if len(stripped) <= length:
            return stripped
        cut = stripped[:length].rsplit(" ", 1)[0] or stripped[:length]
        return cut.rstrip(",;:.") + "…"

    return ""


def display_title(text: str) -> str:
    title = get_title(text)
    if title in PLACEHOLDER_TITLES:
        return get_snippet(text) or title
    return title
