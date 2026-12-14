"""Semáforo de salud por tema: reglas explícitas y auditables sobre la ficha de analyze.

Cada tema devuelve estado ∈ {bien, vigilar, alerta}, el dato clave, su corte y las reglas
en texto (lo que muestra el botón "¿por qué este semáforo?" del dashboard).
"""
from __future__ import annotations

from typing import Any

ORDEN = {"bien": 0, "vigilar": 1, "alerta": 2}


def _peor(*estados: str) -> str:
    return max(estados, key=ORDEN.__getitem__)


def _tema(clave: str, nombre: str, estado: str, valor: str, etiqueta: str, corte: str,
          frase: str, reglas: list[str], serie: str) -> dict[str, Any]:
    return dict(clave=clave, nombre=nombre, estado=estado, valor=valor, etiqueta=etiqueta,
                corte=corte, frase=frase, reglas=reglas, serie=serie)


def calidad(f: dict[str, Any]) -> tuple[str, str]:
    """¿El crecimiento lo empuja la demanda privada o el gasto público? Devuelve (estado, motivo)."""
    pub, priv = f["demanda_publica_aa"], f["demanda_privada_aa"]
    ex4, ext = f["exceso_publico"], f["exceso_publico_trim"]
    base = f"gasto público {pub:+.1f}% vs demanda privada {priv:+.1f}% a/a"
    if f["cont_privada_4t"] < 0:
        return "alerta", f"la demanda privada interna se contrae (4 trim.); {base}."
    if ex4 > 0.5:
        return "alerta", f"el gasto público sostiene el crecimiento (exceso {ex4:+.2f} pp, 4 trim.); {base}."
    if ex4 > 0.25:
        return "vigilar", f"el gasto público aporta más que su peso (exceso {ex4:+.2f} pp, 4 trim.); {base}."
    if ext > 0.25 and pub > 2 * max(priv, 0):
        return "vigilar", (f"en el último trimestre el gasto público empuja de más (exceso {ext:+.2f} pp); "
                           f"{base}.")
    return "bien", f"lo empuja la demanda privada; {base}."


