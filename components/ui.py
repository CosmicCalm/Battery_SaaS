"""
components/ui.py
Reusable Streamlit UI components shared across pages.
"""

import streamlit as st
import pandas as pd
from auth.auth import logout_user, get_current_user


# ─────────────────────────────────────────────
# GLOBAL CSS
# ─────────────────────────────────────────────

def inject_css() -> None:
    st.markdown("""
    <style>
        .block-container { padding-top: 1.5rem; }
        .stAlert { border-radius: 10px; }

        div[data-testid="stMetric"] {
            background: #f8f9fa;
            border-radius: 12px;
            padding: 0.85rem 1rem;
            border: 1px solid #e9ecef;
        }
        .plage-box {
            background: #f0faf4;
            border: 1px solid #b7dfc8;
            border-radius: 8px;
            padding: 6px 12px;
            margin-bottom: 6px;
            font-size: 13px;
            color: #155724;
        }
        .user-badge {
            background: #e8f4fd;
            border: 1px solid #b8daff;
            border-radius: 20px;
            padding: 4px 14px;
            font-size: 13px;
            color: #004085;
            display: inline-block;
        }
        .sim-card {
            background: #fff;
            border: 1px solid #dee2e6;
            border-radius: 10px;
            padding: 12px 16px;
            margin-bottom: 8px;
        }
    </style>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# NAVIGATION SIDEBAR
# ─────────────────────────────────────────────

def nav_to(page: str) -> None:
    """Navigate to a page using the custom router."""
    st.session_state["current_page"] = page
    st.rerun()


def render_sidebar_nav() -> None:
    """Render the navigation sidebar for authenticated users."""
    user = get_current_user()
    current = st.session_state.get("current_page", "home")

    with st.sidebar:
        st.markdown(f"""
        <div class='user-badge'>👤 {user['username']}</div>
        """, unsafe_allow_html=True)

        st.markdown("---")

        # Highlight active page with different style
        def nav_button(label: str, page: str) -> None:
            is_active = current == page
            style = "primary" if is_active else "secondary"
            if st.button(label, use_container_width=True, type=style, key=f"nav_{page}"):
                nav_to(page)

        nav_button("🏠 Accueil",           "home")
        nav_button("⚡ Analyse",            "analyse")
        nav_button("📁 Mes simulations",    "dashboard")

        st.markdown("---")

        if st.button("🚪 Se déconnecter", use_container_width=True):
            logout_user()
            st.rerun()


# ─────────────────────────────────────────────
# BATTERY PARAMS SIDEBAR SECTION
# ─────────────────────────────────────────────

def render_battery_params() -> dict:
    """
    Render battery parameter inputs in the sidebar.
    Returns a dict with all values.
    """
    st.sidebar.header("🔧 Paramètres de la batterie")

    p_sous   = st.sidebar.number_input("Puissance souscrite (kW)",   min_value=1.0,  value=36.0,  step=1.0)
    p_batt   = st.sidebar.number_input("Capacité batterie (kWh)",    min_value=1.0,  value=100.0, step=5.0)
    p_charge = st.sidebar.number_input("Puissance de charge (kW)",   min_value=0.5,  value=30.0,  step=1.0)
    p_dech   = st.sidebar.number_input("Puissance de décharge (kW)", min_value=0.5,  value=30.0,  step=1.0)
    soc_init = st.sidebar.number_input("SOC initial (kWh)",          min_value=0.0,  max_value=p_batt, value=0.0, step=5.0)

    return {
        "p_sous": p_sous, "p_batt": p_batt,
        "p_charge": p_charge, "p_dech": p_dech,
        "soc_init": soc_init,
    }


def render_plages_config() -> list[tuple]:
    """
    Render the creuse plage configuration section in the sidebar.
    Returns the current list of plages.
    """
    if "plages_creuses" not in st.session_state:
        st.session_state["plages_creuses"] = [(22, 6)]

    st.sidebar.markdown("---")
    st.sidebar.header("🕐 Plages heures creuses")
    st.sidebar.caption("Périodes où la batterie se charge.")

    plages = st.session_state["plages_creuses"]

    for i, (s, e) in enumerate(plages):
        col_label, col_del = st.sidebar.columns([4, 1])
        with col_label:
            st.markdown(
                f"<div class='plage-box'>🟢 Plage {i+1} &nbsp; <b>{s:02d}h → {e:02d}h</b></div>",
                unsafe_allow_html=True
            )
        with col_del:
            st.markdown("<div style='margin-top:4px'></div>", unsafe_allow_html=True)
            if st.button("✕", key=f"del_plage_{i}"):
                if len(plages) > 1:
                    st.session_state["plages_creuses"].pop(i)
                    st.rerun()
                else:
                    st.sidebar.warning("Au moins une plage requise.")

    st.sidebar.markdown("**➕ Ajouter une plage**")
    c1, c2 = st.sidebar.columns(2)
    with c1:
        new_s = st.number_input("Début (h)", 0, 23, 12, 1, key="ns")
    with c2:
        new_e = st.number_input("Fin (h)",   0, 23, 14, 1, key="ne")

    if st.sidebar.button("➕ Ajouter", use_container_width=True):
        if (new_s, new_e) in st.session_state["plages_creuses"]:
            st.sidebar.warning("Cette plage existe déjà.")
        elif new_s == new_e:
            st.sidebar.warning("Début et fin identiques.")
        else:
            st.session_state["plages_creuses"].append((new_s, new_e))
            st.rerun()

    st.sidebar.markdown("**⚡ Préréglages**")
    c1, c2 = st.sidebar.columns(2)
    with c1:
        if st.button("EDF standard", use_container_width=True, key="pr1"):
            st.session_state["plages_creuses"] = [(22, 6)]
            st.rerun()
    with c2:
        if st.button("EDF Tempo", use_container_width=True, key="pr2"):
            st.session_state["plages_creuses"] = [(22, 6), (12, 14)]
            st.rerun()

    return st.session_state["plages_creuses"]


# ─────────────────────────────────────────────
# TABLE STYLING HELPERS
# ─────────────────────────────────────────────

def style_simulation_table(display_df: pd.DataFrame, p_sous: float):
    """Apply color styling to the hourly simulation table."""

    def color_etat(val):
        m = {"Charge": "background-color:#E1F5EE;color:#0F6E56",
             "Décharge": "background-color:#FAECE7;color:#993C1D",
             "Repos": "background-color:#F1EFE8;color:#5F5E5A"}
        return m.get(val, "")

    def color_tarif(val):
        return ("background-color:#E6F1FB;color:#185FA5"
                if val == "Creuse" else "background-color:#FAEEDA;color:#854F0B")

    def color_dep(val):
        return "color:#993C1D;font-weight:500" if val > p_sous else ""

    return (
        display_df.style
        .map(color_etat,  subset=["État batterie"])
        .map(color_tarif, subset=["Tarif"])
        .map(color_dep,   subset=["Besoins (kWh)"])
        .format({
            "Besoins (kWh)":      "{:.2f}",
            "Puiss. batt. (kW)":  "{:+.2f}",
            "SOC (kWh)":          "{:.2f}",
            "Conso réseau (kWh)": "{:.2f}",
        })
    )


def style_besoins_table(summary_df: pd.DataFrame):
    """Apply green/red color to the creuse/pleine besoins table."""
    return (
        summary_df.style
        .map(lambda v: "background-color:#d4edda;color:#155724;font-weight:500",
             subset=["Besoins Creuse (kWh)"])
        .map(lambda v: "background-color:#f8d7da;color:#721c24;font-weight:500",
             subset=["Besoins Pleine (kWh)"])
        .format({"Besoins Creuse (kWh)": "{:.2f}", "Besoins Pleine (kWh)": "{:.2f}"})
    )
