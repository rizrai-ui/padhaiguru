"""PadhaiGuru API.

Endpoints
  GET  /api/health       which services are configured (drives "key not set" banners)
  POST /api/transcribe   audio -> text via Sarvam; 503 + fallback=browser if no key
  POST /api/ask          question -> structured answer (LLM + notes, or demo mode)
  POST /api/tts          text -> speech audio via Sarvam; 503 + fallback=browser if no key
  POST /api/quiz-check   checks the student's spoken answer to the recall question
"""
import logging
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, File, Form, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import demo, feedback, llm, quiz, rag, stt, tts
from .config import LANGUAGES, ProviderNotConfigured, settings

log = logging.getLogger("padhaiguru")
MAX_AUDIO_BYTES = 10 * 1024 * 1024

app = FastAPI(title="PadhaiGuru API", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=settings().cors_origins, allow_methods=["*"], allow_headers=["*"])

UNCLEAR = {
    "en": "I couldn't hear your question clearly. Could you please say it again?",
    "hi": "मैं आपका सवाल ठीक से सुन नहीं पाया। क्या आप दोबारा बोलेंगे?",
    "kn": "ನಿಮ್ಮ ಪ್ರಶ್ನೆ ಸ್ಪಷ್ಟವಾಗಿ ಕೇಳಿಸಲಿಲ್ಲ. ದಯವಿಟ್ಟು ಮತ್ತೊಮ್ಮೆ ಹೇಳಿ?",
    "mr": "मला तुमचा प्रश्न नीट ऐकू आला नाही. कृपया पुन्हा सांगाल का?",
}
NOT_FOUND = {
    "en": "I could not find this topic in my notes yet. You can ask me about: {topics}.",
    "hi": "यह विषय अभी मेरे नोट्स में नहीं मिला। आप इनके बारे में पूछ सकते हैं: {topics}।",
    "kn": "ಈ ವಿಷಯ ನನ್ನ ನೋಟ್ಸ್‌ನಲ್ಲಿ ಇನ್ನೂ ಸಿಕ್ಕಿಲ್ಲ. ನೀವು ಇವುಗಳ ಬಗ್ಗೆ ಕೇಳಬಹುದು: {topics}.",
    "mr": "हा विषय अजून माझ्या नोट्समध्ये सापडला नाही. तुम्ही याबद्दल विचारू शकता: {topics}.",
}
QUIZ_RIGHT = {
    "en": "Correct! Well done.",
    "hi": "बिल्कुल सही! शाबाश।",
    "kn": "ಸರಿ! ತುಂಬಾ ಚೆನ್ನಾಗಿದೆ.",
    "mr": "बरोबर! शाब्बास.",
}
QUIZ_WRONG = {
    "en": "Not quite. The answer is: {answer}.",
    "hi": "ठीक नहीं। सही उत्तर है: {answer}।",
    "kn": "ಸರಿಯಲ್ಲ. ಸರಿ ಉತ್ತರ: {answer}.",
    "mr": "बरोबर नाही. अचूक उत्तर आहे: {answer}.",
}
SUPPORTED_DEMO_LANGS = ("en", "hi", "kn", "mr")


def _text(table: dict, lang: str, **fmt) -> str:
    return table.get(lang, table["en"]).format(**fmt)


class AskRequest(BaseModel):
    question: str = ""
    lang: str = "hi"
    class_level: int = Field(8, ge=1, le=12)


class TTSRequest(BaseModel):
    text: str
    lang: str = "hi"


class QuizRequest(BaseModel):
    student_answer: str = ""
    expected_answer: str = ""
    accept: list = []
    lang: str = "hi"


@app.get("/api/health")
def health():
    s = settings()
    notices = []
    if not s.stt_ready:
        notices.append("Speech-to-text key not set: using the browser microphone instead.")
    if not s.tts_ready:
        notices.append("Text-to-speech key not set: using the browser voice instead.")
    if not s.llm_ready:
        notices.append("AI model key not set: running in demo mode with built-in study notes.")
    return {
        "status": "ok",
        "stt": {"provider": s.stt_provider, "ready": s.stt_ready, "fallback": "browser"},
        "tts": {"provider": s.tts_provider, "ready": s.tts_ready, "fallback": "browser"},
        "llm": {"provider": s.llm_provider, "ready": s.llm_ready, "model": s.llm_model},
        "demo_mode": not s.llm_ready,
        "languages": {code: name for code, (_, name) in LANGUAGES.items()},
        "topics": rag.topics("en"),
        "notices": notices,
    }


