"""Cliente del API SIE de Banxico (REST).

Respeta los límites: máximo 20 series por consulta y ventanas de máximo 5 años.
El token sale de config.load_token().
"""
from __future__ import annotations

import time
from datetime import date, timedelta

import pandas as pd
import requests

import config

SIE_API = "https://www.banxico.org.mx/SieAPIRest/service/v1"
MAX_IDS = 20
MAX_DIAS = 365 * 5  # 5 años por petición (1826 días)


def _segmentar(inicio: str, fin: str):
    """Divide [inicio, fin] en ventanas de <=5 años."""
    a = date.fromisoformat(inicio)
    b = date.fromisoformat(fin)
    ventanas: list[tuple[str, str]] = []
    cur = a
    while cur <= b:
        sig = min(b, cur + timedelta(days=MAX_DIAS - 1))
        ventanas.append((cur.isoformat(), sig.isoformat()))
        cur = sig + timedelta(days=1)
    return ventanas


def _normalizar_dato(v: str) -> float:
    if v in ("N/E", "N/D", ""):
        return float("nan")
    return float(v.replace(",", ""))


def fetch_series(token: str, ids: list[str], inicio: str, fin: str,
                 sleep_s: float = 1.2) -> pd.DataFrame:
    """Descarga las series ids en [inicio, fin].

    Devuelve DataFrame en formato largo: columnas id, fecha, valor.
    """
    filas: list[pd.Series] = []
    trozos = [ids[i:i + MAX_IDS] for i in range(0, len(ids), MAX_IDS)]
    for trozo in trozos:
        id_str = ",".join(trozo)
        for v_inicio, v_fin in _segmentar(inicio, fin):
            url = f"{SIE_API}/series/{id_str}/datos/{v_inicio}/{v_fin}"
            r = requests.get(url, params={"token": token, "mediaType": "json"}, timeout=60)
            r.raise_for_status()
            payload = r.json()
            for serie in payload["bmx"]["series"]:
                sid = serie["idSerie"]
                for obs in serie.get("datos", []):
                    filas.append(pd.Series({"id": sid,
                                            "fecha": pd.to_datetime(obs["fecha"], dayfirst=True),
                                            "valor": _normalizar_dato(obs["dato"])}))
            time.sleep(sleep_s)
    df = pd.DataFrame(filas)
    if df.empty:
        return df
    df = df.sort_values(["id", "fecha"]).reset_index(drop=True)
    df = df.drop_duplicates(subset=["id", "fecha"], keep="last")
    return df


def token_o_error() -> str:
    token = config.load_token()
    if not token:
        raise RuntimeError(
            "No hay token de Banxico SIE. Ponlo en la variable BANXICO_TOKEN "
            "o en el archivo .banxico.token del repo."
        )
    return token