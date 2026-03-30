from __future__ import annotations


class GetCharacterStateTool:
    name = "get_character_state"
    description = "Get the current snapshot of a character before a chapter."

    def __init__(self, retriever) -> None:
        self.retriever = retriever

    def run(self, payload: dict) -> dict:
        return {
            "state": self.retriever.get_character_state(
                character_id=payload["character_id"],
                at_chapter=payload["at_chapter"],
            )
        }
