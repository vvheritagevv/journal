from datetime import datetime 
from pathlib import Path

def create_entry(base_path: Path, template_path: Path, title: str |None = None,) -> Path:
    now = datetime.now()
    
    entry_dir = (
        base_path
        / str(now.year)
        / f"{now.month:02d}"
        / f"{now.day:02d}"

    )

    entry_dir.mkdir(parents=True, exist_ok=True)

    entry_file = entry_dir / f"{now.strftime('%H%M%S')}.md"


    template = template_path.read_text()

    content = template.format(
        date=now.strftime("%Y-%m-%d"),
        time=now.strftime("%H:%M"),
        title=title or "Title"
    )

    entry_file.write_text(content)

    return entry_file
