---
SCHEMA: 2
FORMAT: project-tracker
ID: ADR-003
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
  - 3e6672f
CREATED_BY: null
UPDATED_BY: null
CREATED_AT: '2026-07-28T03:00:28.595406+00:00'
UPDATED_AT: '2026-07-28T03:00:28.595406+00:00'
---

# BM25F search over literal substring

## Background

Search used literal substring matching ("q in value.lower()"). A
query like "login race condition" only matched if that exact phrase
appeared verbatim; "race condition on login" returned zero results.
This silently told agents "no related work exists" when the truth was
"your search syntax was wrong."

## Decision

Hand-rolled BM25F (no new dependencies). Two fields with weights:
frontmatter 3.0, body 1.0. Query split into terms with OR-match and
bonus for matching more terms. IDF and per-field scores computed live
at search time (no persisted index).

## Verification

8 search tests pass. "login race condition" matches "race condition
on login" with frontmatter hits outranking body-only matches.