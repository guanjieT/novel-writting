from __future__ import annotations

import time
from pathlib import Path
from typing import Any

from app.llm.openai_responses import OpenAIResponsesClient


class OpenAIFileSearchManager:
    """Helpers for OpenAI hosted vector stores + file_search."""

    def __init__(self, client: OpenAIResponsesClient, search_model: str = "gpt-4.1") -> None:
        self.client = client
        self.search_model = search_model

    def create_vector_store(self, name: str) -> str:
        sdk = self.client._require_client()
        store = sdk.vector_stores.create(name=name)
        return store.id

    def upload_file(self, file_path: str) -> str:
        sdk = self.client._require_client()
        with open(file_path, "rb") as fh:
            result = sdk.files.create(file=fh, purpose="assistants")
        return result.id

    def attach_file(self, vector_store_id: str, file_id: str) -> dict[str, Any]:
        sdk = self.client._require_client()
        result = sdk.vector_stores.files.create(vector_store_id=vector_store_id, file_id=file_id)
        return result.model_dump() if hasattr(result, "model_dump") else result

    def wait_until_ready(self, vector_store_id: str, *, timeout_s: int = 120, poll_interval_s: float = 2.0) -> list[dict[str, Any]]:
        sdk = self.client._require_client()
        deadline = time.time() + timeout_s
        while time.time() < deadline:
            listing = sdk.vector_stores.files.list(vector_store_id=vector_store_id)
            items = listing.model_dump().get("data", []) if hasattr(listing, "model_dump") else listing.get("data", [])
            if items and all(item.get("status") == "completed" for item in items):
                return items
            time.sleep(poll_interval_s)
        raise TimeoutError(f"vector store {vector_store_id} did not become ready within {timeout_s}s")

    def ingest_paths(self, vector_store_id: str, paths: list[str]) -> list[dict[str, Any]]:
        attached: list[dict[str, Any]] = []
        for path in paths:
            file_id = self.upload_file(path)
            attached.append(self.attach_file(vector_store_id, file_id))
        return attached

    def search(self, query: str, vector_store_ids: list[str], *, filters: dict[str, Any] | None = None, max_num_results: int = 6) -> dict[str, Any]:
        tool = {
            "type": "file_search",
            "vector_store_ids": vector_store_ids,
            "max_num_results": max_num_results,
        }
        if filters:
            tool["filters"] = filters
        result = self.client.generate_text(
            instructions="You search the knowledge base and answer concisely with grounded evidence.",
            user_input=query,
            tools=[tool],
            include=["file_search_call.results"],
        )
        return {"answer": result.output_text, "results": result.file_search_results, "response_id": result.response_id}
