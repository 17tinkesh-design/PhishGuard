import sqlite3
import os
import json

from datetime import datetime, timezone


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATABASE_DIR = os.path.join(BASE_DIR, "database")

DATABASE_PATH = os.path.join(
    DATABASE_DIR, "phishguard.db"
)


def get_connection():

    os.makedirs(DATABASE_DIR, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)

    connection.row_factory = sqlite3.Row

    return connection


# ==================================
# CREATE DATABASE TABLE
# ==================================

def init_db():

    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS scan_history (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            url TEXT NOT NULL,

            prediction INTEGER NOT NULL,

            result TEXT NOT NULL,

            risk_score REAL NOT NULL,

            risk_level TEXT NOT NULL,

            indicators TEXT NOT NULL,

            scanned_at TEXT NOT NULL

        )
    """)

    connection.commit()
    connection.close()

    print("SQLite database initialized successfully!")


# ==================================
# SAVE SCAN HISTORY
# ==================================

def save_scan(url, prediction, result,
              risk_score, risk_level, indicators):

    connection = get_connection()

    scanned_at = datetime.now(
        timezone.utc
    ).isoformat(timespec="seconds")

    connection.execute("""
        INSERT INTO scan_history
        (
            url,
            prediction,
            result,
            risk_score,
            risk_level,
            indicators,
            scanned_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        url,
        prediction,
        result,
        risk_score,
        risk_level,
        json.dumps(indicators),
        scanned_at
    ))

    connection.commit()
    connection.close()


# ==================================
# GET SCAN HISTORY
# ==================================

def get_history(search="", risk=""):

    connection = get_connection()

    query = """
        SELECT * FROM scan_history
        WHERE 1=1
    """

    params = []

    if search:
        query += " AND url LIKE ?"
        params.append(f"%{search}%")

    if risk in ["Low", "Medium", "High"]:
        query += " AND risk_level = ?"
        params.append(risk)

    query += " ORDER BY id DESC LIMIT 100"

    rows = connection.execute(
        query, params
    ).fetchall()

    connection.close()

    return [dict(row) for row in rows]


# ==================================
# GET DASHBOARD STATISTICS
# ==================================

def get_stats():

    connection = get_connection()

    stats = connection.execute("""
        SELECT

            COUNT(*) AS total_scans,

            SUM(
                CASE WHEN prediction = 1
                THEN 1 ELSE 0 END
            ) AS phishing_count,

            SUM(
                CASE WHEN prediction = 0
                THEN 1 ELSE 0 END
            ) AS legitimate_count,

            SUM(
                CASE WHEN risk_level = 'High'
                THEN 1 ELSE 0 END
            ) AS high_risk_count

        FROM scan_history
    """).fetchone()

    connection.close()

    return {
        "total_scans": stats["total_scans"] or 0,
        "phishing_count": stats["phishing_count"] or 0,
        "legitimate_count": stats["legitimate_count"] or 0,
        "high_risk_count": stats["high_risk_count"] or 0
    }


# ==================================
# CLEAR HISTORY
# ==================================

def clear_history():

    connection = get_connection()

    connection.execute("DELETE FROM scan_history")

    connection.commit()
    connection.close()