"""
database/db.py
Handles SQLite connection and table creation.
All tables are created here on first run.
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "battery_saas.db")


def get_connection() -> sqlite3.Connection:
    """Return a SQLite connection with row_factory for dict-like access."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Create all tables if they don't exist yet."""
    conn = get_connection()
    cursor = conn.cursor()

    # ── Users table ──
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            email       TEXT    NOT NULL UNIQUE,
            username    TEXT    NOT NULL UNIQUE,
            password    TEXT    NOT NULL,
            created_at  TEXT    DEFAULT (datetime('now'))
        )
    """)

    # ── Simulations table ──
    # Stores every simulation run by a user
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS simulations (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id         INTEGER NOT NULL,
            name            TEXT    NOT NULL,
            p_sous          REAL    NOT NULL,
            p_batt          REAL    NOT NULL,
            p_charge        REAL    NOT NULL,
            p_dech          REAL    NOT NULL,
            plages          TEXT    NOT NULL,   -- JSON string e.g. "[[22,6],[12,14]]"
            soc_init        REAL    NOT NULL,
            nb_lignes       INTEGER NOT NULL,
            total_besoins   REAL,
            total_discharge REAL,
            heures_dep      INTEGER,
            heures_couv     INTEGER,
            result_csv      TEXT,              -- full CSV result stored as text
            created_at      TEXT    DEFAULT (datetime('now')),
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    conn.commit()
    conn.close()
