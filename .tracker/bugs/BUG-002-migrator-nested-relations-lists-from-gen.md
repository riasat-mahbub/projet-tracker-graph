---
SCHEMA: 2
FORMAT: project-tracker
ID: BUG-002
TYPE: bug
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
  fixed_by:
  - FEAT-006
AFFECTS:
  files:
  - tracker/services/migrator.py
LINKS:
  commits:
  - 5f374ee
CREATED_BY: null
UPDATED_BY: null
CREATED_AT: '2026-07-28T03:00:28.600187+00:00'
UPDATED_AT: '2026-07-28T03:00:28.600187+00:00'
---

# Migrator nested RELATIONS lists from generator bug

## Background

existing[k].extend(v for v_ in v if v_ not in existing[k]) yielded v
(the full list) instead of v_ (each element). This caused RELATIONS
values to be nested lists like [[FEAT-018]] instead of [FEAT-018],
breaking GraphBuilder iteration.

## Resolution

Changed to extend(v_ for v_ in v if v_ not in existing[k]).
Discovered by test_migrator.py.