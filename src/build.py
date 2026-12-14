"""Construye los DataFrames procesados (mensual, trimestral, anual) desde data/raw."""
from __future__ import annotations

import pandas as pd

import config


def _leer_raw(nombre: str) -> pd.DataFrame:
    return pd.read_csv(config.DATA_RAW / nombre, parse_dates=["fecha"])


def _pivotar_a(ids: list[str], df_long: pd.DataFrame, freq: str,
               renombrar: dict[str, str] | None = None) -> pd.DataFrame:
    """Devuelve tabla ancha indexada por periodo freq con columnas = nombres de fila."""
    sub = df_long[df_long["id"].isin(ids)].copy()
    if sub.empty:
        return pd.DataFrame()
    sub["periodo"] = sub["fecha"].dt.to_period(freq)
    wide = sub.pivot_table(index="periodo", columns="id", values="valor", aggfunc="mean")
    renombrar = renombrar or {sid: config.SERIES[sid]["row"] for sid in wide.columns}
    wide = wide.rename(columns=renombrar)
    return wide


def _resample_diarias(df_long: pd.DataFrame) -> pd.DataFrame:
    """Diarias (FX, TIIE, reservas) -> mensual según config.series.resample; se descartan los originales."""
    ids_d = [sid for sid, meta in config.SERIES.items() if meta.get("freq") == "D"]
    base = df_long[~df_long["id"].isin(ids_d)]
    extras = []
    for sid in ids_d:
        meta = config.SERIES[sid]
        seg = df_long[df_long["id"] == sid].set_index("fecha")["valor"]
        seg = seg.resample("ME").agg(meta["resample"])
        tmp = pd.DataFrame({"id": sid, "fecha": seg.index, "valor": seg.values})
        extras.append(tmp)
    if extras:
        return pd.concat([base, pd.concat(extras)], ignore_index=True)
    return base


def build(lorig: dict[str, pd.DataFrame] | None = None) -> dict[str, pd.DataFrame]:
    """lorig: opcional dict {clave: DataFrame(id, fecha, valor)}. Si es None, lee de raw."""
    if lorig is None:
        lorig = {
            "banxico": _leer_raw("banxico.csv"),
            "fred": _leer_raw("fred.csv"),
            "wdi": _leer_raw("wdi_poblacion.csv"),
            "inegi": _leer_raw("inegi.csv") if (config.DATA_RAW / "inegi.csv").exists() else None,
        }

    bx = lorig["banxico"]
    bx = _resample_diarias(bx)

    ids_m = [sid for sid, m in config.SERIES.items() if m["freq"] == "M"]
    ids_q = [sid for sid, m in config.SERIES.items() if m["freq"] == "Q"]
    ids_r = [sid for sid, m in config.SERIES.items() if m["freq"] == "D"]

    mensual = _pivotar_a(ids_m, bx, "M")
    mensual = mensual.join(_pivotar_a(ids_r, bx, "M"), how="outer")
    trimestral = _pivotar_a(ids_q, bx, "Q")

    fr = lorig["fred"]
    mo = _pivotar_a(["LRHUTTTTMXM156S"], fr, "M", renombrar={"LRHUTTTTMXM156S": "desocupacion"})
    mensual = mensual.join(mo, how="outer")

    if lorig.get("inegi") is not None:
        import inegi
        ren = {sid: m["name"] for sid, m in inegi.SERIES.items()}
        ine = lorig["inegi"].assign(id=lambda d: d["id"].astype(str))   # ids numéricos → texto
        mensual = mensual.join(_pivotar_a(list(ren), ine, "M", renombrar=ren), how="outer")

    anual_pob = lorig["wdi"].copy()
    anual_pob["periodo"] = anual_pob["fecha"].dt.to_period("Y")
    pobl = anual_pob.groupby("periodo")["valor"].last().to_frame("poblacion")

    mensual = mensual.sort_index()
    trimestral = trimestral.sort_index()

    mensual.to_csv(config.DATA_PROC / "macro_monthly.csv", index_label="periodo")
    trimestral.to_csv(config.DATA_PROC / "macro_quarterly.csv", index_label="periodo")
    pobl.to_csv(config.DATA_PROC / "poblacion.csv", index_label="periodo")

    return {"monthly": mensual, "quarterly": trimestral, "annual": pobl}


def load() -> dict[str, pd.DataFrame]:
    """Carga los procesados desde disco."""
    m = pd.read_csv(config.DATA_PROC / "macro_monthly.csv", index_col="periodo")
    q = pd.read_csv(config.DATA_PROC / "macro_quarterly.csv", index_col="periodo")
    p = pd.read_csv(config.DATA_PROC / "poblacion.csv", index_col="periodo")
    m.index = pd.PeriodIndex(m.index, freq="M")
    q.index = pd.PeriodIndex(q.index, freq="Q")
    p.index = pd.PeriodIndex(p.index, freq="Y")
    return {"monthly": m.dropna(how="all"), "quarterly": q.dropna(how="all"),
            "annual": p.dropna(how="all")}