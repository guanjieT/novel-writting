from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, Iterable, List, Optional


@dataclass
class ResponsesResult:
    response_id: str | None
    model: str
    output_text: str
    raw_output: list[dict[str, Any]] = field(default_factory=list)
    tool_calls: list[dict[str, Any]] = field(default_factory=list)
    file_search_results: list[dict[str, Any]] = field(default_factory=list)


class OpenAIResponsesClient:
    """Thin wrapper around the official OpenAI Python SDK.

    This client supports two modes:
    1) plain text generation
    2) iterative function-calling loops with local tool execution

    It is written to degrade gracefully when the SDK is missing or no API key
    is configured, so the rest of the framework can still run in local mode.
    """

    def __init__(self, model: str = "gpt-5", api_key: str | None = None) -> None:
        self.model = model
        self.api_key = api_key or os.getenv("OPENAI_API_KEY", "")
        self._client = None
        self._sdk_error: str | None = None
        try:
            from openai import OpenAI  # type: ignore

            self._client = OpenAI(api_key=self.api_key or None)
        except Exception as exc:  # pragma: no cover - import/runtime guard
            self._sdk_error = str(exc)

    @property
    def available(self) -> bool:
        return self._client is not None and bool(self.api_key)

    @property
    def unavailable_reason(self) -> str:
        if self._client is None:
            return self._sdk_error or "openai sdk unavailable"
        if not self.api_key:
            return "OPENAI_API_KEY is not set"
        return "unknown"

    def _require_client(self):
        if not self.available:
            raise RuntimeError(f"OpenAI client unavailable: {self.unavailable_reason}")
        return self._client

    def _serialize_item(self, item: Any) -> dict[str, Any]:
        if item is None:
            return {}
        if isinstance(item, dict):
            return item
        if hasattr(item, "model_dump"):
            return item.model_dump()
        if hasattr(item, "to_dict"):
            return item.to_dict()
        data = {}
        for attr in ["id", "type", "name", "arguments", "call_id", "results", "content"]:
            if hasattr(item, attr):
                data[attr] = getattr(item, attr)
        if hasattr(item, "__dict__"):
            data.update({k: v for k, v in vars(item).items() if not k.startswith("_")})
        return data

    def _extract_output_items(self, response: Any) -> list[dict[str, Any]]:
        output = getattr(response, "output", None)
        if output is None and isinstance(response, dict):
            output = response.get("output", [])
        return [self._serialize_item(item) for item in (output or [])]

    def _extract_tool_calls(self, response: Any) -> list[dict[str, Any]]:
        items = self._extract_output_items(response)
        return [item for item in items if item.get("type") == "function_call"]

    def _extract_file_results(self, response: Any) -> list[dict[str, Any]]:
        payload = response.model_dump() if hasattr(response, "model_dump") else response
        results: list[dict[str, Any]] = []

        def walk(node: Any) -> None:
            if isinstance(node, dict):
                if node.get("type") == "file_search_call" and isinstance(node.get("results"), list):
                    for result in node["results"]:
                        if isinstance(result, dict):
                            results.append(result)
                for value in node.values():
                    walk(value)
            elif isinstance(node, list):
                for value in node:
                    walk(value)

        walk(payload)
        return results

    def generate_text(
        self,
        *,
        instructions: str,
        user_input: str,
        include: Optional[list[str]] = None,
        tools: Optional[list[dict[str, Any]]] = None,
        previous_response_id: str | None = None,
        store: bool = False,
    ) -> ResponsesResult:
        client = self._require_client()
        response = client.responses.create(
            model=self.model,
            instructions=instructions,
            input=user_input,
            tools=tools or [],
            include=include or [],
            previous_response_id=previous_response_id,
            store=store,
        )
        return ResponsesResult(
            response_id=getattr(response, "id", None),
            model=getattr(response, "model", self.model),
            output_text=getattr(response, "output_text", ""),
            raw_output=self._extract_output_items(response),
            tool_calls=self._extract_tool_calls(response),
            file_search_results=self._extract_file_results(response),
        )

    def generate_with_tool_loop(
        self,
        *,
        instructions: str,
        user_input: str,
        tools: list[dict[str, Any]],
        tool_executor: Callable[[str, dict[str, Any]], dict[str, Any]],
        include: Optional[list[str]] = None,
        max_steps: int = 8,
        store: bool = False,
    ) -> ResponsesResult:
        client = self._require_client()
        response = client.responses.create(
            model=self.model,
            instructions=instructions,
            input=user_input,
            tools=tools,
            include=include or [],
            store=store,
        )
        step = 0
        aggregate_file_results = self._extract_file_results(response)

        while step < max_steps:
            step += 1
            tool_calls = self._extract_tool_calls(response)
            if not tool_calls:
                break

            tool_outputs: list[dict[str, str]] = []
            for call in tool_calls:
                call_name = call.get("name")
                call_id = call.get("call_id")
                raw_args = call.get("arguments") or "{}"
                try:
                    parsed_args = json.loads(raw_args) if isinstance(raw_args, str) else raw_args
                except json.JSONDecodeError:
                    parsed_args = {"_raw_arguments": raw_args}
                result = tool_executor(call_name, parsed_args)
                tool_outputs.append(
                    {
                        "type": "function_call_output",
                        "call_id": call_id,
                        "output": json.dumps(result, ensure_ascii=False),
                    }
                )

            response = client.responses.create(
                model=self.model,
                previous_response_id=getattr(response, "id", None),
                input=tool_outputs,
                tools=tools,
                include=include or [],
                store=store,
            )
            aggregate_file_results.extend(self._extract_file_results(response))

        return ResponsesResult(
            response_id=getattr(response, "id", None),
            model=getattr(response, "model", self.model),
            output_text=getattr(response, "output_text", ""),
            raw_output=self._extract_output_items(response),
            tool_calls=self._extract_tool_calls(response),
            file_search_results=aggregate_file_results,
        )
