"""Demo mode: answer straight from the study notes, no LLM needed."""


def pick_language(chunk: dict, lang: str) -> str:
    """Use the requested language if the note has it, otherwise English."""
    return lang if lang in chunk else "en"


def build(chunk: dict, lang: str) -> dict:
    used = pick_language(chunk, lang)
    block = chunk[used]
    return {
        "language_used": used,
        "topic": block["topic"],
        "simple_explanation": block["simple_explanation"],
        "real_world_analogy": block["real_world_analogy"],
        "key_takeaway": block["key_takeaway"],
        "active_recall_question": block["quiz"]["question"],
        "expected_answer": block["quiz"]["expected"],
        "accept": block["quiz"].get("accept", [block["quiz"]["expected"]]),
        "visual": block.get("visual"),
    }
