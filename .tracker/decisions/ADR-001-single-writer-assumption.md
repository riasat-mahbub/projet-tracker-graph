---
SCHEMA: 2
FORMAT: project-tracker
ID: ADR-001
TYPE: adr
STATUS: DONE
PRIORITY: null
SEVERITY: null
EFFORT: null
OWNER: null
CONFIDENCE: Medium
TAGS: null
RELATIONS: null
AFFECTS:
  files:
    - tracker/services/dashboard_builder.py
    - tracker/commands/new.py
LINKS:
  commits:
    - 6fc67c7
    - 06384ef
    - 3e6672f
    - 3b397a5
    - 5f374ee
CREATED_BY: null
UPDATED_BY: null
CREATED_AT: '2026-07-28T01:57:40.267722+00:00'
UPDATED_AT: '2026-07-28T01:57:40.267722+00:00'
---

# Single-writer assumption

## Background

The project-tracker-graph tool is designed to be invoked by AI coding agents (OpenCode,
Claude Code, Reasonix, etc.) during development sessions. As multi-agent workflows
become more common, the natural next step is multiple agents editing the same tracker
directory concurrently — either from different harnesses or different shells on the
same machine.

## Investigation

The current implementation makes no provisions for concurrent access:

- **No file locking.** When an agent calls `tracker new` or `tracker close`, the
  tool reads, modifies, and writes entry files without any advisory or mandatory lock.
- **No ID-collision detection.** ID generation (`_next_id`) scans existing entries
  to find the next number, but this is a non-atomic read-modify-write. Two agents
  calling `tracker new` simultaneously could race and produce the same ID.
- **No conflict resolution.** If two agents modify the same entry file, the last
  write wins silently — no merge, no backup, no warning.

Adding proper concurrency support (file locking, atomic ID generation, merge
conflict detection) would add significant complexity: lock files, lock servers,
or distributed coordination. For the current scale (single user, single project),

## Decision

We accept the single-writer assumption as a documented trade-off.

Specifically:
1. The tool assumes at most one agent (or human) writes to the tracker directory
   at any given time.
2. Concurrent readers are safe — `tracker search`, `tracker validate`, and
   `tracker stats` are read-only and can run in parallel.
3. Write operations (`tracker new`, `tracker close`, `tracker migrate`,
   `tracker rebuild`, `tracker doctor`) must not overlap.
4. Multi-agent workflows should serialize writes through a single coordinator
   agent, or use separate feature branches with manual merge.

## Implementation

No code changes are required for this ADR — it codifies the existing design.
The tool remains zero-dependency (only PyYAML) for its core operation. If
concurrent writes become a real requirement in the future, the recommended
approach is:

1. Add a `tracker lock` / `tracker unlock` pair using a simple PID file
   in the tracker directory with a configurable timeout.
2. Make ID generation atomic (e.g., store a counter file, increment under an
   `fcntl.flock`).
3. Optionally, add a `READY` file committing to the schema version already
   established by SCHEMA: 2.

## Verification

- `tracker validate` passes.
- `tracker rebuild` completes without error.
- Single-agent workflow from README continues to work.

## Follow-up

If concurrent writes become a real bottleneck, revisit with a proper locking
ADR and implementation. For now, document this limitation in the README and
move on.
