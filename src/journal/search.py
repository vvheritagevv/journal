from journal.models import JournalEntry


def search_entries(entries: list[JournalEntry], term: str) -> list[JournalEntry]:
    # The title and tags are part of the file text, so one check covers all three.
    term = term.lower()
    return [entry for entry in entries if term in entry.text.lower()]
