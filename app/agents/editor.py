from __future__ import annotations

from app.agents.base import BaseAgent
from app.state import AgentOutput, NovelTask, RetrievedContext


class EditorAgent(BaseAgent):
    name = "editor"

    def run(self, task: NovelTask, ctx: RetrievedContext) -> AgentOutput:
        content = "\n".join(
            [
                "# 文稿修订建议",
                "- 强化林墨的感官观察链条。",
                "- 压缩对环境的重复冷色描写。",
                "- 给苏晚保留更多信息遮蔽，避免台词过满。",
                "- 百万字项目里，尽量把本章新增信息映射到现有主线，不要再平添孤立设定。",
            ]
        )
        return AgentOutput(content=content)
