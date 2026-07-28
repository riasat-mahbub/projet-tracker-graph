import subprocess
from pathlib import Path
from typing import Any


def _git_show_files(repo_path: Path, commit_hash: str) -> list[str]:
    try:
        result = subprocess.run(
            ["git", "-C", str(repo_path), "diff-tree", "--no-commit-id",
             "--name-only", "-r", commit_hash],
            capture_output=True, text=True, timeout=10,
        )
        if result.returncode != 0:
            return []
        return [f.strip() for f in result.stdout.split("\n") if f.strip()]
    except (subprocess.TimeoutExpired, FileNotFoundError, OSError):
        return []


def build_entry_commits(entries: list[dict[str, Any]]) -> dict[str, list[str]]:
    result: dict[str, list[str]] = {}
    for entry in entries:
        eid = str(entry["metadata"].get("ID", ""))
        if not eid:
            continue
        links = entry["metadata"].get("LINKS", {}) or {}
        commits = links.get("commits", [])
        if isinstance(commits, list):
            result[eid] = [c for c in commits if isinstance(c, str)]
    return result


def build_commit_files(repo_path: Path, entries: list[dict[str, Any]]) -> dict[str, list[str]]:
    seen: set[str] = set()
    result: dict[str, list[str]] = {}
    for entry in entries:
        links = entry["metadata"].get("LINKS", {}) or {}
        commits = links.get("commits", [])
        if isinstance(commits, list):
            for c in commits:
                if isinstance(c, str) and c not in seen:
                    seen.add(c)
                    files = _git_show_files(repo_path, c)
                    if files:
                        result[c] = files
    return result
