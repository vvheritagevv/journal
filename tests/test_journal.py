import tempfile
import unittest
from pathlib import Path
from unittest import mock

from journal import storage
from journal import config as config_mod
from journal.config import Config, ConfigError, get_template, init_config, load_config, parse_config

TEMPLATE_FILE = get_template("daily")
FREEWRITE_TEMPLATE_FILE = get_template("freewrite")
from journal.entries import create_entry, fill_template, find_today
from journal import __version__
from journal.listing import filter_by_tags, tag_counts
from journal.listing import parse_entry
from journal.markdown import display_title, get_snippet, get_title
from journal.listing import filter_by_journal, format_entry
from journal.cli import build_parser
from journal.metadata import get_tags
from journal.search import search_entries
from journal import selection
from journal.listing import display_entries
import io
import subprocess
from contextlib import redirect_stdout
from datetime import datetime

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

    def test_snippet_skips_front_matter_headings_and_placeholders(self):
        text = "---\ntags:\n  -\n---\n\n# Freewriting\n\n## Thoughts\n- []\n\ncouldn't sleep again\n"
        self.assertEqual(get_snippet(text), "couldn't sleep again")

    def test_snippet_truncates_at_word_boundary(self):
        text = "# Freewriting\n\n" + "word " * 30
        snippet = get_snippet(text, length=20)
        self.assertTrue(snippet.endswith("…"))
        self.assertLessEqual(len(snippet), 21)
        self.assertNotIn("wor…", snippet)

    def test_display_title_uses_snippet_only_for_placeholders(self):
        self.assertEqual(display_title("# Freewriting\n\nhello there\n"), "hello there")
        self.assertEqual(display_title("# Title\n\nhello there\n"), "hello there")
        self.assertEqual(display_title("# Job hunt\n\nhello there\n"), "Job hunt")
        self.assertEqual(display_title("# Freewriting\n\n"), "Freewriting")

    def test_inline_tags(self):
        self.assertEqual(get_tags("---\ntags: [work, 'self-care']\n---\n"), ["work", "self-care"])
        self.assertEqual(get_tags("---\ntags: work, career\n---\n"), ["work", "career"])
        self.assertEqual(get_tags("---\ntags: []\n---\n"), [])

    def test_tags_only_read_from_front_matter(self):
        text = "---\ndate: 2026-01-01\n---\n\ntags:\n  - not-a-tag\n"
        self.assertEqual(get_tags(text), [])

    def test_fill_template_leaves_other_braces_alone(self):
        template = "# {title}\n```js\nconst x = {a: 1};\n```\n{unknown} {{escaped}}\n"
        out = fill_template(template, {"date": "", "time": "", "title": "{date}", "tags": ""})
        self.assertEqual(out, "# {date}\n```js\nconst x = {a: 1};\n```\n{unknown} {{escaped}}\n")


