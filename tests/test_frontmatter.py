from pathlib import Path

from tracker.parsers.frontmatter import parse_entry, format_entry


SIMPLE_BODY = "# Test\n\nSome body content\n"


def _write(tmp_path: Path, content: str) -> Path:
    p = tmp_path / "entry.md"
    p.write_text(content, encoding="utf-8")
    return p


def test_parse_minimal(tmp_path):
    text = f"---\nSCHEMA: 2\nID: BUG-001\nTYPE: bug\nSTATUS: PROPOSED\n---\n\n{SIMPLE_BODY}"
    entry = parse_entry(_write(tmp_path, text))
    assert entry["metadata"]["ID"] == "BUG-001"
    assert entry["metadata"]["TYPE"] == "bug"
    assert entry["metadata"]["STATUS"] == "PROPOSED"
    assert entry["body"] == SIMPLE_BODY


def test_parse_strips_computed(tmp_path):
    text = f"---\nSCHEMA: 2\nID: BUG-001\nTYPE: bug\nSTATUS: DONE\nCOMPUTED:\n  referenced_by:\n    - FEAT-002\n---\n\n{SIMPLE_BODY}"
    entry = parse_entry(_write(tmp_path, text))
    assert "COMPUTED" not in entry["metadata"]


def test_parse_no_computed(tmp_path):
    text = f"---\nSCHEMA: 2\nID: TASK-001\nTYPE: task\nSTATUS: IN_PROGRESS\n---\n\n{SIMPLE_BODY}"
    entry = parse_entry(_write(tmp_path, text))
    assert "COMPUTED" not in entry
    assert entry["metadata"]["ID"] == "TASK-001"


def test_round_trip_preserves_fields(tmp_path):
    meta = {
        "SCHEMA": 2,
        "FORMAT": "project-tracker",
        "ID": "BUG-001",
        "TYPE": "bug",
        "STATUS": "IN_PROGRESS",
        "PRIORITY": "High",
        "TAGS": ["auth", "race-condition"],
    }
    body = "# Login race\n\n## Background\n\nSome description here.\n"
    formatted = format_entry(meta, body)
    entry = parse_entry(_write(tmp_path, formatted))
    for k, v in meta.items():
        assert entry["metadata"][k] == v, f"Field {k} differs after round-trip"
    assert entry["body"] == body


def test_round_trip_with_stale_computed(tmp_path):
    text = f"---\nSCHEMA: 2\nID: FEAT-002\nTYPE: feature\nSTATUS: DONE\nCOMPUTED:\n  referenced_by:\n    - BUG-001\n---\n\nDone.\n"
    entry = parse_entry(_write(tmp_path, text))
    assert "COMPUTED" not in entry["metadata"]
    body = "# A feature\n\nDone.\n"
    formatted = format_entry({"SCHEMA": 2, "ID": "FEAT-002", "TYPE": "feature", "STATUS": "DONE"}, body)
    assert "COMPUTED" not in formatted


def test_format_never_emits_computed(tmp_path):
    meta = {"SCHEMA": 2, "ID": "BUG-001", "TYPE": "bug", "STATUS": "PROPOSED"}
    body = "No computed.\n"
    formatted = format_entry(meta, body)
    assert "COMPUTED" not in formatted


def test_parse_list_fields(tmp_path):
    text = f"---\nSCHEMA: 2\nID: BUG-001\nTYPE: bug\nSTATUS: PROPOSED\nTAGS:\n  - auth\n  - critical\n---\n\n{SIMPLE_BODY}"
    entry = parse_entry(_write(tmp_path, text))
    assert entry["metadata"]["TAGS"] == ["auth", "critical"]


def test_parse_dict_field(tmp_path):
    text = f"---\nSCHEMA: 2\nID: BUG-001\nTYPE: bug\nSTATUS: PROPOSED\nAFFECTS:\n  files:\n    - backend/api/auth.py\n---\n\n{SIMPLE_BODY}"
    entry = parse_entry(_write(tmp_path, text))
    assert entry["metadata"]["AFFECTS"]["files"] == ["backend/api/auth.py"]
