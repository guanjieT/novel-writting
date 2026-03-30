from __future__ import annotations

from app.tools.chapter_eval import ChapterEvalTool
from app.tools.continuity_check import ContinuityCheckTool
from app.tools.get_character_state import GetCharacterStateTool
from app.tools.lock_canon_fact import LockCanonFactTool
from app.tools.memory_compact import MemoryCompactTool
from app.tools.save_memory import SaveMemoryTool
from app.tools.search_memory import SearchMemoryTool
from app.tools.thread_report import ThreadReportTool
from app.tools.update_timeline import UpdateTimelineTool
from app.tools.web_research import WebResearchTool


def build_tool_registry(retriever, writer, store) -> dict:
    return {
        "search_memory": SearchMemoryTool(retriever),
        "save_memory": SaveMemoryTool(writer),
        "get_character_state": GetCharacterStateTool(retriever),
        "update_timeline": UpdateTimelineTool(writer),
        "lock_canon_fact": LockCanonFactTool(writer),
        "continuity_check": ContinuityCheckTool(store),
        "web_research": WebResearchTool(),
        "chapter_eval": ChapterEvalTool(),
        "thread_report": ThreadReportTool(retriever),
        "memory_compact": MemoryCompactTool(),
    }
