import os
import shlex
import subprocess
from pathlib import Path

from journal.config import get_config


def resolve_editor() -> tuple[str, str]:
    """Return the editor command and where it came from."""
    if get_config().editor:
        return get_config().editor, "config"
    for var in ("VISUAL", "EDITOR"):
        if os.environ.get(var):
            return os.environ[var], f"${var}"
    return "nvim", "default"


def open_editor(file: Path, line: int | None = None) -> None:
    editor, _ = resolve_editor()

    # shlex handles editors with arguments, e.g. EDITOR="code -w".
    command = shlex.split(editor)

    if line is not None:
        command.append(f"+{line}")

    command.append(str(file))

    subprocess.run(command)
