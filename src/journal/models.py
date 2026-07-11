from dataclasses import dataclass
from pathlib import Path


@dataclass
class JournalEntry:
    path: Path
    date: str
    time: str
    title: str
