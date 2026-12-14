"""Módulo Territorio: cruza la coyuntura macro con la geografía de la inclusión financiera.

Fuente del índice territorial: `desiertos-bancarios/data/processed/municipios_indices.csv`
(por municipio: IIF/IAF/IUF 0-100, icarencias, GISTAR/p_value, cluster hot-spot). El
índice es un corte transversal; el cruce con la coyuntura es de distribución geográfica,
no temporal.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from config import ROOT

RUTA_TABLA = ROOT / "data" / "processed" / "territorio_indices.csv"
IIF_BAJA = 30.0
IIF_ALTA = 60.0


def _gini(x: pd.Series) -> float:
    """Coeficiente de Gini de una serie de valores (0 = igualdad perfecta)."""
    x = pd.Series(x).dropna()
    if len(x) < 2 or x.sum() == 0:
        return float("nan")
    s = x.sort_values().values
    n = len(s)
    return float(2 * sum((i + 1) * v for i, v in enumerate(s)) / (n * s.sum()) - (n + 1) / n)


def leer() -> pd.DataFrame:
    """Lee el índice territorial y normaliza columnas."""
    df = pd.read_csv(RUTA_TABLA, encoding="utf-8-sig")
    df = df.dropna(subset=["IAF", "IUF", "IIF", "icarencias"])
    return df.copy()


def agregados_estatales(df: pd.DataFrame) -> pd.DataFrame:
    """IIF/IAF/IUF por estado: simple, ponderado por población y Gini de inclusión."""
    pob_total = df.groupby("Estado")["Poblacion"].sum()
    out = pd.DataFrame(index=pob_total.index)
    for col in ("IAF", "IUF", "IIF"):
        gm = df.groupby("Estado").apply(lambda g: _gini(g[col]), include_groups=False)
        out[f"{col}_prom"] = df.groupby("Estado")[col].mean().round(1)
        out[f"{col}_pond"] = (df.groupby("Estado").apply(
            lambda g: (g[col] * g["Poblacion"]).sum() / g["Poblacion"].sum(),
            include_groups=False)).round(1)
        out[f"{col}_gini"] = gm.round(3)
    hot = df[df["cluster"].str.startswith("Punto caliente", na=False)]
    out["hot_municipios"] = hot.groupby("Estado").size()
    out["hot_municipios"] = out["hot_municipios"].fillna(0).astype(int)
    hot_pop = hot.groupby("Estado")["Poblacion"].sum()
    out["pob_hot_mill"] = (hot_pop / 1_000_000).reindex(out.index).fillna(0).round(3)
    out["poblacion_mill"] = (pob_total / 1_000_000).round(3)
    out = out.sort_values("IIF_pond", ascending=False)
    return out


def resumen_nacional(df: pd.DataFrame) -> dict[str, object]:
    n = len(df)
    res: dict[str, object] = {
        "municipios": n,
        "poblacion": df["Poblacion"].sum(),
        "iif_pond": float((df["IIF"] * df["Poblacion"]).sum() / df["Poblacion"].sum()),
        "pct_iif_baja": float((df["IIF"] < IIF_BAJA).mean() * 100),
        "pct_iif_alta": float((df["IIF"] >= IIF_ALTA).mean() * 100),
        "gini_iif": _gini(df["IIF"]),
        "hot_municipios": int(df["cluster"].str.startswith("Punto caliente", na=False).sum()),
        "hot_poblacion_pct": float(df.loc[df["cluster"].str.startswith("Punto caliente", na=False),
                                         "Poblacion"].sum() / df["Poblacion"].sum() * 100),
    }
    return res


def cruce_coyuntura(resumen: dict[str, object], ficha: dict[str, float | str]) -> str:
    """Redacta el bloque 'geografía de la coyuntura' del dashboard."""
    ii = ficha.get("inflacion_aa", float("nan"))
    smg = ficha.get("smg_real_var_12m", float("nan"))
    cre = ficha.get("pib_var_aa", float("nan"))
    pct = resumen["pct_iif_baja"]
    gini = resumen["gini_iif"]
    return (
        f"La coyuntura (crecimiento de {cre:+.1f} %, inflación de {ii:.1f} % y salario real "
        f"{smg:+.1f} %) no se distribuye igual en el territorio. El {pct:.0f} % de "
        f"los {resumen['municipios']} municipios tiene inclusión financiera baja (IIF < "
        f"{IIF_BAJA:.0f}): ahí el costo real de la inflación y el acceso al crédito se "
        f"transmiten con más fricción. El Gini de inclusión entre municipios es de "
        f"{gini:.2f}, y solo el {resumen['hot_poblacion_pct']:.1f} % de la población vive en "
        f"los {resumen['hot_municipios']} clústeres de alta inclusión."
    )