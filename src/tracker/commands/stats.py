from tracker import Tracker
from tracker._utils import find_tracker_root


def cmd_stats(args) -> None:
    root = find_tracker_root()
    stats = Tracker(root).stats()
    print(f"Total entries: {stats['total']}\n")
    print("By type:")
    for t, count in sorted(stats.get("by_type", {}).items()):
        print(f"  {t:<12} {count}")
    print("\nBy status:")
    for s, count in sorted(stats.get("by_status", {}).items()):
        print(f"  {s:<14} {count}")



