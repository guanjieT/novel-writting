from __future__ import annotations

from textwrap import dedent

from app.agents.base import BaseAgent
from app.state import AgentOutput, NovelTask, RetrievedContext


class DrafterAgent(BaseAgent):
    name = "drafter"

    def run(self, task: NovelTask, ctx: RetrievedContext) -> AgentOutput:
        scene_tool = self.tools["search_memory"]
        scene_results = scene_tool.run(
            {
                "query": f"{task.chapter_id} 场景卡",
                "filters": {"doc_type": ["scene"], "chapter_id": task.chapter_id},
                "top_k": 8,
            }
        )["results"]

        scene_titles = [item["metadata"].get("title", "未命名场景") for item in scene_results]
        style_hint = ctx.style[0]["text"] if ctx.style else "文风应克制、凝练、带轻微冷意。"
        volume_label = task.volume_id or "vol_01"
        act_label = task.act_id or "act_01"

        draft = dedent(f"""
        第1章　禁城初夜

        雨是在城门将落未落的时候压下来的。

        林墨牵着马立在青灰色城砖下，衣摆被风卷得贴在腿侧，像一层薄冷的铁。他把路引递过去时，注意到守门军士的手指在纸角多停了一息。那不是审查文牒时该有的停顿，更像是在确认一枚早就知道会出现的印记。

        他没有抬头，只把这一息记在心里。城门洞深，火把的光被湿气揉得发虚，每个人的影子都像被拉长过一次，再按回泥水里。

        入城之后，他没有直接去约定的落脚处，而是先绕了一段不合时宜的弯路。陌生城市最诚实的东西从来不是地图，而是夜里谁在看你。果然，第二个街口开始，背后的脚步便像潮水里的碎石，不远不近，总在那里。

        驿馆不大，门匾旧得发黑。掌柜把房牌递来时，笑得太热络，仿佛早已认得他。林墨进屋后先看窗，再看桌，再看床沿。有人翻动过他的包袱，却又故意恢复得不够仔细——这不像搜查，像提醒。

        他沉默片刻，把真正要紧的药册压进床板暗缝，又把一封无关轻重的旧信放到了最显眼的地方。

        半夜，果然有人动了那封信。

        林墨追出去时，雨已经细得像一层看不见的线。巷子尽头先后掠过两道影子，速度不同，落点却都极稳。他这才明白，盯上他的并不只是一拨人。前一人像猎犬，后一人却更像是在看着猎犬不要咬得太快。

        第一支弩箭破空而来时，他侧身慢了半寸。

        不是因为躲不开，而是因为他忽然看见屋檐上还有第三个人。

        那人自高处落下，衣色几乎融进夜里，只在转腕时露出一线冷白。她替他拨开箭锋，动作干净得近乎敷衍，像随手弹开一片落叶。可箭头扎进墙缝时发出的闷响，却让林墨的目光更深了一层。

        “你欠我一次。”

        女子的声音比雨还淡。

        林墨没有立刻答话。他闻到她袖口有极轻的沉水香，不像市井会用的东西，也不像军中常备。她既不愿暴露身份，却又不想让他真的死在这里。这样的立场，比刀更难防。

        “我还不知道你是谁。”他说。

        “那就先记住一句话。”她向后退了半步，站到檐影最暗的地方，“这座城里，想见你的人未必都想让你开口；想杀你的人，也未必真希望你现在死。”

        她说完便走，像从来没来过。

        林墨抬手按住手臂上被箭锋擦出的伤，血并不多，却足够让他确认今晚所有试探都还只是开胃的小菜。他低头看了看掌心那一点温热的红，忽然笑了下。

        真正危险的地方，从来不是别人看你，而是有人希望你知道：他们正在看你。

        ---
        [卷幕位置] {volume_label} / {act_label}
        [场景依据] {', '.join(scene_titles) if scene_titles else '无'}
        [风格提示] {style_hint}
        """).strip()

        summary = "林墨入禁城即遭遇多方试探，在驿馆设下反向诱饵后引出跟踪者，夜巷冲突中被身份不明的苏晚救下，并得知城中势力既想见他又不想让他轻易开口。"
        timeline_event = {
            "id": f"{task.chapter_id}_event_1",
            "novel_id": task.novel_id,
            "chapter_id": task.chapter_id,
            "doc_type": "timeline",
            "text": "林墨初入禁城，于夜巷遭伏击，苏晚首次现身并留下警告。",
            "metadata": {"time_index": 1, "participants": ["lin_mo", "su_wan"], "volume_id": volume_label, "act_id": act_label},
        }
        canon_fact = {
            "id": f"canon_{task.chapter_id}_su_wan_first_appearance",
            "novel_id": task.novel_id,
            "doc_type": "canon",
            "text": "苏晚在林墨入禁城第一夜首次现身，立场暧昧，但明确阻止林墨被当场杀死。",
            "metadata": {"canon_locked": True, "chapter_id": task.chapter_id, "volume_id": volume_label},
        }
        thread_state = {
            "id": f"thread_touch_{task.chapter_id}_old_case",
            "novel_id": task.novel_id,
            "text": "宫变旧案线索在本章被重新激活：主角确认自己一入城就被提前盯上，说明旧案相关情报已触发禁城内部防备。",
            "metadata": {"thread_id": "old_case", "status": "open", "last_touched_chapter": task.chapter_id, "volume_id": volume_label, "act_id": act_label},
        }
        character_snapshot = {
            "id": f"snapshot_lin_mo_{task.chapter_id}",
            "novel_id": task.novel_id,
            "text": "林墨当前公开状态：初入禁城的外来文士；隐藏状态：继续追查宫变旧案；伤势：右臂轻微擦伤；心理状态：确认被多方势力同时观察。",
            "metadata": {"entity_id": "lin_mo", "chapter_id": task.chapter_id, "volume_id": volume_label, "act_id": act_label, "time_index": 1},
        }

        return AgentOutput(
            content=draft,
            memory_updates=[
                {
                    "type": "chapter_summary",
                    "chapter_id": task.chapter_id or "ch_unknown",
                    "summary": summary,
                    "metadata": {
                        "novel_id": task.novel_id,
                        "arc_id": task.arc_id,
                        "doc_type": "chapter",
                        "volume_id": volume_label,
                        "act_id": act_label,
                        "kind": "summary",
                        "target_words": task.constraints.get("target_words", 1200),
                    },
                },
                {"type": "timeline_event", "event": timeline_event},
                {"type": "canon_fact", "fact": canon_fact},
                {"type": "thread_state", "thread_state": thread_state},
                {"type": "character_snapshot", "snapshot": character_snapshot},
            ],
            metadata={"summary": summary},
        )
