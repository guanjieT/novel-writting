from app.rag.inmemory import InMemoryNovelStore
from app.rag.retriever import SimpleRetriever
from app.rag.schemas import MemoryRecord
from app.rag.writer import SimpleMemoryWriter
from app.tools.save_memory import SaveMemoryTool


def test_get_character_state_respects_time_index():
    store = InMemoryNovelStore()
    store.add(
        MemoryRecord(
            id="char_lin_mo",
            novel_id="novel_demo",
            doc_type="character",
            text="林墨：谨慎克制。",
            metadata={"entity_id": "lin_mo", "chapter_id": "ch_000"},
        )
    )
    store.add(
        MemoryRecord(
            id="snapshot_lin_mo_ch001",
            novel_id="novel_demo",
            doc_type="character_state",
            text="林墨在第一章受了轻伤。",
            metadata={"entity_id": "lin_mo", "chapter_id": "ch_001", "time_index": 1},
        )
    )
    store.add(
        MemoryRecord(
            id="snapshot_lin_mo_ch003",
            novel_id="novel_demo",
            doc_type="character_state",
            text="林墨在第三章恢复行动力。",
            metadata={"entity_id": "lin_mo", "chapter_id": "ch_003", "time_index": 3},
        )
    )

    retriever = SimpleRetriever(store)
    state_ch1 = retriever.get_character_state("lin_mo", "ch_001")
    assert "第一章" in state_ch1["public_status"]

    state_ch4 = retriever.get_character_state("lin_mo", "ch_004")
    assert "第三章" in state_ch4["public_status"]


def test_save_memory_validates_required_fields():
    store = InMemoryNovelStore()
    writer = SimpleMemoryWriter(store)
    tool = SaveMemoryTool(writer)

    missing_type = tool.run({})
    assert missing_type["ok"] is False

    missing_fields = tool.run({"type": "chapter_summary", "summary": "x"})
    assert missing_fields["ok"] is False
    assert "chapter_id" in missing_fields["missing"]

    ok_result = tool.run(
        {
            "type": "chapter_summary",
            "chapter_id": "ch_001",
            "summary": "测试摘要",
            "metadata": {"novel_id": "novel_demo"},
        }
    )
    assert ok_result["ok"] is True
    assert len(store.all()) == 1
    assert store.all()[0].text == "测试摘要"
