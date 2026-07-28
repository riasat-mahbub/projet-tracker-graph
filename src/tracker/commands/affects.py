import json

from tracker._utils import find_tracker_root


def cmd_affects(args) -> None:
    root = find_tracker_root()
    graph_path = root / "graph.json"
    if not graph_path.exists():
        print(f"graph.json not found at {graph_path}. Run 'tracker rebuild' first")
        return

    data = json.loads(graph_path.read_text(encoding="utf-8"))
    nodes = data.get("nodes", {})

    path = args.path

    entry_ids: set[str] = set()

    commit_files = data.get("commit_files", {})
    entry_commits = data.get("entry_commits", {})
    matching_commits = {ch for ch, files in commit_files.items() if path in files}
    for eid, commits in entry_commits.items():
        if matching_commits.intersection(commits):
            entry_ids.add(eid)

    files_index = data.get("files_index", {})
    for eid in files_index.get(path, []):
        entry_ids.add(eid)

    if not entry_ids:
        print(f"No entries affect '{path}'")
        return

    print(f"{'ID':<14} {'Type':<10} {'Status':<14} Name")
    print("-" * 80)
    for eid in sorted(entry_ids):
        node = nodes.get(eid, {})
        name = node.get("name", "") or eid
        print(f"{eid:<14} {node.get('type', ''):<10} {node.get('status', ''):<14} {name[:42]}")