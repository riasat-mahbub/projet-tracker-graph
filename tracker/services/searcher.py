from pathlib import Path
from typing import Any

from tracker.parsers.frontmatter import scan_entries


class Searcher:
    def __init__(self, tracker_dir: Path):
        self.tracker_dir = tracker_dir

    def search(self, query: str) -> list[dict[str, Any]]:
        q = query.lower()
        results = []
        for entry in scan_entries(self.tracker_dir):
            meta = entry["metadata"]
            body = entry["body"].lower()
            score = 0

            for field, value in meta.items():
                if isinstance(value, str) and q in value.lower():
                    score += 3
                elif isinstance(value, list):
                    for item in value:
                        if isinstance(item, str) and q in item.lower():
                            score += 2
                elif isinstance(value, dict):
                    for k, v in (value.items() if isinstance(value, dict) else []):
                        if isinstance(v, list):
                            for item in v:
                                if isinstance(item, str) and q in item.lower():
                                    score += 1

            if q in body:
                score += 1

            if score > 0:
                results.append({
                    "id": meta.get("ID"),
                    "type": meta.get("TYPE"),
                    "status": meta.get("STATUS"),
                    "priority": meta.get("PRIORITY"),
                    "name": meta.get("NAME", meta.get("SUMMARY", entry["path"].stem)),
                    "path": str(entry["path"].relative_to(self.tracker_dir)),
                    "score": score,
                    "snippet": self._snippet(entry["body"], q),
                })

        results.sort(key=lambda r: r["score"], reverse=True)
        return results

    @staticmethod
    def _snippet(body: str, query: str, context: int = 60) -> str:
        idx = body.lower().find(query)
        if idx < 0:
            return body[:120].replace("\n", " ")
        start = max(0, idx - context)
        end = min(len(body), idx + len(query) + context)
        snippet = body[start:end].replace("\n", " ")
        if start > 0:
            snippet = "..." + snippet
        if end < len(body):
            snippet = snippet + "..."
        return snippet
