"""Derivados: tasas anuales, valores reales, per cápita, ratios y descomposición por demanda."""
from __future__ import annotations

import pandas as pd

pd.set_option("display.width", 160)


def _var_aa(x: pd.Series, lags: int) -> pd.Series:
    return x.pct_change(lags) * 100


def _a_periodo(idx: pd.PeriodIndex, freq: str) -> pd.PeriodIndex:
    return idx.to_timestamp().to_period(freq)


def derive(datos: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    m = datos["monthly"].copy()
    q = datos["quarterly"].copy()
    pob = datos["annual"].copy()

    # ---------------- Mensual ----------------
    m["inflacion_aa"] = _var_aa(m["inpc"], 12)
    m["inflacion_sub_aa"] = _var_aa(m["inpc_subyacente"], 12)
    m["tasa_real"] = m["tiie28"] - m["inflacion_aa"]
    m["m2_real"] = m["m2"] / m["inpc"] * 100
    m["m2_real_aa"] = _var_aa(m["m2_real"], 12)
    m["remesas_mdp"] = m["remesas"] * m["tipo_cambio"]
    # exportaciones/importaciones de mercancías vienen en miles de dólares
    m["exportaciones_mdd"] = m["exportaciones_m"] / 1_000
    m["importaciones_mdd"] = m["importaciones_m"] / 1_000
    m["balanza_mdd"] = (m["exportaciones_m"] - m["importaciones_m"]) / 1_000
    m["meses_reservas"] = m["reservas"] / m["importaciones_mdd"]

    # Deuda neta del SPF pasa a millones de pesos (la serie viene en miles de MDP)
    m["deuda_mdp"] = m["deuda_spf"] * 1_000
    m["deuda_interna_mdp"] = m["deuda_interna_spf"] * 1_000
    m["deuda_externa_mdp"] = m["deuda_externa_spf"] * 1_000
    # Deuda externa neta en dólares: revela exposición cambiaria del acervo
    m["deuda_externa_mdd"] = m["deuda_externa_mdp"] / m["tipo_cambio"]
    m["deuda_ext_share_pct"] = m["deuda_externa_mdp"] / m["deuda_mdp"] * 100
    # Acervo real (deflactado) y su crecimiento real a/a
    m["deuda_real"] = m["deuda_mdp"] / m["inpc"] * 100
    m["deuda_real_aa"] = (m["deuda_real"].pct_change(12) * 100).round(2)

    # RFSP: SG589 viene como flujo ACUMULADO del año (enero = arranque del año).
    # Flujo mensual = diferencia dentro del año; enero conserva su valor bruto.
    m["rfsp_flujo"] = m["rfsp"].groupby(m["rfsp"].index.year).diff()
    m["rfsp_flujo"] = m["rfsp_flujo"].where(m["rfsp_flujo"].notna(), m["rfsp"])
    m["rfsp_ttm"] = m["rfsp_flujo"].rolling(12, min_periods=12).sum()

    # ---------------- Trimestral ----------------
    q["pib_var_aa_ds"] = _var_aa(q["pib_real_ds"], 4)
    q["pib_var_aa"] = _var_aa(q["pib_real_orig"], 4)
    q["igae_var_aa"] = None  # IGAE es mensual

    # Contribuciones al crecimiento anual del PIB (pp), base 2018
    nivel = q[["pib_demanda", "cons_priv", "cons_gob", "fbc", "exportaciones_dem", "importaciones_dem"]]
    for col in ["cons_priv", "cons_gob", "fbc", "exportaciones_dem"]:
        q[f"cont_{col}"] = (nivel[col] - nivel[col].shift(4)) / nivel["pib_demanda"].shift(4) * 100
    q["cont_importaciones_dem"] = (nivel["importaciones_dem"] - nivel["importaciones_dem"].shift(4)
                                   ) / nivel["pib_demanda"].shift(4) * 100

    # Deuda/PIB: deuda mensual de fin de trimestre / PIB corriente del trimestre
    deuda_q = m["deuda_mdp"].copy()
    deuda_q.index = deuda_q.index.to_timestamp().to_period("Q")
    deuda_q = deuda_q.groupby(deuda_q.index).last().reindex(q.index)
    q["deuda_pib"] = deuda_q / q["pib_corriente"] * 100
    for col, nombre in [("deuda_interna_mdp", "deuda_interna_pib"),
                        ("deuda_externa_mdp", "deuda_externa_pib")]:
        s = m[col].groupby(m[col].index.to_timestamp().to_period("Q")).last().reindex(q.index)
        q[nombre] = s / q["pib_corriente"] * 100

    # RFSP 12m al cierre de cada trimestre / PIB corriente del trimestre (anualizado)
    rfsp_q = m["rfsp_ttm"].copy()
    rfsp_q.index = rfsp_q.index.to_timestamp().to_period("Q")
    rfsp_q = rfsp_q.groupby(rfsp_q.index).last().reindex(q.index)
    q["rfsp_pib"] = rfsp_q / q["pib_corriente"] * 100

    # Inversión: composición pública/privada y su dinámica (constantes base 2018)
    q["inv_privada_share"] = q["fbkf_privada"] / q["fbc"] * 100
    q["inv_publica_share"] = q["fbkf_publica"] / q["fbc"] * 100
    q["inv_privada_aa"] = _var_aa(q["fbkf_privada"], 4)
    q["inv_publica_aa"] = _var_aa(q["fbkf_publica"], 4)

    # Brecha de producción (desviación % respecto a tendencia central de 12 trimestres)
    q["brecha"] = (q["pib_real_ds"] / q["pib_real_ds"].rolling(12, center=True).mean() - 1) * 100

    # ---------------- Anual ----------------
    # Las series trimestrales de PIB de Banxico vienen expresadas como FLUJOS ANUALIZADOS:
    # el promedio de los 4 trimestres del año equivale al valor anual real.
    pib_anual = q["pib_real_orig"].groupby(_a_periodo(q.index, "Y")).mean()
    pib_nom_anual = q["pib_corriente"].groupby(_a_periodo(q.index, "Y")).mean()
    d = pd.DataFrame(index=pib_anual.index)
    d["pib_real"] = pib_anual
    d["pib_nominal"] = pib_nom_anual
    d["pib_percapita"] = (pib_anual / pob["poblacion"].reindex(d.index, method="ffill")) * 1_000_000
    d["pib_var"] = _var_aa(pib_anual, 1)

    # Deuda neta promedio anual y su relación con PIB nominal
    deuda_anual = m["deuda_mdp"].groupby(_a_periodo(m["deuda_mdp"].index, "Y")).mean()
    d["deuda_pib_anual"] = deuda_anual.reindex(d.index) / pib_nom_anual * 100
    int_anual = m["deuda_interna_mdp"].groupby(_a_periodo(m["deuda_interna_mdp"].index, "Y")).mean()
    ext_anual = m["deuda_externa_mdp"].groupby(_a_periodo(m["deuda_externa_mdp"].index, "Y")).mean()
    d["deuda_interna_pib_anual"] = int_anual.reindex(d.index) / pib_nom_anual * 100
    d["deuda_externa_pib_anual"] = ext_anual.reindex(d.index) / pib_nom_anual * 100
    d["deuda_ext_share_anual"] = ext_anual.reindex(d.index) / deuda_anual.reindex(d.index) * 100

# RFSP anual como % del PIB nominal: el valor de diciembre de cada año = déficit del año
    rfsp_dic = m["rfsp"].groupby(_a_periodo(m["rfsp"].index, "Y")).last()
    d["rfsp_pib_anual"] = rfsp_dic.reindex(d.index) / pib_nom_anual * 100

    # Inflación dic-dic anual
    inpc_dic = m["inpc"].groupby(_a_periodo(m["inpc"].index, "Y")).last()
    d["inflacion_dic"] = _var_aa(inpc_dic, 1)

    return {"monthly": m, "quarterly": q, "annual": d, "poblacion": pob}


def load_or_derive() -> dict[str, pd.DataFrame]:
    import build
    return derive(build.load())