from pathlib import Path

from tracker.services.searcher import BM25FSearcher


def _add_entry(tracker_dir: Path, subdir: str, eid: str, name: str,
               type_: str = "bug", status: str = "PROPOSED",
               tags: list[str] | None = None,
               body: str = "") -> None:
    folder = tracker_dir / subdir
    folder.mkdir(parents=True, exist_ok=True)
    tags_yaml = ""
    if tags:
        tag_lines = "\n".join(f"    - {t}" for t in tags)
        tags_yaml = f"TAGS:\n{tag_lines}\n"
    content = (
        f"---\n"
        f"SCHEMA: 2\n"
        f"ID: {eid}\n"
        f"TYPE: {type_}\n"
        f"STATUS: {status}\n"
        f"NAME: {name}\n"
        f"{tags_yaml}"
        f"---\n\n"
        f"{body}"
    )
    (folder / f"{eid}-{name.lower().replace(' ', '-')}.md").write_text(
        content, encoding="utf-8"
    )


def test_multi_word_or_match(tmp_path):
    _add_entry(tmp_path, "bugs", "BUG-001", "Login crash",
               body="Race condition on login page")
    _add_entry(tmp_path, "bugs", "BUG-002", "Export timeout",
               body="Export hangs on large files")
    searcher = BM25FSearcher(tmp_path)
    results = searcher.search("login race condition")
    ids = [r["id"] for r in results]
    assert "BUG-001" in ids, "BUG-001 should match 'login race condition' via OR"
    assert len(results) >= 1


def test_single_term(tmp_path):
    _add_entry(tmp_path, "bugs", "BUG-001", "Auth bug", body="authentication flow broken")
    _add_entry(tmp_path, "features", "FEAT-001", "Export feature", body="export to CSV")
    searcher = BM25FSearcher(tmp_path)
    results = searcher.search("auth")
    ids = [r["id"] for r in results]
    assert "BUG-001" in ids
    assert "FEAT-001" not in ids


def test_no_results(tmp_path):
    _add_entry(tmp_path, "bugs", "BUG-001", "Auth bug", body="authentication")
    searcher = BM25FSearcher(tmp_path)
    results = searcher.search("zzznonexistent")
    assert len(results) == 0


def test_empty_query_returns_empty(tmp_path):
    _add_entry(tmp_path, "bugs", "BUG-001", "Auth bug", body="authentication")
    searcher = BM25FSearcher(tmp_path)
    results = searcher.search("")
    assert len(results) == 0


def test_frontmatter_match_outranks_body(tmp_path):
    _add_entry(tmp_path, "bugs", "BUG-001", "Something else",
               body="critical bug here")
    _add_entry(tmp_path, "bugs", "BUG-002", "Critical auth bug",
               body="minor issue")
    searcher = BM25FSearcher(tmp_path)
    results = searcher.search("critical")
    assert len(results) >= 2
    assert results[0]["id"] == "BUG-002", "BUG-002 has 'critical' in NAME, should rank higher"


def test_ranking_by_term_count(tmp_path):
    _add_entry(tmp_path, "bugs", "BUG-001", "Login", body="")
    _add_entry(tmp_path, "bugs", "BUG-002", "Login timeout", body="")
    searcher = BM25FSearcher(tmp_path)
    results = searcher.search("login timeout")
    ids = [r["id"] for r in results]
    assert results[0]["id"] == "BUG-002", "BUG-002 matches both terms, should rank #1"
    assert "BUG-001" in ids, "BUG-001 matches 'login', should still appear"


def test_body_match(tmp_path):
    _add_entry(tmp_path, "bugs", "BUG-001", "Misc", body="This is about authentication tokens")
    _add_entry(tmp_path, "features", "FEAT-001", "Misc", body="Nothing relevant here")
    searcher = BM25FSearcher(tmp_path)
    results = searcher.search("authentication")
    ids = [r["id"] for r in results]
    assert "BUG-001" in ids
    assert "FEAT-001" not in ids


def test_snippet_present(tmp_path):
    _add_entry(tmp_path, "bugs", "BUG-001", "Auth bug",
               body="This is a long body about authentication tokens and how they work.")
    searcher = BM25FSearcher(tmp_path)
    results = searcher.search("authentication")
    assert len(results) == 1
    assert "authentication" in results[0]["snippet"].lower()
