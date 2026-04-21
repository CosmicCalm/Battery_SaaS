"""
database/models.py
CRUD functions for users and simulations.
No ORM — plain SQL for simplicity and full control.
"""

import json
import sqlite3
from database.db import get_connection


# ─────────────────────────────────────────────
# USER MODELS
# ─────────────────────────────────────────────

def create_user(email: str, username: str, hashed_password: str) -> int | None:
    """
    Insert a new user. Returns the new user id, or None if email/username already exists.
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (email, username, password) VALUES (?, ?, ?)",
            (email.lower().strip(), username.strip(), hashed_password)
        )
        conn.commit()
        return cursor.lastrowid
    except sqlite3.IntegrityError:
        return None
    finally:
        conn.close()


def get_user_by_email(email: str) -> dict | None:
    """Return user row as dict, or None if not found."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE email = ?", (email.lower().strip(),))
        row = cursor.fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def get_user_by_id(user_id: int) -> dict | None:
    """Return user row as dict, or None if not found."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        row = cursor.fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


# ─────────────────────────────────────────────
# SIMULATION MODELS
# ─────────────────────────────────────────────

def save_simulation(
    user_id: int,
    name: str,
    p_sous: float,
    p_batt: float,
    p_charge: float,
    p_dech: float,
    plages: list,
    soc_init: float,
    nb_lignes: int,
    total_besoins: float,
    total_discharge: float,
    heures_dep: int,
    heures_couv: int,
    result_csv: str,
) -> int:
    """Save a simulation result. Returns the new simulation id."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO simulations (
                user_id, name, p_sous, p_batt, p_charge, p_dech,
                plages, soc_init, nb_lignes,
                total_besoins, total_discharge,
                heures_dep, heures_couv, result_csv
            ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, (
            user_id, name, p_sous, p_batt, p_charge, p_dech,
            json.dumps(plages), soc_init, nb_lignes,
            round(total_besoins, 2), round(total_discharge, 2),
            int(heures_dep), int(heures_couv), result_csv
        ))
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


def get_simulations_by_user(user_id: int) -> list[dict]:
    """Return all simulations for a user, newest first."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, name, p_sous, p_batt, p_charge, p_dech,
                   plages, soc_init, nb_lignes,
                   total_besoins, total_discharge,
                   heures_dep, heures_couv, created_at
            FROM simulations
            WHERE user_id = ?
            ORDER BY created_at DESC
        """, (user_id,))
        return [dict(row) for row in cursor.fetchall()]
    finally:
        conn.close()


def get_simulation_by_id(sim_id: int, user_id: int) -> dict | None:
    """Return a single simulation with CSV, only if it belongs to the user."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM simulations
            WHERE id = ? AND user_id = ?
        """, (sim_id, user_id))
        row = cursor.fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def delete_simulation(sim_id: int, user_id: int) -> bool:
    """Delete a simulation. Returns True if a row was deleted."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM simulations WHERE id = ? AND user_id = ?",
            (sim_id, user_id)
        )
        conn.commit()
        return cursor.rowcount > 0
    finally:
        conn.close()
