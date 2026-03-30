from __future__ import annotations


class ThreadReportTool:
    name = "thread_report"
    description = "Summarize long-range unresolved plot threads for million-word projects."

    def __init__(self, retriever) -> None:
        self.retriever = retriever

    def run(self, payload: dict) -> dict:
        novel_id = payload.get("novel_id")
        top_k = payload.get("top_k", 8)
        hits = self.retriever.search(
            query=payload.get("query", "长期线索 未回收伏笔 主线 支线"),
            filters={"doc_type": ["thread"], **({"volume_id": payload.get("volume_id")} if payload.get("volume_id") else {})},
            top_k=top_k,
        )
        return {"threads": hits, "count": len(hits), "novel_id": novel_id}
