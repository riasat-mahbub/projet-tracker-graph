from pathlib import Path
from tracker.parsers.frontmatter import scan_entries
from tracker.services.graph_builder import GraphBuilder
from tracker.services.dashboard_builder import DashboardBuilder


def cmd_rebuild(args) -> None:
    root = _find_tracker_root(Path.cwd())
    entries = scan_entries(root)
    graph = GraphBuilder(entries).build()
    DashboardBuilder(root, entries, graph).rebuild_all()
    print(f"Rebuilt indexes, graph.json ({len(graph.nodes)} nodes), and COMPUTED backlinks for {len(entries)} entries")


def _find_tracker_root(start: Path) -> Path:
    cur = start.resolve()
    for candidate in [cur] + list(cur.parents):
        maybe = candidate / "tracker"
        if maybe.is_dir():
            return maybe
    raise SystemExit(f"No tracker/ found at or above {start}")
