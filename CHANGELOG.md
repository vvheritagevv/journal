# Changelog

All notable changes to this project are documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.2.0] - 2026-12-25

### Added

- `journal today [title]` opens today's daily entry, or creates it if there
  isn't one yet.
- `open` and `search` use [fzf](https://github.com/junegunn/fzf) with a live
  preview when it's installed (and `bat` for highlighting, if present), falling
  back to the numbered list.
- `journal list` shows the 10 newest entries by default, with `-n N` and
  `-a`/`--all` to see more.
- `freewrite` takes an optional topic (used as the title) and repeatable
  `-t TAG` options, and has a short alias, `fw`.
- Entries with a placeholder title (`Title`, `Freewriting`) are listed by their
  opening words instead.
- Listings show which journal each entry belongs to (`daily`, `fw`). `list`,
  `open` and `search` can be filtered with `-f`/`--freewrite` or `--type NAME`.
- Optional config file at `~/.config/journal/config.toml` (respects
  `$XDG_CONFIG_HOME`) with `journal_root`, `editor`, `default_template` and
  `list_limit` settings.
- `journal config` shows the settings in effect; `journal config --init`
  writes a commented starter file.
- Custom templates: a file in `~/.config/journal/templates/` overrides the
  built-in template of the same name, and `default_template` can name any
  template or path.
- Templates support a `{tags}` placeholder and a `<!-- cursor -->` marker; the
  editor opens with the cursor on the marker's line.
- `EDITOR`/`VISUAL` values with arguments (e.g. `code -w`) are supported, and
  `$VISUAL` is preferred over `$EDITOR`.
- `journal tags` lists every tag with the number of entries using it.
- `-t`/`--tag` on `list`, `open` and `search` filters by tag (repeatable, all
  must match, case-insensitive).
- `new` and `today` accept `-t TAG` like `freewrite`. The daily template now
  has a `{tags}` placeholder.
- `journal open some words` starts fzf with that query (or filters the
  numbered list without fzf).
- `search` accepts several terms or quoted phrases; entries must contain all of
  them.
- Inline front-matter tags (`tags: [work, career]` or `tags: work, career`).
- `journal --version`.
- Unit test suite (`make test`) and `make install`.
- README covering features, installation, usage, templates and configuration.

### Changed

- **Entries are now stored in `~/Journals/<journal>/YYYY/MM/DD/`** (one folder
  per journal, e.g. `daily` and `freewrite`) instead of `entries/` in the
  current directory. See the upgrade note below.
- Entries from all journals are listed together, newest first.
- Templates are packaged inside the app (`src/journal/templates/`), so they're
  found however it's installed.
- The freewrite template is trimmed to front matter, title and cursor.
- Each entry file is read once per command instead of three or four times.
- Search no longer matches front-matter keys, so searching `time` or `tags` no
  longer returns every entry. Dates and tag values are still searchable.
- Tags are only read from the front matter, not from a `tags:` line in the
  body.
- The version number lives in `journal/__init__.py`.

### Fixed

- Tags lost their hyphens (`self-care` was shown as `selfcare`).
- Titles kept trailing whitespace from the template.
- Two entries created in the same second overwrote each other; the second is
  now saved as `HHMMSS-2.md`.
- Pressing Ctrl-D or Ctrl-C at the selection prompt crashed with a traceback.
- Hidden folders such as `.git` inside the journal folder were scanned for
  entries.
- Custom templates containing `{` or `}` (e.g. in code blocks) crashed entry
  creation; only the known placeholders are replaced now.

### Removed

- Generated `journal.egg-info` metadata is no longer tracked in git.

### Upgrading

Older versions saved entries to `entries/` in the directory you ran `journal`
from. To keep them visible, move them into the daily journal:

```sh
mkdir -p ~/Journals/daily
mv entries/* ~/Journals/daily/
```

Or set `journal_root` in the config file to point somewhere else.

## [0.1.0] - 2026-07-14

First working version.

### Added

- `journal new [title]` creates a dated Markdown entry from the daily template
  and opens it in `$EDITOR` (default `nvim`).
- `journal freewrite` creates an entry from a separate free-writing template.
- `journal list` shows a numbered list of entries with date, time and title.
- `journal open` lets you pick an entry from the list by number.
- `journal search TERM` finds entries by title, tag or body text.
- Tags in the YAML front matter, shown in listings.
- Entries are organised as `YYYY/MM/DD/HHMMSS.md`.
- Roadmap, changelog and BSD 2-Clause license.

[Unreleased]: https://github.com/vvheritagevv/journal/compare/v0.2.0...HEAD
[0.2.0]: https://github.com/vvheritagevv/journal/compare/0725f66...v0.2.0
[0.1.0]: https://github.com/vvheritagevv/journal/tree/0725f66
