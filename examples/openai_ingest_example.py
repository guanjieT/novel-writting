from __future__ import annotations

from app.config import get_settings
from app.llm.openai_responses import OpenAIResponsesClient
from app.rag.openai_file_search import OpenAIFileSearchManager


if __name__ == "__main__":
    settings = get_settings()
    client = OpenAIResponsesClient(model=settings.openai_model, api_key=settings.openai_api_key)
    manager = OpenAIFileSearchManager(client)

    vector_store_id = manager.create_vector_store("novel_demo_knowledge")
    print("vector_store_id=", vector_store_id)

    attached = manager.ingest_paths(
        vector_store_id,
        [
            "examples/knowledge/world_bible.md",
            "examples/knowledge/characters.md",
        ],
    )
    print(attached)
    print(manager.wait_until_ready(vector_store_id))
