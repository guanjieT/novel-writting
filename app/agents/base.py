from __future__ import annotations

from typing import Dict

from app.state import AgentOutput, NovelTask, RetrievedContext


class BaseAgent:
    name = "base"

    def __init__(self, tools: Dict[str, object]):
        self.tools = tools

    def run(self, task: NovelTask, ctx: RetrievedContext) -> AgentOutput:
        raise NotImplementedError
