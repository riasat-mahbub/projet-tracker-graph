---
SCHEMA: 2
FORMAT: project-tracker
ID: FEAT-005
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
  - ADR-002
AFFECTS:
  files:
  - tracker/services/graph_builder.py
  - tracker/services/dashboard_builder.py
  - tracker/parsers/frontmatter.py
  - tracker/services/migrator.py
  - tracker/services/doctor.py
LINKS:
  commits:
  - 3b397a5
CREATED_BY: null
UPDATED_BY: null
CREATED_AT: '2026-07-28T03:00:28.598339+00:00'
UPDATED_AT: '2026-07-28T03:00:28.598339+00:00'
---

# Dual-edge graph plus zero-file rebuild

## Implementation

GraphBuilder.build() walks relations once, pushes both forward relations
and reverse edges onto each target node. Removed inverse_edges dict and
compute_backlinks(). graph.json nodes now include reverse key. Removed
_inject_computed from DashboardBuilder. format_entry/write_entry no
longer take computed parameter. Rebuild writes zero .md files.