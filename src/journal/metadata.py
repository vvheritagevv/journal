def split_front_matter(text: str) -> tuple[str, str]:
    """Split text into (front matter, body). Front matter is "" if there is none."""
    lines = text.splitlines(keepends=True)
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                return "".join(lines[1:i]), "".join(lines[i + 1:])
    return "", text


def _clean(tag: str) -> str:
    return tag.strip().strip("'\"").strip()


def get_tags(text: str) -> list[str]:
    """Return the front-matter tags.

    Accepts a YAML list (one "- tag" per line) or the inline forms
    "tags: [a, b]" and "tags: a, b".
    """
    front, _ = split_front_matter(text)
    tags = []
    in_tags = False

    for line in front.splitlines():
        stripped = line.strip()

        if not in_tags:
            if stripped.startswith("tags:"):
                inline = stripped[len("tags:"):].strip()
                if inline:
                    items = inline.strip("[]").split(",")
                    return [tag for tag in map(_clean, items) if tag]
                in_tags = True
            continue

        # "- item" or a bare "-" placeholder; anything else ends the list.
        if stripped != "-" and not stripped.startswith("- "):
            break

        tag = _clean(stripped[1:])
        if tag:
            tags.append(tag)

    return tags
