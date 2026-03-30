from __future__ import annotations

from textwrap import dedent

from app.agents.base import BaseAgent
from app.state import AgentOutput, NovelTask, RetrievedContext


class PlannerAgent(BaseAgent):
    name = "planner"

    def _run_million_word_mode(self, task: NovelTask, ctx: RetrievedContext) -> AgentOutput:
        total_words = int(task.constraints.get("target_total_words", 1_000_000))
        total_volumes = int(task.constraints.get("target_volumes", 8))
        words_per_volume = total_words // total_volumes
        acts_per_volume = int(task.constraints.get("acts_per_volume", 3))
        chapters_per_volume = int(task.constraints.get("chapters_per_volume", 30))
        words_per_chapter = words_per_volume // chapters_per_volume

        lines = [
            "# 百万字长篇蓝图",
            f"- 总体体量：约 {total_words:,} 字",
            f"- 卷数：{total_volumes} 卷",
            f"- 每卷结构：{acts_per_volume} 幕 / {chapters_per_volume} 章 / 约 {words_per_volume:,} 字",
            f"- 单章建议体量：约 {words_per_chapter:,} 字",
            "- 架构原则：先卷级闭环，再幕级推进，最后章级执行。",
            "",
            "## 结构分层",
            "1. 系列层：总主题、终局答案、主角总成长弧、三条长期主线。",
            "2. 卷层：每卷有独立问题、阶段性高潮、阶段性代价，能单卷成立。",
            "3. 幕层：每幕只解决一个阶段目标，负责节奏切换与阵营重排。",
            "4. 章层：每章至少推进角色、信息、风险三者之一。",
            "",
            "## 推荐分配",
        ]
        for volume_idx in range(1, total_volumes + 1):
            lines.append(
                f"- 第{volume_idx}卷：约 {words_per_volume:,} 字，前10章建立局势，中10章扩大代价，后10章完成卷级爆点并改写下一卷起点。"
            )

        lines.extend(
            [
                "",
                "## 长期记忆策略",
                "- 最近2章：允许带入正文片段。",
                "- 最近10章：只带摘要、人物状态快照、时间线。",
                "- 更早章节：只通过 canon / thread / timeline / volume summary 回忆。",
                "- 每卷结束必须写回：卷摘要、角色弧变化、势力变化、未回收伏笔、已锁定事实。",
                "",
                "## 线索账本要求",
                "- 主长期线：3条，贯穿全书。",
                "- 中期线：每卷2-3条，跨1-2卷解决。",
                "- 卷内线：每卷5-8条，必须形成回报感。",
                "",
                "## 风险控制",
                "- 不允许连续三章只加信息不改局势。",
                "- 不允许角色关系在无桥接章节的情况下突然跃迁。",
                "- 不允许只靠正文记忆，必须同步摘要与状态快照。",
            ]
        )

        return AgentOutput(
            content="\n".join(lines),
            metadata={
                "planning_mode": "million_words",
                "target_total_words": total_words,
                "target_volumes": total_volumes,
                "chapters_per_volume": chapters_per_volume,
            },
        )

    def run(self, task: NovelTask, ctx: RetrievedContext) -> AgentOutput:
        if task.constraints.get("planning_mode") == "million_words" or int(task.constraints.get("target_total_words", 0)) >= 1_000_000:
            return self._run_million_word_mode(task, ctx)

        target_scene_count = int(task.constraints.get("target_scene_count", 4))
        pov = task.constraints.get("pov", "未指定")
        current_volume = task.volume_id or "vol_01"
        current_act = task.act_id or "act_01"

        chapter_premise = "林墨进入禁城后发现自己被卷入一场表面平静、实则处处试探的权力棋局。"
        emotional_turn = "从克制观察，转为被动应对，再到主动留下一个反向试探。"
        continuity_risks = [
            "需保持林墨初到禁城时对地形不熟，不应出现过度熟悉的路径描写。",
            "苏晚在本章只应以谨慎观察姿态出现，不宜过早暴露真实立场。",
            "本章必须至少触碰一条长期线索，否则长篇推进会显得空转。",
        ]

        scene_cards = []
        templates = [
            ("scene_1", "城门盘查", "lin_mo", "进入禁城并隐藏真实来意", "守卫盘问过细，随行文牒似乎被人提前做了标记", "林墨意识到自己从入城开始就被看见了", "宫变旧案可能已经有人提前防备"),
            ("scene_2", "驿馆试探", "lin_mo", "判断监视者来自哪一方", "房间里留下过分明显的搜查痕迹，像是故意示警", "林墨决定顺势抛出一个假线索", "至少两股势力同时盯上他"),
            ("scene_3", "夜巷尾随", "lin_mo", "验证谁会对假线索上钩", "跟踪者并非单一势力，彼此也在试探", "苏晚短暂现身，替他挡掉一支冷箭", "苏晚并非单纯的刺客或护卫"),
            ("scene_4", "屋檐对话", "lin_mo", "借受伤与感谢打开心理缝隙", "苏晚仍然不肯说明身份，只留下一个半真半假的提醒", "林墨确认禁城里至少有一股力量不希望他太快死", "下一章可顺势接入第一名知情人的线索"),
        ]

        for sid, title, scene_pov, goal, obstacle, ending_hook, reveal in templates[:target_scene_count]:
            scene_cards.append(
                {
                    "scene_id": sid,
                    "chapter_id": task.chapter_id or "ch_unknown",
                    "title": title,
                    "pov": scene_pov,
                    "goal": goal,
                    "obstacle": obstacle,
                    "reveal": reveal,
                    "ending_hook": ending_hook,
                    "metadata": {
                        "arc_id": task.arc_id,
                        "novel_id": task.novel_id,
                        "volume_id": current_volume,
                        "act_id": current_act,
                    },
                }
            )

        content_lines = [
            f"# 章节计划：{task.chapter_id or '未命名章节'}",
            f"- 卷 / 幕：{current_volume} / {current_act}",
            f"- POV：{pov}",
            f"- 章节命题：{chapter_premise}",
            f"- 情绪转折：{emotional_turn}",
            "- 需要触碰的长期线索：宫变旧案、苏晚真实立场",
            "- 场景卡：",
        ]
        for idx, card in enumerate(scene_cards, 1):
            content_lines.append(dedent(f"""
            {idx}. **{card['title']}**
               - 目标：{card['goal']}
               - 阻碍：{card['obstacle']}
               - 揭示：{card['reveal']}
               - 收尾钩子：{card['ending_hook']}
            """).strip())
        content_lines.append("- 连续性风险：")
        content_lines.extend([f"  - {item}" for item in continuity_risks])

        memory_updates = [{"type": "scene_card", "scene_card": card} for card in scene_cards]

        return AgentOutput(
            content="\n".join(content_lines),
            memory_updates=memory_updates,
            continuity_risks=continuity_risks,
            metadata={"scene_cards": scene_cards, "planning_mode": "chapter"},
        )