@app.post("/api/transcribe")
async def transcribe(audio: UploadFile = File(...), lang: str = Form("hi")):
    data = await audio.read()
    if not data:
        return JSONResponse({"error": "empty_audio", "retry": True, "message": _text(UNCLEAR, lang)}, status_code=422)
    if len(data) > MAX_AUDIO_BYTES:
        return JSONResponse({"error": "audio_too_large"}, status_code=413)
    try:
        text = await stt.transcribe(data, audio.filename, audio.content_type, lang)
    except ProviderNotConfigured as exc:
        return JSONResponse({"error": exc.code, "fallback": "browser"}, status_code=503)
    except Exception:  # network error, bad audio format, provider outage
        log.exception("STT failed")
        return JSONResponse({"error": "stt_failed", "fallback": "browser"}, status_code=502)
    if len(text) < 2:
        return JSONResponse({"error": "no_speech", "retry": True, "message": _text(UNCLEAR, lang)}, status_code=422)
    return {"text": text, "provider": settings().stt_provider}


@app.post("/api/ask")
async def ask(req: AskRequest):
    lang = req.lang if req.lang in LANGUAGES else "en"
    question = req.question.strip()

    if len(question) < 3:
        return {"found": False, "reason": "unclear", "language": lang, "message": _text(UNCLEAR, lang)}

    hits = rag.search(question)
    if not hits:
        note_lang = lang if lang in SUPPORTED_DEMO_LANGS else "en"
        message = _text(NOT_FOUND, lang, topics=", ".join(rag.topics(note_lang)[:6]))
        return {"found": False, "reason": "not_found", "language": lang, "message": message}

    best = hits[0][1]
    mode, answer = "demo", None
    if settings().llm_ready:
        try:
            answer = await llm.explain(question, lang, req.class_level, [chunk for _, chunk in hits])
            answer["language_used"] = lang
            answer["accept"] = [answer.get("expected_answer", "")]
            mode = "llm"
        except llm.NotCoveredError:
            note_lang = lang if lang in SUPPORTED_DEMO_LANGS else "en"
            message = _text(NOT_FOUND, lang, topics=", ".join(rag.topics(note_lang)[:6]))
            return {"found": False, "reason": "not_found", "language": lang, "message": message}
        except Exception:
            log.exception("LLM failed, falling back to demo answer")
            mode = "demo_fallback"
    if answer is None:
        answer = demo.build(best, lang)

    # If the model skipped the visual, reuse the one stored with the notes.
    visual = answer.get("visual") or best.get(demo.pick_language(best, lang), {}).get("visual")
    if not (isinstance(visual, dict) and visual.get("type") in ("equation", "flow", "steps")):
        visual = None

    spoken = " ".join(
        part for part in (answer["topic"], answer["simple_explanation"], answer["real_world_analogy"], answer["key_takeaway"]) if part
    )
    return {
        "found": True,
        "mode": mode,
        "language": lang,
        "language_used": answer["language_used"],
        "topic": answer["topic"],
        "simple_explanation": answer["simple_explanation"],
        "real_world_analogy": answer["real_world_analogy"],
        "key_takeaway": answer["key_takeaway"],
        "active_recall_question": answer["active_recall_question"],
        "expected_answer": answer.get("expected_answer", ""),
        "accept": answer.get("accept", []),
        "visual": visual,
        "spoken_text": spoken,
        "sources": [{"id": c["id"], "subject": c["subject"], "class": c["class"]} for _, c in hits],
    }


@app.post("/api/tts")
async def text_to_speech(req: TTSRequest):
    text = req.text.strip()
    if not text:
        return JSONResponse({"error": "empty_text"}, status_code=422)
    try:
        return await tts.synthesize(text, req.lang)
    except ProviderNotConfigured as exc:
        return JSONResponse({"error": exc.code, "fallback": "browser"}, status_code=503)
    except Exception:
        log.exception("TTS failed")
        return JSONResponse({"error": "tts_failed", "fallback": "browser"}, status_code=502)


@app.post("/api/quiz-check")
def quiz_check(req: QuizRequest):
    lang = req.lang if req.lang in LANGUAGES else "en"
    said = req.student_answer.strip().lower()
    accepted = [a.strip().lower() for a in (req.accept or [req.expected_answer]) if a and a.strip()]
    correct = quiz.is_correct(said, accepted)
    feedback = _text(QUIZ_RIGHT, lang) if correct else _text(QUIZ_WRONG, lang, answer=req.expected_answer)
    return {"correct": correct, "feedback": feedback}


@app.get("/api/suggestions")
def suggestions(class_level: int = 8, lang: str = "en", recent: str = ""):
    ids = [x for x in recent.split(",") if x]
    return {"topics": rag.suggest(class_level, lang if lang in SUPPORTED_DEMO_LANGS else "en", ids)}


class FeedbackRequest(BaseModel):
    rating: Literal["up", "down"]
    reason: str = Field("", max_length=100)
    comment: str = Field("", max_length=1000)
    question: str = Field("", max_length=500)
    topic: str = Field("", max_length=200)
    mode: str = Field("", max_length=30)
    lang: str = Field("", max_length=5)
    class_level: int = 0
    sources: list = []


@app.post("/api/feedback")
def send_feedback(req: FeedbackRequest):
    feedback.save(req.model_dump())
    return {"ok": True}


# The web page lives in app/static. Mounted last so every /api route above wins.
app.mount("/", StaticFiles(directory=Path(__file__).parent / "static", html=True), name="web")
