from pathlib import Path
from tracker._utils import get_tracker_dir_name
from tracker.models.schema import TYPE_TO_FOLDER, SCHEMA_CURRENT


def cmd_init(args) -> None:
    root = Path(args.path or get_tracker_dir_name())
    root.mkdir(parents=True, exist_ok=True)
    for folder in set(TYPE_TO_FOLDER.values()):
        (root / folder).mkdir(exist_ok=True)

    template_path = root / "_template.md"
    if not template_path.exists():
        bundled = Path(__file__).parent.parent.parent / "assets" / "_template.md"
        if bundled.exists():
            template_path.write_text(bundled.read_text(encoding="utf-8"), encoding="utf-8")
        else:
            template_path.write_text(_default_template(), encoding="utf-8")

    from tracker.commands.rebuild import cmd_rebuild
    cmd_rebuild(args)
    print(f"Initialized SCHEMA {SCHEMA_CURRENT} tracker at {root}/")


def _default_template() -> str:
    return """---
SCHEMA: 2
FORMAT: project-tracker
ID: BUG-001
TYPE: bug
STATUS: PROPOSED
PRIORITY: Medium
SEVERITY: Medium
EFFORT: M
OWNER:
CONFIDENCE: Medium
TAGS:
RELATIONS:
AFFECTS:
LINKS:
CREATED_BY:
UPDATED_BY:
---
# Title

## Background

## Investigation

## Decision

## Implementation

## Verification

## Follow-up
"""
