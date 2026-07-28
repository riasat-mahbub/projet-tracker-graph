---
SCHEMA: 2
FORMAT: project-tracker
ID: EPIC-001
TYPE: epic
STATUS: DONE
PRIORITY: null
SEVERITY: null
EFFORT: null
OWNER: null
CONFIDENCE: Medium
TAGS: null
RELATIONS:
  contains:
  - ADR-001
  - ADR-002
  - ADR-003
  - ADR-004
  - FEAT-001
  - FEAT-002
  - FEAT-003
  - FEAT-004
  - FEAT-005
  - FEAT-006
  - FEAT-007
  - BUG-001
  - BUG-002
  - BUG-003
AFFECTS: null
LINKS:
  commits:
  - 6fc67c7
  - 06384ef
  - 3e6672f
  - 3b397a5
  - 5f374ee
  - ab0a8f1
  - b225d3f
  - e4b2e6e
CREATED_BY: null
UPDATED_BY: null
CREATED_AT: '2026-07-28T03:00:28.601056+00:00'
UPDATED_AT: '2026-07-28T03:00:28.601056+00:00'
---

# Tool v2 overhaul

## Background

Project-tracker-graph v1.0.0 had several limitations: literal-substring
search returned false negatives, rebuild caused unnecessary file churn
via COMPUTED block injection, AFFECTS.files drifted from the canonical
source in LINKS.commits, no timestamps, and no reverse file lookup.

## Scope

Four ADRs, seven features, and three bug fixes. Tool bumped to 2.0.0.
SCHEMA stays at 2 (no frontmatter format change). Skill repo updated to
reflect new commands, dual-edge graph format, and timestamp fields.