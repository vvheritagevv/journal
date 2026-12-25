import tempfile
import unittest
from pathlib import Path
from unittest import mock

from journal import storage
from journal.config import FREEWRITE_TEMPLATE_FILE, TEMPLATE_FILE
from journal.entries import create_entry
from journal.listing import parse_entry
from journal.markdown import get_title
from journal.metadata import get_tags
from journal.search import search_entries

SAMPLE = """---
date: 2026-01-02
tags:
  - self-care
  - work
  -
---

# My title 

body text
"""


class ParsingTests(unittest.TestCase):
    def test_tags_keep_hyphens_and_stop_at_front_matter_end(self):
        self.assertEqual(get_tags(SAMPLE), ["self-care", "work"])

    def test_no_tags(self):
        self.assertEqual(get_tags("# Hi\n"), [])

    def test_title_is_stripped(self):
        self.assertEqual(get_title(SAMPLE), "My title")

    def test_missing_title(self):
        self.assertEqual(get_title("no heading"), "Untitled")


class EntryTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def write(self, rel, text=SAMPLE):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        return path

    def test_builtin_templates_exist(self):
        self.assertTrue(TEMPLATE_FILE.is_file())
        self.assertTrue(FREEWRITE_TEMPLATE_FILE.is_file())

    def test_create_entry_strips_cursor_and_keeps_newline(self):
        path, line = create_entry(self.root, TEMPLATE_FILE, "Hello")
        text = path.read_text()
        self.assertNotIn("<!-- cursor -->", text)
        self.assertTrue(text.endswith("\n"))
        self.assertIsNotNone(line)
        self.assertIn("# Hello", text)

    def test_same_second_entries_do_not_overwrite(self):
        with mock.patch("journal.entries.datetime") as dt:
            from datetime import datetime
            dt.now.return_value = datetime(2026, 1, 2, 3, 4, 5)
            first, _ = create_entry(self.root, TEMPLATE_FILE, "One")
            second, _ = create_entry(self.root, TEMPLATE_FILE, "Two")
        self.assertNotEqual(first, second)
        self.assertEqual(second.name, "030405-2.md")
        self.assertIn("# One", first.read_text())

    def test_parse_entry(self):
        entry = parse_entry(self.write("daily/2026/01/02/093000.md"))
        self.assertEqual((entry.date, entry.time), ("2026-01-02", "09:30"))
        self.assertEqual(entry.title, "My title")
        self.assertEqual(entry.tags, ["self-care", "work"])

    def test_all_entries_sorted_across_journals_and_skip_hidden(self):
        self.write("daily/2025/12/31/080000.md")
        self.write("freewrite/2026/01/01/070000.md")
        self.write("daily/2026/01/01/090000.md")
        self.write(".git/2026/01/01/100000.md")
        with mock.patch.object(storage, "DEFAULT_JOURNAL_ROOT", self.root):
            entries = storage.get_all_entries()
        self.assertEqual(
            [(e.date, e.time) for e in entries],
            [("2026-01-01", "09:00"), ("2026-01-01", "07:00"), ("2025-12-31", "08:00")],
        )

    def test_search_is_case_insensitive(self):
        entry = parse_entry(self.write("daily/2026/01/02/093000.md"))
        self.assertEqual(search_entries([entry], "BODY"), [entry])
        self.assertEqual(search_entries([entry], "nope"), [])


if __name__ == "__main__":
    unittest.main()
