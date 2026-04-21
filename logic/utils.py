"""
logic/utils.py
Utility functions: file parsing, formatting, CSV export.
No Streamlit imports.
"""

import io
import json
import pandas as pd


SAMPLE_DATA = """Date-heure;Besoins (kWh)
01/01/2026 00:00;44.000198421646
01/01/2026 01:00;45
01/01/2026 02:00;30.58347125140924
01/01/2026 03:00;34.16682074408117
01/01/2026 04:00;36.91683314543405
01/01/2026 05:00;41.66685456595265
01/01/2026 06:00;61.16694250281848
01/01/2026 07:00;48.250217587373164
01/01/2026 08:00;42.33352423900789
01/01/2026 09:00;45.08353664036077
01/01/2026 10:00;48.750219842164604
01/01/2026 11:00;56.83358962795942
01/01/2026 12:00;55.66691770011273
01/01/2026 13:00;35.08349154453213
01/01/2026 14:00;33.91681961668546
01/01/2026 15:00;33.333483652762126
01/01/2026 16:00;33.0001488162345
01/01/2026 17:00;35.25015896279594
01/01/2026 18:00;36.58349830890643
01/01/2026 19:00;40.41684892897406
01/01/2026 20:00;51.083563697857954
01/01/2026 21:00;36.416830890642615
01/01/2026 22:00;32.66681397970687
01/01/2026 23:00;34.6668229988726
"""


def parse_uploaded_file(uploaded_file) -> tuple[pd.DataFrame | None, str | None]:
    """
    Parse a CSV or Excel uploaded file.
    Returns (df, error_message). If successful, error_message is None.
    """
    name = uploaded_file.name.lower()
    try:
        if name.endswith(".xlsx") or name.endswith(".xls"):
            df = pd.read_excel(uploaded_file, header=0)
        else:
            raw = uploaded_file.read().decode("utf-8", errors="replace")
            uploaded_file.seek(0)
            sep = ";" if raw.count(";") > raw.count(",") else ","
            if raw.count("\t") > raw.count(sep):
                sep = "\t"
            df = pd.read_csv(uploaded_file, sep=sep, header=0)

        df.columns = ["date_heure", "besoins"] + list(df.columns[2:])
        df = df[["date_heure", "besoins"]].dropna()
        df["besoins"] = pd.to_numeric(df["besoins"], errors="coerce")
        df.dropna(subset=["besoins"], inplace=True)
        df.reset_index(drop=True, inplace=True)

        if df.empty:
            return None, "Le fichier ne contient aucune donnée valide."

        return df, None

    except Exception as e:
        return None, f"Erreur de lecture : {e}"


def get_sample_df() -> pd.DataFrame:
    """Return the built-in sample DataFrame."""
    df = pd.read_csv(io.StringIO(SAMPLE_DATA), sep=";")
    df.columns = ["date_heure", "besoins"]
    df["besoins"] = pd.to_numeric(df["besoins"], errors="coerce")
    return df


def df_to_csv_string(df: pd.DataFrame) -> str:
    """Serialize a DataFrame to a semicolon-separated CSV string."""
    return df.to_csv(index=False, sep=";", decimal=",")


def df_to_excel_bytes(df_sim: pd.DataFrame, summary_df: pd.DataFrame) -> bytes:
    """Return Excel file bytes with two sheets."""
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        df_sim.to_excel(writer, index=False, sheet_name="Simulation")
        summary_df.to_excel(writer, index=False, sheet_name="Besoins par jour")
    return buf.getvalue()


def format_plages(plages: list[tuple]) -> str:
    """Return a human-readable plages summary. e.g. '22h → 06h  |  12h → 14h'"""
    return "  |  ".join(f"{s:02d}h → {e:02d}h" for s, e in plages)


def plages_to_json(plages: list[tuple]) -> str:
    """Serialize plages list to JSON string for DB storage."""
    return json.dumps(plages)


def plages_from_json(s: str) -> list[tuple]:
    """Deserialize plages from JSON string."""
    return [tuple(p) for p in json.loads(s)]
