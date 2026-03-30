from __future__ import annotations

from app.agents.base import BaseAgent
from app.state import AgentOutput, NovelTask, RetrievedContext


class ResearcherAgent(BaseAgent):
    name = "researcher"

    def run(self, task: NovelTask, ctx: RetrievedContext) -> AgentOutput:
        findings = ctx.research or []
        lines = ["# 研究输出", f"- 命中资料条数：{len(findings)}"]
        for item in findings[:5]:
            lines.append(f"  - {item['text'][:80]}")
        if not findings:
            lines.append("- 当前没有命中资料，建议接入真实研究工具。")
        lines.append("- 百万字项目建议把研究资料按主题分仓：制度 / 地理 / 军事 / 医疗 / 礼法。")
        return AgentOutput(content="\n".join(lines))
