from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from app.llm.openai_responses import OpenAIResponsesClient
from app.prompts.system import get_task_instructions
from app.state import AgentOutput, NovelTask, RetrievedContext
from app.tools.openapi_schemas import build_openai_function_schemas


class OpenAIWorkflowEngine:
    """Runs a novel task through the Responses API with local tools and optional hosted file_search."""

    def __init__(
        self,
        llm: OpenAIResponsesClient,
        tools: dict[str, Any],
        skills_root: str = ".agents/skills",
        vector_store_ids: list[str] | None = None,
    ) -> None:
        self.llm = llm
        self.tools = tools
        self.skills_root = Path(skills_root)
        self.vector_store_ids = vector_store_ids or []

    def _tool_executor(self, name: str, args: dict[str, Any]) -> dict[str, Any]:
        if name not in self.tools:
            return {"error": f"unknown tool: {name}"}
        return self.tools[name].run(args)

    def _skill_text(self, task_type: str) -> str:
        mapping = {
            "plan": self.skills_root / "chapter-planner" / "SKILL.md",
            "draft": self.skills_root / "scene-drafter" / "SKILL.md",
            "audit": self.skills_root / "continuity-audit" / "SKILL.md",
            "revise": self.skills_root / "character-voice-polish" / "SKILL.md",
        }
        path = mapping.get(task_type)
        if not path or not path.exists():
            return ""
        return path.read_text(encoding="utf-8")

    def _context_block(self, task: NovelTask, ctx: RetrievedContext) -> str:
        def brief(items: list[dict[str, Any]], limit: int = 4) -> list[dict[str, Any]]:
            return items[:limit]

        payload = {
            "task": {
                "task_type": task.task_type,
                "novel_id": task.novel_id,
                "chapter_id": task.chapter_id,
                "arc_id": task.arc_id,
                "volume_id": task.volume_id,
                "act_id": task.act_id,
                "constraints": task.constraints,
            },
            "memory_context": {
                "canon": brief(ctx.canon, 6),
                "characters": brief(ctx.characters, 6),
                "timeline": brief(ctx.timeline, 6),
                "chapters": brief(ctx.chapters, 6),
                "scenes": brief(ctx.scenes, 6),
                "style": brief(ctx.style, 3),
                "research": brief(ctx.research, 5),
                "unresolved_threads": brief(ctx.unresolved_threads, 8),
                "recent_chapter_summaries": brief(ctx.recent_chapter_summaries, 8),
                "character_snapshots": brief(ctx.character_snapshots, 6),
                "series_outline": brief(ctx.series_outline, 2),
                "volume_outlines": brief(ctx.volume_outlines, 3),
                "act_outlines": brief(ctx.act_outlines, 3),
            },
        }
        return json.dumps(payload, ensure_ascii=False, indent=2)

    def run(self, task: NovelTask, ctx: RetrievedContext) -> AgentOutput:
        system = get_task_instructions(task.task_type)
        skill = self._skill_text(task.task_type)
        user_input = (
            f"用户目标：{task.user_goal}\n\n"
            f"当前上下文：\n{self._context_block(task, ctx)}\n\n"
            "输出要求：\n"
            "1. 先给正文结果。\n"
            "2. 再给可执行建议或风险提示。\n"
            "3. 不要捏造与锁定 canon 冲突的事实。\n"
        )
        if skill:
            user_input += f"\n被命中的写作 skill：\n{skill}\n"

        function_tools = build_openai_function_schemas(enabled_tools=list(self.tools.keys()))
        tools = list(function_tools)
        include: list[str] = []
        if self.vector_store_ids:
            tools.append(
                {
                    "type": "file_search",
                    "vector_store_ids": self.vector_store_ids,
                    "max_num_results": 6,
                }
            )
            include.append("file_search_call.results")

        result = self.llm.generate_with_tool_loop(
            instructions=system,
            user_input=user_input,
            tools=tools,
            tool_executor=self._tool_executor,
            include=include,
            store=False,
        )
        return AgentOutput(
            content=result.output_text or "[OpenAI 返回为空]",
            metadata={
                "response_id": result.response_id,
                "model": result.model,
                "tool_calls": result.tool_calls,
                "file_search_results": result.file_search_results,
                "mode": "openai",
            },
        )
