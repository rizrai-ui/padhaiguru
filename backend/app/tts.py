"""Text-to-speech through Sarvam. Long answers are split, spoken in pieces,
and joined into one WAV so the frontend has a single clip to pause and speed up."""
import base64
import hashlib
import io
import os
import re
import wave
from pathlib import Path

import httpx

from .config import LANGUAGES, ProviderNotConfigured, settings

SARVAM_TTS_URL = "https://api.sarvam.ai/text-to-speech"
MAX_CHARS = 450  # keep each request small; Sarvam limits text per call
CACHE_DIR = Path(os.getenv("TTS_CACHE_DIR", "/tmp/padhaiguru_tts_cache"))


def pronounce_for_tts(text: str, lang: str) -> str:
    """Turn math symbols (², ³, +, =, ×) into spoken words so TTS reads them clearly."""
    hi = lang == "hi"
    if hi:
        # Hindi TTS mangles parenthetical English labels like "घर्षण (Friction)".
        text = re.sub(r"\s*\([A-Za-z][A-Za-z0-9\s\-]*\)", "", text)
        # Use Devanagari danda (।) for sentence pauses in Hindi TTS.
        text = re.sub(r"(?<!\d)\.(?!\d)", "।", text)
        # Avoid cold-starting on a bare topic word (and skip repeating it if the explanation starts with it).
        m = re.match(r"^([^।!?]+)[।]\s+(.*)$", text)
        if m:
            topic, rest = m.group(1).strip(), m.group(2).strip()
            if rest.startswith(topic):
                text = f"आइए समझते हैं। {rest}"
            else:
                text = f"आइए समझते हैं। {topic}... {rest}"
    text = re.sub(r"\)\s*²", ") whole squared" if not hi else ") का वर्ग", text)
    text = re.sub(r"²", " squared" if not hi else " का वर्ग", text)
    text = re.sub(r"³", " cubed" if not hi else " का घन", text)
    text = re.sub(r"\b(\d*)ab\b", lambda m: f"{m.group(1) + ' ' if m.group(1) else ''}a b", text)
    text = text.replace("×", " times " if not hi else " गुणा ")
    text = text.replace("+", " plus " if not hi else " जमा ")
    text = text.replace("=", " equals " if not hi else " बराबर ")
    if not hi:
        # Pronounce math variable "a" as the letter "A" (ˈA), not "uh" or "eye".
        text = re.sub(r"(?:(?<=\()|(?<=\bplus\s)|(?<=\bequals\s)|(?<=\btimes\s)|(?<=\b2\s))\ba\b|\ba(?=\s+(?:squared|cubed|plus|equals|times|b)\b)", "eh", text)
    return re.sub(r"\s{2,}", " ", text).strip()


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
    spoken = pronounce_for_tts(text, lang)
    cache_tag = f"piper|{s.piper_tts_url}" if s.tts_provider == "piper" else f"{s.tts_model}|{s.tts_speaker}"
    key = hashlib.sha256(f"{code}|{cache_tag}|{spoken}".encode()).hexdigest()
    cached = CACHE_DIR / f"{key}.wav"
    if cached.exists():
        return {"audio_base64": base64.b64encode(cached.read_bytes()).decode(), "mime": "audio/wav", "cached": True}

    if s.tts_provider == "piper":
        piper_lang = code.replace("-", "_")
        async with httpx.AsyncClient(timeout=20) as client:
            resp = await client.post(f"{s.piper_tts_url}/synthesize", json={"text": spoken, "lang": piper_lang})
            resp.raise_for_status()
            merged = resp.content
    else:
        clips = []
        async with httpx.AsyncClient(timeout=45) as client:
            for piece in split_text(spoken):
                payload = {
                    "text": piece,
                    "target_language_code": code,
                    "speaker": s.tts_speaker,
                    "model": s.tts_model,
                }
                resp = await client.post(SARVAM_TTS_URL, headers={"api-subscription-key": s.sarvam_key}, json=payload)
                resp.raise_for_status()
                clips.append(base64.b64decode(resp.json()["audios"][0]))
        merged = merge_wavs(clips)
    try:
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        cached.write_bytes(merged)
    except OSError:
        pass
    return {"audio_base64": base64.b64encode(merged).decode(), "mime": "audio/wav", "cached": False}
