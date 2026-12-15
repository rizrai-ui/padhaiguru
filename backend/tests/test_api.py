"""Run with:  cd backend && pip install -r requirements-dev.txt && pytest
These tests run with NO keys, exactly like the judges' machines."""
import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def no_keys(monkeypatch):
    for name in ("SARVAM_API_KEY", "OPENAI_API_KEY", "STT_PROVIDER", "TTS_PROVIDER", "PIPER_TTS_URL", "TTS_BASE_URL", "LLM_PROVIDER"):
        monkeypatch.delenv(name, raising=False)


def test_health_works_without_keys():
    body = client.get("/api/health").json()
    assert body["status"] == "ok"
    assert body["demo_mode"] is True
    assert len(body["notices"]) == 3


def test_hinglish_question_finds_friction():
    r = client.post("/api/ask", json={"question": "Sir, yeh friction energy loss kaise create karta hai?", "lang": "hi"})
    body = r.json()
    assert body["found"] and body["sources"][0]["id"] == "friction"
    assert "घर्षण" in body["topic"]


def test_hindi_question_finds_photosynthesis_with_equation():
    body = client.post("/api/ask", json={"question": "प्रकाश संश्लेषण क्या होता है", "lang": "hi"}).json()
    assert body["found"] and body["visual"]["type"] == "equation"


def test_unknown_topic_is_honest():
    body = client.post("/api/ask", json={"question": "who won the cricket world cup", "lang": "en"}).json()
    assert body["found"] is False and body["reason"] == "not_found"


def test_empty_question_asks_to_repeat():
    body = client.post("/api/ask", json={"question": " ", "lang": "hi"}).json()
    assert body["found"] is False and body["reason"] == "unclear"


def test_unsupported_language_falls_back_to_english_notes():
    body = client.post("/api/ask", json={"question": "what is the water cycle", "lang": "ta"}).json()
    assert body["found"] and body["language_used"] == "en"


def test_transcribe_without_key_points_to_browser():
    r = client.post("/api/transcribe", files={"audio": ("a.webm", b"1234", "audio/webm")}, data={"lang": "hi"})
    assert r.status_code == 503 and r.json()["fallback"] == "browser"


def test_tts_without_key_points_to_browser():
    r = client.post("/api/tts", json={"text": "namaste", "lang": "hi"})
    assert r.status_code == 503 and r.json()["error"] == "tts_key_not_set"


def test_quiz_check():
    ok = client.post("/api/quiz-check", json={"student_answer": "it is oxygen", "expected_answer": "Oxygen", "accept": ["oxygen"], "lang": "en"}).json()
    bad = client.post("/api/quiz-check", json={"student_answer": "nitrogen", "expected_answer": "Oxygen", "accept": ["oxygen"], "lang": "en"}).json()
    assert ok["correct"] is True and bad["correct"] is False


def test_english_words_spelled_in_devanagari_still_match():
    # Chrome's Hindi recogniser writes spoken English words in Devanagari
    body = client.post("/api/ask", json={"question": "टेल मी समथिंग अबाउट फोटोसिंथेसिस", "lang": "hi"}).json()
    assert body["found"] and body["sources"][0]["id"] == "photosynthesis"


def test_quiz_accepts_devanagari_spelling_and_near_misses():
    from app.quiz import is_correct
    assert is_correct("कंडेन्सेशन", ["condensation", "कंडेन्सेशन"])
    assert is_correct("it is condensasion", ["condensation"])      # near miss
    assert is_correct("हीट", ["heat", "हीट"])
    assert not is_correct("100", ["10"])                           # short answers stay exact
    assert not is_correct("", ["10"])


def test_feedback_is_saved(monkeypatch, tmp_path):
    target = tmp_path / "feedback.jsonl"
    monkeypatch.setenv("FEEDBACK_FILE", str(target))
    r = client.post("/api/feedback", json={"rating": "down", "reason": "Not what I asked", "question": "what is friction", "lang": "en"})
    assert r.status_code == 200 and r.json() == {"ok": True}
    assert "Not what I asked" in target.read_text(encoding="utf-8")
    assert client.post("/api/feedback", json={"rating": "maybe"}).status_code == 422


def test_suggestions_are_short_deduplicated_and_in_the_requested_language():
    en = client.get("/api/suggestions", params={"class_level": 8, "lang": "en"}).json()["topics"]
    hi = client.get("/api/suggestions", params={"class_level": 8, "lang": "hi"}).json()["topics"]
    assert 1 <= len(en) <= 4 and len(en) == len({x["id"] for x in en})
    assert all(any("\u0900" <= ch <= "\u097f" for ch in x["topic"]) for x in hi)


def test_recent_topics_come_first():
    top = client.get("/api/suggestions", params={"class_level": 8, "lang": "en", "recent": "water-cycle,unknown-id"}).json()["topics"]
    assert top[0]["id"] == "water-cycle" and "unknown-id" not in [x["id"] for x in top]


def test_a_plus_b_square_returns_steps_visual():
    body = client.post("/api/ask", json={"question": "explain (a+b)^2 whole square", "lang": "en"}).json()
    assert body["found"] and body["sources"][0]["id"] == "a-plus-b-square"
    assert body["visual"]["type"] == "steps" and body["visual"]["scene"] == "a-plus-b-square"


