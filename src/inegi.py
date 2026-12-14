"""Cliente mínimo de la API de Indicadores de INEGI (BIE/BISE).

Token en `.inegi.token` (raíz del proyecto, ignorado por git).
Formato que funciona: área `00`, fuente `BIE-BISE`. Las observaciones llegan de la más reciente a
la más antigua; TIME_PERIOD es 'AAAA/MM' (mensual), 'AAAA/0T' (trimestral) o 'AAAA' (anual).
Si un id de la lista no existe, la API rechaza toda la consulta → se pide serie por serie.
"""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.request

import pandas as pd

import config

URL = ("https://www.inegi.org.mx/app/api/indicadores/desarrolladores/jsonxml/INDICATOR/"
       "{id}/es/00/false/BIE-BISE/2.0/{token}?type=json")
RUTA_TOKEN = config.ROOT / ".inegi.token"

# ENOE nacional, mensual, serie original (desde 2005-01). Validado contra boletines (TIL1 oct-2026 55.68).
SERIES: dict[str, dict[str, str]] = {
    # 444557–444560 ("PEA", "PNEA", "ocupada", "desocupada") son ESTRUCTURA en % (PEA+PNEA = 100),
    # redundantes con participación y TD; no son niveles de personas.
    "444602": dict(name="participacion", label="Tasa de participación (%)"),
    "444603": dict(name="td_inegi", label="Tasa de desocupación, OIT (%)"),
    "444607": dict(name="subocupacion", label="Tasa de subocupación (% de ocupados)"),
    "444608": dict(name="tcco", label="Tasa de condiciones críticas de ocupación (% de ocupados)"),
    "444609": dict(name="tosi1", label="Tasa de ocupación en el sector informal 1 (%)"),
    "444610": dict(name="til1", label="Tasa de informalidad laboral 1 (% de ocupados)"),
}


def token() -> str:
    if not RUTA_TOKEN.exists():
        raise SystemExit(f"Falta el token de INEGI en {RUTA_TOKEN}")
    return RUTA_TOKEN.read_text().strip()


def _fecha(p: str) -> pd.Timestamp:
    partes = p.split("/")
    if len(partes) == 1:
        return pd.Timestamp(int(partes[0]), 1, 1)
    a, b = int(partes[0]), int(partes[1])
    return pd.Timestamp(a, b, 1)  # mensual: b = mes


def fetch(ids: list[str], tok: str, intentos: int = 3) -> pd.DataFrame:
    filas = []
    for sid in ids:
        for k in range(intentos):
            try:
                with urllib.request.urlopen(URL.format(id=sid, token=tok), timeout=60) as r:
                    obs = json.load(r)["Series"][0]["OBSERVATIONS"]
                break
            except (urllib.error.URLError, TimeoutError) as e:
                if k == intentos - 1:
                    raise RuntimeError(f"INEGI {sid}: {e}") from None
                time.sleep(2 * (k + 1))
        for o in obs:
            if o["OBS_VALUE"] not in (None, ""):
                filas.append((sid, _fecha(o["TIME_PERIOD"]), float(o["OBS_VALUE"])))
    return pd.DataFrame(filas, columns=["id", "fecha", "valor"]).sort_values(["id", "fecha"])
