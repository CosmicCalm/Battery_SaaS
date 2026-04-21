"""
app.py
Main entry point for the Battery SaaS application.
Handles routing between: login/register → home → analyse → dashboard.
"""

import streamlit as st
from database.db import init_db
from auth.auth import init_session, is_authenticated
from components.ui import inject_css

# ── Page config — must be first Streamlit call ──
st.set_page_config(
    page_title="BatterySim — Simulateur Batterie",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Init DB on first run ──
init_db()

# ── Init session ──
init_session()
inject_css()


# ─────────────────────────────────────────────
# AUTH GATE — Login / Register
# ─────────────────────────────────────────────

def render_auth() -> None:
    """Render login and register forms side by side."""

    # Hero header
    st.markdown("""
    <div style='text-align:center;padding:2rem 0 1rem;'>
        <h1 style='font-size:2.5rem;margin-bottom:0.25rem;'>⚡ BatterySim</h1>
        <p style='color:#555;font-size:1.1rem;'>
            Simulez, analysez et conseillez la batterie idéale pour vos clients.
        </p>
    </div>
    """, unsafe_allow_html=True)

    col_left, col_right = st.columns(2, gap="large")

    # ── Login ──
    with col_left:
        st.subheader("🔑 Connexion")
        with st.form("login_form"):
            email    = st.text_input("Email",        placeholder="votre@email.com")
            password = st.text_input("Mot de passe", type="password")
            submit   = st.form_submit_button("Se connecter", use_container_width=True)

        if submit:
            from auth.auth import attempt_login
            ok, msg = attempt_login(email, password)
            if ok:
                st.success(msg)
                st.rerun()
            else:
                st.error(msg)

    # ── Register ──
    with col_right:
        st.subheader("📝 Créer un compte")
        with st.form("register_form"):
            reg_email    = st.text_input("Email",                   placeholder="votre@email.com",  key="r_email")
            reg_username = st.text_input("Nom d'utilisateur",       placeholder="Jean Dupont",       key="r_user")
            reg_pass     = st.text_input("Mot de passe",            type="password",                 key="r_pass")
            reg_confirm  = st.text_input("Confirmer mot de passe",  type="password",                 key="r_conf")
            reg_submit   = st.form_submit_button("Créer mon compte", use_container_width=True)

        if reg_submit:
            from auth.auth import attempt_register
            ok, msg = attempt_register(reg_email, reg_username, reg_pass, reg_confirm)
            if ok:
                st.success(msg)
                st.rerun()
            else:
                st.error(msg)

    # Features section
    st.markdown("---")
    st.markdown("### Ce que vous pouvez faire")
    f1, f2, f3 = st.columns(3)
    with f1:
        st.markdown("""
        <div style='background:#f0faf4;border-radius:10px;padding:1rem;border:1px solid #b7dfc8;'>
            <b>⚡ Simulation heure par heure</b><br>
            <span style='font-size:13px;color:#555;'>
                Calculez l'état SOC, la puissance batterie et la conso réseau
                sur toute la période de vos données.
            </span>
        </div>
        """, unsafe_allow_html=True)
    with f2:
        st.markdown("""
        <div style='background:#e8f4fd;border-radius:10px;padding:1rem;border:1px solid #b8daff;'>
            <b>🕐 Plages personnalisables</b><br>
            <span style='font-size:13px;color:#555;'>
                Configurez plusieurs plages heures creuses / pleines
                selon le contrat EDF de votre client (standard, Tempo, etc.).
            </span>
        </div>
        """, unsafe_allow_html=True)
    with f3:
        st.markdown("""
        <div style='background:#fff8e1;border-radius:10px;padding:1rem;border:1px solid #ffe082;'>
            <b>📁 Historique personnel</b><br>
            <span style='font-size:13px;color:#555;'>
                Sauvegardez chaque simulation et retrouvez-la dans votre
                espace personnel pour la comparer ou la télécharger.
            </span>
        </div>
        """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# ROUTER
# ─────────────────────────────────────────────

if not is_authenticated():
    render_auth()
else:
    # Route to the correct page based on session
    page = st.session_state.get("current_page", "home")

    if page == "home":
        from pages.home import render
        render()
    elif page == "analyse":
        from pages.analyse import render
        render()
    elif page == "dashboard":
        from pages.dashboard import render
        render()
    else:
        from pages.home import render
        render()
