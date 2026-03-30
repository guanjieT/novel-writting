from __future__ import annotations

from typing import Any


def _schema(name: str, description: str, properties: dict[str, Any], required: list[str]) -> dict[str, Any]:
    return {
        "type": "function",
        "name": name,
        "description": description,
        "strict": True,
        "parameters": {
            "type": "object",
            "properties": properties,
            "required": required,
            "additionalProperties": False,
        },
    }


SCHEMAS: dict[str, dict[str, Any]] = {
    "search_memory": _schema(
        "search_memory",
        "Search the novel memory store using query text, metadata filters, and top_k.",
        {
            "query": {"type": "string", "description": "What to search for in novel memory."},
            "filters": {"type": "object", "description": "Metadata filters such as doc_type, chapter_id, volume_id."},
            "top_k": {"type": "integer", "description": "How many results to return."},
        },
        ["query", "filters", "top_k"],
    ),
    "save_memory": _schema(
        "save_memory",
        "Write a summary, timeline event, canon fact, scene card, thread state, or character snapshot into memory.",
        {
            "type": {"type": "string", "enum": ["chapter_summary", "timeline_event", "canon_fact", "scene_card", "thread_state", "character_snapshot"]},
            "chapter_id": {"type": ["string", "null"]},
            "summary": {"type": ["string", "null"]},
            "metadata": {"type": ["object", "null"]},
            "event": {"type": ["object", "null"]},
            "fact": {"type": ["object", "null"]},
            "scene_card": {"type": ["object", "null"]},
            "thread_state": {"type": ["object", "null"]},
            "snapshot": {"type": ["object", "null"]},
        },
        ["type"],
    ),
    "get_character_state": _schema(
        "get_character_state",
        "Get the latest snapshot for a character before a target chapter.",
        {
            "character_id": {"type": "string"},
            "at_chapter": {"type": "string"},
        },
        ["character_id", "at_chapter"],
    ),
    "update_timeline": _schema(
        "update_timeline",
        "Persist a timeline event into memory.",
        {"event": {"type": "object"}},
        ["event"],
    ),
    "lock_canon_fact": _schema(
        "lock_canon_fact",
        "Persist a locked canon fact.",
        {"fact": {"type": "object"}},
        ["fact"],
    ),
    "continuity_check": _schema(
        "continuity_check",
        "Check canon, characters, timeline, threads, and recent summaries for continuity risks.",
        {
            "chapter_id": {"type": ["string", "null"]},
            "novel_id": {"type": ["string", "null"]},
            "context": {"type": "object"},
        },
        ["chapter_id", "novel_id", "context"],
    ),
    "chapter_eval": _schema(
        "chapter_eval",
        "Return rubric scores for continuity, pacing, and character consistency.",
        {},
        [],
    ),
    "thread_report": _schema(
        "thread_report",
        "Summarize unresolved long-range plot threads.",
        {
            "novel_id": {"type": ["string", "null"]},
            "query": {"type": ["string", "null"]},
            "volume_id": {"type": ["string", "null"]},
            "top_k": {"type": ["integer", "null"]},
        },
        [],
    ),
    "memory_compact": _schema(
        "memory_compact",
        "Return a context compaction strategy for million-word novels.",
        {"chapter_ids": {"type": "array", "items": {"type": "string"}}},
        ["chapter_ids"],
    ),
    "web_research": _schema(
        "web_research",
        "Query an external research source. In the starter project this is a placeholder.",
        {"query": {"type": "string"}},
        ["query"],
    ),
}


def build_openai_function_schemas(enabled_tools: list[str] | None = None) -> list[dict[str, Any]]:
    if not enabled_tools:
        return list(SCHEMAS.values())
    return [SCHEMAS[name] for name in enabled_tools if name in SCHEMAS]
