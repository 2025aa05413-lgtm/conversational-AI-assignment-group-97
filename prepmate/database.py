import sqlite3
import json
from contextlib import contextmanager
from .config import DB_DIR, DB_PATH

def connect():
    DB_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@contextmanager
def connection():
    """Commit/rollback transactions and always close the SQLite connection."""
    conn = connect()
    try:
        with conn:
            yield conn
    finally:
        conn.close()

def initialize_database():
    with connection() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS student_memory (
            profile_id TEXT NOT NULL, memory_key TEXT NOT NULL, memory_value TEXT NOT NULL,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP, PRIMARY KEY(profile_id, memory_key))""")
        conn.execute("""CREATE TABLE IF NOT EXISTS conversation_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT, profile_id TEXT NOT NULL,
            user_message TEXT NOT NULL, assistant_response TEXT NOT NULL,
            resource_ids TEXT NOT NULL DEFAULT '[]',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP)""")
        # Backward-compatible migration for databases created before V6.7.
        columns = {row[1] for row in conn.execute("PRAGMA table_info(conversation_log)").fetchall()}
        if "resource_ids" not in columns:
            conn.execute("ALTER TABLE conversation_log ADD COLUMN resource_ids TEXT NOT NULL DEFAULT '[]'")

def upsert_memory(profile_id, key, value):
    with connection() as conn:
        conn.execute("""INSERT INTO student_memory(profile_id,memory_key,memory_value,updated_at)
            VALUES(?,?,?,CURRENT_TIMESTAMP) ON CONFLICT(profile_id,memory_key)
            DO UPDATE SET memory_value=excluded.memory_value,updated_at=CURRENT_TIMESTAMP""",
            (profile_id, key, value))

def get_memories(profile_id):
    with connection() as conn:
        rows = conn.execute("SELECT memory_key,memory_value FROM student_memory WHERE profile_id=?", (profile_id,)).fetchall()
    return {r['memory_key']: r['memory_value'] for r in rows}

def save_turn(profile_id, user_message, assistant_response, resource_ids=None):
    """Persist a chat turn and the stable IDs of resources shown in that response."""
    encoded_ids = json.dumps(list(resource_ids or []))
    with connection() as conn:
        conn.execute("""INSERT INTO conversation_log
            (profile_id,user_message,assistant_response,resource_ids) VALUES(?,?,?,?)""",
            (profile_id, user_message, assistant_response, encoded_ids))

def get_recent_turns(profile_id, limit=8):
    with connection() as conn:
        rows = conn.execute("SELECT user_message,assistant_response,resource_ids,created_at FROM conversation_log WHERE profile_id=? ORDER BY id DESC LIMIT ?",
                            (profile_id, limit)).fetchall()
    turns = []
    for row in reversed(rows):
        item = dict(row)
        try:
            item["resource_ids"] = json.loads(item.get("resource_ids") or "[]")
        except (TypeError, json.JSONDecodeError):
            item["resource_ids"] = []
        turns.append(item)
    return turns


def delete_memory(profile_id, key):
    with connection() as conn:
        conn.execute(
            "DELETE FROM student_memory WHERE profile_id=? AND memory_key=?",
            (profile_id, key)
        )
