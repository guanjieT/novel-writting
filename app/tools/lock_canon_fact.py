from __future__ import annotations


class LockCanonFactTool:
    name = "lock_canon_fact"
    description = "Persist a locked canon fact."

    def __init__(self, writer) -> None:
        self.writer = writer

    def run(self, payload: dict) -> dict:
        self.writer.lock_canon_fact(payload["fact"])
        return {"ok": True}
