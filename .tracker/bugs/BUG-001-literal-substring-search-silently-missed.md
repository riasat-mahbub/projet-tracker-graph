---
SCHEMA: 2
FORMAT: project-tracker
ID: BUG-001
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
  - FEAT-003
AFFECTS:
  files:
  - tracker/services/searcher.py
LINKS:
  commits:
  - 3e6672f
CREATED_BY: null
UPDATED_BY: null
CREATED_AT: '2026-07-28T03:00:28.599669+00:00'
UPDATED_AT: '2026-07-28T03:00:28.599669+00:00'
---

# Literal-substring search silently missed multi-word queries

## Background

Search used q in value.lower() -- literal substring matching treated
the entire query as one string. tracker search "login race condition"
returned nothing when the entry said "race condition on login" -- the
words appeared but not as a contiguous substring.

## Resolution

BM25F search splits the query into independent terms with OR-match.
Each term contributes to the score independently. Same query now finds
the entry and scores it by how many terms appear and where (frontmatter
matches carry 3x weight over body matches).