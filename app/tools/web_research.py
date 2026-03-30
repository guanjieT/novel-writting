from __future__ import annotations


class WebResearchTool:
    name = "web_research"
    description = "Placeholder for external research calls."

    def run(self, payload: dict) -> dict:
        return {
            "results": [
                {
                    "title": "placeholder",
                    "content": f"模拟研究结果：{payload.get('query', '')}",
                }
            ]
        }
