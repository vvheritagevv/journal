from pathlib import Path


def get_tags(path: Path) -> list[str]:
    tags = []

    in_tags = False

    for line in path.read_text().splitlines():

        if line.strip() == "tags:":
            in_tags = True
            continue

        if in_tags:
            if not line.startswith("  -"):
                break

            tag = line.replace("-", "").strip()

            if tag:
                tags.append(tag)

    return tags
