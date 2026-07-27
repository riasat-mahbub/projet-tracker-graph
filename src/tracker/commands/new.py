from pathlib import Path
from typing import Any

import yaml

from tracker.models.schema import TYPE_PREFIXES, TYPE_TO_FOLDER, SCHEMA_CURRENT
from tracker.parsers.frontmatter import parse_entry, scan_entries


def cmd_new(args) -> None:
    root = _find_tracker_root(Path.cwd())
    type_ = args.type
    name = args.name
    entry = create_entry(
        root, type_, name,
        summary=args.summary,
        status=args.status or "PROPOSED",
        tags=args.tags,
        priority=getattr(args, "priority", None),
        severity=getattr(args, "severity", None),
        effort=getattr(args, "effort", None),
        owner=getattr(args, "owner", None),
        description=args.description,
    )
    print(f"Created {entry['path']}")


def create_entry(tracker_dir: Path, type_: str, name: str, **kw) -> dict[str, Any]:
    folder = tracker_dir / TYPE_TO_FOLDER[type_]
    folder.mkdir(parents=True, exist_ok=True)

    entry_id = _next_id(tracker_dir, type_)
    slug = _slugify(name)
    filename = f"{entry_id}-{slug}.md"
    path = folder / filename

    summary = kw.get("summary") or name
    status = kw.get("status", "PROPOSED")
    tags = kw.get("tags", "")
    if isinstance(tags, str):
        tags = [t.strip() for t in tags.split(",") if t.strip()]

    metadata = {
        "SCHEMA": SCHEMA_CURRENT,
        "FORMAT": "project-tracker",
        "ID": entry_id,
        "TYPE": type_,
        "STATUS": status,
        "PRIORITY": kw.get("priority") or None,
        "SEVERITY": kw.get("severity") or None,
        "EFFORT": kw.get("effort") or None,
        "OWNER": kw.get("owner") or None,
        "CONFIDENCE": "Medium",
        "TAGS": tags if tags else None,
        "RELATIONS": None,
        "AFFECTS": None,
        "LINKS": None,
        "CREATED_BY": None,
        "UPDATED_BY": None,
    }

    description = kw.get("description")
    if description:
        body = f"# {name}\n\n## Background\n\n{description}\n\n## Investigation\n\n\n## Decision\n\n\n## Implementation\n\n\n## Verification\n\n\n## Follow-up\n"
    else:
        body = f"# {name}\n\n## Background\n\n\n## Investigation\n\n\n## Decision\n\n\n## Implementation\n\n\n## Verification\n\n\n## Follow-up\n"

    from tracker.parsers.frontmatter import format_entry
    path.write_text(format_entry(metadata, None, body), encoding="utf-8")

    from tracker.commands.rebuild import cmd_rebuild
    cmd_rebuild(None)

    return {"path": str(path), "id": entry_id}


def _next_id(tracker_dir: Path, type_: str) -> str:
    prefix = TYPE_PREFIXES[type_]
    max_num = 0
    for entry in scan_entries(tracker_dir):
        eid = entry["metadata"].get("ID", "")
        if eid.startswith(prefix):
            try:
                num = int(eid.split("-", 1)[1])
                max_num = max(max_num, num)
            except (ValueError, IndexError):
                pass
    return f"{prefix}-{max_num + 1:03d}"


def _slugify(name: str) -> str:
    import re
    slug = name.strip().lower()
    slug = re.sub(r"[^a-z0-9]+", "-", slug)
    return slug.strip("-")


def _find_tracker_root(start: Path) -> Path:
    cur = start.resolve()
    for candidate in [cur] + list(cur.parents):
        maybe = candidate / "tracker"
        if maybe.is_dir():
            return maybe
    return start / "tracker"
