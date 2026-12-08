"""Settings read from environment variables.

Settings are rebuilt on every call so tests (and `docker compose` restarts)
always see the current environment. Nothing here requires a key: with no
keys set every provider is simply reported as "not ready" and the API
falls back to demo mode / browser speech.
"""
import os
from dataclasses import dataclass

# short code -> (BCP-47 code used by Sarvam, English name used in prompts)
LANGUAGES = {
    "en": ("en-IN", "English"),
    "hi": ("hi-IN", "Hindi"),
    "ta": ("ta-IN", "Tamil"),
    "te": ("te-IN", "Telugu"),
    "bn": ("bn-IN", "Bengali"),
    "mr": ("mr-IN", "Marathi"),
    "gu": ("gu-IN", "Gujarati"),
    "kn": ("kn-IN", "Kannada"),
    "ml": ("ml-IN", "Malayalam"),
    "pa": ("pa-IN", "Punjabi"),
}


class ProviderNotConfigured(Exception):
    """Raised when a feature needs an API key that is not set."""

    def __init__(self, code: str):
        super().__init__(code)
        self.code = code  # e.g. "stt_key_not_set"


def _env(name: str, default: str = "") -> str:
    return os.getenv(name, default).strip()


@dataclass(frozen=True)
class Settings:
    sarvam_key: str
    openai_key: str
    stt_provider: str
    tts_provider: str
    llm_provider: str
    llm_key: str
    llm_base_url: str
    llm_model: str
    stt_model: str
    tts_model: str
    tts_speaker: str
    piper_tts_url: str
    cors_origins: list

    @property
    def stt_ready(self) -> bool:
        return self.stt_provider == "sarvam" and bool(self.sarvam_key)

    @property
    def tts_ready(self) -> bool:
        if self.tts_provider == "piper":
            return bool(self.piper_tts_url)
        return self.tts_provider == "sarvam" and bool(self.sarvam_key)

    @property
    def llm_ready(self) -> bool:
        return self.llm_provider in ("openai", "sarvam", "ollama") and bool(self.llm_key)


def settings() -> Settings:
    sarvam = _env("SARVAM_API_KEY")
    openai = _env("OPENAI_API_KEY")
    piper_url = _env("PIPER_TTS_URL") or _env("TTS_BASE_URL")

    stt = _env("STT_PROVIDER") or ("sarvam" if sarvam else "none")
    tts = _env("TTS_PROVIDER") or ("piper" if piper_url else "sarvam" if sarvam else "none")
    llm = _env("LLM_PROVIDER") or ("openai" if openai else "sarvam" if sarvam else "demo")

    if llm == "openai":
        key = openai
        base = _env("LLM_BASE_URL") or "https://api.openai.com/v1"
        model = _env("LLM_MODEL") or "gpt-4o-mini"
    elif llm == "sarvam":
        key = sarvam
        base = _env("LLM_BASE_URL") or "https://api.sarvam.ai/v1"
        model = _env("LLM_MODEL") or "sarvam-m"
    elif llm == "ollama":
        key = _env("LLM_API_KEY") or "ollama"
        base = _env("LLM_BASE_URL") or "http://host.docker.internal:11434/v1"
        model = _env("LLM_MODEL") or "qwen2.5:3b"
    else:
        key, base, model = "", "", ""

    origins = [o.strip() for o in (_env("CORS_ORIGINS") or "*").split(",") if o.strip()]
    return Settings(
        sarvam_key=sarvam,
        openai_key=openai,
        stt_provider=stt,
        tts_provider=tts,
        llm_provider=llm,
        llm_key=key,
        llm_base_url=base,
        llm_model=model,
        stt_model=_env("STT_MODEL") or "saarika:v2.5",
        tts_model=_env("TTS_MODEL") or "bulbul:v3",
        tts_speaker=_env("TTS_SPEAKER") or "priya",
        piper_tts_url=piper_url.rstrip("/"),
        cors_origins=origins,
    )
