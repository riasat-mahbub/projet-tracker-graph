from pathlib import Path
from typing import Any

from tracker.parsers.frontmatter import parse_entry, write_entry


def cmd_close(args) -> None:
    root = _find_tracker_root(Path.cwd())
    result = close_entry(root, args.id, args.resolution or "")
    print(f"Closed {result['id']}")


def close_entry(tracker_dir: Path, entry_id: str, resolution: str) -> dict[str, Any]:
    for folder in tracker_dir.iterdir():
        if not folder.is_dir() or folder.name.startswith("."):
            continue
        for p in folder.glob("*.md"):
            if p.name.lower() in ("index.md", "readme.md", "_template.md"):
                continue
            try:
                entry = parse_entry(p)
            except Exception:
                continue
            if entry["metadata"].get("ID") == entry_id:
                entry["metadata"]["STATUS"] = "DONE"
                entry["metadata"]["UPDATED_BY"] = "tracker close"
                if resolution:
                    body = entry["body"].rstrip()
                    if "## Verification" in body:
                        body = body.replace("## Verification", f"## Resolution\n\n{resolution}\n\n## Verification")
                    else:
                        body = body + f"\n\n## Resolution\n\n{resolution}\n"
                    entry["body"] = body
                write_entry(p, entry["metadata"], entry.get("computed"), entry["body"])

                from tracker.commands.rebuild import cmd_rebuild
                cmd_rebuild(None)

                return {"id": entry_id, "path": str(p)}
    raise ValueError(f"Entry '{entry_id}' not found")


def _find_tracker_root(start: Path) -> Path:
    cur = start.resolve()
    for candidate in [cur] + list(cur.parents):
        maybe = candidate / "tracker"
        if maybe.is_dir():
            return maybe
    return start / "tracker"
