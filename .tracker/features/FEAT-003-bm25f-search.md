---
SCHEMA: 2
FORMAT: project-tracker
ID: FEAT-003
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
  - ADR-003
AFFECTS:
  files:
  - tracker/services/searcher.py
LINKS:
  commits:
  - 3e6672f
CREATED_BY: null
UPDATED_BY: null
CREATED_AT: '2026-07-28T03:00:28.597465+00:00'
UPDATED_AT: '2026-07-28T03:00:28.597465+00:00'
---

# BM25F search

## Implementation

Hand-rolled BM25F searcher. Two fields with weights: frontmatter 3.0,
body 1.0. Tokenizes query into terms with regex [a-z0-9]+. IDF
computed per query term from the live corpus at search time. Multi-word
queries use OR-match with higher scores for matching more terms.