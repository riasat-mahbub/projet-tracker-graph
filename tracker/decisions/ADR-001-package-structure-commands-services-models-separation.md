---
SCHEMA: 2
FORMAT: project-tracker
ID: ADR-001
TYPE: adr
STATUS: DONE
PRIORITY: High
SEVERITY: null
EFFORT: null
OWNER: null
CONFIDENCE: Medium
TAGS:
- architecture
RELATIONS: null
AFFECTS: null
LINKS: null
CREATED_BY: null
UPDATED_BY: null
---

# Package structure: commands services models separation

## Background

Split into commands/ (thin wrappers), services/ (business logic), models/ (data types), parsers/ (I/O), and templates/ (output). Each command file is ~5-15 lines, each service is independently testable.

## Investigation


## Decision


## Implementation


## Verification


## Follow-up
