from __future__ import annotations

import hashlib
import json
import math
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any, Dict, Iterable, List


@dataclass
class VectorDocument:
    id: str
    text: str
    metadata: dict[str, Any]
    vector: list[float]


class LocalVectorStore:
    """A tiny persistent vector store for demos.

    It uses hashed token counts to create fixed-size vectors, so it runs offline
    without external services. Replace this with Chroma, pgvector, Milvus, or
    another production store when needed.
    """

    def __init__(self, path: str = "data/local_vector_store.json", dim: int = 256) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.dim = dim
        self.docs: list[VectorDocument] = []
        if self.path.exists():
            self._load()

    def _load(self) -> None:
        payload = json.loads(self.path.read_text(encoding="utf-8"))
        self.docs = [VectorDocument(**item) for item in payload.get("docs", [])]
        self.dim = payload.get("dim", self.dim)

    def _save(self) -> None:
        self.path.write_text(json.dumps({"dim": self.dim, "docs": [asdict(doc) for doc in self.docs]}, ensure_ascii=False, indent=2), encoding="utf-8")

    def _tokenize(self, text: str) -> list[str]:
        cleaned = text.lower()
        for ch in ["，", "。", "：", ":", "；", ";", "、", ",", "（", "）", "(", ")", "[", "]", "{", "}", "\n", "\t"]:
            cleaned = cleaned.replace(ch, " ")
        words = [tok.strip() for tok in cleaned.split() if tok.strip()]
        joined = "".join(words)
        chargrams = [joined[i:i+2] for i in range(max(0, len(joined)-1))]
        return words + chargrams

    def _embed(self, text: str) -> list[float]:
        vec = [0.0] * self.dim
        for token in self._tokenize(text):
            slot = int(hashlib.md5(token.encode("utf-8")).hexdigest(), 16) % self.dim
            vec[slot] += 1.0
        norm = math.sqrt(sum(x * x for x in vec)) or 1.0
        return [x / norm for x in vec]

    def add(self, doc_id: str, text: str, metadata: dict[str, Any] | None = None) -> None:
        self.docs.append(VectorDocument(id=doc_id, text=text, metadata=metadata or {}, vector=self._embed(text)))
        self._save()

    def similarity_search(self, query: str, *, filters: dict[str, Any] | None = None, top_k: int = 8) -> list[dict[str, Any]]:
        qvec = self._embed(query)
        results: list[dict[str, Any]] = []
        for doc in self.docs:
            if filters and not self._match(doc.metadata, filters):
                continue
            score = sum(a * b for a, b in zip(qvec, doc.vector))
            results.append({"id": doc.id, "text": doc.text, "metadata": doc.metadata, "score": round(score, 4)})
        results.sort(key=lambda item: item["score"], reverse=True)
        return results[:top_k]

    def _match(self, metadata: dict[str, Any], filters: dict[str, Any]) -> bool:
        for key, expected in filters.items():
            actual = metadata.get(key)
            if isinstance(expected, list):
                if actual not in expected:
                    return False
            elif actual != expected:
                return False
        return True
