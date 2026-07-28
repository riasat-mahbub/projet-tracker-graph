import json
from pathlib import Path
from typing import Any

import yaml

from tracker.models.schema import (
    VALID_TYPES,
    VALID_STATUSES,
    VALID_PRIORITIES,
    VALID_SEVERITIES,
    VALID_EFFORTS,
    VALID_CONFIDENCES,
    VALID_RELATION_TYPES,
    TYPE_PREFIXES,
    REQUIRED_FIELDS,
    SCHEMA_CURRENT,
)
from tracker.parsers.frontmatter import parse_entry, scan_entries


class TrackerValidator:
    def __init__(self, tracker_dir: Path):
        self.tracker_dir = tracker_dir
        self.errors: list[dict] = []
        self.warnings: list[dict] = []
        self.all_ids: set[str] = set()
        self.entries: list[dict] = []

    def validate(self) -> dict[str, Any]:
        self.entries = scan_entries(self.tracker_dir)
        self.all_ids = {e["metadata"].get("ID") for e in self.entries if e["metadata"].get("ID")}

        for entry in self.entries:
            self._validate_entry(entry)

        self._check_duplicate_ids()
        self._check_broken_refs()
        self._check_commit_consistency()

        return {
            "valid": len(self.errors) == 0,
            "total_entries": len(self.entries),
            "errors": self.errors,
            "warnings": self.warnings,
        }

    def _validate_entry(self, entry: dict[str, Any]) -> None:
        meta = entry["metadata"]
        path = entry["path"]
        rel = path.relative_to(self.tracker_dir) if self.tracker_dir in path.parents else path

        for field in REQUIRED_FIELDS:
            if field not in meta or meta[field] is None:
                self.errors.append({"path": str(rel), "field": field, "issue": "missing"})

        schema_v = meta.get("SCHEMA")
        if schema_v is not None and schema_v > SCHEMA_CURRENT:
            self.warnings.append({"path": str(rel), "field": "SCHEMA", "issue": f"newer schema ({schema_v}) than tool ({SCHEMA_CURRENT})"})

        entry_id = str(meta.get("ID", ""))
        type_ = str(meta.get("TYPE", "")).lower()
        prefix = entry_id.split("-")[0] if "-" in entry_id else ""

        if type_ in TYPE_PREFIXES and prefix != TYPE_PREFIXES[type_]:
            self.warnings.append({"path": str(rel), "field": "ID", "issue": f"ID prefix '{prefix}' does not match type '{type_}' (expected '{TYPE_PREFIXES[type_]}')"})

        if type_ not in VALID_TYPES:
            self.errors.append({"path": str(rel), "field": "TYPE", "issue": f"invalid type '{type_}'"})

        status = str(meta.get("STATUS", ""))
        if status and status not in VALID_STATUSES:
            self.errors.append({"path": str(rel), "field": "STATUS", "issue": f"invalid status '{status}'"})

        priority = meta.get("PRIORITY")
        if priority and priority not in VALID_PRIORITIES:
            self.errors.append({"path": str(rel), "field": "PRIORITY", "issue": f"invalid priority '{priority}'"})

        severity = meta.get("SEVERITY")
        if severity and severity not in VALID_SEVERITIES:
            self.errors.append({"path": str(rel), "field": "SEVERITY", "issue": f"invalid severity '{severity}'"})

        effort = meta.get("EFFORT")
        if effort and effort not in VALID_EFFORTS:
            self.errors.append({"path": str(rel), "field": "EFFORT", "issue": f"invalid effort '{effort}'"})

        confidence = meta.get("CONFIDENCE")
        if confidence and confidence not in VALID_CONFIDENCES:
            self.errors.append({"path": str(rel), "field": "CONFIDENCE", "issue": f"invalid confidence '{confidence}'"})

        relations = meta.get("RELATIONS") or {}
        if not isinstance(relations, dict):
            self.errors.append({"path": str(rel), "field": "RELATIONS", "issue": "must be a mapping"})
        else:
            for rel_type, targets in relations.items():
                if rel_type not in VALID_RELATION_TYPES:
                    self.warnings.append({"path": str(rel), "field": f"RELATIONS.{rel_type}", "issue": f"unknown relation type '{rel_type}'"})
                if not isinstance(targets, list):
                    self.errors.append({"path": str(rel), "field": f"RELATIONS.{rel_type}", "issue": "must be a list"})

    def _check_duplicate_ids(self) -> None:
        seen: dict[str, list[Path]] = {}
        for entry in self.entries:
            eid = entry["metadata"].get("ID")
            if not eid:
                continue
            seen.setdefault(eid, []).append(entry["path"])
        for eid, paths in seen.items():
            if len(paths) > 1:
                self.errors.append({"field": "ID", "issue": f"duplicate ID '{eid}' in {[str(p.name) for p in paths]}"})

    def _check_broken_refs(self) -> None:
        for entry in self.entries:
            meta = entry["metadata"]
            path = entry["path"]
            rel = path.relative_to(self.tracker_dir) if self.tracker_dir in path.parents else path
            relations = meta.get("RELATIONS") or {}
            for rel_type, targets in relations.items():
                if not isinstance(targets, list):
                    continue
                for target in targets:
                    if target not in self.all_ids:
                        self.warnings.append({"path": str(rel), "field": f"RELATIONS.{rel_type}", "issue": f"references '{target}' which does not exist"})

    def _check_commit_consistency(self) -> None:
        graph_path = self.tracker_dir / "graph.json"
        if not graph_path.exists():
            return
        data = json.loads(graph_path.read_text(encoding="utf-8"))
        commit_files = data.get("commit_files", {})
        if not commit_files:
            return
        for entry in self.entries:
            meta = entry["metadata"]
            eid = str(meta.get("ID", ""))
            path = entry["path"]
            rel = path.relative_to(self.tracker_dir) if self.tracker_dir in path.parents else path
            links = meta.get("LINKS", {}) or {}
            commits = links.get("commits", [])
            if not isinstance(commits, list) or not commits:
                continue
            affects = meta.get("AFFECTS", {}) or {}
            affect_files = affects.get("files", [])
            if not isinstance(affect_files, list):
                continue
            all_commit_files: set[str] = set()
            for ch in commits:
                if isinstance(ch, str):
                    all_commit_files.update(commit_files.get(ch, []))
            for f in affect_files:
                if isinstance(f, str) and f not in all_commit_files:
                    self.warnings.append({
                        "path": str(rel),
                        "field": "AFFECTS.files",
                        "issue": f"'{f}' not in linked commits' diffs — AFFECTS may be stale",
                    })
