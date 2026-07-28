import math
import re
from collections import Counter
from pathlib import Path
from typing import Any

from tracker.parsers.frontmatter import scan_entries


class BM25FSearcher:
    FIELD_WEIGHTS = {"frontmatter": 3.0, "body": 1.0}
    K1 = 1.2
    B = 0.75

    def __init__(self, tracker_dir: Path):
        self.tracker_dir = tracker_dir

    @staticmethod
    def _tokenize(text: str) -> list[str]:
        return re.findall(r"[a-z0-9]+", text.lower())

    def _extract_field_tokens(self, entry: dict[str, Any]) -> dict[str, Counter]:
        meta = entry["metadata"]
        body = entry.get("body", "")

        fm_parts: list[str] = []
        for key, val in meta.items():
            if key == "COMPUTED":
                continue
            if isinstance(val, str):
                fm_parts.append(val)
            elif isinstance(val, list):
                for item in val:
                    if isinstance(item, str):
                        fm_parts.append(item)
            elif isinstance(val, dict):
                for subkey, subval in val.items():
                    fm_parts.append(subkey)
                    if isinstance(subval, list):
                        for item in subval:
                            if isinstance(item, str):
                                fm_parts.append(item)
                    elif isinstance(subval, str):
                        fm_parts.append(subval)

        return {
            "frontmatter": Counter(self._tokenize(" ".join(str(p) for p in fm_parts if p))),
            "body": Counter(self._tokenize(body)),
        }

    def search(self, query: str) -> list[dict[str, Any]]:
        entries = scan_entries(self.tracker_dir)
        if not entries:
            return []

        query_terms = self._tokenize(query)
        if not query_terms:
            return []

        doc_fields = [self._extract_field_tokens(e) for e in entries]
        n = len(entries)

        idf: dict[str, float] = {}
        for term in query_terms:
            doc_count = sum(
                1 for df in doc_fields
                if term in df["frontmatter"] or term in df["body"]
            )
            idf[term] = math.log(1 + (n - doc_count + 0.5) / (doc_count + 0.5))

        avg_len: dict[str, float] = {}
        for field in ("frontmatter", "body"):
            lengths = [sum(df[field].values()) for df in doc_fields]
            avg_len[field] = sum(lengths) / n if n else 1.0

        results: list[dict[str, Any]] = []
        for i, entry in enumerate(entries):
            df = doc_fields[i]
            meta = entry["metadata"]
            score = 0.0

            for term in query_terms:
                for field in ("frontmatter", "body"):
                    tf = df[field].get(term, 0)
                    if tf > 0:
                        field_len = sum(df[field].values())
                        f_no = field
                        k1 = self.K1
                        b = self.B
                        avg = avg_len[f_no] or 1.0
                        num = tf * (k1 + 1)
                        den = tf + k1 * (1 - b + b * (field_len / avg))
                        score += self.FIELD_WEIGHTS[f_no] * idf[term] * (num / den)

            if score > 0:
                results.append({
                    "id": meta.get("ID"),
                    "type": meta.get("TYPE"),
                    "status": meta.get("STATUS"),
                    "priority": meta.get("PRIORITY"),
                    "name": meta.get("NAME") or meta.get("SUMMARY") or entry["path"].stem,
                    "path": str(entry["path"].relative_to(self.tracker_dir)),
                    "score": round(score, 2),
                    "snippet": self._snippet(entry.get("body", ""), query_terms),
                })

        results.sort(key=lambda r: r["score"], reverse=True)
        return results

    @staticmethod
    def _snippet(body: str, query_terms: list[str], context: int = 60) -> str:
        lower = body.lower()
        best_idx = len(body)
        for term in query_terms:
            idx = lower.find(term)
            if 0 <= idx < best_idx:
                best_idx = idx
        if best_idx == len(body):
            return body[:120].replace("\n", " ")
        start = max(0, best_idx - context)
        end = min(len(body), best_idx + len(query_terms[0]) + context)
        snippet = body[start:end].replace("\n", " ")
        if start > 0:
            snippet = "..." + snippet
        if end < len(body):
            snippet = snippet + "..."
        return snippet


# Re-export as Searcher for backward compat
Searcher = BM25FSearcher
