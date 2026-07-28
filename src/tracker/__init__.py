from pathlib import Path
from typing import Any

from tracker._utils import get_tracker_dir_name
from tracker.services.validator import TrackerValidator
from tracker.services.graph_builder import GraphBuilder
from tracker.services.dashboard_builder import DashboardBuilder
from tracker.services.migrator import TrackerMigrator
from tracker.services.searcher import Searcher
from tracker.services.doctor import Doctor
from tracker.parsers.frontmatter import scan_entries


class Tracker:
    def __init__(self, root: str | Path):
        self.root = Path(root).resolve()
        self.tracker_dir = self._find_tracker_dir()

    def _find_tracker_dir(self) -> Path:
        cur = self.root
        dir_name = get_tracker_dir_name()
        for candidate in [cur] + list(cur.parents):
            maybe = candidate / dir_name
            if maybe.is_dir():
                return maybe
        return self.root / dir_name

    def validate(self) -> dict[str, Any]:
        return TrackerValidator(self.tracker_dir).validate()

    def rebuild(self) -> dict[str, Any]:
        entries = scan_entries(self.tracker_dir)
        graph = GraphBuilder(entries).build()
        DashboardBuilder(self.tracker_dir, entries, graph).rebuild_all()
        return {"entries": len(entries), "graph_nodes": len(graph.nodes)}

    def migrate(self, target: int = 2) -> dict[str, Any]:
        return TrackerMigrator(self.tracker_dir).migrate(target)

    def doctor(self) -> dict[str, Any]:
        return Doctor(self.tracker_dir).run()

    def search(self, query: str) -> list[dict[str, Any]]:
        return Searcher(self.tracker_dir).search(query)

    def affects(self, path: str) -> list[dict[str, Any]]:
        graph_path = self.tracker_dir / "graph.json"
        if not graph_path.exists():
            return []
        import json
        data = json.loads(graph_path.read_text(encoding="utf-8"))
        files_index = data.get("files_index", {})
        nodes = data.get("nodes", {})
        entry_ids = files_index.get(path, [])
        result: list[dict[str, Any]] = []
        for eid in entry_ids:
            node = nodes.get(eid, {})
            result.append({
                "id": eid,
                "name": node.get("name", ""),
                "type": node.get("type", ""),
                "status": node.get("status", ""),
                "priority": node.get("priority", ""),
            })
        return result

    def stats(self) -> dict[str, Any]:
        entries = scan_entries(self.tracker_dir)
        counts: dict[str, Any] = {}
        for e in entries:
            t = e["metadata"].get("TYPE", "unknown")
            s = e["metadata"].get("STATUS", "UNKNOWN")
            counts.setdefault("by_type", {}).setdefault(t, 0)
            counts["by_type"][t] += 1
            counts.setdefault("by_status", {}).setdefault(s, 0)
            counts["by_status"][s] += 1
        counts["total"] = len(entries)
        return counts

    def new_entry(self, type_: str, name: str, **kw) -> dict[str, Any]:
        from tracker.commands.new import create_entry
        return create_entry(self.tracker_dir, type_, name, **kw)

    def close_entry(self, entry_id: str, resolution: str = "") -> dict[str, Any]:
        from tracker.commands.close import close_entry
        return close_entry(self.tracker_dir, entry_id, resolution)


__all__ = ["Tracker"]
