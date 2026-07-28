---
SCHEMA: 2
FORMAT: project-tracker
ID: FEAT-001
TYPE: feature
STATUS: DONE
PRIORITY: null
SEVERITY: null
EFFORT: null
OWNER: null
CONFIDENCE: Medium
TAGS: null
RELATIONS:
  epic:
  - EPIC-001
AFFECTS:
  files:
  - tracker/_utils.py
  - tracker/cli.py
  - tracker/__init__.py
LINKS:
  commits:
  - 6fc67c7
CREATED_BY: null
UPDATED_BY: null
CREATED_AT: '2026-07-28T03:00:28.596468+00:00'
UPDATED_AT: '2026-07-28T03:00:28.596468+00:00'
---

# Configurable data directory

## Implementation

Centralized find_tracker_root() in tracker/_utils.py, used by all
command files. Added TRACKER_DIR env var and --tracker-dir CLI flag.
tracker init respects get_tracker_dir_name() for the default path.