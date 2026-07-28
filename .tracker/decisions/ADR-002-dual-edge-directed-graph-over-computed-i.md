---
SCHEMA: 2
FORMAT: project-tracker
ID: ADR-002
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
  related:
  - ADR-001
AFFECTS: null
LINKS:
  commits:
  - 3b397a5
CREATED_BY: null
UPDATED_BY: null
CREATED_AT: '2026-07-28T03:00:28.594607+00:00'
UPDATED_AT: '2026-07-28T03:00:28.594607+00:00'
---

# Dual-edge directed graph over COMPUTED injection

## Background

Rebuild injected COMPUTED backlinks into every .md file, causing
file churn, mtime updates, and git diff noise on every cycle. The
inverse_edges dict and compute_backlinks() materialized relations on
demand instead of storing them persistently.

## Decision

Store both forward relations and incoming reverse edges on each node
in graph.json. One-pass build pushes reverse onto targets during the
relations walk. COMPUTED block injection is removed entirely --
graph.json is the single source of truth. Rebuild writes zero .md files.

## Verification

22 tests pass, rebuild idempotent (same MD5 before/after), graph.json
has reverse key on every node.