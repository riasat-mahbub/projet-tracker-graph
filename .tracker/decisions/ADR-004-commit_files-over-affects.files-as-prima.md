---
SCHEMA: 2
FORMAT: project-tracker
ID: ADR-004
TYPE: adr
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
AFFECTS: null
LINKS:
  commits:
  - ab0a8f1
CREATED_BY: null
UPDATED_BY: null
CREATED_AT: '2026-07-28T03:00:28.595925+00:00'
UPDATED_AT: '2026-07-28T03:00:28.595925+00:00'
---

# commit_files over AFFECTS.files as primary source

## Background

AFFECTS.files required agents to manually list which source files an
entry touched. The same information already existed in LINKS.commits --
git diff-tree can extract it automatically. Requiring agents to
maintain both meant AFFECTS.files would inevitably drift.

## Options considered

1. Conservative over-broad: commit_files maps every file in a commit
to ALL entries that link that commit. If a commit serves multiple
entries, all entries are returned for any file in the commit. Stale
AFFECTS.files is a fallback. Chosen -- never false negatives.
2. Sub-commit scoping: LINKS.commits entries include per-entry file
lists. More precise but reintroduces the data-integrity problem.
3. Conventional commit messages: parse commit messages for file scoping.
Depends on agent writing structured messages.

## Decision

Conservative over-broad. Git diff-tree runs during rebuild to cache
commit_files in graph.json. tracker affects uses commit_files as
primary source, AFFECTS.files as legacy fallback. Validator warns when
AFFECTS.files lists a path not in linked commits.