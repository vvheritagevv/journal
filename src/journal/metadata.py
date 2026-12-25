def get_tags(text: str) -> list[str]:
    """Return the items of the front-matter ``tags:`` list."""
    tags = []
    in_tags = False

    for line in text.splitlines():
        stripped = line.strip()

        if stripped == "tags:":
            in_tags = True
            continue

        if in_tags:
            # "- item" or a bare "-" placeholder; anything else (incl. "---") ends the list.
            if stripped != "-" and not stripped.startswith("- "):
                break

            tag = stripped[1:].strip()
            if tag:
                tags.append(tag)

    return tags
