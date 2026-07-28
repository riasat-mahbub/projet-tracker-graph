from tracker._utils import find_tracker_root
from tracker.parsers.frontmatter import scan_entries
from tracker.services.graph_builder import GraphBuilder
from tracker.services.dashboard_builder import DashboardBuilder


def cmd_rebuild(args) -> None:
    root = find_tracker_root()
    entries = scan_entries(root)
    graph = GraphBuilder(entries).build()
    DashboardBuilder(root, entries, graph).rebuild_all()
    print(f"Rebuilt indexes and graph.json ({len(graph.nodes)} nodes) for {len(entries)} entries")
