---
SCHEMA: 2
FORMAT: project-tracker
ID: FEAT-007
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
AFFECTS:
  files:
  - tracker/services/commit_resolver.py
  - tracker/services/graph_builder.py
  - tracker/services/validator.py
  - tracker/commands/affects.py
  - tracker/__init__.py
LINKS:
  commits:
  - ab0a8f1
CREATED_BY: null
UPDATED_BY: null
CREATED_AT: '2026-07-28T03:00:28.599232+00:00'
UPDATED_AT: '2026-07-28T03:00:28.599232+00:00'
---

# commit_files cache during rebuild

## Implementation

New commit_resolver service runs git diff-tree for each unique commit
hash in LINKS.commits across all entries during graph build. Stores
commit_files (hash -> file list) and entry_commits (entry ID -> commits)
in graph.json. Validator warns when AFFECTS.files lists a path not in
any linked commit.