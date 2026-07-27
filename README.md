# project-tracker-graph

A Python tool and library for maintaining a file-based project knowledge graph.
Every bug, feature, decision (ADR), task, epic, and doc lives as a Markdown file
with YAML frontmatter.  A `rebuild` step generates dashboards, a JSON adjacency
graph, and automatic backlinks so coding agents can walk the project structure
without parsing every file.

## Quickstart

```bash
pip install pyyaml

# From the repo root (editable install):
pip install -e .

# Or without installing:
python -m tracker init
```

## Usage

```bash
# Scaffold a tracker/ in the current project
tracker init

# Create entries
tracker new bug "Login race condition" --priority High
tracker new feature "Bulk export" --effort L
tracker new adr "Choose Postgres over MySQL" --status DONE
tracker new task "Audit dependencies" --tags security
tracker new epic "Authentication rewrite"

# Close an entry
tracker close BUG-001 --resolution "Fixed with write lock"

# Validate everything
tracker validate

# Regenerate dashboards, graph.json, and backlinks
tracker rebuild

# Upgrade from tracker v1 format
tracker migrate

# Auto-fix common issues
tracker doctor

# Search
tracker search "authentication"

# Stats
tracker stats
```

## API

```python
from tracker import Tracker

t = Tracker(".")                # or a path to the project root
t.validate()
t.rebuild()
t.search("auth")
stats = t.stats()
```

## Directory layout

```
tracker/
├── README.md              # generated dashboard
├── _template.md            # entry template
├── graph.json              # generated adjacency list
├── bugs/                   # BUG-001-*.md
├── features/               # FEAT-023-*.md
├── decisions/              # ADR-004-*.md
├── tasks/                  # TASK-017-*.md
├── epics/                  # EPIC-001-*.md
└── docs/                   # DOC-002-*.md
```

## Schema

Every entry uses YAML frontmatter with a Markdown body:

```yaml
---
SCHEMA: 2
FORMAT: project-tracker
ID: BUG-001
TYPE: bug
STATUS: IN_PROGRESS
PRIORITY: High
SEVERITY: Critical
EFFORT: M
OWNER: Agent
CONFIDENCE: High
TAGS:
  - auth
  - race-condition
RELATIONS:
  depends_on:
    - FEAT-018
  blocks:
    - TASK-003
  epic:
    - EPIC-001
AFFECTS:
  modules:
    - authentication
  files:
    - backend/api/auth.py
LINKS:
  commits:
    - abc123f
CREATED_BY: Human
UPDATED_BY: Agent
COMPUTED:
  referenced_by:
    - BUG-003
  epic: EPIC-001
---
# Title

## Background

## Investigation

## Decision

## Implementation

## Verification

## Follow-up
```
