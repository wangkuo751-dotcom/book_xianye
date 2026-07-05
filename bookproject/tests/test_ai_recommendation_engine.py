from app.recommendation_engine import build_reader_profile_text, retrieve_candidate_books
from app.recommendation_graph import create_recommendation_graph


def test_reader_profile_text_includes_preferences_and_reading_signals():
    profile = {
        "query": "今晚想读温暖恋爱故事",
        "preferences": {"topics": ["恋爱", "治愈"], "moods": ["温暖"], "goal": "睡前放松"},
        "favorites": [{"book": {"bname": "心跳引擎", "author": "闲页 SPACE", "previewTitle": "恋爱与成长"}}],
        "history": [{"book": {"bname": "面向大海，春暖花开", "author": "海子"}}],
        "progress": [{"book": {"bname": "小王子", "author": "圣埃克苏佩里"}, "progressPercent": 35}],
    }

    text = build_reader_profile_text(profile)

    assert "温暖恋爱故事" in text
    assert "恋爱" in text
    assert "治愈" in text
    assert "睡前放松" in text
    assert "心跳引擎" in text
    assert "面向大海，春暖花开" in text
    assert "35" in text


def test_retrieve_candidate_books_prefers_matching_warm_books():
    profile_text = "用户喜欢恋爱 治愈 温暖 睡前放松 心跳故事"
    books = [
        {
            "bid": "tech",
            "bname": "FastAPI 实战",
            "author": "Python 作者",
            "previewTitle": "后端开发",
            "canReadFullText": True,
            "copyrightStatus": "test_only",
            "contentSource": "manual",
        },
        {
            "bid": "warm",
            "bname": "心跳引擎",
            "author": "闲页 SPACE",
            "previewTitle": "温暖恋爱与治愈日常",
            "canReadFullText": True,
            "copyrightStatus": "test_only",
            "contentSource": "manual",
        },
    ]

    candidates = retrieve_candidate_books(profile_text, books, limit=1)

    assert candidates[0]["bid"] == "warm"
    assert candidates[0]["vectorScore"] > 0


def test_recommendation_graph_exposes_expected_nodes():
    graph = create_recommendation_graph()

    nodes = set(graph.get_graph().nodes)

    assert {
        "build_profile",
        "retrieve_candidates",
        "check_cache",
        "call_model",
        "save_cache",
    }.issubset(nodes)
