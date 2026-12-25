# journal

A small command-line journal that keeps every entry as a plain Markdown file
and opens it in your own editor. No database, no app, no lock-in: your journal
is a folder of `.md` files you can read, grep, sync or back up however you like.

```
$ journal list
Journal Entries
===============

 1. 2026-12-25 06:50  daily  Looking back on the year [family]
 2. 2026-12-24 22:10  fw     couldn't sleep again, thinking about the…
 3. 2026-12-24 07:15  daily  Morning pages [work, planning]
```

## Features

- **Daily entries** from a template with sections for thoughts, lessons, notes
  and tomorrow's tasks. `journal today` reopens today's entry instead of
  starting a new one.
- **Freewriting** with almost no setup: `journal fw` opens a blank page. Add a
  topic and tags if you want them, or skip them and the list shows your
  opening words instead.
- **Your editor.** Entries open in `$VISUAL` / `$EDITOR` (default `nvim`), with
  the cursor already where you start writing.
- **Fuzzy picking with fzf.** `open` and `search` use [fzf](https://github.com/junegunn/fzf)
  with a live preview when it's installed, and fall back to a numbered list.
- **Search** across every entry's text, title, tags and date. Every word must
  match, and quoted phrases match as a whole.
- **Tags** in YAML front matter, shown in listings. `journal tags` lists them
  with counts, and `--tag` filters `list`, `open` and `search`.
- **Plain files** in a predictable layout: `~/Journals/<journal>/YYYY/MM/DD/HHMMSS.md`.
- **Optional config file** for the journal location, editor, default template
  and list length.
- **No dependencies** beyond Python 3.11+.

## Installation

Requires Python 3.11 or newer.

```sh
git clone git@github.com:vvheritagevv/journal.git
cd journal
python3 -m venv .venv
. .venv/bin/activate
make install          # same as: pip install -e .
journal --version
```

This installs the `journal` command into the virtual environment. To use it
from anywhere, either activate the venv or link the script onto your `PATH`,
for example `ln -s "$PWD/.venv/bin/journal" ~/.local/bin/journal`.

**Optional:** install `fzf` for the fuzzy picker, and `bat` for a syntax
highlighted preview inside it. Both are picked up automatically.

## Usage

| Command | What it does |
|---|---|
| `journal today [title] [-t TAG ...]` | Open today's daily entry, or create it if there isn't one yet |
| `journal new [title] [-t TAG ...]` | Always create a new daily entry |
| `journal fw [topic] [-t TAG ...]` | Start a freewrite (`freewrite` is the long form) |
| `journal list [-n N \| -a]` | List the newest entries (10 by default) |
| `journal open [words]` | Pick an entry and open it, optionally starting with a query |
| `journal search TERM ...` | Find entries containing every term, pick one and open it |
| `journal tags` | List every tag with the number of entries using it |
| `journal config [--init]` | Show the settings in effect, or create a starter config file |

On the creating commands, `-t TAG` adds a tag (repeat it for more). On `list`,
`open` and `search` it filters instead:

- `-t work` / `--tag work` shows only entries tagged `work`; repeat it to
  require several tags
- `-f` / `--freewrite` shows freewrite entries only
- `--type daily` (or `--type freewrite`, `--type fw`, or any journal folder name)

`journal tags` also accepts `-f` and `--type`.

### Examples

```sh
journal today                          # the usual daily routine
journal today "Planning the new year" -t planning   # title and tags only used if the entry is new

journal fw                             # just write
journal fw "job hunt" -t career -t anxiety

journal list -n 25                     # more history
journal list -f                        # only freewrites
journal list -t career                 # only entries tagged career
journal tags                           # what tags have I used?

journal open                           # pick from everything
journal open job hunt                  # picker opens with "job hunt" typed in
journal open --type daily              # pick from daily entries only

journal search interview               # case-insensitive
journal search "job hunt" offer        # the phrase "job hunt" AND the word offer
journal search 2026-07 -t fitness      # July 2026 entries tagged fitness
```

### Picking an entry

With fzf installed, `open` and `search` show a fuzzy finder. Type to filter by
date, journal, title or tags, use the arrow keys to move, Enter to open and Esc
to cancel. The right-hand pane previews the entry.

`journal open some words` starts the finder with those words already typed.

Without fzf you get a numbered list; type the number and press Enter. Words
given to `open` filter that list the same way `search` does.

## Entries

Each entry is a Markdown file with YAML front matter:

```markdown
---
date: 2026-12-25
time: 06:50
tags:
  - career
  - anxiety
---

# job hunt

Started writing here…
```

- The **title** is the first `# Heading`. If it's still a placeholder
  (`Title` or `Freewriting`), listings show the first line you wrote instead.
- **Tags** go in the `tags:` list in the front matter, one `- tag` per line,
  or inline as `tags: [work, career]`. Tag matching ignores case.
- The **journal** is the top-level folder (`daily`, `freewrite`). Any other
  folder under the journal root with the same `YYYY/MM/DD/HHMMSS.md` layout is
  listed and searchable too.

Files are never renamed or rewritten after creation, so you're free to edit,
move or sync them with other tools.

## Templates

Two templates ship with the app: `daily` and `freewrite`. To customise one,
copy it to `~/.config/journal/templates/` with the same name and edit it. Your
copy takes priority over the built-in one:

```sh
mkdir -p ~/.config/journal/templates
cp src/journal/templates/daily.md ~/.config/journal/templates/
```

You can also add your own templates there and make one the default for
`journal new` / `journal today` with the `default_template` setting (below).

Templates can use these placeholders:

| Placeholder | Replaced with |
|---|---|
| `{date}` | `2026-12-25` |
| `{time}` | `06:50` |
| `{title}` | The title or topic you gave, or a default |
| `{tags}` | Tags from `-t`, as front-matter list items |
| `<!-- cursor -->` | Removed; the editor opens with the cursor on this line |

Only these exact placeholders are replaced, so other braces (code blocks, for
example) are left as they are. If you pass `-t` to a template without a
`{tags}` placeholder, journal warns that the tags weren't added.

## Configuration

Everything works without a config file. To change the defaults:

```sh
journal config --init      # writes ~/.config/journal/config.toml, all commented out
journal config             # shows the settings in effect and where they come from
```

```toml
# Where journals are stored. Each journal is a subfolder (daily, freewrite, ...).
journal_root = "~/Journals"

# Editor command. Overrides $VISUAL and $EDITOR. Arguments are allowed.
editor = "nvim"

# Template for `journal new` and `journal today`: a name looked up in
# ~/.config/journal/templates/ and then the built-in templates, or a file path.
default_template = "daily"

# How many entries `journal list` shows (0 = all).
list_limit = 10
```

The config directory follows `$XDG_CONFIG_HOME` if it's set. Mistakes in the
file are reported as a single line naming the file and the problem.

**Editor priority:** `editor` in the config, then `$VISUAL`, then `$EDITOR`,
then `nvim`. Editors are started as `<editor> +<line> <file>`, which vim,
neovim, nano, micro, kakoune and most terminal editors understand.

## Development

```sh
make test      # runs the unittest suite, no extra packages needed
```

The code lives in `src/journal/`:

| Module | Responsibility |
|---|---|
| `cli.py` | Commands and argument parsing |
| `config.py` | Config file, template lookup, journal paths |
| `entries.py` | Creating entries from templates, finding today's entry |
| `storage.py` | Loading all entries across journals, newest first |
| `listing.py` | Parsing entries and formatting the list |
| `markdown.py` / `metadata.py` | Titles, opening-line snippets, tags |
| `search.py` | Full-text search |
| `selection.py` | fzf picker and numbered-list fallback |
| `editor.py` | Choosing and launching the editor |

See [ROADMAP.md](ROADMAP.md) for planned features.

## License

BSD 2-Clause. See [LICENSE](LICENSE).
