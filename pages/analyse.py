"""
pages/analyse.py
Battery simulation analysis page.
"""

import io
import streamlit as st
import pandas as pd

from auth.auth import get_current_user
from components.ui import (
    inject_css, render_sidebar_nav,
    render_battery_params, render_plages_config,
    style_simulation_table, style_besoins_table,
)
from logic.simulator import simulate, compute_metrics, build_besoins_par_jour
from logic.utils import (
    parse_uploaded_file, get_sample_df,
    df_to_csv_string, df_to_excel_bytes,
    format_plages, plages_to_json,
)
from database.models import save_simulation


def render() -> None:
    inject_css()
    render_sidebar_nav()

    st.title("⚡ Analyse de batterie")
    st.caption("Simulez l'état de puissance heure par heure et trouvez la batterie adaptée.")

    # ── Sidebar params ──
    params = render_battery_params()
    plages = render_plages_config()

    st.sidebar.markdown("---")
    with st.sidebar.expander("ℹ️ Rappel logique"):
        st.markdown("""
**Heure creuse** → batterie charge :
```
charge = min(p_charge, capacité − SOC)
```
**Heure pleine** → batterie décharge si dépassement :
```
déficit = besoins − p_souscrite
décharge = min(p_dech, SOC, déficit)
```
        """)

    # ── File upload ──
    st.subheader("📂 Chargement des données")
    col_up, col_sample = st.columns([2, 1])

    with col_up:
        uploaded = st.file_uploader(
            "Glissez votre fichier (CSV ou Excel)",
            type=["csv", "xlsx", "xls"],
            help="2 colonnes : Date-heure | Besoins (kWh)"
        )
    with col_sample:
        from logic.utils import SAMPLE_DATA
        st.download_button(
            "⬇️ Données exemple",
            data=SAMPLE_DATA,
            file_name="donnees_exemple.csv",
            mime="text/csv",
        )
        use_sample = st.button("▶ Utiliser l'exemple")

    # Active plages banner
    st.info(f"🕐 Plages creuses actives : **{format_plages(plages)}**")

    # ── Load data ──
    df_raw = None
    if uploaded:
        df_raw, err = parse_uploaded_file(uploaded)
        if err:
            st.error(err)
        else:
            st.success(f"✅ Fichier chargé — {len(df_raw)} lignes")
    elif use_sample:
        df_raw = get_sample_df()
        st.info("ℹ️ Données exemple chargées (1 journée — 01/01/2026)")

    # ── Simulate ──
    if df_raw is not None:
        p_sous   = params["p_sous"]
        p_batt   = params["p_batt"]
        p_charge = params["p_charge"]
        p_dech   = params["p_dech"]
        soc_init = params["soc_init"]

        df_sim = simulate(df_raw, p_sous, p_batt, p_charge, p_dech, plages, soc_init)
        metrics = compute_metrics(df_sim, p_sous)
        summary_df = build_besoins_par_jour(df_sim)

        # ── Metrics ──
        st.subheader("📊 Résumé")
        c1, c2, c3, c4, c5 = st.columns(5)
        c1.metric("Besoins totaux",       f"{metrics['total_besoins']:.1f} kWh")
        c2.metric("Conso réseau totale",  f"{metrics['total_reseau']:.1f} kWh",
                  delta=f"−{metrics['economie']:.1f} kWh", delta_color="normal")
        c3.metric("Énergie déchargée",    f"{metrics['total_discharge']:.1f} kWh")
        c4.metric("SOC max atteint",      f"{metrics['max_soc']:.1f} kWh")
        c5.metric(
            f"Dépassements : {metrics['heures_dep']} h",
            f"{metrics['heures_couv']} h couvertes",
            delta=f"{metrics['heures_non_couv']} h non couvertes",
            delta_color="inverse"
        )

        # ── Save simulation form ──
        st.markdown("---")
        with st.expander("💾 Enregistrer cette simulation"):
            sim_name = st.text_input("Nom de la simulation", placeholder="Ex: Client Dupont — Jan 2026")
            if st.button("💾 Sauvegarder", use_container_width=True):
                if not sim_name.strip():
                    st.warning("Veuillez donner un nom à cette simulation.")
                else:
                    user = get_current_user()
                    csv_str = df_to_csv_string(df_sim)
                    save_simulation(
                        user_id=user["id"],
                        name=sim_name.strip(),
                        p_sous=p_sous, p_batt=p_batt,
                        p_charge=p_charge, p_dech=p_dech,
                        plages=plages, soc_init=soc_init,
                        nb_lignes=len(df_sim),
                        total_besoins=metrics["total_besoins"],
                        total_discharge=metrics["total_discharge"],
                        heures_dep=metrics["heures_dep"],
                        heures_couv=metrics["heures_couv"],
                        result_csv=csv_str,
                    )
                    st.success(f"✅ Simulation « {sim_name} » sauvegardée !")

        # ── Table 1 : Besoins par jour ──
        st.subheader("📅 Besoins par jour — Creuse vs Pleine")
        st.dataframe(style_besoins_table(summary_df), use_container_width=True)

        # ── Table 2 : Hourly detail ──
        st.subheader("📋 Tableau horaire — État de puissance de batterie")

        display_df = df_sim[["date_heure", "besoins", "tarif",
                              "puissance_batterie_kw", "soc_kwh",
                              "etat_batterie", "conso_reseau_kwh"]].copy()
        display_df.columns = ["Date / Heure", "Besoins (kWh)", "Tarif",
                               "Puiss. batt. (kW)", "SOC (kWh)",
                               "État batterie", "Conso réseau (kWh)"]

        st.dataframe(style_simulation_table(display_df, p_sous),
                     use_container_width=True, height=420)

        # ── Export ──
        st.subheader("⬇️ Exporter")
        col_csv, col_xlsx = st.columns(2)
        with col_csv:
            st.download_button(
                "📄 CSV",
                data=df_to_csv_string(df_sim).encode("utf-8"),
                file_name="simulation.csv",
                mime="text/csv",
            )
        with col_xlsx:
            st.download_button(
                "📊 Excel",
                data=df_to_excel_bytes(df_sim, summary_df),
                file_name="simulation.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )

    else:
        st.info("👆 Chargez un fichier ou utilisez les données exemple pour démarrer.")
