from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class JournalEntry:
    path: Path
    date: str
    time: str
    title: str
    tags: list[str] = field(default_factory=list)
    text: str = field(default="", repr=False)
    journal: str = ""  # e.g. "daily", "freewrite"
