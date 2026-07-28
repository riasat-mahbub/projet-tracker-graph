import re
from pathlib import Path
from typing import Any

import yaml

from tracker.models.schema import TYPE_PREFIXES, TYPE_TO_FOLDER, SCHEMA_CURRENT
from tracker.parsers.frontmatter import parse_entry, format_entry


V1_LINK_PATTERN = re.compile(r"(?P<key>[\w-]+)=(?P<value>[\w-]+)")

LINK_MAP = {
    "fix-commit": ("LINKS", "commits"),
    "related-feature": ("RELATIONS", "related"),
    "related-issue": ("RELATIONS", "related"),
    "related-adr": ("RELATIONS", "related"),
    "parent": ("RELATIONS", "parent"),
    "depends-on": ("RELATIONS", "depends_on"),
    "blocks": ("RELATIONS", "blocks"),
    "epic": ("RELATIONS", "epic"),
}


class TrackerMigrator:
    def __init__(self, tracker_dir: Path):
        self.tracker_dir = tracker_dir
        self.migrated: list[str] = []
        self.warnings: list[str] = []
        self.errors: list[str] = []

    def migrate(self, target_schema: int = 2) -> dict[str, Any]:
        if target_schema != 2:
            return {"migrated": 0, "errors": [f"Unsupported target schema {target_schema}"]}

        for folder in list(self.tracker_dir.iterdir()):
            if not folder.is_dir() or folder.name.startswith("."):
                continue
            for p in sorted(folder.glob("*.md")):
                if p.name.lower() in ("index.md", "readme.md", "_template.md"):
                    continue
                try:
                    self._migrate_file(p, folder.name)
                except (ValueError, yaml.YAMLError) as e:
                    self.errors.append(f"{p.name}: {e}")

        self._regenerate_indexes()
        return {
            "migrated": len(self.migrated),
            "warnings": self.warnings,
            "errors": self.errors,
        }

    def _migrate_file(self, path: Path, current_folder: str) -> None:
        entry = parse_entry(path)
        meta = entry["metadata"]

        schema = meta.get("SCHEMA")
        if schema is not None and schema >= 2:
            return

        self.migrated.append(path.name)
        old_id = str(meta.get("ID", ""))
        type_ = str(meta.get("TYPE", "bug")).lower()
        prefix = TYPE_PREFIXES.get(type_, "BUG")

        new_id = f"{prefix}-{old_id.zfill(3)}" if not old_id.startswith(prefix) else old_id
        meta["ID"] = new_id
        meta["SCHEMA"] = SCHEMA_CURRENT
        meta.pop("SUMMARY", None)

        v1_links = meta.get("LINKS", "")
        if isinstance(v1_links, str) and v1_links.strip():
            new_links: dict[str, Any] = {}
            new_relations: dict[str, Any] = {}
            for match in V1_LINK_PATTERN.finditer(v1_links):
                key, value = match.group("key"), match.group("value")
                mapping = LINK_MAP.get(key)
                if mapping is None:
                    self.warnings.append(f"{path.name}: unknown link key '{key}', storing in LINKS.raw")
                    new_links.setdefault("raw", [])
                    new_links["raw"].append(f"{key}={value}")
                    continue
                section, subsection = mapping
                if section == "LINKS":
                    new_links.setdefault(subsection, [])
                    new_links[subsection].append(value)
                elif section == "RELATIONS":
                    known_prefixes = set(TYPE_PREFIXES.values())
                    existing_prefix = value.split("-")[0] if "-" in value else ""
                    if existing_prefix in known_prefixes:
                        ref = value
                    else:
                        related_type = meta.get("TYPE", "bug")
                        if subsection == "related" and key == "related-feature":
                            related_prefix = "FEAT"
                        elif subsection == "related" and key == "related-issue":
                            related_prefix = "TASK"
                        elif subsection == "related" and key == "related-adr":
                            related_prefix = "ADR"
                        else:
                            related_prefix = TYPE_PREFIXES.get(related_type, "BUG")
                        ref = f"{related_prefix}-{value.zfill(3)}"
                    new_relations.setdefault(subsection, [])
                    new_relations[subsection].append(ref)
            if new_links:
                meta["LINKS"] = new_links
            if new_relations:
                existing = meta.get("RELATIONS", {}) or {}
                for k, v in new_relations.items():
                    existing.setdefault(k, [])
                    existing[k].extend(v_ for v_ in v if v_ not in existing[k])
                meta["RELATIONS"] = existing
        elif isinstance(v1_links, dict):
            pass
        else:
            meta.pop("LINKS", None)

        new_folder = TYPE_TO_FOLDER.get(type_, current_folder)
        expected_dir = self.tracker_dir / new_folder
        expected_dir.mkdir(exist_ok=True)
        target_path = expected_dir / f"{new_id}-{path.stem.split('-', 1)[-1] if '-' in path.stem else path.stem}.md"

        body = entry["body"]
        if not body.strip() or body.strip() == "Full details. For bugs: what happened, root cause.\nFor features: what it does, why it matters.\nFor issues: context, impact, resolution if applicable.":
            body = f"# {meta.get('NAME', meta.get('NAME', path.stem))}\n\n## Background\n\n## Investigation\n\n## Decision\n\n## Implementation\n\n## Verification\n\n## Follow-up\n"

        self._write_migrated(path, target_path, meta, body)
        if path != target_path:
            path.unlink(missing_ok=True)

    def _write_migrated(self, old_path: Path, new_path: Path, meta: dict, body: str) -> None:
        new_path.parent.mkdir(parents=True, exist_ok=True)
        meta.pop("COMPUTED", None)
        new_path.write_text(format_entry(meta, body), encoding="utf-8")

    def _regenerate_indexes(self) -> None:
        from tracker.services.graph_builder import GraphBuilder
        entries = []
        for folder in self.tracker_dir.iterdir():
            if not folder.is_dir() or folder.name.startswith("."):
                continue
            for p in sorted(folder.glob("*.md")):
                if p.name.lower() in ("index.md", "readme.md", "_template.md"):
                    continue
                try:
                    entries.append(parse_entry(p))
                except (ValueError, yaml.YAMLError):
                    pass
        graph = GraphBuilder(entries, tracker_dir=self.tracker_dir).build()
        from tracker.services.dashboard_builder import DashboardBuilder
        DashboardBuilder(self.tracker_dir, entries, graph).rebuild_all()
