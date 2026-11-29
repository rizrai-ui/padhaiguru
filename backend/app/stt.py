"""Speech-to-text. Sarvam is the primary provider; the browser is the fallback.

If no key is set we raise ProviderNotConfigured and the frontend switches to
the browser's own SpeechRecognition without the student noticing.
"""
import httpx

from .config import LANGUAGES, ProviderNotConfigured, settings

SARVAM_STT_URL = "https://api.sarvam.ai/speech-to-text"


async def transcribe(audio: bytes, filename: str, content_type: str, lang: str) -> str:
    s = settings()
    if not s.stt_ready:
        raise ProviderNotConfigured("stt_key_not_set")

    # "unknown" asks Sarvam to detect the language, which suits code-mixed speech.
    code = LANGUAGES.get(lang, ("unknown", ""))[0]
    files = {"file": (filename or "audio.webm", audio, content_type or "audio/webm")}
    data = {"model": s.stt_model, "language_code": code}
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(SARVAM_STT_URL, headers={"api-subscription-key": s.sarvam_key}, files=files, data=data)
    resp.raise_for_status()
    return (resp.json().get("transcript") or "").strip()
