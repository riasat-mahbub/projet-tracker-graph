import os
from pathlib import Path


def find_tracker_root(start: Path | None = None) -> Path:
    start = (start or Path.cwd()).resolve()
    dir_name = os.environ.get("TRACKER_DIR", "tracker")
    for candidate in [start] + list(start.parents):
        maybe = candidate / dir_name
        if maybe.is_dir():
            return maybe
    raise SystemExit(f"No {dir_name}/ found at or above {start}")


def get_tracker_dir_name() -> str:
    return os.environ.get("TRACKER_DIR", "tracker")
