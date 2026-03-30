from app.tools.openapi_schemas import build_openai_function_schemas


def test_build_openai_function_schemas_contains_search_memory():
    schemas = build_openai_function_schemas(["search_memory", "chapter_eval"])
    names = {item["name"] for item in schemas}
    assert "search_memory" in names
    assert "chapter_eval" in names
