from __future__ import annotations

from app.agents.base import BaseAgent
from app.state import AgentOutput, NovelTask, RetrievedContext


class ContinuityAgent(BaseAgent):
    name = "continuity"

    def run(self, task: NovelTask, ctx: RetrievedContext) -> AgentOutput:
        checker = self.tools["continuity_check"]
        report = checker.run(
            {
                "novel_id": task.novel_id,
                "chapter_id": task.chapter_id,
                "context": {
                    "canon": ctx.canon,
                    "characters": ctx.characters,
                    "timeline": ctx.timeline,
                    "chapters": ctx.chapters,
                    "unresolved_threads": ctx.unresolved_threads,
                    "recent_chapter_summaries": ctx.recent_chapter_summaries,
                },
            }
        )

        thread_report = self.tools["thread_report"].run(
            {"novel_id": task.novel_id, "volume_id": task.volume_id, "top_k": 5}
        )

        risks = report["risks"]
        suggestions = report["suggestions"]
        score = report["score"]

        lines = [f"# 连续性审校：{task.chapter_id}", f"- 总评分：{score:.2f}", "- 风险项："]
        if risks:
            lines.extend([f"  - {item}" for item in risks])
        else:
            lines.append("  - 暂未发现明显硬冲突。")
        lines.append("- 修订建议：")
        lines.extend([f"  - {item}" for item in suggestions])
        lines.append("- 当前长期线索：")
        for item in thread_report["threads"][:5]:
            lines.append(f"  - {item['text'][:80]}")

        return AgentOutput(
            content="\n".join(lines),
            continuity_risks=risks,
            eval_scores={"continuity": score},
        )
