"""Diagnóstico de coyuntura: ficha de últimos valores, fase del ciclo y correlaciones."""
from __future__ import annotations

import pandas as pd


def _ult(x: pd.Series) -> pd.Series:
    v = x.dropna()
    return float(v.iloc[-1]) if len(v) else float("nan")


def ficha(datos: dict[str, pd.DataFrame]) -> dict[str, float | str]:
    m, q, a = datos["monthly"], datos["quarterly"], datos["annual"]
    out: dict[str, float | str] = {}

    out["q_ult"] = str(q["pib_var_aa_ds"].dropna().index[-1])
    out["pib_var_aa"] = round(_ult(q["pib_var_aa_ds"]), 2)
    out["brecha"] = round(_ult(q["brecha"]), 2)
    out["consumo_var_aa"] = round(_ult((m["imcp"].pct_change(12) * 100).dropna()), 2)
    out["inversion_var_aa"] = round(_ult((m["ifb"].pct_change(12) * 100).dropna()), 2)
    for c in ["cont_cons_priv", "cont_cons_gob", "cont_fbc", "cont_exportaciones_dem", "cont_importaciones_dem"]:
        out[c] = round(_ult(q[c]), 2)
    out["inflacion_aa"] = round(_ult(m["inflacion_aa"]), 2)
    out["inflacion_sub_aa"] = round(_ult(m["inflacion_sub_aa"]), 2)
    out["tiie28"] = round(_ult(m["tiie28"]), 2)
    out["tasa_real"] = round(_ult(m["tasa_real"]), 2)
    out["desocupacion"] = round(_ult(m["desocupacion"]), 2)
    out["smg_real_var_12m"] = round(_ult((m["smg_real"].pct_change(12) * 100).dropna()), 2)
    out["remuneracion_real_var_12m"] = round(_ult((m["remuneracion_real"].pct_change(12) * 100).dropna()), 2)
    out["m2_real_aa"] = round(_ult(m["m2_real_aa"]), 2)

    re12 = m["remesas"].dropna().tail(12).sum()
    bz12 = m["balanza_mdd"].dropna().tail(12).sum()
    out["remesas_12m"] = round(re12, 1)
    out["balanza_12m"] = round(bz12, 1)

    out["deuda_pib"] = round(_ult(q["deuda_pib"]), 2)
    out["deuda_pib_anual"] = round(_ult(a["deuda_pib_anual"]), 2)
    out["deuda_interna_pib"] = round(_ult(q["deuda_interna_pib"]), 2)
    out["deuda_externa_pib"] = round(_ult(q["deuda_externa_pib"]), 2)
    out["deuda_externa_mdd"] = round(_ult(m["deuda_externa_mdd"]), 0)
    out["deuda_ext_share_pct"] = round(_ult(m["deuda_ext_share_pct"]), 2)
    out["deuda_real_aa"] = round(_ult(m["deuda_real_aa"]), 2)
    out["rfsp_pib"] = round(_ult(q["rfsp_pib"]), 2)
    out["rfsp_ttm_mdp"] = round(_ult(m["rfsp_ttm"]), 0)
    out["inv_privada_aa"] = round(_ult(q["inv_privada_aa"]), 2)
    out["inv_publica_aa"] = round(_ult(q["inv_publica_aa"]), 2)
    out["inv_publica_share"] = round(_ult(q["inv_publica_share"]), 2)
    out["reservas_mdd"] = round(_ult(m["reservas"]), 0)
    out["meses_reservas"] = round(_ult(m["meses_reservas"]), 2)

    pib_pc = a["pib_percapita"].dropna()
    out["pib_percapita"] = round(_ult(pib_pc), 0)
    out["pib_var_anual"] = round(_ult(a["pib_var"]), 2)
    out["deuda_pib_anual"] = round(_ult(a["deuda_pib_anual"]), 2)
    out["inflacion_dic"] = round(_ult(a["inflacion_dic"]), 2)
    return out


def fase_ciclo(f: dict[str, float | str]) -> str:
    """Clasificación cualitativa de la fase (lectura austriaca-lite, transparente)."""
    crece = f.get("pib_var_aa", 0) > 1.0
    desacelera = f.get("pib_var_aa", 0) <= 1.0
    brecha_pos = f.get("brecha", 0) > 0.5
    credito_fuerte = f.get("m2_real_aa", 0) > 5.0
    tasa_neg = f.get("tasa_real", 0) < 0.5
    inflacion_baja = f.get("inflacion_aa", 0) < 4.5

    if crece and brecha_pos and credito_fuerte and tasa_neg:
        return ("Fase expansiva con motor monetario (boom de crédito real): crecimiento por encima de la "
                "tendencia con tasa real baja y agregados monetarios acelerándose. Riesgo austriaco de malinversión: "
                "la bonanza actual se apoya en dinero barato, no en ahorro previo; vigilar el día en que la tasa real "
                "gire y el crédito se desinfle.")
    if crece and tasa_neg:
        return ("Crecimiento positivo con tasa de interés real baja: la expansión sigue operando sobre condiciones "
                "monetarias laxas; la sostenibilidad depende de que lo que se invierte hoy genere retorno real.")
    if crece:
        return "Crecimiento positivo (fase de expansión); la tasa real y el crédito no sugieren exceso monetario."
    if desacelera and inflacion_baja and estancamiento(f):
        return "Desaceleración/estancamiento: crecimiento débil con inflación controlada —fase de enfriamiento, no de colapso."
    return "Fase de desaceleración: vigilar si el enfriamiento del crédito real anticipa revisión a la baja."


