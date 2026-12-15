"""Diagnóstico de coyuntura: ficha de últimos valores, fase del ciclo y correlaciones."""
from __future__ import annotations

import pandas as pd


def _ult(x: pd.Series) -> pd.Series:
    v = x.dropna()
    return float(v.iloc[-1]) if len(v) else float("nan")


_MESES = "ene feb mar abr may jun jul ago sep oct nov dic".split()


def _per(x: pd.Series) -> str:
    """Etiqueta del último periodo con dato: '2026Q3', 'nov 2026' o '2025'."""
    v = x.dropna()
    if not len(v):
        return "s/d"
    p = v.index[-1]
    if getattr(p, "freqstr", "").startswith("M"):
        return f"{_MESES[p.month - 1]} {p.year}"
    return str(p)


def ficha(datos: dict[str, pd.DataFrame]) -> dict[str, float | str]:
    m, q, a = datos["monthly"], datos["quarterly"], datos["annual"]
    out: dict[str, float | str] = {}

    out["q_ult"] = str(q["pib_var_aa_ds"].dropna().index[-1])
    out["pib_var_aa"] = round(_ult(q["pib_var_aa_ds"]), 2)
    out["brecha"] = round(_ult(q["brecha"]), 2)
    out["brecha_prov"] = bool(q["brecha_provisional"].loc[q["brecha"].dropna().index[-1]])
    out["consumo_var_aa"] = round(_ult((m["imcp"].pct_change(12) * 100).dropna()), 2)
    out["inversion_var_aa"] = round(_ult((m["ifb"].pct_change(12) * 100).dropna()), 2)
    for c in ["cont_cons_priv", "cont_cons_gob", "cont_fbc", "cont_exportaciones_dem", "cont_importaciones_dem"]:
        out[c] = round(_ult(q[c]), 2)
    out["inflacion_aa"] = round(_ult(m["inflacion_aa"]), 2)
    out["inflacion_sub_aa"] = round(_ult(m["inflacion_sub_aa"]), 2)
    out["tiie28"] = round(_ult(m["tiie28"]), 2)
    out["tasa_real"] = round(_ult(m["tasa_real"]), 2)
    out["desocupacion_sa"] = round(_ult(m["desocupacion"]), 2)        # OCDE/FRED desestacionalizada
    out["desocupacion"] = round(_ult(m["td_inegi"]), 2)               # oficial INEGI (OIT), original
    for c in ["td_inegi_12m", "td_inegi_d12", "til1", "til1_12m", "til1_d12", "subocupacion",
              "subocupacion_12m", "subocupacion_d12", "tcco", "tcco_12m", "tcco_d12", "participacion"]:
        out[c] = round(_ult(m[c]), 2)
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
    for c in ["cont_publica", "cont_privada", "cont_externa", "cont_resto", "peso_publico",
              "demanda_publica_aa", "demanda_privada_aa", "cont_publica_4t", "cont_privada_4t",
              "exceso_publico", "exceso_publico_trim", "pib_demanda_aa"]:
        out[c] = round(_ult(q[c]), 2)
    out["inv_privada_aa"] = round(_ult(q["inv_privada_aa"]), 2)
    out["inv_publica_aa"] = round(_ult(q["inv_publica_aa"]), 2)
    out["inv_publica_share"] = round(_ult(q["inv_publica_share"]), 2)
    out["reservas_mdd"] = round(_ult(m["reservas"]), 0)
    out["meses_reservas"] = round(_ult(m["meses_reservas"]), 2)
    for c in ["meses_reservas_d12", "reservas_var_12m", "remesas_usd_var_12m", "remesas_real_var_12m"]:
        out[c] = round(_ult(m[c]), 2)
    # Reservas frente a la deuda externa neta del sector público (mismo orden de magnitud = poco colchón)
    out["reservas_vs_deuda_ext"] = round(_ult(m["reservas"]) / _ult(m["deuda_externa_mdd"]), 2)

    pib_pc = a["pib_percapita"].dropna()
    out["pib_percapita"] = round(_ult(pib_pc), 0)
    out["pib_pc_var"] = round(_ult(pib_pc.pct_change() * 100), 2)

    # Corte de cada bloque: las fuentes publican con rezagos distintos.
    per = {
        "pib": _per(q["pib_var_aa_ds"]),
        "demanda": _per(q["inv_privada_aa"]),
        "calidad": _per(q["exceso_publico"]),
        "imcp": _per(m["imcp"]), "ifb": _per(m["ifb"]),
        "inflacion": _per(m["inflacion_aa"]), "tasa": _per(m["tasa_real"]),
        "m2": _per(m["m2_real_aa"]), "empleo": _per(m["td_inegi"]),
        "smg": _per(m["smg_real"]), "remuneracion": _per(m["remuneracion_real"]),
        "remesas": _per(m["remesas"]), "reservas": _per(m["reservas"]),
        "cobertura": _per(m["meses_reservas"]),
        "deuda": _per(m["deuda_externa_mdd"]), "deuda_q": _per(q["deuda_pib"]),
        "rfsp": _per(q["rfsp_pib"]), "anual": _per(a["pib_percapita"]),
    }
    out["per"] = per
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
    p = f["per"]
    t = f"""== Coyuntura de la economía mexicana ==
Último trimestre medido: {f['q_ult']}   (cada línea indica su corte entre [ ])

Crecimiento y actividad
  PIB real (desest., a/a):      {f['pib_var_aa']:.2f} %   | brecha vs tendencia: {f['brecha']:+.1f} %{' (provisional)' if f['brecha_prov'] else ''}   [{p['pib']}]
  Consumo privado (a/a):        {f['consumo_var_aa']:.1f} %   | Inversión fija (a/a): {f['inversion_var_aa']:.1f} %   [{p['imcp']}]
  Inversión privada/pública:    {f['inv_privada_aa']:+.1f} % / {f['inv_publica_aa']:+.1f} % (a/a) | pública = {f['inv_publica_share']:.1f} % de la FBCF   [{p['demanda']}]
  Contribuciones al PIB (pp):   consumo privado {f['cont_cons_priv']:+.1f} ·
    gobierno {f['cont_cons_gob']:+.1f} · inversión {f['cont_fbc']:+.1f} · exportaciones {f['cont_exportaciones_dem']:+.1f} ·
    importaciones {-f['cont_importaciones_dem']:+.1f} (restan; suma ≈ crecimiento del PIB)   [{p['demanda']}]
  Calidad del crecimiento:      demanda pública {f['demanda_publica_aa']:+.1f} % vs privada interna {f['demanda_privada_aa']:+.1f} % (a/a)   [{p['calidad']}]
    aportes (pp): público {f['cont_publica']:+.1f} · privado interno {f['cont_privada']:+.1f} · externo neto {f['cont_externa']:+.1f} · resto {f['cont_resto']:+.1f}
    exceso público vs su peso ({f['peso_publico']:.0f} % de la demanda interna): trimestre {f['exceso_publico_trim']:+.2f} pp · prom. 4 trim. {f['exceso_publico']:+.2f} pp

Precios y dinero
  Inflación INPC (a/a):         {f['inflacion_aa']:.2f} %   | subyacente: {f['inflacion_sub_aa']:.2f} %   [{p['inflacion']}]
  TIIE 28d:                     {f['tiie28']:.2f} %   | tasa real (TIIE − infl. pasada): {f['tasa_real']:.2f} %   [{p['tasa']}]
  M2 real (a/a):                {f['m2_real_aa']:.1f} %   [{p['m2']}]

Mercado laboral y salarios
  Desocupación OIT (INEGI):     {f['desocupacion']:.2f} % (prom. 12 m {f['td_inegi_12m']:.2f} %, {f['td_inegi_d12']:+.2f} pp a/a)   [{p['empleo']}]
  Informalidad laboral (TIL1):  {f['til1']:.1f} % (prom. 12 m {f['til1_12m']:.1f} %, {f['til1_d12']:+.2f} pp a/a)
  Subocupación:                 {f['subocupacion']:.1f} % (prom. 12 m {f['subocupacion_12m']:.1f} %, {f['subocupacion_d12']:+.2f} pp a/a)
  Condiciones críticas (TCCO):  {f['tcco']:.1f} % ({f['tcco_d12']:+.2f} pp a/a; sube mecánicamente cuando sube el SMG)
  SMG real (12m): {f['smg_real_var_12m']:+.1f} %   [{p['smg']}]
  Remuneraciones reales (12m):  {f['remuneracion_real_var_12m']:+.1f} %   [{p['remuneracion']}]

Sector externo
  Remesas (últimos 12m, mdd):   {f['remesas_12m']:,.0f}   | balanza mercancías (12m, mdd): {f['balanza_12m']:,.0f}   [{p['remesas']}]
  Reservas internacionales:     {f['reservas_mdd']:,.0f} mdd  = {f['meses_reservas']:.1f} meses de importación   [{p['reservas']}]

Finanzas públicas
  Deuda neta SPF/PIB (trim.):   {f['deuda_pib']:.1f} %   [{p['deuda_q']}]   | anual promedio: {f['deuda_pib_anual']:.1f} %   [{p['anual']}]
    interna/PIB: {f['deuda_interna_pib']:.1f} %   | externa/PIB: {f['deuda_externa_pib']:.1f} %
  Deuda externa neta:           {f['deuda_externa_mdd']:,.0f} mdd   ({f['deuda_ext_share_pct']:.1f} % del acervo)   [{p['deuda']}]
  Crecimiento real del acervo:  {f['deuda_real_aa']:+.1f} % (12m, deflactado con INPC)   [{p['deuda']}]
  RFSP (12m, % PIB):            {f['rfsp_pib']:.1f} %   | requerimientos 12m: {f['rfsp_ttm_mdp']/1000:,.1f} miles de MDP   [{p['rfsp']}]
    (RFSP = déficit a financiar; positivo = endeudamiento del sector público)

Bienestar (último año completo: {p['anual']})
  PIB per cápita real:          {f['pib_percapita']:,.0f} MXN ({f['pib_pc_var']:+.2f} %)  | crecimiento PIB anual: {f['pib_var_anual']:.2f} %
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