---
SCHEMA: 2
FORMAT: project-tracker
ID: BUG-003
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
CREATED_AT: '2026-07-28T03:00:28.600624+00:00'
UPDATED_AT: '2026-07-28T03:00:28.600624+00:00'
---

# Migrator double-prefixes already-prefixed entry IDs

## Background

V1 migration always prepended the source type prefix regardless of
whether the value already had a known prefix. depends-on=FEAT-018
became BUG-FEAT-018 when migrating a bug entry.

## Resolution

Check if the value already has a known TYPE_PREFIXES prefix before
prepending. If found, use the value as-is.