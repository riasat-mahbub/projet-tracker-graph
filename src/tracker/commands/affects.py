import json

from tracker._utils import find_tracker_root


def cmd_affects(args) -> None:
    root = find_tracker_root()
    graph_path = root / "graph.json"
    if not graph_path.exists():
        print(f"graph.json not found at {graph_path}. Run 'tracker rebuild' first")
        return

    data = json.loads(graph_path.read_text(encoding="utf-8"))
    files_index = data.get("files_index", {})
    nodes = data.get("nodes", {})

    path = args.path
    entry_ids = files_index.get(path, [])

    if not entry_ids:
        print(f"No entries affect '{path}'")
        return

    print(f"{'ID':<14} {'Type':<10} {'Status':<14} Name")
    print("-" * 80)
    for eid in entry_ids:
        node = nodes.get(eid, {})
        name = node.get("name", "") or eid
        print(f"{eid:<14} {node.get('type', ''):<10} {node.get('status', ''):<14} {name[:42]}")
