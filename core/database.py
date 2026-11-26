import os
import sqlite3
from contextlib import closing
from core.config import DATA_DIR, LABS, hash_flag

DB_PATH = os.environ.get("KILAS_DB_PATH", os.path.join(DATA_DIR, "kilas_platform.db"))

SCHEMA = """
CREATE TABLE IF NOT EXISTS solves (
    lab_id TEXT PRIMARY KEY,
    points INTEGER DEFAULT 0,
    solved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    attempts INTEGER DEFAULT 1
);
CREATE TABLE IF NOT EXISTS clue_unlocks (
    lab_id TEXT PRIMARY KEY,
    unlocked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS attempts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    lab_id TEXT,
    submitted_flag TEXT,
    is_correct INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_platform_db():
    """Creates platform storage for solves, clues, and audit logs (idempotent)."""
    os.makedirs(DATA_DIR, exist_ok=True)
    with closing(get_db()) as conn:
        conn.executescript(SCHEMA)
        conn.commit()

def get_solved_lab_ids() -> set:
    """One query for every solved lab, so card rendering stays O(1) queries."""
    with closing(get_db()) as conn:
        return {row["lab_id"] for row in conn.execute("SELECT lab_id FROM solves")}

def is_lab_solved(lab_id: str) -> bool:
    with closing(get_db()) as conn:
        return conn.execute("SELECT 1 FROM solves WHERE lab_id = ?", (lab_id,)).fetchone() is not None

def record_solve(lab_id: str, points: int = 100) -> bool:
    with closing(get_db()) as conn:
        conn.execute(
            "INSERT INTO solves (lab_id, points, attempts) VALUES (?, ?, 1) "
            "ON CONFLICT(lab_id) DO UPDATE SET solved_at = CURRENT_TIMESTAMP",
            (lab_id, points),
        )
        conn.commit()
        return True

def record_attempt(lab_id: str, submitted_flag: str, is_correct: bool):
    """Stores a salted hash of the guess, never the plaintext (a correct guess is the flag)."""
    with closing(get_db()) as conn:
        conn.execute(
            "INSERT INTO attempts (lab_id, submitted_flag, is_correct) VALUES (?, ?, ?)",
            (lab_id, hash_flag(submitted_flag), 1 if is_correct else 0),
        )
        conn.commit()

def is_clue_unlocked(lab_id: str) -> bool:
    with closing(get_db()) as conn:
        return conn.execute("SELECT 1 FROM clue_unlocks WHERE lab_id = ?", (lab_id,)).fetchone() is not None

def unlock_clue(lab_id: str) -> bool:
    with closing(get_db()) as conn:
        conn.execute("INSERT OR IGNORE INTO clue_unlocks (lab_id) VALUES (?)", (lab_id,))
        conn.commit()
        return True

def get_platform_stats(solved_ids=None) -> dict:
    """Aggregated progress. Pass solved_ids when the caller already fetched them."""
    solved = get_solved_lab_ids() if solved_ids is None else set(solved_ids)
    total_labs = len(LABS)
    solved_count = sum(1 for lab in LABS if lab["id"] in solved)
    return {
        "total_labs": total_labs,
        "solved_count": solved_count,
        "total_points": sum(lab["points"] for lab in LABS if lab["id"] in solved),
        "max_points": sum(lab["points"] for lab in LABS),
        "percentage": int(solved_count / total_labs * 100) if total_labs else 0,
    }