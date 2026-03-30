from __future__ import annotations

from collections import defaultdict
from typing import Dict, List

from app.rag.schemas import MemoryRecord


class InMemoryNovelStore:
    def __init__(self) -> None:
        self.records: List[MemoryRecord] = []
        self.by_doc_type: Dict[str, List[MemoryRecord]] = defaultdict(list)

    def add(self, record: MemoryRecord) -> None:
        self.records.append(record)
        self.by_doc_type[record.doc_type].append(record)

    def all(self) -> List[MemoryRecord]:
        return list(self.records)


def seed_demo_data(store: InMemoryNovelStore) -> None:
    seed_records = [
        MemoryRecord(
            id="series_blueprint",
            novel_id="novel_demo",
            doc_type="outline",
            text=(
                "项目目标：构建一部约100万字的悬疑权谋长篇，计划8卷、24幕、240章。"
                "前4卷完成主角从被动潜入到掌握棋局的第一阶段，后4卷完成旧案翻转、阵营洗牌和终局对决。"
            ),
            metadata={"scope": "series", "target_total_words": 1000000, "target_volumes": 8, "target_chapters": 240},
        ),
        MemoryRecord(
            id="volume_01_outline",
            novel_id="novel_demo",
            doc_type="outline",
            text="第一卷《入城》：约12万字，3幕，30章。核心任务是让林墨活着进入禁城权力网络，并埋下宫变旧案、苏晚真实立场、北境边军异动三条长期线索。",
            metadata={"scope": "volume", "volume_id": "vol_01", "target_words": 120000, "target_chapters": 30},
        ),
        MemoryRecord(
            id="act_01_outline",
            novel_id="novel_demo",
            doc_type="outline",
            text="第一卷第一幕《看见》：约4万字，8章。主角初入禁城，被至少三股势力审视，必须在不暴露目标的前提下建立第一个安全落脚点。",
            metadata={"scope": "act", "volume_id": "vol_01", "act_id": "act_01", "target_words": 40000, "target_chapters": 8},
        ),
        MemoryRecord(
            id="char_lin_mo",
            novel_id="novel_demo",
            doc_type="character",
            text="林墨：男主角，谨慎克制，擅长观察和反试探，不轻易暴露真实意图。长期成长方向是从局外调查者转为主动设局者。",
            metadata={"entity_id": "lin_mo", "chapter_id": "ch_000", "arc_id": "arc_01", "volume_id": "vol_01"},
        ),
        MemoryRecord(
            id="char_su_wan",
            novel_id="novel_demo",
            doc_type="character",
            text="苏晚：立场不明的关键人物，行动利落，擅长隐藏真实态度。长期任务是在互相利用与逐步信任之间摇摆。",
            metadata={"entity_id": "su_wan", "chapter_id": "ch_000", "arc_id": "arc_01", "volume_id": "vol_01"},
        ),
        MemoryRecord(
            id="snapshot_lin_mo_ch000",
            novel_id="novel_demo",
            doc_type="character_state",
            text="林墨当前公开状态：假身份入城的外来文士；隐藏状态：追查宫变旧案；伤势：无；资源：一份伪造文牒、一册药册、一条未验证线人线索。",
            metadata={"entity_id": "lin_mo", "chapter_id": "ch_000", "volume_id": "vol_01", "act_id": "act_01", "time_index": 0},
        ),
        MemoryRecord(
            id="world_forbidden_city",
            novel_id="novel_demo",
            doc_type="canon",
            text="禁城夜间巡防森严，外来者入城后的前两夜通常会被各方势力暗中观察。",
            metadata={"canon_locked": True, "chapter_id": "ch_000", "volume_id": "vol_01"},
        ),
        MemoryRecord(
            id="world_travel_rule",
            novel_id="novel_demo",
            doc_type="canon",
            text="北城门到内城东驿馆，步行最快也要两刻钟；若夜雨道路湿滑，则需更久。任何当夜跨城追逐都必须考虑这一时间成本。",
            metadata={"canon_locked": True, "chapter_id": "ch_000", "volume_id": "vol_01"},
        ),
        MemoryRecord(
            id="thread_old_case",
            novel_id="novel_demo",
            doc_type="thread",
            text="长期线索：宫变旧案。当前状态：仅知案卷被拆散，部分证据可能藏于禁城档库和边军旧营。短期推进目标：确认第一名知情人是否仍活着。",
            metadata={"thread_id": "old_case", "status": "open", "priority": "critical", "last_touched_chapter": "ch_000"},
        ),
        MemoryRecord(
            id="thread_su_wan",
            novel_id="novel_demo",
            doc_type="thread",
            text="长期线索：苏晚真实立场。当前状态：她会在关键时刻干预，但目的不明。短期推进目标：让林墨确认她服务的不是单一势力。",
            metadata={"thread_id": "su_wan_alignment", "status": "open", "priority": "high", "last_touched_chapter": "ch_000"},
        ),
        MemoryRecord(
            id="style_sample_1",
            novel_id="novel_demo",
            doc_type="style",
            text="文风要求：冷静、克制、画面感强；对话短促，信息不说尽；环境描写服务于悬疑与压迫感。长篇层面上，要保证每卷都有独立情绪主色，但整体文风不能断裂。",
            metadata={},
        ),
        MemoryRecord(
            id="timeline_pre_1",
            novel_id="novel_demo",
            doc_type="timeline",
            text="林墨携带伪造身份文牒进入北境，目标是查明宫变旧案相关线索。",
            metadata={"time_index": 0, "participants": ["lin_mo"], "volume_id": "vol_01", "act_id": "act_01"},
        ),
        MemoryRecord(
            id="chapter_summary_ch000",
            novel_id="novel_demo",
            doc_type="chapter",
            text="序章：林墨确定旧案线索指向禁城，于雨前动身，选择以最低存在感的方式进入城中。",
            metadata={"chapter_id": "ch_000", "volume_id": "vol_01", "act_id": "act_01", "kind": "summary", "time_index": 0},
        ),
        MemoryRecord(
            id="research_guard_shift",
            novel_id="novel_demo",
            doc_type="research",
            text="古代城门夜间盘查常围绕文牒、兵器、同行人数和行程理由展开，可作为入城试探细节参考。",
            metadata={},
        ),
    ]
    for record in seed_records:
        store.add(record)
