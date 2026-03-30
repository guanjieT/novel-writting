from __future__ import annotations


class UpdateTimelineTool:
    name = "update_timeline"
    description = "Persist a timeline event."

    def __init__(self, writer) -> None:
        self.writer = writer

    def run(self, payload: dict) -> dict:
        self.writer.save_timeline_event(payload["event"])
        return {"ok": True}
