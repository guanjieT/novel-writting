from __future__ import annotations

from typing import Dict

from app.agents.continuity import ContinuityAgent
from app.agents.drafter import DrafterAgent
from app.agents.editor import EditorAgent
from app.agents.lorekeeper import LorekeeperAgent
from app.agents.planner import PlannerAgent
from app.agents.researcher import ResearcherAgent
from app.state import AgentOutput, NovelTask, RetrievedContext


class NovelOrchestrator:
    def __init__(self, retriever, writer, tools: Dict[str, object]):
        self.retriever = retriever
        self.writer = writer
        self.tools = tools
        self.agents = {
            "plan": PlannerAgent(tools),
            "draft": DrafterAgent(tools),
            "audit": ContinuityAgent(tools),
            "revise": EditorAgent(tools),
            "lore": LorekeeperAgent(tools),
            "research": ResearcherAgent(tools),
        }

    def build_context(self, task: NovelTask) -> RetrievedContext:
        ctx = RetrievedContext()
        base_scope = {}
        if task.volume_id:
            base_scope["volume_id"] = task.volume_id
        if task.act_id:
            base_scope["act_id"] = task.act_id

        ctx.canon = self.retriever.get_locked_canon(task.novel_id)
        ctx.timeline = self.retriever.search(
            query=task.user_goal,
            filters={"doc_type": ["timeline"], **base_scope},
            top_k=8,
        )
        ctx.unresolved_threads = self.retriever.search(
            query="未回收伏笔 未解决冲突 当前卷悬念 长期主线",
            filters={"doc_type": ["thread"], **({"volume_id": task.volume_id} if task.volume_id else {})},
            top_k=8,
        )
        ctx.series_outline = self.retriever.search(
            query="总蓝图 系列规划 百万字 结构",
            filters={"doc_type": ["outline"], "scope": "series"},
            top_k=2,
        )
        ctx.volume_outlines = self.retriever.search(
            query=task.user_goal or "当前卷规划",
            filters={"doc_type": ["outline"], "scope": "volume", **({"volume_id": task.volume_id} if task.volume_id else {})},
            top_k=4,
        )
        ctx.act_outlines = self.retriever.search(
            query=task.user_goal or "当前幕规划",
            filters={"doc_type": ["outline"], "scope": "act", **base_scope},
            top_k=4,
        )
        ctx.recent_chapter_summaries = self.retriever.search(
            query="最近章节 摘要 承接",
            filters={"doc_type": ["chapter"], "kind": "summary", **({"volume_id": task.volume_id} if task.volume_id else {})},
            top_k=10,
        )

        if task.task_type in {"plan", "draft", "audit", "revise"}:
            ctx.characters = self.retriever.search(
                query=task.user_goal,
                filters={"doc_type": ["character"], **({"volume_id": task.volume_id} if task.volume_id else {})},
                top_k=8,
            )
            ctx.character_snapshots = self.retriever.search(
                query="角色状态 快照 伤势 目标",
                filters={"doc_type": ["character_state"], **base_scope},
                top_k=8,
            )
            ctx.chapters = self.retriever.search(
                query=task.user_goal,
                filters={"doc_type": ["chapter", "scene", "outline"], **base_scope},
                top_k=10,
            )
            ctx.style = self.retriever.search(
                query="风格 叙事 节奏 对话 样本",
                filters={"doc_type": ["style"]},
                top_k=4,
            )
            if task.chapter_id:
                ctx.scenes = self.retriever.search(
                    query=f"{task.chapter_id} 场景卡",
                    filters={"doc_type": ["scene"], "chapter_id": task.chapter_id},
                    top_k=8,
                )

        if task.task_type in {"research", "draft"}:
            ctx.research = self.retriever.search(
                query=task.user_goal,
                filters={"doc_type": ["research"]},
                top_k=6,
            )

        return ctx

    def _write_back(self, task: NovelTask, output: AgentOutput) -> None:
        for update in output.memory_updates:
            update_type = update.get("type")
            if update_type == "chapter_summary":
                self.writer.save_summary(
                    chapter_id=update["chapter_id"],
                    summary=update["summary"],
                    metadata=update.get("metadata", {}),
                )
            elif update_type == "timeline_event":
                self.writer.save_timeline_event(update["event"])
            elif update_type == "canon_fact":
                self.writer.lock_canon_fact(update["fact"])
            elif update_type == "scene_card":
                self.writer.save_scene_card(update["scene_card"])
            elif update_type == "thread_state":
                self.writer.save_thread_state(update["thread_state"])
            elif update_type == "character_snapshot":
                self.writer.save_character_snapshot(update["snapshot"])

    def write_back(self, task: NovelTask, output: AgentOutput) -> None:
        if not output.memory_updates:
            return
        self._write_back(task, output)

    def run(self, task: NovelTask) -> AgentOutput:
        if task.task_type not in self.agents:
            raise ValueError(f"Unsupported task_type: {task.task_type}")

        ctx = self.build_context(task)
        agent = self.agents[task.task_type]
        output = agent.run(task, ctx)
        self._write_back(task, output)
        return output