def estancamiento(f: dict[str, float | str]) -> bool:
    return f.get("pib_var_aa", 0) <= 0.5


def texto_resumen(f: dict[str, float | str], fase: str) -> str:
    t = f"""== Coyuntura de la economía mexicana ==
Último trimestre medido: {f['q_ult']}

Crecimiento y actividad
  PIB real (desest., a/a):      {f['pib_var_aa']:.2f} %   | brecha vs tendencia: {f['brecha']:+.1f} %
  Consumo privado (a/a):        {f['consumo_var_aa']:.1f} %   | Inversión fija (a/a): {f['inversion_var_aa']:.1f} %
  Inversión privada/pública:    {f['inv_privada_aa']:+.1f} % / {f['inv_publica_aa']:+.1f} % (a/a) | pública = {f['inv_publica_share']:.1f} % de la FBCF
  Contribuciones al PIB (pp, último trim.):  consumo privado {f['cont_cons_priv']:+.1f} ·
    gobierno {f['cont_cons_gob']:+.1f} · inversión {f['cont_fbc']:+.1f} · exportaciones {f['cont_exportaciones_dem']:+.1f} ·
    importaciones {f['cont_importaciones_dem']:+.1f} (suma ≈ crecimiento del PIB)

Precios y dinero
  Inflación INPC (a/a):         {f['inflacion_aa']:.2f} %   | subyacente: {f['inflacion_sub_aa']:.2f} %
  TIIE 28d:                     {f['tiie28']:.2f} %   | tasa real (TIIE − infl. pasada): {f['tasa_real']:.2f} %
  M2 real (a/a):                {f['m2_real_aa']:.1f} %

Mercado laboral y salarios
  Tasa de desocupación:         {f['desocupacion']:.2f} %   | SMG real (12m): {f['smg_real_var_12m']:+.1f} %
  Remuneraciones reales (12m):  {f['remuneracion_real_var_12m']:+.1f} %

Sector externo
  Remesas (últimos 12m, mdd):   {f['remesas_12m']:,.0f}   | balanza mercancías (12m, mdd): {f['balanza_12m']:,.0f}
  Reservas internacionales:     {f['reservas_mdd']:,.0f} mdd  = {f['meses_reservas']:.1f} meses de importación

Finanzas públicas
  Deuda neta SPF/PIB (trim.):   {f['deuda_pib']:.1f} %   | anual promedio: {f['deuda_pib_anual']:.1f} %
    interna/PIB: {f['deuda_interna_pib']:.1f} %   | externa/PIB: {f['deuda_externa_pib']:.1f} %
  Deuda externa neta:           {f['deuda_externa_mdd']:,.0f} mdd   ({f['deuda_ext_share_pct']:.1f} % del acervo)
  Crecimiento real del acervo:  {f['deuda_real_aa']:+.1f} % (12m, deflactado con INPC)
  RFSP (12m, % PIB):            {f['rfsp_pib']:.1f} %   | requerimientos 12m: {f['rfsp_ttm_mdp']/1000:,.1f} miles de MDP
    (RFSP = déficit a financiar; positivo = endeudamiento del sector público)

Bienestar
  PIB per cápita real (anual):  {f['pib_percapita']:,.0f} MXN  | crecimiento PIB anual: {f['pib_var_anual']:.2f} %
  Inflación dic-dic:            {f['inflacion_dic']:.2f} %

Fase del ciclo (lectura austriaca-lite)
  {fase}
"""
    return t


def correlaciones(datos: dict[str, pd.DataFrame]) -> pd.DataFrame:
    q = datos["quarterly"]
    m = datos["monthly"]

    def a_trimestral(s: pd.Series) -> pd.Series:
        return s.groupby(s.index.to_timestamp().to_period("Q")).last()

    m2_q = a_trimestral(m["m2_real_aa"])
    c = pd.DataFrame({
        "PIB": q["pib_var_aa_ds"],
        "M2 real": m2_q,
        "Tasa real": a_trimestral(m["tasa_real"]),
        "Inflación": a_trimestral(m["inflacion_aa"]),
        "Consumo": a_trimestral((m["imcp"].pct_change(12) * 100)),
        "Inversión": a_trimestral((m["ifb"].pct_change(12) * 100)),
        "Desocupación": m["desocupacion"].groupby(
            m["desocupacion"].index.to_timestamp().to_period("Q")).mean(),
        "Brecha": q["brecha"],
        "SMG real": a_trimestral((m["smg_real"].pct_change(12) * 100)),
    })
    tabla = c.corr(min_periods=8).dropna(how="all").dropna(axis=1, how="all")
    return tabla.round(2)