class CliParsingTests(unittest.TestCase):
    def test_version(self):
        out = io.StringIO()
        with redirect_stdout(out), self.assertRaises(SystemExit):
            build_parser().parse_args(["--version"])
        self.assertIn(__version__, out.getvalue())

    def test_tag_options(self):
        parser = build_parser()
        self.assertEqual(parser.parse_args(["new", "-t", "work"]).tag, ["work"])
        self.assertEqual(parser.parse_args(["today", "Hi", "-t", "a", "-t", "b"]).tag, ["a", "b"])
        self.assertEqual(parser.parse_args(["list", "-t", "work"]).filter_tags, ["work"])
        self.assertEqual(parser.parse_args(["search", "x", "--tag", "work"]).filter_tags, ["work"])

    def test_open_query_and_search_terms(self):
        parser = build_parser()
        self.assertEqual(parser.parse_args(["open"]).query, [])
        self.assertEqual(parser.parse_args(["open", "job", "hunt"]).query, ["job", "hunt"])
        self.assertEqual(parser.parse_args(["search", "job hunt", "career"]).terms, ["job hunt", "career"])

    def test_fw_alias_topic_and_tags(self):
        args = build_parser().parse_args(["fw", "job hunt", "-t", "career", "-t", "anxiety"])
        self.assertEqual((args.topic, args.tag), ("job hunt", ["career", "anxiety"]))

    def test_type_filters(self):
        parser = build_parser()
        self.assertEqual(parser.parse_args(["list", "-f"]).type, "freewrite")
        self.assertEqual(parser.parse_args(["open", "--type", "daily"]).type, "daily")
        self.assertIsNone(parser.parse_args(["search", "x"]).type)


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
        entries = storage.get_all_entries(self.root)
        self.assertEqual(
            [(e.date, e.time) for e in entries],
            [("2026-01-01", "09:00"), ("2026-01-01", "07:00"), ("2025-12-31", "08:00")],
        )

    def test_search_is_case_insensitive(self):
        entry = parse_entry(self.write("daily/2026/01/02/093000.md"))
        self.assertEqual(search_entries([entry], "BODY"), [entry])
        self.assertEqual(search_entries([entry], "nope"), [])

    def test_freewrite_with_topic_and_tags(self):
        path, line = create_entry(self.root, FREEWRITE_TEMPLATE_FILE, "job hunt", ["career", "self-care"])
        text = path.read_text()
        self.assertEqual(get_tags(text), ["career", "self-care"])
        self.assertEqual(get_title(text), "job hunt")
        self.assertEqual(text.splitlines()[line - 1], "")

    def test_freewrite_without_tags_has_placeholder(self):
        path, _ = create_entry(self.root, FREEWRITE_TEMPLATE_FILE, "Freewriting")
        self.assertIn("tags:\n  -\n---", path.read_text())

    def test_journal_type_label_and_filter(self):
        daily = parse_entry(self.write("daily/2026/01/02/010000.md"))
        fw = parse_entry(self.write("freewrite/2026/01/02/020000.md", "# Freewriting\n\nrambling thoughts\n"))
        self.assertEqual((daily.journal, fw.journal), ("daily", "freewrite"))
        self.assertIn("  fw     rambling thoughts", format_entry(fw))
        self.assertEqual(filter_by_journal([daily, fw], "fw"), [fw])
        self.assertEqual(filter_by_journal([daily, fw], "freewrite"), [fw])
        self.assertEqual(filter_by_journal([daily, fw], None), [daily, fw])

    def test_daily_template_takes_tags(self):
        path, _ = create_entry(self.root, TEMPLATE_FILE, "Day", ["work"])
        self.assertEqual(get_tags(path.read_text()), ["work"])

    def test_tags_warning_when_template_has_no_placeholder(self):
        template = self.root / "plain.md"
        template.write_text("# {title}\n")
        err = io.StringIO()
        with mock.patch("sys.stderr", err):
            create_entry(self.root / "out", template, "x", ["work"])
        self.assertIn("{tags}", err.getvalue())

    def test_search_ignores_front_matter_keys_and_requires_all_terms(self):
        entry = parse_entry(self.write("daily/2026/01/02/093000.md",
                                       "---\ndate: 2026-01-02\ntime: 09:30\ntags:\n  - career\n---\n\n# Job hunt\n\nHad an interview today\n"))
        self.assertEqual(search_entries([entry], "time"), [])
        self.assertEqual(search_entries([entry], "tags"), [])
        self.assertEqual(search_entries([entry], "career"), [entry])      # tag value
        self.assertEqual(search_entries([entry], "2026-01"), [entry])     # date value
        self.assertEqual(search_entries([entry], ["job", "interview"]), [entry])
        self.assertEqual(search_entries([entry], ["job", "nope"]), [])
        self.assertEqual(search_entries([entry], "had an interview"), [entry])  # phrase

    def test_tag_filter_and_counts(self):
        a = parse_entry(self.write("daily/2026/01/02/010000.md", "---\ntags: [Work, career]\n---\n"))
        b = parse_entry(self.write("daily/2026/01/02/020000.md", "---\ntags: [work]\n---\n"))
        c = parse_entry(self.write("daily/2026/01/02/030000.md", "---\ntags:\n  -\n---\n"))
        self.assertEqual(filter_by_tags([a, b, c], ["work"]), [a, b])
        self.assertEqual(filter_by_tags([a, b, c], ["work", "CAREER"]), [a])
        self.assertEqual(filter_by_tags([a, b, c], None), [a, b, c])
        self.assertEqual(tag_counts([a, b, c]), [("work", 2), ("career", 1)])

    def test_fzf_gets_initial_query(self):
        a = parse_entry(self.write("daily/2026/01/02/010000.md"))
        cancelled = subprocess.CompletedProcess([], 130, stdout="")
        with mock.patch("journal.selection.shutil.which", return_value="/usr/bin/fzf"), \
             mock.patch("journal.selection.subprocess.run", return_value=cancelled) as run:
            selection.pick_entry([a], ["job", "hunt"])
        self.assertIn("--query=job hunt", run.call_args.args[0])

    def test_fallback_picker_filters_by_query(self):
        a = parse_entry(self.write("daily/2026/01/02/010000.md", "# Alpha\n"))
        b = parse_entry(self.write("daily/2026/01/02/020000.md", "# Beta\n"))
        with mock.patch("journal.selection.shutil.which", return_value=None), \
             mock.patch("builtins.input", return_value="1"), redirect_stdout(io.StringIO()):
            self.assertIs(selection.pick_entry([a, b], ["beta"]), b)

    def test_find_today_returns_latest_or_none(self):
        now = datetime(2026, 1, 2, 12, 0, 0)
        self.assertIsNone(find_today(self.root, now))
        self.write("2026/01/02/080000.md")
        latest = self.write("2026/01/02/080000-2.md")
        self.write("2026/01/01/230000.md")
        self.assertEqual(find_today(self.root, now), latest)

    def test_display_limit(self):
        entries = [parse_entry(self.write(f"daily/2026/01/02/0{i}0000.md")) for i in range(5)]
        out = io.StringIO()
        with redirect_stdout(out):
            display_entries(entries, limit=2)
        text = out.getvalue()
        self.assertIn(" 2. ", text)
        self.assertNotIn(" 3. ", text)
        self.assertIn("Showing 2 of 5", text)

    def test_fzf_select_maps_line_back_to_entry(self):
        a = parse_entry(self.write("daily/2026/01/02/010000.md"))
        b = parse_entry(self.write("daily/2026/01/02/020000.md"))
        done = subprocess.CompletedProcess([], 0, stdout=f"{b.path}\tsomething\n")
        with mock.patch("journal.selection.subprocess.run", return_value=done) as run:
            self.assertIs(selection.fzf_select([a, b]), b)
        self.assertIn(f"{a.path}\t", run.call_args.kwargs["input"])

    def test_fzf_cancel_returns_none(self):
        a = parse_entry(self.write("daily/2026/01/02/010000.md"))
        cancelled = subprocess.CompletedProcess([], 130, stdout="")
        with mock.patch("journal.selection.subprocess.run", return_value=cancelled):
            self.assertIsNone(selection.fzf_select([a]))

    def test_pick_entry_falls_back_without_fzf(self):
        a = parse_entry(self.write("daily/2026/01/02/010000.md"))
        with mock.patch("journal.selection.shutil.which", return_value=None), \
             mock.patch("builtins.input", return_value="1"), redirect_stdout(io.StringIO()):
            self.assertIs(selection.pick_entry([a]), a)


class ConfigTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)
        self.file = self.dir / "config.toml"

    def tearDown(self):
        self._tmp.cleanup()

    def test_missing_file_gives_defaults(self):
        self.assertEqual(load_config(self.file), Config())

    def test_values_are_read_and_expanded(self):
        self.file.write_text('journal_root = "~/Notes"\neditor = "vim -n"\ndefault_template = "freewrite"\nlist_limit = 0\n')
        config = load_config(self.file)
        self.assertEqual(config.journal_root, Path.home() / "Notes")
        self.assertEqual(config.editor, "vim -n")
        self.assertEqual(config.default_template, "freewrite")
        self.assertEqual(config.list_limit, 0)

    def test_starter_file_is_valid_and_all_defaults(self):
        self.assertTrue(init_config(self.file))
        self.assertFalse(init_config(self.file))  # never overwrites
        self.assertEqual(load_config(self.file), Config())

    def test_bad_values_raise(self):
        for bad in ({"list_limit": "10"}, {"list_limit": -1}, {"list_limit": True},
                    {"journal_root": 5}, {"default_template": " "}):
            with self.subTest(bad=bad), self.assertRaises(ConfigError):
                parse_config(bad, self.file)

    def test_invalid_toml_raises(self):
        self.file.write_text("list_limit = = 3\n")
        with self.assertRaises(ConfigError):
            load_config(self.file)

    def test_unknown_key_warns_but_loads(self):
        err = io.StringIO()
        with mock.patch("sys.stderr", err):
            config = parse_config({"list_limt": 5}, self.file)
        self.assertEqual(config, Config())
        self.assertIn("list_limt", err.getvalue())

    def test_template_lookup_user_dir_then_builtin_then_path(self):
        user = self.dir / "templates"
        user.mkdir()
        (user / "daily.md").write_text("# custom\n")
        with mock.patch.object(config_mod, "USER_TEMPLATES", user):
            self.assertEqual(get_template("daily"), user / "daily.md")
            self.assertTrue(get_template("freewrite.md").is_file())  # built-in
            self.assertEqual(get_template(str(user / "daily.md")), user / "daily.md")
            with self.assertRaises(ConfigError):
                get_template("nope")
            with self.assertRaises(ConfigError):
                get_template(str(self.dir / "missing.md"))


if __name__ == "__main__":
    unittest.main()
