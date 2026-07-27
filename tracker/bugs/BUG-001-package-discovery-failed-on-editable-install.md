---
SCHEMA: 2
FORMAT: project-tracker
ID: BUG-001
TYPE: bug
STATUS: DONE
PRIORITY: High
SEVERITY: null
EFFORT: null
OWNER: null
CONFIDENCE: Medium
TAGS:
- packaging
RELATIONS: null
AFFECTS: null
LINKS: null
CREATED_BY: null
UPDATED_BY: null
---

# Package discovery failed on editable install

## Background

assets/ directory at repo root was detected as a top-level package by setuptools, breaking pip install -e. Fixed by adding explicit [tool.setuptools.packages.find] include directive to pyproject.toml.

## Investigation


## Decision


## Implementation


## Verification


## Follow-up
