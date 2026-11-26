from __future__ import annotations

import os
import subprocess
from pathlib import Path

from .session import SESSIONS_DIR


class CaptureError(Exception):
    pass


def log_path(slug: str) -> Path:
    return SESSIONS_DIR / f"{slug}.terminal.log"


def in_tmux() -> bool:
    return bool(os.environ.get("TMUX"))


def start_capture(slug: str) -> Path:
    if not in_tmux():
        raise CaptureError(
            "You're not inside tmux, so there's no pane to capture. Start tmux, "
            "run your box there, and call `sherpa watch` again."
        )
    SESSIONS_DIR.mkdir(parents=True, exist_ok=True)
    path = log_path(slug)
    try:
        subprocess.run(
            ["tmux", "pipe-pane", "-o", f"cat >> {path}"],
            check=True, capture_output=True, text=True,
        )
    except (subprocess.CalledProcessError, OSError) as exc:
        raise CaptureError(f"Could not start tmux capture: {exc}") from exc
    return path


def stop_capture() -> None:
    if not in_tmux():
        return
    subprocess.run(["tmux", "pipe-pane"], check=False, capture_output=True)


def read_tail(slug: str, max_bytes: int = 4000) -> str | None:
    path = log_path(slug)
    if not path.is_file():
        return None
    data = path.read_bytes()[-max_bytes:]
    return data.decode("utf-8", errors="replace")
