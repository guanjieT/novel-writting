from __future__ import annotations


class ChapterEvalTool:
    name = "chapter_eval"
    description = "Return simple rubric scores for a chapter."

    def run(self, payload: dict) -> dict:
        return {
            "scores": {
                "continuity": 0.88,
                "pacing": 0.82,
                "character_consistency": 0.9,
                "foreshadowing": 0.79,
            }
        }
