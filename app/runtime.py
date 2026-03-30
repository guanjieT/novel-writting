from __future__ import annotations

from app.bootstrap import build_demo_runtime
from app.config import Settings
from app.llm.openai_responses import OpenAIResponsesClient
from app.llm.response_workflow import OpenAIWorkflowEngine
from app.orchestrator import NovelOrchestrator


class RuntimeFacade:
    def __init__(self, orchestrator: NovelOrchestrator, openai_engine: OpenAIWorkflowEngine | None = None) -> None:
        self.orchestrator = orchestrator
        self.openai_engine = openai_engine

    def run(self, task, mode: str = "local"):
        if mode == "openai":
            if not self.openai_engine:
                raise RuntimeError("OpenAI mode requested, but the runtime was built without OpenAI support.")
            ctx = self.orchestrator.build_context(task)
            output = self.openai_engine.run(task, ctx)
            self.orchestrator.write_back(task, output)
            return output
        return self.orchestrator.run(task)


def build_runtime(settings: Settings) -> RuntimeFacade:
    orchestrator = build_demo_runtime()
    openai_engine = None
    if settings.has_openai:
        llm = OpenAIResponsesClient(model=settings.openai_model, api_key=settings.openai_api_key)
        if llm.available:
            openai_engine = OpenAIWorkflowEngine(
                llm=llm,
                tools=orchestrator.tools,
                skills_root=".agents/skills",
                vector_store_ids=settings.vector_store_ids,
            )
    return RuntimeFacade(orchestrator=orchestrator, openai_engine=openai_engine)
