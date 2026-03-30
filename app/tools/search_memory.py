from __future__ import annotations


class SearchMemoryTool:
    name = "search_memory"
    description = "Search novel memory with filters and top_k."

    def __init__(self, retriever) -> None:
        self.retriever = retriever

    def run(self, payload: dict) -> dict:
        return {
            "results": self.retriever.search(
                query=payload.get("query", ""),
                filters=payload.get("filters", {}),
                top_k=payload.get("top_k", 8),
            )
        }
