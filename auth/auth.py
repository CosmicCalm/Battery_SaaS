"""
auth/auth.py
Handles password hashing, verification, and session state management.
Uses bcrypt for secure password storage.
"""

import bcrypt
import streamlit as st
from database.models import create_user, get_user_by_email


# ─────────────────────────────────────────────
# PASSWORD HELPERS
# ─────────────────────────────────────────────

def hash_password(plain: str) -> str:
    """Hash a plain-text password with bcrypt. Returns a string."""
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(plain.encode("utf-8"), salt).decode("utf-8")


def verify_password(plain: str, hashed: str) -> bool:
    """Return True if plain matches the stored bcrypt hash."""
    return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))


# ─────────────────────────────────────────────
# SESSION STATE HELPERS
# ─────────────────────────────────────────────

def init_session() -> None:
    """Initialize auth-related session keys if not present."""
    if "authenticated" not in st.session_state:
        st.session_state["authenticated"] = False
    if "user" not in st.session_state:
        st.session_state["user"] = None


def is_authenticated() -> bool:
    """Return True if the current session has a logged-in user."""
    return st.session_state.get("authenticated", False)


def get_current_user() -> dict | None:
    """Return the current user dict, or None if not logged in."""
    return st.session_state.get("user", None)


def login_user(user: dict) -> None:
    """Set session state for a logged-in user."""
    st.session_state["authenticated"] = True
    st.session_state["user"] = user


def logout_user() -> None:
    """Clear all session state and log out."""
    for key in list(st.session_state.keys()):
        del st.session_state[key]


# ─────────────────────────────────────────────
# AUTH ACTIONS
# ─────────────────────────────────────────────

def attempt_login(email: str, password: str) -> tuple[bool, str]:
    """
    Try to log in with email + password.
    Returns (success: bool, message: str).
    """
    if not email or not password:
        return False, "Veuillez remplir tous les champs."

    user = get_user_by_email(email)
    if not user:
        return False, "Aucun compte trouvé avec cet email."

    if not verify_password(password, user["password"]):
        return False, "Mot de passe incorrect."

    login_user(user)
    return True, f"Bienvenue, {user['username']} !"


def attempt_register(email: str, username: str, password: str, confirm: str) -> tuple[bool, str]:
    """
    Try to create a new account.
    Returns (success: bool, message: str).
    """
    if not email or not username or not password or not confirm:
        return False, "Veuillez remplir tous les champs."

    if len(password) < 6:
        return False, "Le mot de passe doit contenir au moins 6 caractères."

    if password != confirm:
        return False, "Les mots de passe ne correspondent pas."

    if "@" not in email:
        return False, "Adresse email invalide."

    hashed = hash_password(password)
    user_id = create_user(email, username, hashed)

    if user_id is None:
        return False, "Cet email ou nom d'utilisateur est déjà utilisé."

    # Auto-login after registration
    user = get_user_by_email(email)
    login_user(user)
    return True, f"Compte créé avec succès. Bienvenue, {username} !"
