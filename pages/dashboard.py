"""
pages/dashboard.py
User dashboard — list, view and delete past simulations.
"""

import io
import streamlit as st
import pandas as pd

from auth.auth import get_current_user
from components.ui import inject_css, render_sidebar_nav
from database.models import (
    get_simulations_by_user,
    get_simulation_by_id,
    delete_simulation,
)
from logic.utils import plages_from_json, format_plages


def render() -> None:
    inject_css()
    render_sidebar_nav()

    user = get_current_user()
    st.title("📁 Mes simulations")
    st.caption("Retrouvez, consultez et téléchargez vos simulations précédentes.")

    # ── Init session keys ──
    if "open_sim_id" not in st.session_state:
        st.session_state["open_sim_id"] = None
    if "confirm_delete_id" not in st.session_state:
        st.session_state["confirm_delete_id"] = None

    # ── Load data ──
    try:
        sims = get_simulations_by_user(user["id"])
    except Exception as e:
        st.error(f"Erreur de chargement des simulations : {e}")
        return

    # ── Empty state ──
    if not sims:
        st.info("Vous n'avez pas encore de simulation enregistrée.")
        if st.button("⚡ Lancer une analyse"):
            st.session_state["current_page"] = "analyse"
            st.rerun()
        return

    # ── Summary metrics ──
    col1, col2, col3 = st.columns(3)
    total_b = sum((s["total_besoins"] or 0) for s in sims)
    total_d = sum((s["total_discharge"] or 0) for s in sims)
    col1.metric("Simulations",            len(sims))
    col2.metric("Besoins cumulés",        f"{total_b:,.0f} kWh")
    col3.metric("Énergie déchargée cumulée", f"{total_d:,.0f} kWh")

    st.divider()

    # ── Simulation list ──
    for sim in sims:
        sim_id   = sim["id"]
        is_open  = st.session_state["open_sim_id"] == sim_id
        plages_str = format_plages(plages_from_json(sim["plages"]))

        # Safe access with fallbacks
        total_besoins  = sim["total_besoins"]  or 0.0
        total_disch    = sim["total_discharge"] or 0.0
        heures_dep     = sim["heures_dep"]      or 0
        heures_couv    = sim["heures_couv"]     or 0

        # ── Card header ──
        with st.container(border=True):
            c_info, c_open, c_del = st.columns([6, 1.5, 1])

            with c_info:
                st.markdown(f"**{sim['name']}**")
                st.caption(
                    f"🔋 {sim['p_batt']} kWh  ·  "
                    f"⚡ Souscrite {sim['p_sous']} kW  ·  "
                    f"📊 {sim['nb_lignes']} lignes  ·  "
                    f"🕐 {plages_str}  ·  "
                    f"📅 {sim['created_at'][:16]}"
                )
                st.caption(
                    f"Besoins : **{total_besoins:,.1f} kWh**  ·  "
                    f"Déchargé : **{total_disch:,.1f} kWh**  ·  "
                    f"Dépassements couverts : **{heures_couv}/{heures_dep} h**"
                )

            with c_open:
                btn_label = "🔼 Fermer" if is_open else "🔽 Détails"
                if st.button(btn_label, key=f"tog_{sim_id}", use_container_width=True):
                    st.session_state["open_sim_id"] = None if is_open else sim_id
                    st.session_state["confirm_delete_id"] = None
                    st.rerun()

            with c_del:
                if st.session_state["confirm_delete_id"] == sim_id:
                    if st.button("✅ Oui", key=f"conf_{sim_id}", use_container_width=True):
                        delete_simulation(sim_id, user["id"])
                        if st.session_state["open_sim_id"] == sim_id:
                            st.session_state["open_sim_id"] = None
                        st.session_state["confirm_delete_id"] = None
                        st.rerun()
                else:
                    if st.button("🗑️", key=f"del_{sim_id}", use_container_width=True, help="Supprimer"):
                        st.session_state["confirm_delete_id"] = sim_id
                        st.rerun()

        # ── Detail panel ── shown outside the card container
        if is_open:
            with st.container(border=True):
                st.markdown(f"##### 📋 Détail — {sim['name']}")

                try:
                    full = get_simulation_by_id(sim_id, user["id"])

                    if not full or not full.get("result_csv"):
                        st.warning("Données de résultat non disponibles.")
                    else:
                        df_result = pd.read_csv(
                            io.StringIO(full["result_csv"]),
                            sep=";",
                            decimal=","
                        )

                        # Sub-metrics
                        m1, m2, m3, m4 = st.columns(4)
                        m1.metric("Besoins totaux",    f"{total_besoins:,.1f} kWh")
                        m2.metric("Énergie déchargée", f"{total_disch:,.1f} kWh")
                        m3.metric("Heures couvertes",  f"{heures_couv} h")
                        m4.metric("Heures non couvertes", f"{heures_dep - heures_couv} h")

                        st.dataframe(df_result, use_container_width=True, height=340)

                        # ── Download ──
                        st.markdown("**Télécharger :**")
                        dl1, dl2, _ = st.columns([1, 1, 3])

                        with dl1:
                            st.download_button(
                                label="📄 CSV",
                                data=full["result_csv"].encode("utf-8"),
                                file_name=f"{sim['name'].replace(' ', '_')}.csv",
                                mime="text/csv",
                                key=f"dl_csv_{sim_id}",
                                use_container_width=True,
                            )
                        with dl2:
                            buf = io.BytesIO()
                            with pd.ExcelWriter(buf, engine="openpyxl") as writer:
                                df_result.to_excel(writer, index=False, sheet_name="Simulation")
                            st.download_button(
                                label="📊 Excel",
                                data=buf.getvalue(),
                                file_name=f"{sim['name'].replace(' ', '_')}.xlsx",
                                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                                key=f"dl_xlsx_{sim_id}",
                                use_container_width=True,
                            )

                except Exception as e:
                    st.error(f"Erreur lors du chargement du détail : {e}")
