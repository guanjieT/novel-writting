from app.bootstrap import build_demo_runtime
from app.state import NovelTask


def test_demo_plan_runs():
    orchestrator = build_demo_runtime()
    output = orchestrator.run(
        NovelTask(
            task_type="plan",
            novel_id="novel_demo",
            user_goal="测试章节规划",
            chapter_id="ch_001",
            arc_id="arc_01",
            volume_id="vol_01",
            act_id="act_01",
        )
    )
    assert "章节计划" in output.content


def test_million_word_blueprint_runs():
    orchestrator = build_demo_runtime()
    output = orchestrator.run(
        NovelTask(
            task_type="plan",
            novel_id="novel_demo",
            user_goal="测试百万字蓝图",
            constraints={"planning_mode": "million_words", "target_total_words": 1_000_000},
        )
    )
    assert "百万字长篇蓝图" in output.content
