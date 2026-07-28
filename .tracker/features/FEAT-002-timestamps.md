---
SCHEMA: 2
FORMAT: project-tracker
ID: FEAT-002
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
  - tracker/models/schema.py
  - tracker/commands/new.py
  - tracker/commands/close.py
  - assets/_template.md
LINKS:
  commits:
  - 06384ef
CREATED_BY: null
UPDATED_BY: null
CREATED_AT: '2026-07-28T03:00:28.597025+00:00'
UPDATED_AT: '2026-07-28T03:00:28.597025+00:00'
---

# Timestamps

## Implementation

Added CREATED_AT and UPDATED_AT timestamp fields to OPTIONAL_FIELDS.
Auto-set both on entry creation (new.py) and update UPDATED_AT on close
(close.py). ISO 8601 format with UTC timezone. Template updated.