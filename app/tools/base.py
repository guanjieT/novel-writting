from __future__ import annotations

from typing import Any, Dict, Protocol


class Tool(Protocol):
    name: str
    description: str

    def run(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        ...
