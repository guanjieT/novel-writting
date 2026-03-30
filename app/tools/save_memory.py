from __future__ import annotations


class SaveMemoryTool:
    name = "save_memory"
    description = "Write summaries, timeline events, canon facts, scene cards, thread states, or character snapshots into memory."

    def __init__(self, writer) -> None:
        self.writer = writer

    def run(self, payload: dict) -> dict:
        item_type = payload.get("type")
        if not item_type:
            return {"ok": False, "error": "missing type", "missing": ["type"]}

        requirements = {
            "chapter_summary": ["chapter_id", "summary"],
            "timeline_event": ["event"],
            "canon_fact": ["fact"],
            "scene_card": ["scene_card"],
            "thread_state": ["thread_state"],
            "character_snapshot": ["snapshot"],
        }
        needed = requirements.get(item_type)
        if not needed:
            return {"ok": False, "error": f"Unsupported memory save type: {item_type}", "type": item_type}
        missing = [key for key in needed if payload.get(key) is None]
        if missing:
            return {"ok": False, "error": "missing required fields", "missing": missing, "type": item_type}
        if item_type == "chapter_summary":
            self.writer.save_summary(payload["chapter_id"], payload["summary"], payload.get("metadata", {}))
        elif item_type == "timeline_event":
            self.writer.save_timeline_event(payload["event"])
        elif item_type == "canon_fact":
            self.writer.lock_canon_fact(payload["fact"])
        elif item_type == "scene_card":
            self.writer.save_scene_card(payload["scene_card"])
        elif item_type == "thread_state":
            self.writer.save_thread_state(payload["thread_state"])
        elif item_type == "character_snapshot":
            self.writer.save_character_snapshot(payload["snapshot"])
        return {"ok": True, "type": item_type}
