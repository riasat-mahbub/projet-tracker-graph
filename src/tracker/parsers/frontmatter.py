import yaml
from pathlib import Path
from typing import Any

SCHEMA_SOURCE = object()
COMPUTED_SOURCE = object()


def parse_entry(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    parts = text.split("---", 2)
    if len(parts) < 3:
        raise ValueError(f"Missing frontmatter delimiters in {path}")
    raw_yaml, body = parts[1], parts[2]
    metadata = yaml.safe_load(raw_yaml) or {}
    authored = {k: v for k, v in metadata.items() if k != "COMPUTED"}
    computed = metadata.get("COMPUTED", {})
    return {
        "metadata": authored,
        "computed": computed,
        "body": body.lstrip("\n") if body else "",
        "path": path,
    }


def format_entry(metadata: dict, computed: dict | None, body: str) -> str:
    output = dict(metadata)
    if computed:
        output["COMPUTED"] = computed
    yaml_str = yaml.dump(
        output,
        default_flow_style=False,
        sort_keys=False,
        allow_unicode=True,
        width=80,
    )
    return f"---\n{yaml_str}---\n\n{body}"


def write_entry(path: Path, metadata: dict, computed: dict | None, body: str) -> None:
    path.write_text(format_entry(metadata, computed, body), encoding="utf-8")


def scan_entries(tracker_dir: Path) -> list[dict[str, Any]]:
    entries = []
    for folder in tracker_dir.iterdir():
        if not folder.is_dir() or folder.name.startswith("."):
            continue
        for p in sorted(folder.glob("*.md")):
            if p.name.lower() in ("index.md", "readme.md", "_template.md"):
                continue
            try:
                entries.append(parse_entry(p))
            except (ValueError, yaml.YAMLError) as e:
                print(f"Warning: skipping {p}: {e}")
    return entries
