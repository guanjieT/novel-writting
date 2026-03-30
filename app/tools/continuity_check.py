from __future__ import annotations

from typing import List


class ContinuityCheckTool:
    name = "continuity_check"
    description = "Check canon, character, timeline, thread and pacing consistency."

    def __init__(self, store) -> None:
        self.store = store

    def run(self, payload: dict) -> dict:
        chapter_id = payload.get("chapter_id")
        context = payload.get("context", {})
        canon = context.get("canon", [])
        timeline = context.get("timeline", [])
        characters = context.get("characters", [])
        unresolved_threads = context.get("unresolved_threads", [])
        recent_summaries = context.get("recent_chapter_summaries", [])

        risks: List[str] = []
        suggestions: List[str] = []

        if not canon:
            risks.append("缺少锁定 canon，上下文不足，可能漏检硬冲突。")
            suggestions.append("先补齐 canon ledger，再进行正式审校。")

        if not characters:
            risks.append("未找到人物卡，可能导致角色口吻与动机校验不足。")
            suggestions.append("补录主要角色人物卡和近期状态快照。")

        if not timeline:
            risks.append("缺少时间线事件，无法验证章节前后事件间隔。")
            suggestions.append("为每章落地时间线节点，至少包含 time_index 和参与者。")

        if len(unresolved_threads) < 2:
            risks.append("长期线索台账过薄，百万字项目容易出现中段失焦。")
            suggestions.append("至少维持 3 条主长期线和 5-8 条卷内线索，并在每章记录 touched / delayed / resolved。")

        if len(recent_summaries) < 2:
            suggestions.append("为最近章节保留摘要快照，避免长篇写作时只能依赖正文回溯。")

        score = max(0.0, 1.0 - 0.12 * len(risks))
        return {"risks": risks, "suggestions": suggestions, "score": round(score, 2)}
