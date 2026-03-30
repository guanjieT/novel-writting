from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app.config import get_settings
from app.runtime import build_runtime
from app.state import NovelTask

BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


def create_app() -> FastAPI:
    settings = get_settings()
    runtime = build_runtime(settings)
    app = FastAPI(title="Novel Agent UI")

    @app.get("/", response_class=HTMLResponse)
    async def index(request: Request):
        return templates.TemplateResponse(
            "index.html",
            {
                "result": None,
                "request": request,
                "defaults": {
                    "mode": "openai" if settings.use_openai_by_default and settings.has_openai else "local",
                    "task_type": "plan",
                    "novel_id": "novel_demo",
                    "chapter_id": "ch_001",
                    "volume_id": "vol_01",
                    "act_id": "act_01",
                    "goal": "帮我规划第一章，要求保持压迫感和长期悬念。",
                },
            },
        )

    @app.post("/run", response_class=HTMLResponse)
    async def run(
        request: Request,
        mode: str = Form("local"),
        task_type: str = Form("plan"),
        novel_id: str = Form("novel_demo"),
        chapter_id: str = Form("ch_001"),
        volume_id: str = Form("vol_01"),
        act_id: str = Form("act_01"),
        goal: str = Form(...),
    ):
        task = NovelTask(
            task_type=task_type,
            novel_id=novel_id,
            chapter_id=chapter_id or None,
            volume_id=volume_id or None,
            act_id=act_id or None,
            user_goal=goal,
        )
        error = None
        result = None
        try:
            result = runtime.run(task, mode=mode)
        except Exception as exc:  # pragma: no cover - ui guard
            error = str(exc)
        return templates.TemplateResponse(
            "index.html",
            {
                "request": request,
                "result": result,
                "error": error,
                "defaults": {
                    "mode": mode,
                    "task_type": task_type,
                    "novel_id": novel_id,
                    "chapter_id": chapter_id,
                    "volume_id": volume_id,
                    "act_id": act_id,
                    "goal": goal,
                },
            },
        )

    return app
