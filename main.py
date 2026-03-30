from __future__ import annotations

import argparse
import sys
from pathlib import Path

from rich.console import Console
from rich.panel import Panel

from app.config import get_settings
from app.llm.openai_responses import OpenAIResponsesClient
from app.rag.openai_file_search import OpenAIFileSearchManager
from app.runtime import build_runtime
from app.state import NovelTask

console = Console()


def build_task(args) -> NovelTask:
    return NovelTask(
        task_type=args.task_type,
        novel_id=args.novel_id,
        user_goal=args.goal,
        chapter_id=args.chapter_id,
        arc_id=args.arc_id,
        volume_id=args.volume_id,
        act_id=args.act_id,
        constraints={"target_words": args.target_words} if getattr(args, "target_words", None) else {},
    )


def cmd_run(args) -> None:
    runtime = build_runtime(get_settings())
    task = build_task(args)
    output = runtime.run(task, mode=args.mode)
    console.print(Panel(output.content, title=f"{args.mode}:{args.task_type}"))
    if output.metadata:
        console.print(Panel(str(output.metadata), title="metadata"))


def cmd_demo(args) -> None:
    runtime = build_runtime(get_settings())
    demo_tasks = [
        NovelTask(task_type="plan", novel_id="novel_demo", chapter_id="ch_001", volume_id="vol_01", act_id="act_01", user_goal="规划第一章，保持压迫感和长期悬念。"),
        NovelTask(task_type="draft", novel_id="novel_demo", chapter_id="ch_001", volume_id="vol_01", act_id="act_01", user_goal="起草第一章，突出林墨的警觉和苏晚的暧昧立场。", constraints={"target_words": 3200}),
        NovelTask(task_type="audit", novel_id="novel_demo", chapter_id="ch_001", volume_id="vol_01", act_id="act_01", user_goal="检查第一章是否冲突。"),
    ]
    for task in demo_tasks:
        output = runtime.run(task, mode=args.mode)
        console.print(Panel(output.content, title=f"{args.mode}:{task.task_type}"))


def cmd_million(args) -> None:
    runtime = build_runtime(get_settings())
    task = NovelTask(
        task_type="plan",
        novel_id="novel_demo",
        user_goal="给我一套适用于百万字权谋悬疑长篇的分层规划蓝图。",
        constraints={
            "planning_mode": "million_words",
            "target_total_words": 1_000_000,
            "target_volumes": 8,
            "acts_per_volume": 3,
            "chapters_per_volume": 30,
        },
    )
    output = runtime.run(task, mode=args.mode)
    console.print(Panel(output.content, title=f"{args.mode}:million"))


def cmd_web(args) -> None:
    import uvicorn
    from app.web.server import create_app

    settings = get_settings()
    uvicorn.run(create_app(), host=settings.web_host, port=settings.web_port)


def _get_manager() -> OpenAIFileSearchManager:
    settings = get_settings()
    client = OpenAIResponsesClient(model=settings.openai_model, api_key=settings.openai_api_key)
    if not client.available:
        raise RuntimeError(client.unavailable_reason)
    return OpenAIFileSearchManager(client, search_model=settings.hosted_search_model)


def cmd_create_vector_store(args) -> None:
    manager = _get_manager()
    vector_store_id = manager.create_vector_store(args.name)
    console.print(f"vector_store_id={vector_store_id}")


def cmd_ingest(args) -> None:
    manager = _get_manager()
    attached = manager.ingest_paths(args.vector_store_id, args.paths)
    console.print(Panel(str(attached), title="attached"))
    ready = manager.wait_until_ready(args.vector_store_id)
    console.print(Panel(str(ready), title="ready"))


def cmd_search_hosted(args) -> None:
    manager = _get_manager()
    result = manager.search(args.query, vector_store_ids=args.vector_store_ids)
    console.print(Panel(result["answer"], title="answer"))
    console.print(Panel(str(result["results"]), title="results"))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Novel Agent runner")
    sub = parser.add_subparsers(dest="command", required=True)

    for name, func in [("run", cmd_run), ("demo", cmd_demo), ("million", cmd_million)]:
        p = sub.add_parser(name)
        p.set_defaults(func=func)
        p.add_argument("--mode", choices=["local", "openai"], default="local")
        if name == "run":
            p.add_argument("--task-type", default="plan", choices=["plan", "draft", "audit", "revise", "research", "lore"])
            p.add_argument("--novel-id", default="novel_demo")
            p.add_argument("--chapter-id", default="ch_001")
            p.add_argument("--arc-id", default="arc_01")
            p.add_argument("--volume-id", default="vol_01")
            p.add_argument("--act-id", default="act_01")
            p.add_argument("--goal", required=True)
            p.add_argument("--target-words", type=int, default=0)

    p = sub.add_parser("web")
    p.set_defaults(func=cmd_web)

    p = sub.add_parser("create-vector-store")
    p.set_defaults(func=cmd_create_vector_store)
    p.add_argument("--name", required=True)

    p = sub.add_parser("ingest")
    p.set_defaults(func=cmd_ingest)
    p.add_argument("--vector-store-id", required=True)
    p.add_argument("paths", nargs="+", help="one or more local files")

    p = sub.add_parser("search-hosted")
    p.set_defaults(func=cmd_search_hosted)
    p.add_argument("--query", required=True)
    p.add_argument("--vector-store-ids", nargs="+", required=True)

    return parser


if __name__ == "__main__":
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)
