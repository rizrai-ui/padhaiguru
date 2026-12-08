"""SQLite + FTS5 storage for PadhaiGuru lessons, seeded from data/knowledge.json."""
import json
import os
import sqlite3
from pathlib import Path

DATA_FILE = Path(__file__).parent / "data" / "knowledge.json"


def _db_path() -> Path:
    return Path(os.getenv("PADHAIGURU_DB", "/tmp/padhaiguru.db"))


def _searchable_text(chunk: dict) -> str:
    parts = list(chunk.get("keywords", []))
    for block in chunk.values():
        if isinstance(block, dict):
            parts.append(block.get("topic", ""))
            parts.append(block.get("simple_explanation", ""))
    return " ".join(parts)


def sync_db(data_file: Path = DATA_FILE) -> Path:
    """Ensure the SQLite database and FTS5 index match `data_file`."""
    path = _db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    stat = data_file.stat()
    stamp = f"{stat.st_mtime_ns}:{stat.st_size}"

    with sqlite3.connect(path) as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT)")
        conn.execute("CREATE TABLE IF NOT EXISTS lessons (id TEXT PRIMARY KEY, subject TEXT, class_level INTEGER, payload TEXT)")
        conn.execute("CREATE VIRTUAL TABLE IF NOT EXISTS lessons_fts USING fts5(id UNINDEXED, body)")
        row = conn.execute("SELECT value FROM meta WHERE key = 'seed_stamp'").fetchone()
        if row and row[0] == stamp:
            return path

        chunks = json.loads(data_file.read_text(encoding="utf-8"))
        conn.execute("DELETE FROM lessons")
        conn.execute("DELETE FROM lessons_fts")
        for c in chunks:
            conn.execute(
                "INSERT INTO lessons (id, subject, class_level, payload) VALUES (?, ?, ?, ?)",
                (c["id"], c["subject"], int(c.get("class", 8)), json.dumps(c, ensure_ascii=False)),
            )
            conn.execute("INSERT INTO lessons_fts (id, body) VALUES (?, ?)", (c["id"], _searchable_text(c)))
        conn.execute("INSERT OR REPLACE INTO meta (key, value) VALUES ('seed_stamp', ?)", (stamp,))
        conn.commit()
    return path


def load_lessons() -> list:
    """Return all lesson records from SQLite (auto-seeding if needed)."""
    path = sync_db()
    with sqlite3.connect(path) as conn:
        rows = conn.execute("SELECT payload FROM lessons").fetchall()
    return [json.loads(r[0]) for r in rows]


def fts_candidates(tokens: list) -> list:
    """Return matching lesson IDs from SQLite FTS5 for clean alphanumeric tokens."""
    clean = [t for t in tokens if t.isalnum() and len(t) >= 2]
    if not clean:
        return []
    query = " OR ".join(f'"{t}"' for t in clean)
    path = sync_db()
    with sqlite3.connect(path) as conn:
        rows = conn.execute(
            "SELECT id FROM lessons_fts WHERE lessons_fts MATCH ? ORDER BY rank LIMIT 10",
            (query,),
        ).fetchall()
    return [r[0] for r in rows]
