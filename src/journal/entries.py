import re
import sys
from datetime import datetime
from importlib.resources.abc import Traversable
from pathlib import Path

CURSOR_MARKER = "<!-- cursor -->"

# Only these exact placeholders are replaced, so other braces in a template
# (code blocks, LaTeX, ...) are left alone.
PLACEHOLDER = re.compile(r"\{(date|time|title|tags)\}")


def fill_template(template: str, values: dict[str, str]) -> str:
    # One pass, so a title like "{date}" isn't itself substituted.
    return PLACEHOLDER.sub(lambda match: values[match.group(1)], template)


def create_entry(
    base_path: Path,
    template_path: Path | Traversable,
    title: str | None = None,
    tags: list[str] | None = None,
) -> tuple[Path, int | None]:
    """Create an entry from a template.

    Returns the new file and the line number of the cursor marker
    (if the template has one), so the editor can start there.
    """
    now = datetime.now()

    entry_dir = base_path / str(now.year) / f"{now.month:02d}" / f"{now.day:02d}"
    entry_dir.mkdir(parents=True, exist_ok=True)

    template = template_path.read_text()
    if tags and "{tags}" not in template:
        print(f"journal: template {template_path} has no {{tags}} placeholder; tags not added",
              file=sys.stderr)

    content = fill_template(template, {
        "date": now.strftime("%Y-%m-%d"),
        "time": now.strftime("%H:%M"),
        "title": title or "Title",
        "tags": format_tags(tags),
    })

    # Strip the cursor marker before writing, instead of rewriting the file later.
    cursor_line = None
    lines = content.splitlines(keepends=True)
    for i, line in enumerate(lines):
        if CURSOR_MARKER in line:
            lines[i] = line.replace(CURSOR_MARKER, "")
            cursor_line = i + 1
            break

    entry_file = _write_new(entry_dir, now.strftime("%H%M%S"), "".join(lines))

    return entry_file, cursor_line


def format_tags(tags: list[str] | None) -> str:
    """Render tags as front-matter list items (a bare "-" placeholder if none)."""
    if not tags:
        return "  -"
    return "\n".join(f"  - {tag}" for tag in tags)


def _write_new(entry_dir: Path, stem: str, content: str) -> Path:
    """Write to HHMMSS.md, or HHMMSS-2.md, -3, ... if that name is taken.

    Opening with mode "x" fails instead of overwriting an existing entry.
    """
    candidate, n = entry_dir / f"{stem}.md", 1
    while True:
        try:
            with candidate.open("x") as f:
                f.write(content)
            return candidate
        except FileExistsError:
            n += 1
            candidate = entry_dir / f"{stem}-{n}.md"


def find_today(base_path: Path, now: datetime | None = None) -> Path | None:
    """Return the most recent entry created today under base_path, if any."""
    now = now or datetime.now()
    day_dir = base_path / str(now.year) / f"{now.month:02d}" / f"{now.day:02d}"
    if not day_dir.is_dir():
        return None
    # Stems are HHMMSS (or HHMMSS-N), so the lexical max is the latest.
    return max(day_dir.glob("*.md"), key=lambda p: p.stem, default=None)
