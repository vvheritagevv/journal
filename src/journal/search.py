from pathlib import Path

from journal.metadata import get_tags


def search_entries(entries, term: str):
    results = []

    term = term.lower()

    for entry in entries:
        title_match = term in entry.title.lower()

        tags = get_tags(entry.path)
        tag_match = any(term in tag.lower() for tag in tags)

        body = entry.path.read_text().lower()
        body_match = term in body

        if title_match or tag_match or body_match:
            results.append(entry)

    return results
