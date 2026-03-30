from __future__ import annotations

from app.orchestrator import NovelOrchestrator
from app.rag.inmemory import InMemoryNovelStore, seed_demo_data
from app.rag.retriever import SimpleRetriever
from app.rag.writer import SimpleMemoryWriter
from app.tools.registry import build_tool_registry


def build_demo_runtime() -> NovelOrchestrator:
    store = InMemoryNovelStore()
    seed_demo_data(store)

    retriever = SimpleRetriever(store)
    writer = SimpleMemoryWriter(store)
    tools = build_tool_registry(retriever=retriever, writer=writer, store=store)

    return NovelOrchestrator(retriever=retriever, writer=writer, tools=tools)
