from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class MemoryRecord(BaseModel):
    id: str
    novel_id: str
    doc_type: str
    text: str
    metadata: Dict[str, Any] = Field(default_factory=dict)


class SearchRequest(BaseModel):
    query: str
    filters: Dict[str, Any] = Field(default_factory=dict)
    top_k: int = 8


class SearchResult(BaseModel):
    text: str
    score: float
    source_id: str
    metadata: Dict[str, Any] = Field(default_factory=dict)


class CharacterState(BaseModel):
    character_id: str
    chapter_id: str
    public_status: str
    hidden_status: Optional[str] = None
    relations: Dict[str, str] = Field(default_factory=dict)
    injuries: List[str] = Field(default_factory=list)
