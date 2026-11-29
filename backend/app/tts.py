"""Text-to-speech through Sarvam. Long answers are split, spoken in pieces,
and joined into one WAV so the frontend has a single clip to pause and speed up."""
import base64
import io
import re
import wave

import httpx

from .config import LANGUAGES, ProviderNotConfigured, settings

SARVAM_TTS_URL = "https://api.sarvam.ai/text-to-speech"
MAX_CHARS = 450  # keep each request small; Sarvam limits text per call


def split_text(text: str, limit: int = MAX_CHARS) -> list:
    """Split on sentence ends and pack sentences into pieces under `limit` characters."""
    sentences = re.split(r"(?<=[.!?।])\s+", text.strip())
    pieces, current = [], ""
    for sentence in sentences:
        if current and len(current) + len(sentence) + 1 > limit:
            pieces.append(current)
            current = sentence
        else:
            current = f"{current} {sentence}".strip()
    if current:
        pieces.append(current)
    # a single very long sentence: hard-cut it
    out = []
    for piece in pieces:
        while len(piece) > limit:
            out.append(piece[:limit])
            piece = piece[limit:]
        out.append(piece)
    return out


def merge_wavs(clips: list) -> bytes:
    if len(clips) == 1:
        return clips[0]
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as writer:
        for i, clip in enumerate(clips):
            with wave.open(io.BytesIO(clip), "rb") as reader:
                if i == 0:
                    writer.setparams(reader.getparams())
                writer.writeframes(reader.readframes(reader.getnframes()))
    return buffer.getvalue()


async def synthesize(text: str, lang: str) -> dict:
    s = settings()
    if not s.tts_ready:
        raise ProviderNotConfigured("tts_key_not_set")

    code = LANGUAGES.get(lang, LANGUAGES["en"])[0]
    clips = []
    async with httpx.AsyncClient(timeout=45) as client:
        for piece in split_text(text):
            payload = {
                "text": piece,
                "target_language_code": code,
                "speaker": s.tts_speaker,
                "model": s.tts_model,
            }
            resp = await client.post(SARVAM_TTS_URL, headers={"api-subscription-key": s.sarvam_key}, json=payload)
            resp.raise_for_status()
            clips.append(base64.b64decode(resp.json()["audios"][0]))
    return {"audio_base64": base64.b64encode(merge_wavs(clips)).decode(), "mime": "audio/wav"}
