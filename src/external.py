"""Descargas complementarias sin token: FRED (desempleo OECD/ENOE) y WDI (población)."""
from __future__ import annotations

import pandas as pd
import requests

import config

FRED_CSV = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={serie}"
WDI_API = ("https://api.worldbank.org/v2/country/MEX/indicator/{indicator}"
           "?format=json&per_page=100")


def fetch_fred(serie: str, inicio: str, fin: str) -> pd.DataFrame:
    """Desempleo nacional mensual (OECD/ENOE vía FRED)."""
    r = requests.get(FRED_CSV.format(serie=serie), timeout=60)
    r.raise_for_status()
    df = pd.read_csv(__import__("io").StringIO(r.text), parse_dates=[0])
    df.columns = ["fecha", "valor"]
    df = df[(df.fecha >= inicio) & (df.fecha <= fin)]
    df["id"] = serie
    df["valor"] = pd.to_numeric(df["valor"], errors="coerce")
    return df[["id", "fecha", "valor"]]


def fetch_wdi_poblacion(indicator: str, inicio: str, fin: str) -> pd.DataFrame:
    """Población total anual (Banco Mundial)."""
    rows: list[pd.Series] = []
    url = WDI_API.format(indicator=indicator)
    while url:
        r = requests.get(url, timeout=60)
        r.raise_for_status()
        payload = r.json()
        if len(payload) < 2 or not payload[1]:
            break
        for obs in payload[1]:
            if obs["value"] is None:
                continue
            rows.append(pd.Series({"id": indicator,
                                   "fecha": pd.to_datetime(str(obs["date"]), format="%Y"),
                                   "valor": float(obs["value"])}))
        pagina = payload[0].get("page", 1)
        paginas = payload[0].get("pages", 1)
        url = None if pagina >= paginas else url.replace(f"&page={pagina}", "").replace(
            "?format=json", f"?format=json&page={pagina + 1}")
    df = pd.DataFrame(rows)
    if df.empty:
        return df
    df["fecha"] = df["fecha"].dt.to_period("Y").dt.to_timestamp("Y-DEC")
    df = df[(df.fecha >= inicio) & (df.fecha <= fin)]
    return df[["id", "fecha", "valor"]]