def test_pythagoras_and_water_cycle_have_scenes():
    py = client.post("/api/ask", json={"question": "pythagoras theorem", "lang": "en"}).json()
    wc = client.post("/api/ask", json={"question": "water cycle", "lang": "en"}).json()
    assert py["visual"]["type"] == "steps" and py["visual"]["scene"] == "pythagoras"
    assert wc["visual"]["type"] == "flow" and wc["visual"]["scene"] == "water-cycle"


def test_tts_pronounces_math_symbols():
    from app.tts import pronounce_for_tts
    en = pronounce_for_tts("Imagine a big square: (a + b)² = a² + 2ab + b²", "en")
    hi = pronounce_for_tts("घर्षण (Friction). घर्षण वह बल है। (a + b)² = a² + 2ab + b²", "hi")
    quiz_hi = pronounce_for_tts("जाँचिए. हथेलियाँ रगड़ने पर कौन-सी ऊर्जा मिलती है?", "hi")
    assert "Imagine a big square" in en  # prose article "a" stays untouched
    assert "(eh plus b) whole squared" in en and "eh squared" in en and "2 eh b" in en and "²" not in en
    assert "(Friction)" not in hi and hi.startswith("आइए समझते हैं। घर्षण वह बल है") and "का वर्ग" in hi and "2 a b" in hi and "²" not in hi
    assert quiz_hi.startswith("जाँचिए। हथेलियाँ")


def test_piper_tts_provider_config_and_request(monkeypatch, tmp_path):
    import httpx
    from app import tts

    monkeypatch.setenv("TTS_PROVIDER", "piper")
    monkeypatch.setenv("PIPER_TTS_URL", "http://192.168.1.19:5050/")
    monkeypatch.setattr(tts, "CACHE_DIR", tmp_path)

    body = client.get("/api/health").json()
    assert body["tts"]["provider"] == "piper" and body["tts"]["ready"] is True

    called = {}

    class FakeResp:
        content = b"RIFFfakewav"
        def raise_for_status(self): pass

    class FakeClient:
        def __init__(self, *a, **kw): pass
        async def __aenter__(self): return self
        async def __aexit__(self, *a): pass
        async def post(self, url, json=None):
            called["url"] = url
            called["json"] = json
            return FakeResp()

    monkeypatch.setattr(httpx, "AsyncClient", FakeClient)
    r = client.post("/api/tts", json={"text": "(a + b)²", "lang": "hi"})
    assert r.status_code == 200
    assert called["url"] == "http://192.168.1.19:5050/synthesize"
    assert called["json"]["lang"] == "hi_IN"
    assert "का वर्ग" in called["json"]["text"]


def test_sqlite_database_has_all_lessons_in_four_languages():
    from app import db
    lessons = db.load_lessons()
    assert len(lessons) >= 200
    for item in lessons:
        for code in ("en", "hi", "kn", "mr"):
            assert code in item and item[code]["topic"] and item[code]["quiz"]["question"]
    assert "friction" in db.fts_candidates(["friction"])


def test_kannada_and_marathi_answers_and_suggestions():
    kn = client.post("/api/ask", json={"question": "ಗುರುತ್ವಾಕರ್ಷಣೆ ಎಂದರೆ ಏನು", "lang": "kn"}).json()
    mr = client.post("/api/ask", json={"question": "ओहमचा नियम सांगा", "lang": "mr"}).json()
    assert kn["found"] and kn["language_used"] == "kn" and kn["sources"][0]["id"] == "gravity"
    assert mr["found"] and mr["language_used"] == "mr" and mr["sources"][0]["id"] == "electric-current"

    kn_sug = client.get("/api/suggestions", params={"class_level": 8, "lang": "kn"}).json()["topics"]
    mr_sug = client.get("/api/suggestions", params={"class_level": 8, "lang": "mr"}).json()["topics"]
    assert len(kn_sug) == 4 and len(mr_sug) == 4


def test_ollama_config_and_grounded_refusal(monkeypatch):
    from app import llm
    monkeypatch.setenv("LLM_PROVIDER", "ollama")
    health = client.get("/api/health").json()
    assert health["llm"]["provider"] == "ollama" and health["llm"]["ready"] is True
    assert health["llm"]["model"] == "qwen2.5:3b"

    async def fake_chat(*a, **kw):
        return '{"covered": false}'

    monkeypatch.setattr(llm, "_chat", fake_chat)
    r = client.post("/api/ask", json={"question": "friction in quantum chromodynamics?", "lang": "en"}).json()
    assert r["found"] is False and r["reason"] == "not_found"


@pytest.mark.parametrize("query", [
    "who won the IPL match yesterday",
    "best biryani recipe in bangalore",
    "latest bollywood movie release",
    "stock market nifty prediction",
])
def test_out_of_scope_questions_refuse_honestly(query):
    body = client.post("/api/ask", json={"question": query, "lang": "en"}).json()
    assert body["found"] is False and body["reason"] == "not_found"


def test_all_class6_hindi_and_english_topics_resolve_with_visuals():
    from app import db
    c6 = [item for item in db.load_lessons() if item.get("class") == 6]
    assert len(c6) == 50
    for lang in ("hi", "en"):
        for item in c6:
            body = client.post("/api/ask", json={"question": item[lang]["topic"], "class_level": 6, "lang": lang}).json()
            assert body["found"] is True, f"Failed {lang}/{item['id']}"
            assert body["sources"][0]["id"] == item["id"]
            assert (body.get("visual") or {}).get("scene"), f"Missing scene for {lang}/{item['id']}"
