import json
from pathlib import Path
from typing import Any

from tracker.models.schema import TYPE_TO_FOLDER, FOLDER_TO_TYPES
from tracker.parsers.frontmatter import scan_entries, write_entry
from tracker.services.graph_builder import GraphBuilder


class DashboardBuilder:
    def __init__(self, tracker_dir: Path, entries: list[dict], graph: GraphBuilder):
        self.tracker_dir = tracker_dir
        self.entries = entries
        self.graph = graph

    def rebuild_all(self) -> None:
        self._write_graph_json()
        self._inject_computed()
        for folder in self.tracker_dir.iterdir():
            if not folder.is_dir() or folder.name.startswith("."):
                continue
            self._write_index(folder)
        self._write_readme()

    def _write_graph_json(self) -> None:
        (self.tracker_dir / "graph.json").write_text(
            json.dumps(self.graph.to_json(), indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    def _inject_computed(self) -> None:
        for entry in self.entries:
            meta = entry["metadata"]
            eid = meta.get("ID")
            if not eid:
                continue
            backlinks = self.graph.compute_backlinks(eid)
            if backlinks:
                write_entry(
                    entry["path"], meta, backlinks, entry["body"],
                )

    def _write_index(self, folder: Path) -> None:
        allowed = FOLDER_TO_TYPES.get(folder.name, set())
        rows = []
        open_count = closed_count = 0
        for entry in self.entries:
            meta = entry["metadata"]
            if allowed and meta.get("TYPE") not in allowed:
                continue
            status = str(meta.get("STATUS", "")).upper()
            if status == "DONE":
                closed_count += 1
            elif status not in ("CANCELLED", "DUPLICATE"):
                open_count += 1
            eid = meta.get("ID", "?")
            name = meta.get("NAME", meta.get("SUMMARY", entry["path"].stem))
            tags = meta.get("TAGS", [])
            tag_str = ", ".join(tags) if isinstance(tags, list) else str(tags or "")
            priority = meta.get("PRIORITY", "")
            prio_tag = f" [{priority}]" if priority else ""
            rows.append(f"| {eid} | [{name}]({entry['path'].name}){prio_tag} | {status} | {tag_str} |")

        lines = ["| ID | Name | Status | Tags |", "|----|------|--------|------|"]
        lines.extend(rows if rows else ["| — | *(no entries)* | | |"])
        lines.append(f"\n**OPEN/IN_PROGRESS:** {open_count}  **DONE:** {closed_count}  **Total:** {open_count + closed_count}")
        (folder / "index.md").write_text(f"# {folder.name} index\n\n" + "\n".join(lines) + "\n", encoding="utf-8")

    def _write_readme(self) -> None:
        items = []
        tot_open = tot_closed = 0
        for folder in sorted(self.tracker_dir.iterdir()):
            if not folder.is_dir() or folder.name.startswith("."):
                continue
            idx = folder / "index.md"
            if not idx.exists():
                continue
            text = idx.read_text(encoding="utf-8")
            counts_line = [l for l in text.splitlines() if "**OPEN" in l]
            items.append(f"| [{folder.name}/]({folder.name}/index.md) | {counts_line[0] if counts_line else ''}")

        from tracker.templates.readme import README_HEADER, README_FOOTER
        body = "\n".join(items) if items else "*(no entries)*"
        (self.tracker_dir / "README.md").write_text(
            README_HEADER + body + "\n\n" + README_FOOTER,
            encoding="utf-8",
        )
