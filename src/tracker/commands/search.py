from pathlib import Path
from tracker.services.searcher import Searcher


def cmd_search(args) -> None:
    root = _find_tracker_root(Path.cwd())
    results = Searcher(root).search(args.query)
    if not results:
        print("No results found")
        return
    print(f"{'ID':<14} {'Type':<10} {'Status':<14} {'Score':<6} Snippet")
    print("-" * 100)
    for r in results:
        eid = r.get("id", "?") or "?"
        print(f"{eid:<14} {r.get('type', ''):<10} {r.get('status', ''):<14} {r.get('score', 0):<6} {r.get('snippet', '')[:70]}")


def _find_tracker_root(start: Path) -> Path:
    cur = start.resolve()
    for candidate in [cur] + list(cur.parents):
        maybe = candidate / "tracker"
        if maybe.is_dir():
            return maybe
    raise SystemExit(f"No tracker/ found at or above {start}")
