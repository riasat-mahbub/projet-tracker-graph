---
SCHEMA: 2
FORMAT: project-tracker
ID: FEAT-004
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
  implements:
  - ADR-004
  depends_on:
  - FEAT-007
AFFECTS:
  files:
  - tracker/commands/affects.py
  - tracker/__init__.py
  - tracker/cli.py
LINKS:
  commits:
  - 3b397a5
  - ab0a8f1
CREATED_BY: null
UPDATED_BY: null
CREATED_AT: '2026-07-28T03:00:28.597904+00:00'
UPDATED_AT: '2026-07-28T03:00:28.597904+00:00'
---

# tracker affects CLI and API

## Implementation

New tracker affects <path> CLI command finds entries that affect a
file. Uses commit_files as primary source (intersection of commit hashes
from commit_files and entry_commits) with AFFECTS.files as legacy
fallback. Corresponding Tracker.affects(path) API method.