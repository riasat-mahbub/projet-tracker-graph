from pathlib import Path
from typing import Any

from tracker.models.schema import INVERSE_MAP


class GraphBuilder:
    def __init__(self, entries: list[dict[str, Any]]):
        self.entries = entries
        self.nodes: dict[str, dict] = {}
        self.inverse_edges: dict[str, dict[str, list[str]]] = {}

    def build(self) -> "GraphBuilder":
        for entry in self.entries:
            meta = entry["metadata"]
            eid = str(meta.get("ID", ""))
            if not eid:
                continue

            node = {
                "type": meta.get("TYPE", ""),
                "status": meta.get("STATUS", ""),
                "priority": meta.get("PRIORITY", ""),
                "relations": meta.get("RELATIONS", {}) or {},
                "affects": meta.get("AFFECTS", {}) or {},
                "referenced_by": [],
            }
            self.nodes[eid] = node

        for eid, node in self.nodes.items():
            for rel_type, targets in node["relations"].items():
                if not isinstance(targets, list):
                    continue
                inverse = INVERSE_MAP.get(rel_type)
                for target in targets:
                    if target in self.nodes:
                        self.nodes[target].setdefault("referenced_by", [])
                        if eid not in self.nodes[target]["referenced_by"]:
                            self.nodes[target]["referenced_by"].append(eid)
                    if inverse:
                        self.inverse_edges.setdefault(eid, {}).setdefault(inverse, [])
                        if target not in self.inverse_edges[eid][inverse]:
                            self.inverse_edges[eid][inverse].append(target)

        return self

    def compute_backlinks(self, entry_id: str) -> dict[str, Any]:
        result: dict[str, Any] = {}
        edges = self.inverse_edges.get(entry_id, {})
        if edges:
            for rel_type, targets in edges.items():
                result[rel_type] = targets
        if entry_id in self.nodes and self.nodes[entry_id].get("referenced_by"):
            result["referenced_by"] = self.nodes[entry_id]["referenced_by"]
        return result

    def to_json(self) -> dict[str, dict]:
        return self.nodes
