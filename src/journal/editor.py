import os
import shlex
import subprocess
from pathlib import Path


def open_editor(file: Path, line: int | None = None) -> None:
    editor = os.environ.get("VISUAL") or os.environ.get("EDITOR") or "nvim"

    # shlex handles editors with arguments, e.g. EDITOR="code -w".
    command = shlex.split(editor)

    if line is not None:
        command.append(f"+{line}")

    command.append(str(file))

    subprocess.run(command)
