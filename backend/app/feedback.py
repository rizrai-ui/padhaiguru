"""Stores thumbs up/down feedback. For now: one line in the server log plus a local file.
(On Render's free plan local files vanish on restart, so the log line is the reliable copy until
feedback moves into Postgres.) No names or contact details are collected."""
import json
import logging
import os
import time
from pathlib import Path

log = logging.getLogger("uvicorn.error")  # uvicorn shows INFO lines from this logger


def save(entry: dict) -> None:
    entry = {"ts": int(time.time()), **entry}
    line = json.dumps(entry, ensure_ascii=False)
    log.info("FEEDBACK %s", line)
    try:
        path = Path(os.getenv("FEEDBACK_FILE") or "/tmp/padhaiguru-feedback.jsonl")
        with path.open("a", encoding="utf-8") as f:
            f.write(line + "\n")
    except OSError:
        log.warning("could not write the feedback file")
