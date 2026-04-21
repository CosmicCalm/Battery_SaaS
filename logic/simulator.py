"""
logic/simulator.py
Pure business logic for battery simulation.
No Streamlit imports — fully testable independently.
"""

import pandas as pd


# ─────────────────────────────────────────────
# CORE LOGIC
# ─────────────────────────────────────────────

def is_heure_creuse(hour: int, plages: list[tuple]) -> bool:
    """
    Return True if `hour` falls in ANY of the creuse ranges.
    plages = list of (hc_start, hc_end) tuples
    Handles overnight ranges (e.g. 22 → 6).
    """
    for (hc_start, hc_end) in plages:
        if hc_start < hc_end:
            if hc_start <= hour < hc_end:
                return True
        else:
            if hour >= hc_start or hour < hc_end:
                return True
    return False


def simulate(
    df: pd.DataFrame,
    p_sous: float,
    p_batt: float,
    p_charge: float,
    p_dech: float,
    plages: list[tuple],
    soc_init: float,
) -> pd.DataFrame:
    """
    Core simulation loop.
    Input  : DataFrame with columns [date_heure, besoins]
    Output : Same DataFrame + columns [tarif, puissance_batterie_kw, soc_kwh, etat_batterie, conso_reseau_kwh]
    """
    df = df.copy()
    df["heure"] = pd.to_datetime(df["date_heure"], dayfirst=True).dt.hour

    soc = soc_init
    rows = []

    for _, row in df.iterrows():
        besoins = row["besoins"]
        h = row["heure"]
        creuse = is_heure_creuse(h, plages)

        if creuse:
            charge = min(p_charge, p_batt - soc)
            charge = max(0.0, charge)
            soc = min(p_batt, soc + charge)
            batt_power = charge
            etat = "Charge" if charge > 0.01 else "Repos"
            reseau = besoins + charge
        else:
            deficit = max(0.0, besoins - p_sous)
            discharge = min(p_dech, soc, deficit)
            discharge = max(0.0, discharge)
            soc = max(0.0, soc - discharge)
            batt_power = -discharge
            etat = "Décharge" if discharge > 0.01 else "Repos"
            reseau = besoins - discharge

        rows.append({
            "tarif":                  "Creuse" if creuse else "Pleine",
            "puissance_batterie_kw":  round(batt_power, 3),
            "soc_kwh":                round(soc, 3),
            "etat_batterie":          etat,
            "conso_reseau_kwh":       round(max(0.0, reseau), 3),
        })

    result = pd.DataFrame(rows)
    df = pd.concat([df.reset_index(drop=True), result], axis=1)
    df.drop(columns=["heure"], inplace=True)
    return df


def compute_metrics(df_sim: pd.DataFrame, p_sous: float) -> dict:
    """
    Compute all summary metrics from a simulation result.
    Returns a dict with all key figures.
    """
    total_besoins   = df_sim["besoins"].sum()
    total_reseau    = df_sim["conso_reseau_kwh"].sum()
    total_discharge = df_sim[df_sim["puissance_batterie_kw"] < 0]["puissance_batterie_kw"].abs().sum()
    max_soc         = df_sim["soc_kwh"].max()
    heures_dep      = int((df_sim["besoins"] > p_sous).sum())
    heures_couv     = int((
        (df_sim["besoins"] > p_sous) &
        (df_sim["conso_reseau_kwh"] <= p_sous)
    ).sum())

    return {
        "total_besoins":    round(total_besoins, 2),
        "total_reseau":     round(total_reseau, 2),
        "economie":         round(total_besoins - total_reseau, 2),
        "total_discharge":  round(total_discharge, 2),
        "max_soc":          round(max_soc, 2),
        "heures_dep":       heures_dep,
        "heures_couv":      heures_couv,
        "heures_non_couv":  heures_dep - heures_couv,
    }


def build_besoins_par_jour(df_sim: pd.DataFrame) -> pd.DataFrame:
    """
    Aggregate besoins by day, split into creuse and pleine.
    """
    df = df_sim.copy()
    df["jour"] = pd.to_datetime(df["date_heure"], dayfirst=True).dt.date

    creuse_s = df[df["tarif"] == "Creuse"].groupby("jour")["besoins"].sum().round(2)
    pleine_s = df[df["tarif"] == "Pleine"].groupby("jour")["besoins"].sum().round(2)

    summary = pd.DataFrame({
        "Jour":                  creuse_s.index.astype(str),
        "Besoins Creuse (kWh)":  creuse_s.values,
        "Besoins Pleine (kWh)":  pleine_s.reindex(creuse_s.index).values,
    }).reset_index(drop=True)

    return summary
