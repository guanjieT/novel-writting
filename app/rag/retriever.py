from __future__ import annotations

import math
from collections import Counter
from typing import Any, Dict, List

from app.rag.schemas import CharacterState, MemoryRecord


class NovelRetriever:
    def search(self, query: str, filters: dict, top_k: int = 8) -> list[dict]:
        raise NotImplementedError

    def get_character_state(self, character_id: str, at_chapter: str) -> dict:
        raise NotImplementedError

    def get_locked_canon(self, novel_id: str) -> list[dict]:
        raise NotImplementedError


class SimpleRetriever(NovelRetriever):
    def __init__(self, store) -> None:
        self.store = store

    def _chapter_index(self, chapter_id: str | None) -> int | None:
        if not chapter_id:
            return None
        digits = "".join(ch for ch in chapter_id if ch.isdigit())
        return int(digits) if digits else None

    def _tokenize(self, text: str) -> List[str]:
        cleaned = text.lower()
        for ch in ["，", "。", "：", ":", "；", ";", "、", ",", "（", "）", "(", ")", "[", "]", "{", "}", "\n", "\t"]:
            cleaned = cleaned.replace(ch, " ")
        tokens = [tok.strip() for tok in cleaned.split() if tok.strip()]
        compact = "".join(tokens)
        bigrams = [compact[i:i + 2] for i in range(len(compact) - 1)] if len(compact) >= 2 else []
        return list(dict.fromkeys(tokens + bigrams))

    def _match_filters(self, record: MemoryRecord, filters: Dict[str, Any]) -> bool:
        if not filters:
            return True
        for key, expected in filters.items():
            if key == "doc_type":
                if record.doc_type not in expected:
                    return False
                continue
            if isinstance(expected, list):
                if record.metadata.get(key) not in expected:
                    return False
                continue
            if record.metadata.get(key) != expected:
                return False
        return True

    def _score(self, query: str, text: str) -> float:
        q_tokens = self._tokenize(query)
        t_tokens = self._tokenize(text)
        if not q_tokens or not t_tokens:
            return 0.0
        q_count = Counter(q_tokens)
        t_count = Counter(t_tokens)
        dot = sum(q_count[t] * t_count[t] for t in q_count)
        q_norm = math.sqrt(sum(v * v for v in q_count.values()))
        t_norm = math.sqrt(sum(v * v for v in t_count.values()))
        if q_norm == 0 or t_norm == 0:
            return 0.0
        return dot / (q_norm * t_norm)

    def search(self, query: str, filters: dict, top_k: int = 8) -> list[dict]:
        candidates = [r for r in self.store.all() if self._match_filters(r, filters)]
        scored = []
        for r in candidates:
            searchable = r.text + " " + " ".join(f"{k} {v}" for k, v in r.metadata.items())
            score = self._score(query, searchable)
            if query.strip() and query.lower() in searchable.lower():
                score += 0.35
            if score > 0 or not query.strip() or (filters and len(candidates) <= top_k):
                scored.append(
                    {
                        "text": r.text,
                        "score": round(score, 4),
                        "source_id": r.id,
                        "metadata": {**r.metadata, "doc_type": r.doc_type, "title": r.metadata.get("title", r.id)},
                    }
                )
        scored.sort(key=lambda x: (x["score"], x["metadata"].get("time_index", -1)), reverse=True)
        return scored[:top_k]

    def get_character_state(self, character_id: str, at_chapter: str) -> dict:
        hits = []
        for idx, record in enumerate(self.store.all()):
            if record.doc_type not in {"character_state", "character"}:
                continue
            if record.metadata.get("entity_id") != character_id:
                continue
            hits.append((idx, record))

        if not hits:
            return CharacterState(
                character_id=character_id,
                chapter_id=at_chapter,
                public_status="unknown",
            ).model_dump()

        at_index = self._chapter_index(at_chapter)
        candidates = []
        for order_idx, record in hits:
            record_index = record.metadata.get("time_index")
            if record_index is None:
                record_index = self._chapter_index(record.metadata.get("chapter_id"))
            if at_index is None or record_index is None or record_index <= at_index:
                candidates.append((record_index, order_idx, record))

        if not candidates:
            candidates = [(None, order_idx, record) for order_idx, record in hits]

        candidates.sort(key=lambda item: (item[0] if item[0] is not None else -1, item[1]))
        latest = candidates[-1][2]
        return CharacterState(
            character_id=character_id,
            chapter_id=at_chapter,
            public_status=latest.text,
        ).model_dump()

    def get_locked_canon(self, novel_id: str) -> list[dict]:
        return [
            {
                "text": r.text,
                "score": 1.0,
                "source_id": r.id,
                "metadata": {**r.metadata, "doc_type": r.doc_type},
            }
            for r in self.store.all()
            if r.novel_id == novel_id and r.doc_type == "canon" and r.metadata.get("canon_locked") is True
        ]
