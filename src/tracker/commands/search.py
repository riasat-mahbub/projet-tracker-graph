from tracker._utils import find_tracker_root
from tracker.services.searcher import Searcher


def cmd_search(args) -> None:
    root = find_tracker_root()
    results = Searcher(root).search(args.query)
    if not results:
        print("No results found")
        return
    print(f"{'ID':<14} {'Type':<10} {'Status':<14} {'Score':<6} Snippet")
    print("-" * 100)
    for r in results:
        eid = r.get("id", "?") or "?"
        print(f"{eid:<14} {r.get('type', ''):<10} {r.get('status', ''):<14} {r.get('score', 0):<6} {r.get('snippet', '')[:70]}")