def temas(f: dict[str, Any]) -> list[dict[str, Any]]:
    p = f["per"]
    out = []

    # Crecimiento = peor de (nivel del PIB, calidad: ¿lo empuja el sector privado o el gasto público?)
    g = f["pib_var_aa"]
    e_nivel = "bien" if g >= 2 else "vigilar" if g >= 0 else "alerta"
    e_cal, motivo = calidad(f)
    out.append(_tema(
        "crecimiento", "Crecimiento", _peor(e_nivel, e_cal), f"{g:+.1f}%", "PIB real a/a", p["pib"],
        f"La economía {'crece' if g > 0 else 'se contrae'} {abs(g):.1f}% anual. Calidad "
        f"({p['calidad']}): {motivo}",
        ["nivel — bien: PIB real ≥ 2 % a/a · vigilar: 0–2 % · alerta: < 0 %",
         "calidad — alerta: la demanda privada interna se contrae (prom. 4 trim.) o el sector público "
         "aporta > 0.5 pp por encima de su peso (prom. 4 trim.)",
         "calidad — vigilar: exceso público > 0.25 pp (prom. 4 trim.), o en el último trimestre "
         "exceso > 0.25 pp con gasto público creciendo a más del doble que el privado",
         "estado = el peor de nivel y calidad",
         "exceso público = aporte público al crecimiento − (su peso en la demanda interna × aporte "
         "interno total); público = consumo de gobierno + inversión pública"],
        "pib_var"))

    # Precios
    inf, gap = f["inflacion_aa"], abs(f["inflacion_aa"] - 3)
    est = "bien" if gap <= 0.5 else "vigilar" if gap <= 1.5 else "alerta"
    out.append(_tema(
        "precios", "Precios", est, f"{inf:.2f}%", "Inflación a/a", p["inflacion"],
        f"Inflación {inf:.1f}% vs meta de 3%; subyacente {f['inflacion_sub_aa']:.1f}%.",
        ["bien: a ≤ 0.5 pp de la meta (3 %)", "vigilar: a ≤ 1.5 pp (rango 2–4 % ± 0.5)",
         "alerta: a más de 1.5 pp"],
        "inflacion"))

    # Empleo: cantidad Y calidad (la desocupación OIT sola engaña en México)
    d, rem, smg = f["td_inegi_12m"], f["remuneracion_real_var_12m"], f["smg_real_var_12m"]
    til, dtil, dsub = f["til1"], f["til1_d12"], f["subocupacion_d12"]
    def _cambio(x: float) -> str:
        return "bien" if x <= 0 else "vigilar" if x <= 0.5 else "alerta"
    e_d = "bien" if d <= 3.5 else "vigilar" if d <= 4.5 else "alerta"
    e_r = "bien" if rem > 0 else "vigilar" if rem > -2 else "alerta"
    out.append(_tema(
        "empleo", "Empleo", _peor(e_d, e_r, _cambio(dtil), _cambio(dsub)), f"{til:.1f}%",
        "Informalidad laboral", p["empleo"],
        f"Informalidad {til:.1f}% de los ocupados ({dtil:+.2f} pp en un año, prom. 12 m); subocupación "
        f"{f['subocupacion']:.1f}% ({dsub:+.2f} pp); desocupación oficial {f['desocupacion']:.1f}%. "
        f"Remuneraciones reales {rem:+.1f}%.",
        ["informalidad (prom. 12 m vs 12 m previos) — bien ≤ 0 pp · vigilar ≤ +0.5 pp · alerta > +0.5 pp",
         "subocupación — mismos umbrales",
         "desocupación OIT (prom. 12 m) — bien ≤ 3.5 % · vigilar ≤ 4.5 % · alerta > 4.5 %",
         "remuneraciones reales 12 m — bien > 0 % · vigilar > −2 % · alerta ≤ −2 %",
         "estado = el peor de los cuatro",
         "la desocupación OIT es baja en México porque sin seguro de desempleo la gente pasa a la "
         "informalidad o deja de buscar: no se compara con la de países como Japón",
         "condiciones críticas (TCCO) no entra: sube mecánicamente cuando sube el salario mínimo"],
        "til1"))

    # Finanzas públicas
    rfsp, deuda, dr = f["rfsp_pib"], f["deuda_pib"], f["deuda_real_aa"]
    e_r = "bien" if rfsp <= 3 else "vigilar" if rfsp <= 5 else "alerta"
    e_d = "bien" if dr <= f["pib_var_aa"] else "vigilar" if deuda < 55 else "alerta"
    out.append(_tema(
        "fiscal", "Finanzas públicas", _peor(e_r, e_d), f"{rfsp:.1f}%", "Déficit amplio (RFSP) % PIB",
        p["rfsp"],
        f"Déficit amplio {rfsp:.1f}% del PIB; deuda neta {deuda:.1f}% del PIB y creciendo "
        f"{dr:+.1f}% real ({'más' if dr > f['pib_var_aa'] else 'menos'} que el PIB).",
        ["RFSP 12 m — bien ≤ 3 % del PIB, vigilar ≤ 5 %, alerta > 5 %",
         "deuda — bien si crece en términos reales ≤ PIB real; si no: vigilar con deuda/PIB < 55 %, "
         "alerta ≥ 55 %",
         "estado = el peor de los dos"],
        "rfsp"))

    # Sector externo
    mr = f["meses_reservas"]
    est = "bien" if mr >= 3 else "vigilar" if mr >= 2 else "alerta"
    out.append(_tema(
        "externo", "Sector externo", est, f"{mr:.1f}", "Meses de importación en reservas", p["reservas"],
        f"Reservas por {f['reservas_mdd'] / 1000:,.0f} mil mdd ({mr:.1f} meses de importación); "
        f"remesas 12 m {f['remesas_12m'] / 1000:,.1f} mil mdd.",
        ["bien: reservas ≥ 3 meses de importación (umbral clásico de suficiencia)",
         "vigilar: 2–3 meses", "alerta: < 2 meses"],
        "reservas"))

    # Bienestar
    pc = f["pib_pc_var"]
    est = "bien" if pc >= 1 else "vigilar" if pc >= 0 else "alerta"
    out.append(_tema(
        "bienestar", "Bienestar", est, f"{pc:+.2f}%", f"PIB per cápita real {p['anual']}", p["anual"],
        f"El ingreso por persona {'subió' if pc > 0 else 'bajó'} {abs(pc):.2f}% en {p['anual']} "
        f"(último año completo).",
        ["bien: PIB per cápita real ≥ 1 % anual", "vigilar: entre 0 y 1 %", "alerta: < 0 % (cae)"],
        "pib_percapita"))
    return out


def veredicto(ts: list[dict[str, Any]]) -> dict[str, Any]:
    por = {e: [t["nombre"] for t in ts if t["estado"] == e] for e in ORDEN}
    n_al, n_vi = len(por["alerta"]), len(por["vigilar"])
    if n_al >= 3:
        estado, titular = "alerta", "La economía muestra señales de deterioro en varios frentes"
    elif n_al + n_vi >= 3:
        estado, titular = "vigilar", "La economía avanza, pero con frentes que vigilar"
    else:
        estado, titular = "bien", "La economía va en buen estado general"
    partes = []
    if por["bien"]:
        partes.append(f"En verde: {', '.join(por['bien'])}.")
    if por["vigilar"]:
        partes.append(f"Por vigilar: {', '.join(por['vigilar'])}.")
    if por["alerta"]:
        partes.append(f"En alerta: {', '.join(por['alerta'])}.")
    return dict(estado=estado, titular=titular, detalle=" ".join(partes),
                regla="alerta si ≥ 3 temas en alerta; vigilar si ≥ 3 temas en vigilar o alerta; "
                      "si no, bien")
