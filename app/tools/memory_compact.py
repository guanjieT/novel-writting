from __future__ import annotations


class MemoryCompactTool:
    name = "memory_compact"
    description = "Create compact context strategy for long-form novels by preferring summaries over raw chapters."

    def run(self, payload: dict) -> dict:
        chapter_ids = payload.get("chapter_ids", [])
        return {
            "strategy": [
                "优先注入最近2章全文片段。",
                "最近10章只注入摘要和状态快照。",
                "更早内容仅通过 thread/canon/timeline 回忆，不直接塞正文。",
                "每卷结束时生成卷摘要、角色弧线摘要和未回收线索摘要。",
            ],
            "covered_chapters": chapter_ids,
        }
