import sqlite3
import os
import datetime
from core.config import DATA_DIR, LABS

DB_PATH = os.path.join(DATA_DIR, "kilas_platform.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_platform_db():
    """Initializes platform storage for solves, clues, and audit logs."""
    os.makedirs(DATA_DIR, exist_ok=True)
    with get_db() as conn:
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS solves (
                lab_id TEXT PRIMARY KEY,
                points INTEGER DEFAULT 0,
                solved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                attempts INTEGER DEFAULT 1
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS clue_unlocks (
                lab_id TEXT PRIMARY KEY,
                unlocked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                lab_id TEXT,
                submitted_flag TEXT,
                is_correct INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_profile (
                id INTEGER PRIMARY KEY,
                handle TEXT DEFAULT 'Cyber Cadet',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Ensure default profile exists
        cursor.execute("SELECT COUNT(*) FROM user_profile")
        if cursor.fetchone()[0] == 0:
            cursor.execute("INSERT INTO user_profile (id, handle) VALUES (1, 'Pentester-KILAS')")
            
        conn.commit()

def is_lab_solved(lab_id: str) -> bool:
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT 1 FROM solves WHERE lab_id = ?", (lab_id,))
        return cursor.fetchone() is not None

def record_solve(lab_id: str, points: int = 100) -> bool:
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO solves (lab_id, points, solved_at, attempts)
            VALUES (?, ?, CURRENT_TIMESTAMP, 1)
            ON CONFLICT(lab_id) DO UPDATE SET
                solved_at = CURRENT_TIMESTAMP
        """, (lab_id, points))
        conn.commit()
        return True

def record_attempt(lab_id: str, submitted_flag: str, is_correct: bool):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO attempts (lab_id, submitted_flag, is_correct)
            VALUES (?, ?, ?)
        """, (lab_id, submitted_flag[:100], 1 if is_correct else 0))
        conn.commit()

def is_clue_unlocked(lab_id: str) -> bool:
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT 1 FROM clue_unlocks WHERE lab_id = ?", (lab_id,))
        return cursor.fetchone() is not None

def unlock_clue(lab_id: str) -> bool:
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT OR IGNORE INTO clue_unlocks (lab_id, unlocked_at)
            VALUES (?, CURRENT_TIMESTAMP)
        """, (lab_id,))
        conn.commit()
        return True

def get_platform_stats():
    """Returns total points, solved count, and completion percentage."""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT lab_id, points, solved_at FROM solves")
        solved_rows = cursor.fetchall()
        
    solved_set = {row["lab_id"]: row for row in solved_rows}
    total_labs = len(LABS)
    solved_count = len(solved_set)
    total_points = sum(row["points"] for row in solved_rows)
    max_points = sum(l["points"] for l in LABS)
    
    percentage = int((solved_count / total_labs) * 100) if total_labs > 0 else 0
    
    return {
        "total_labs": total_labs,
        "solved_count": solved_count,
        "total_points": total_points,
        "max_points": max_points,
        "percentage": percentage,
        "solved_set": solved_set
    }

# Auto initialize when imported
init_platform_db()
