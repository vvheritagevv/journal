from journal.metadata import split_front_matter
from journal.models import JournalEntry


def _searchable_text(entry: JournalEntry) -> str:
    # Front-matter keys ("date:", "tags:", ...) are left out so they don't match
    # every entry; their values are included via the entry's fields.
    _, body = split_front_matter(entry.text)
    return "\n".join([entry.date, entry.title, " ".join(entry.tags), body]).lower()


def search_entries(entries: list[JournalEntry], terms: str | list[str]) -> list[JournalEntry]:
    """Entries containing every term (case-insensitive). Each term may be a phrase."""
    if isinstance(terms, str):
        terms = [terms]
    terms = [term.lower() for term in terms if term.strip()]

    results = []
    for entry in entries:
        text = _searchable_text(entry)
        if all(term in text for term in terms):
            results.append(entry)
    return results
