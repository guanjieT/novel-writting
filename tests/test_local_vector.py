from app.rag.local_vector import LocalVectorStore


def test_local_vector_store_similarity_search(tmp_path):
    store = LocalVectorStore(path=str(tmp_path / "vec.json"))
    store.add("a", "林墨在禁城雨夜被多方试探", {"doc_type": "chapter"})
    store.add("b", "苏晚第一次出现时替林墨挡箭", {"doc_type": "canon"})
    hits = store.similarity_search("苏晚 挡箭", top_k=1)
    assert hits[0]["id"] == "b"
