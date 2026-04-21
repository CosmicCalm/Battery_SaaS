"""
pages/home.py
Landing home page — shown after login.
"""

import streamlit as st
from auth.auth import get_current_user
from database.models import get_simulations_by_user
from components.ui import inject_css, render_sidebar_nav


def render() -> None:
    inject_css()
    render_sidebar_nav()

    user = get_current_user()
    sims = get_simulations_by_user(user["id"])

    # ── Hero ──
    st.title(f"⚡ Bonjour, {user['username']} !")
    st.markdown(
        "Bienvenue sur votre espace **Simulateur Batterie Domestique**. "
        "Analysez la consommation de vos clients et trouvez la batterie idéale."
    )

    st.markdown("---")

    # ── Quick stats ──
    col1, col2, col3 = st.columns(3)
    col1.metric("Simulations effectuées", len(sims))

    if sims:
        last = sims[0]
        col2.metric("Dernière simulation", last["name"])
        col3.metric("Date", last["created_at"][:10])
    else:
        col2.metric("Dernière simulation", "—")
        col3.metric("Date", "—")

    st.markdown("---")

    # ── Feature cards ──
    st.subheader("Que voulez-vous faire ?")
    c1, c2 = st.columns(2)

    with c1:
        st.markdown("""
        <div style='background:#f0faf4;border:1px solid #b7dfc8;border-radius:12px;padding:1.25rem;'>
            <h3 style='margin:0 0 8px;'>⚡ Nouvelle analyse</h3>
            <p style='color:#444;margin:0 0 12px;font-size:14px;'>
                Uploadez les données de consommation d'un client,
                configurez les paramètres batterie et lancez la simulation heure par heure.
            </p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Lancer une analyse →", key="go_analyse", use_container_width=True):
            st.session_state["current_page"] = "analyse"
            st.rerun()

    with c2:
        st.markdown("""
        <div style='background:#e8f4fd;border:1px solid #b8daff;border-radius:12px;padding:1.25rem;'>
            <h3 style='margin:0 0 8px;'>📁 Mes simulations</h3>
            <p style='color:#444;margin:0 0 12px;font-size:14px;'>
                Retrouvez, consultez et téléchargez toutes vos simulations
                précédentes depuis votre historique personnel.
            </p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Voir l'historique →", key="go_dash", use_container_width=True):
            st.session_state["current_page"] = "dashboard"
            st.rerun()

    st.markdown("---")

    # ── Recent simulations preview ──
    if sims:
        st.subheader("🕐 Simulations récentes")
        for sim in sims[:5]:
            plages_str = sim["plages"].replace("[[", "").replace("]]", "").replace("], [", " | ")
            st.markdown(f"""
            <div class='sim-card'>
                <b>{sim['name']}</b>
                <span style='float:right;color:#888;font-size:12px;'>{sim['created_at'][:16]}</span><br>
                <span style='font-size:13px;color:#555;'>
                    Batterie {sim['p_batt']} kWh &nbsp;·&nbsp;
                    Souscrite {sim['p_sous']} kW &nbsp;·&nbsp;
                    {sim['nb_lignes']} lignes &nbsp;·&nbsp;
                    Plages : {plages_str}
                </span>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("Vous n'avez pas encore effectué de simulation. Commencez par **Nouvelle analyse** !")
