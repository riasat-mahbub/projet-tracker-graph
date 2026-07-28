from pathlib import Path
from typing import Any

from tracker.models.schema import INVERSE_MAP
from tracker.services.commit_resolver import build_entry_commits, build_commit_files


class GraphBuilder:
    def __init__(self, entries: list[dict[str, Any]], tracker_dir: Path | None = None):
        self.entries = entries
        self.tracker_dir = tracker_dir
        self.nodes: dict[str, dict] = {}
        self.files_index: dict[str, list[str]] = {}
        self.entry_commits: dict[str, list[str]] = {}
        self.commit_files: dict[str, list[str]] = {}

    def build(self) -> "GraphBuilder":
        for entry in self.entries:
            meta = entry["metadata"]
            eid = str(meta.get("ID", ""))
            if not eid:
                continue
            self.nodes[eid] = {
                "name": meta.get("NAME") or meta.get("SUMMARY", ""),
                "type": meta.get("TYPE", ""),
                "status": meta.get("STATUS", ""),
                "priority": meta.get("PRIORITY", ""),
                "relations": meta.get("RELATIONS", {}) or {},
                "reverse": {},
                "affects": meta.get("AFFECTS", {}) or {},
            }
            affects = meta.get("AFFECTS", {}) or {}
            files = affects.get("files", [])
            if isinstance(files, list):
                for f in files:
                    if isinstance(f, str):
                        self.files_index.setdefault(f, []).append(eid)

        self.entry_commits = build_entry_commits(self.entries)

        if self.tracker_dir:
            repo_path = self.tracker_dir.parent
            self.commit_files = build_commit_files(repo_path, self.entries)

        for source_id, node in self.nodes.items():
            for rel_type, targets in node["relations"].items():
                if not isinstance(targets, list):
                    continue
                inverse = INVERSE_MAP.get(rel_type)
                for target_id in targets:
                    if target_id not in self.nodes:
                        continue
                    target = self.nodes[target_id]
                    target.setdefault("reverse", {}).setdefault("referenced_by", [])
                    if source_id not in target["reverse"]["referenced_by"]:
                        target["reverse"]["referenced_by"].append(source_id)
                    if inverse:
                        target["reverse"].setdefault(inverse, [])
                        if source_id not in target["reverse"][inverse]:
                            target["reverse"][inverse].append(source_id)

        return self

    def to_json(self) -> dict[str, dict]:
        return {
            "nodes": self.nodes,
            "files_index": self.files_index,
            "entry_commits": self.entry_commits,
            "commit_files": self.commit_files,
        }
