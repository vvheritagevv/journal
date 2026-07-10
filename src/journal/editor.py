import os
import subprocess
from pathlib import Path


def open_editor(file: Path):
    editor = os.environ.get(
        "EDITOR",
        "nvim",
    )

    subprocess.run(
        [editor, str(file)]
    )
