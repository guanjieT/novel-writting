from __future__ import annotations

from app.agents.base import BaseAgent
from app.state import AgentOutput, NovelTask, RetrievedContext


class LorekeeperAgent(BaseAgent):
    name = "lorekeeper"

    def run(self, task: NovelTask, ctx: RetrievedContext) -> AgentOutput:
        content = "\n".join(
            [
                "# 设定管理输出",
                "- 已检索当前 canon。",
                "- 建议为禁城增加‘雨夜巡防制度’与‘内外城宵禁差异’两条规则，以提升后续追踪戏的可操作性。",
                "- 对于百万字项目，新增世界规则时必须注明影响范围：单章 / 单卷 / 全书。",
            ]
        )
        return AgentOutput(content=content)
