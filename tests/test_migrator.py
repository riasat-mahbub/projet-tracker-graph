from pathlib import Path

from tracker.models.schema import SCHEMA_CURRENT
from tracker.services.migrator import TrackerMigrator
from tracker.parsers.frontmatter import parse_entry


V1_TEMPLATE = """---
SCHEMA: 1
ID: 4
TYPE: bug
STATUS: PROPOSED
PRIORITY: High
SUMMARY: Short description
LINKS: depends-on=FEAT-018 fix-commit=abc123f
---
# Title

## Background

Full details.
"""

V1_TEMPLATE_NO_LINKS = """---
SCHEMA: 1
ID: 42
TYPE: feature
STATUS: DONE
---
# Feature done

Implemented.
"""


def _make_tracker(tmp_path: Path, filename: str, content: str) -> Path:
    bugs = tmp_path / "bugs"
    bugs.mkdir(parents=True, exist_ok=True)
    p = bugs / filename
    p.write_text(content, encoding="utf-8")
    return tmp_path


def test_migrate_bumps_schema(tmp_path):
    td = _make_tracker(tmp_path, "4-bug.md", V1_TEMPLATE)
    migrator = TrackerMigrator(td)
    report = migrator.migrate(2)
    assert report["migrated"] == 1
    # Find the migrated file
    migrated = list(td.rglob("BUG-004-*.md"))
    assert len(migrated) == 1
    entry = parse_entry(migrated[0])
    assert entry["metadata"]["SCHEMA"] == SCHEMA_CURRENT


def test_migrate_converts_id(tmp_path):
    td = _make_tracker(tmp_path, "4-bug.md", V1_TEMPLATE)
    TrackerMigrator(td).migrate(2)
    migrated = list(td.rglob("BUG-004-*.md"))
    assert len(migrated) == 1
    entry = parse_entry(migrated[0])
    assert entry["metadata"]["ID"] == "BUG-004"


def test_migrate_converts_links(tmp_path):
    td = _make_tracker(tmp_path, "4-bug.md", V1_TEMPLATE)
    TrackerMigrator(td).migrate(2)
    migrated = list(td.rglob("BUG-004-*.md"))
    entry = parse_entry(migrated[0])
    relations = entry["metadata"].get("RELATIONS", {}) or {}
    links = entry["metadata"].get("LINKS", {}) or {}
    assert "FEAT-018" in relations.get("depends_on", [])
    assert "abc123f" in links.get("commits", [])


def test_migrate_removes_old_file(tmp_path):
    td = _make_tracker(tmp_path, "4-bug.md", V1_TEMPLATE)
    old_path = td / "bugs" / "4-bug.md"
    assert old_path.exists()
    TrackerMigrator(td).migrate(2)
    assert not old_path.exists()


def test_migrate_skips_v2(tmp_path):
    td = _make_tracker(tmp_path, "BUG-042-feat.md",
                       "---\nSCHEMA: 2\nID: BUG-042\nTYPE: bug\nSTATUS: DONE\n---\n\nBody.\n")
    report = TrackerMigrator(td).migrate(2)
    assert report["migrated"] == 0


def test_migrate_no_links(tmp_path):
    td = _make_tracker(tmp_path, "42-feature.md", V1_TEMPLATE_NO_LINKS)
    report = TrackerMigrator(td).migrate(2)
    assert report["migrated"] == 1
    migrated = list(td.rglob("FEAT-042-*.md"))
    assert len(migrated) == 1
    entry = parse_entry(migrated[0])
    assert entry["metadata"]["ID"] == "FEAT-042"
    assert entry["metadata"]["SCHEMA"] == SCHEMA_CURRENT
