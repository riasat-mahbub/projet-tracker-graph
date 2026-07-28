from pathlib import Path
from typing import Any

from tracker.parsers.frontmatter import scan_entries
from tracker.services.validator import TrackerValidator
from tracker.services.graph_builder import GraphBuilder
from tracker.services.dashboard_builder import DashboardBuilder
from tracker.parsers.frontmatter import write_entry


class Doctor:
    def __init__(self, tracker_dir: Path):
        self.tracker_dir = tracker_dir
        self.fixes: list[str] = []
        self.unfixable: list[str] = []

    def run(self) -> dict[str, Any]:
        report = TrackerValidator(self.tracker_dir).validate()
        self.fixes.extend(f"validation: {w['issue']}" for w in report.get("warnings", []))
        self.fixes.extend(f"validation: {e['issue']}" for e in report.get("errors", []))

        entries = scan_entries(self.tracker_dir)
        graph = GraphBuilder(entries, tracker_dir=self.tracker_dir).build()
        graph.build()
        DashboardBuilder(self.tracker_dir, entries, graph).rebuild_all()
        self.fixes.append("rebuild: regenerated indexes and graph.json")

        for entry in entries:
            meta = entry["metadata"]
            eid = meta.get("ID")
            if not eid:
                continue
            body = entry["body"].strip()
            if not body:
                write_entry(entry["path"], meta, "# " + (meta.get("NAME", entry["path"].stem)) + "\n\n")
                self.fixes.append(f"{eid}: added empty body placeholder")

        return {
            "fixed": len(self.fixes),
            "fixes": self.fixes,
            "unfixable": self.unfixable,
        }
