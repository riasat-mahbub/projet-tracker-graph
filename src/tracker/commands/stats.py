from pathlib import Path
from tracker import Tracker


def cmd_stats(args) -> None:
    root = _find_tracker_root(Path.cwd())
    stats = Tracker(root).stats()
    print(f"Total entries: {stats['total']}\n")
    print("By type:")
    for t, count in sorted(stats.get("by_type", {}).items()):
        print(f"  {t:<12} {count}")
    print("\nBy status:")
    for s, count in sorted(stats.get("by_status", {}).items()):
        print(f"  {s:<14} {count}")


def _find_tracker_root(start: Path) -> Path:
    cur = start.resolve()
    for candidate in [cur] + list(cur.parents):
        maybe = candidate / "tracker"
        if maybe.is_dir():
            return maybe
    raise SystemExit(f"No tracker/ found at or above {start}")
