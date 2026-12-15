"""Derivados: tasas anuales, valores reales, per cápita, ratios y descomposición por demanda."""
from __future__ import annotations

import pandas as pd

pd.set_option("display.width", 160)


def _var_aa(x: pd.Series, lags: int) -> pd.Series:
    return x.pct_change(lags) * 100


def _a_periodo(idx: pd.PeriodIndex, freq: str) -> pd.PeriodIndex:
    return idx.to_timestamp().to_period(freq)



def _por_anio(x: pd.Series, how: str, completo: int) -> pd.Series:
    """Agrega a año SOLO los años completos (4 trimestres o 12 meses con dato).

    Evita que el año en curso (parcial) entre como si fuera un año cerrado.
    """
    x = x.dropna()
    g = x.groupby(_a_periodo(x.index, "Y"))
    return getattr(g, how)()[g.count() >= completo]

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
    # Cobertura: reservas / importación mensual promedio de 12 meses (un solo mes es muy ruidoso).
    # Solo donde hay importaciones: no se mezcla la reserva de dic con importaciones de oct.
    m["meses_reservas"] = m["reservas"] / m["importaciones_mdd"].rolling(12).mean()
    m["meses_reservas_d12"] = m["meses_reservas"] - m["meses_reservas"].shift(12)
    m["reservas_var_12m"] = m["reservas"].pct_change(12, fill_method=None) * 100
    # Remesas: lo que importa al hogar receptor es su poder de compra en pesos, no los dólares.
    m["remesas_12m"] = m["remesas"].rolling(12).sum()
    m["remesas_usd_var_12m"] = m["remesas_12m"].pct_change(12, fill_method=None) * 100
    m["remesas_real"] = m["remesas_mdp"] / m["inpc"] * 100
    m["remesas_real_var_12m"] = (m["remesas_real"].rolling(12).sum()
                                 .pct_change(12, fill_method=None) * 100)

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
    # ---- Calidad del crecimiento: ¿quién empuja la demanda? (contribuciones a/a, pp) ----
    # pública = consumo de gobierno + inversión pública; privada interna = consumo + inversión privada;
    # externa neta = exportaciones − importaciones; resto = inventarios + discrepancia estadística.
    base = q["pib_demanda"].shift(4)
    delta = lambda c: q[c] - q[c].shift(4)  # noqa: E731
    q["cont_publica"] = (delta("cons_gob") + delta("fbkf_publica")) / base * 100
    q["cont_privada"] = (delta("cons_priv") + delta("fbkf_privada")) / base * 100
    q["cont_externa"] = (delta("exportaciones_dem") - delta("importaciones_dem")) / base * 100
    q["pib_demanda_aa"] = (q["pib_demanda"] / base - 1) * 100
    q["cont_resto"] = q["pib_demanda_aa"] - q["cont_publica"] - q["cont_privada"] - q["cont_externa"]
    publica = q["cons_gob"] + q["fbkf_publica"]
    privada = q["cons_priv"] + q["fbkf_privada"]
    q["peso_publico"] = publica / (publica + privada) * 100        # % de la demanda interna final
    q["demanda_publica_aa"] = _var_aa(publica, 4)
    q["demanda_privada_aa"] = _var_aa(privada, 4)
    # Exceso público: lo que aporta el sector público por encima de su peso en la demanda interna
    # (promedio móvil de 4 trimestres para no reaccionar al ruido de un solo trimestre).
    interna4 = (q["cont_publica"] + q["cont_privada"]).rolling(4).mean()
    q["cont_publica_4t"] = q["cont_publica"].rolling(4).mean()
    q["cont_privada_4t"] = q["cont_privada"].rolling(4).mean()
    q["exceso_publico"] = q["cont_publica_4t"] - q["peso_publico"] / 100 * interna4
    q["exceso_publico_trim"] = q["cont_publica"] - q["peso_publico"] / 100 * (q["cont_publica"] + q["cont_privada"])

    q["inv_privada_share"] = q["fbkf_privada"] / q["fbc"] * 100
    q["inv_publica_share"] = q["fbkf_publica"] / q["fbc"] * 100
    q["inv_privada_aa"] = _var_aa(q["fbkf_privada"], 4)
    q["inv_publica_aa"] = _var_aa(q["fbkf_publica"], 4)

    # ---- Mercado laboral (ENOE/INEGI, serie original mensual): promedios de 12 meses para quitar
    # estacionalidad sin desestacionalizar; cambio = prom. 12 m vs prom. de los 12 m previos.
    for c in ["td_inegi", "til1", "subocupacion", "tcco"]:
        if c in m:
            m[f"{c}_12m"] = m[c].rolling(12, min_periods=12).mean()
            m[f"{c}_d12"] = m[f"{c}_12m"] - m[f"{c}_12m"].shift(12)

    # Brecha de producción (desviación % respecto a tendencia central de 12 trimestres).
    # En los extremos la ventana se acorta (min 7 obs.); los últimos 6 trimestres
    # NO tienen datos futuros para la tendencia => brecha PROVISIONAL (se revisa al llegar datos).
    pib_ds = q["pib_real_ds"]
    q["brecha"] = (pib_ds / pib_ds.rolling(12, center=True, min_periods=7).mean() - 1) * 100
    q["brecha_provisional"] = False
    ult = pib_ds.dropna().index
    if len(ult):
        q.loc[ult[-6:], "brecha_provisional"] = True

    # ---------------- Anual ----------------
    # Las series trimestrales de PIB de Banxico vienen expresadas como FLUJOS ANUALIZADOS:
    # el promedio de los 4 trimestres del año equivale al valor anual real.
    pib_anual = _por_anio(q["pib_real_orig"], "mean", 4)
    pib_nom_anual = _por_anio(q["pib_corriente"], "mean", 4).reindex(pib_anual.index)
    d = pd.DataFrame(index=pib_anual.index)
    d["pib_real"] = pib_anual
    d["pib_nominal"] = pib_nom_anual
    d["pib_percapita"] = (pib_anual / pob["poblacion"].reindex(d.index, method="ffill")) * 1_000_000
    d["pib_var"] = _var_aa(pib_anual, 1)

    # Deuda neta promedio anual y su relación con PIB nominal
    deuda_anual = _por_anio(m["deuda_mdp"], "mean", 12)
    d["deuda_pib_anual"] = deuda_anual.reindex(d.index) / pib_nom_anual * 100
    int_anual = _por_anio(m["deuda_interna_mdp"], "mean", 12)
    ext_anual = _por_anio(m["deuda_externa_mdp"], "mean", 12)
    d["deuda_interna_pib_anual"] = int_anual.reindex(d.index) / pib_nom_anual * 100
    d["deuda_externa_pib_anual"] = ext_anual.reindex(d.index) / pib_nom_anual * 100
    d["deuda_ext_share_anual"] = ext_anual.reindex(d.index) / deuda_anual.reindex(d.index) * 100

    # RFSP anual como % del PIB nominal: el valor de diciembre de cada año = déficit del año
    rfsp_dic = _por_anio(m["rfsp"], "last", 12)
    d["rfsp_pib_anual"] = rfsp_dic.reindex(d.index) / pib_nom_anual * 100

    # Inflación dic-dic anual
    inpc_dic = _por_anio(m["inpc"], "last", 12)
    d["inflacion_dic"] = _var_aa(inpc_dic, 1)

    return {"monthly": m, "quarterly": q, "annual": d, "poblacion": pob}


def load_or_derive() -> dict[str, pd.DataFrame]:
    import build
    return derive(build.load())