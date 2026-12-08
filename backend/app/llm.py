"""Explanation step using any OpenAI-compatible chat endpoint (Sarvam or OpenAI).

The retrieved study notes are passed in as the only allowed source, so the
model explains them in the student's language and level instead of inventing
facts. If anything fails, main.py falls back to demo mode.
"""
import json
import re

import httpx

from .config import LANGUAGES, settings

SYSTEM_PROMPT = """You are PadhaiGuru, a patient, friendly tutor for Indian school students (classes 6-10).
The student spoke their doubt aloud, so the text may be messy, may mix languages (Hinglish, Tanglish) and may contain speech-to-text errors. Read the intent, not the spelling.

Rules:
1. Use ONLY the study notes given below. If they do not cover the question, set "covered" to false.
2. Write in {language}. Keep standard technical terms in English where students learn them that way.
3. Match the level of class {class_level}. Short sentences. No jargon without a plain explanation.
4. The analogy must come from everyday Indian life (kitchen, cricket, bus, market, farm).
5. Return ONLY one JSON object, no markdown, with these keys:
   "covered": true or false,
   "topic": short title,
   "simple_explanation": 3-4 sentences,
   "real_world_analogy": 1-2 sentences,
   "key_takeaway": 1 sentence,
   "active_recall_question": 1 short question the student can answer in a few words,
   "expected_answer": the short correct answer,
   "visual": null, or {{"type": "equation", "latex": "..."}} or {{"type": "flow", "steps": ["...", "..."]}}
"""


class LLMError(Exception):
    pass


class NotCoveredError(LLMError):
    """Raised when the model confirms the study notes do not cover the question."""
    pass


async def _chat(messages: list, max_tokens: int = 900) -> str:
    s = settings()
    headers = {"Authorization": f"Bearer {s.llm_key}", "Content-Type": "application/json"}
    if s.llm_provider == "sarvam":
        headers["api-subscription-key"] = s.llm_key  # Sarvam's native auth header
    body = {"model": s.llm_model, "messages": messages, "temperature": 0.3, "max_tokens": max_tokens}
    async with httpx.AsyncClient(timeout=45) as client:
        resp = await client.post(f"{s.llm_base_url}/chat/completions", headers=headers, json=body)
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]


def parse_json(text: str) -> dict:
    """Pull the JSON object out of a model reply (handles <think> blocks and code fences)."""
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()
    text = re.sub(r"^```(?:json)?|```$", "", text.strip(), flags=re.MULTILINE).strip()
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1:
        raise LLMError("no JSON object in model reply")
    return json.loads(text[start : end + 1])


async def explain(question: str, lang: str, class_level: int, chunks: list) -> dict:
    language = LANGUAGES.get(lang, LANGUAGES["en"])[1]
    notes = []
    for chunk in chunks:
        block = chunk.get(lang) or chunk.get("en")
        notes.append(f"[{block['topic']}] {block['simple_explanation']} Example: {block['real_world_analogy']}")
    system = SYSTEM_PROMPT.format(language=language, class_level=class_level)
    user = "Study notes:\n" + "\n".join(notes) + f"\n\nStudent's spoken question: {question}"
    raw = await _chat([{"role": "system", "content": system}, {"role": "user", "content": user}])
    data = parse_json(raw)
    if not data.get("covered", True):
        raise NotCoveredError("model says the notes do not cover this question")
    for key in ("topic", "simple_explanation", "real_world_analogy", "key_takeaway", "active_recall_question"):
        if not data.get(key):
            raise LLMError(f"missing field: {key}")
    return data
