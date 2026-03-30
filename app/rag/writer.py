from __future__ import annotations

from app.rag.schemas import MemoryRecord


class MemoryWriter:
    def save_summary(self, chapter_id: str, summary: str, metadata: dict) -> None:
        raise NotImplementedError

    def save_timeline_event(self, event: dict) -> None:
        raise NotImplementedError

    def lock_canon_fact(self, fact: dict) -> None:
        raise NotImplementedError

    def save_scene_card(self, scene_card: dict) -> None:
        raise NotImplementedError

    def save_thread_state(self, thread_state: dict) -> None:
        raise NotImplementedError

    def save_character_snapshot(self, snapshot: dict) -> None:
        raise NotImplementedError


class SimpleMemoryWriter(MemoryWriter):
    def __init__(self, store) -> None:
        self.store = store

    def save_summary(self, chapter_id: str, summary: str, metadata: dict) -> None:
        self.store.add(
            MemoryRecord(
                id=f"summary_{chapter_id}",
                novel_id=metadata.get("novel_id", "unknown_novel"),
                doc_type=metadata.get("doc_type", "chapter"),
                text=summary,
                metadata={**metadata, "chapter_id": chapter_id, "kind": metadata.get("kind", "summary")},
            )
        )

    def save_timeline_event(self, event: dict) -> None:
        self.store.add(
            MemoryRecord(
                id=event["id"],
                novel_id=event["novel_id"],
                doc_type=event["doc_type"],
                text=event["text"],
                metadata=event.get("metadata", {}),
            )
        )

    def lock_canon_fact(self, fact: dict) -> None:
        self.store.add(
            MemoryRecord(
                id=fact["id"],
                novel_id=fact["novel_id"],
                doc_type=fact["doc_type"],
                text=fact["text"],
                metadata=fact.get("metadata", {}),
            )
        )

    def save_scene_card(self, scene_card: dict) -> None:
        self.store.add(
            MemoryRecord(
                id=scene_card["scene_id"],
                novel_id=scene_card["metadata"]["novel_id"],
                doc_type="scene",
                text=(
                    f"{scene_card['title']}：目标={scene_card['goal']}；阻碍={scene_card['obstacle']}；"
                    f"揭示={scene_card.get('reveal', '未写')}；钩子={scene_card['ending_hook']}"
                ),
                metadata={
                    **scene_card.get("metadata", {}),
                    "chapter_id": scene_card["chapter_id"],
                    "title": scene_card["title"],
                    "pov": scene_card["pov"],
                },
            )
        )

    def save_thread_state(self, thread_state: dict) -> None:
        self.store.add(
            MemoryRecord(
                id=thread_state["id"],
                novel_id=thread_state["novel_id"],
                doc_type="thread",
                text=thread_state["text"],
                metadata=thread_state.get("metadata", {}),
            )
        )

    def save_character_snapshot(self, snapshot: dict) -> None:
        self.store.add(
            MemoryRecord(
                id=snapshot["id"],
                novel_id=snapshot["novel_id"],
                doc_type="character_state",
                text=snapshot["text"],
                metadata=snapshot.get("metadata", {}),
            )
        )
