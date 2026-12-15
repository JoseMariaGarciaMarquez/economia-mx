"""Exporta todo lo que necesita el dashboard web (web/) a un único data.json.

Estructura:
  meta        emisión, corte del PIB, fuentes
  veredicto   ¿cómo va la economía? (semaforo.veredicto)
  temas       6 tarjetas con estado, dato, corte, reglas y serie de la minigráfica
  series      id -> {nombre, unidad, datos: [[fecha ISO, valor], ...]}
  graficas    tema -> lista de gráficas (qué series, tipo, línea de referencia, nota)
  territorio  diseño A: canales y tabla estatal de alcance/impacto
"""
from __future__ import annotations

import json
import math
from datetime import date
from pathlib import Path
from typing import Any

import pandas as pd

import exposicion
import contexto
import semaforo

RUTA = Path(__file__).resolve().parent.parent / "web" / "src" / "data.json"


def _serie(s: pd.Series, nombre: str, unidad: str) -> dict[str, Any]:
    s = s.dropna()
    freq = s.index.freqstr[0] if isinstance(s.index, pd.PeriodIndex) else "M"
    idx = s.index.to_timestamp() if isinstance(s.index, pd.PeriodIndex) else s.index
    datos = [[t.strftime("%Y-%m-%d"), round(float(v), 3)] for t, v in zip(idx, s.values)
             if math.isfinite(float(v))]
    return dict(nombre=nombre, unidad=unidad, freq=freq, datos=datos)


def _g(titulo: str, series: list[str], tipo: str = "linea", nota: str = "",
       referencia: list[dict[str, Any]] | None = None, unidad: str = "",
       bandas: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    return dict(titulo=titulo, series=series, tipo=tipo, nota=nota,
                referencia=referencia or [], unidad=unidad, bandas=bandas or [])


def _bandas_calidad(q: pd.DataFrame) -> list[dict[str, Any]]:
    """Tramos históricos en que la regla de calidad marcó vigilar/alerta (para sombrear)."""
    cols = ["demanda_publica_aa", "demanda_privada_aa", "exceso_publico", "exceso_publico_trim",
            "cont_privada_4t"]
    est = pd.Series({p: semaforo.calidad(r.to_dict())[0] for p, r in q[cols].dropna().iterrows()})
    out: list[dict[str, Any]] = []
    for p, e in est.items():
        ini, fin = p.start_time.strftime("%Y-%m-%d"), p.end_time.strftime("%Y-%m-%d")
        if out and out[-1]["estado"] == e and out[-1]["_ult"] == p - 1:
            out[-1].update(hasta=fin, _ult=p)
        else:
            out.append(dict(desde=ini, hasta=fin, estado=e, _ult=p))
    return [{k: v for k, v in b.items() if k != "_ult"} for b in out if b["estado"] != "bien"]


def construir(datos: dict[str, pd.DataFrame], ficha: dict[str, Any],
              expo: dict[str, Any]) -> dict[str, Any]:
    m, q, a = datos["monthly"], datos["quarterly"], datos["annual"]
    pct12 = lambda s: s.pct_change(12, fill_method=None) * 100  # noqa: E731

    brecha_firme = q["brecha"].where(~q["brecha_provisional"].astype(bool))
    # el tramo provisional arranca en el último punto firme para que la línea sea continua
    prov_mask = q["brecha_provisional"].astype(bool)
    if prov_mask.any() and (~prov_mask).any():
        prov_mask = prov_mask | (q.index == q.index[~prov_mask][-1])
    brecha_prov = q["brecha"].where(prov_mask)

    S = {
        # crecimiento
        "pib_var": _serie(q["pib_var_aa_ds"], "PIB real (a/a)", "%"),
        "brecha": _serie(brecha_firme, "Brecha vs tendencia", "%"),
        "brecha_prov": _serie(brecha_prov, "Brecha (provisional)", "%"),
        "cont_cons_priv": _serie(q["cont_cons_priv"], "Consumo privado", "pp"),
        "cont_cons_gob": _serie(q["cont_cons_gob"], "Gobierno", "pp"),
        "cont_fbc": _serie(q["cont_fbc"], "Inversión", "pp"),
        "cont_exportaciones_dem": _serie(q["cont_exportaciones_dem"], "Exportaciones", "pp"),
        "cont_importaciones_dem": _serie(-q["cont_importaciones_dem"], "Importaciones (restan)", "pp"),
        "inv_privada": _serie(q["inv_privada_aa"], "Inversión privada (a/a)", "%"),
        "cont_privada": _serie(q["cont_privada"], "Demanda privada interna", "pp"),
        "cont_publica": _serie(q["cont_publica"], "Gasto público", "pp"),
        "cont_externa": _serie(q["cont_externa"], "Sector externo neto", "pp"),
        "cont_resto": _serie(q["cont_resto"], "Inventarios y discrepancia", "pp"),
        "demanda_privada": _serie(q["demanda_privada_aa"], "Demanda privada interna (a/a)", "%"),
        "demanda_publica": _serie(q["demanda_publica_aa"], "Gasto público: consumo + inversión (a/a)", "%"),
        "exceso_publico": _serie(q["exceso_publico"], "Exceso público (prom. 4 trim.)", "pp"),
        "inv_publica": _serie(q["inv_publica_aa"], "Inversión pública (a/a)", "%"),
        # precios
        "inflacion": _serie(m["inflacion_aa"], "Inflación general", "%"),
        "inflacion_sub": _serie(m["inflacion_sub_aa"], "Inflación subyacente", "%"),
        "tiie28": _serie(m["tiie28"], "TIIE 28 días", "%"),
        "tasa_real": _serie(m["tasa_real"], "Tasa real", "%"),
        "tipo_cambio": _serie(m["tipo_cambio"], "Tipo de cambio", "MXN por USD"),
        # empleo
        "desocupacion": _serie(m["desocupacion"], "Desocupación (OCDE, desestacionalizada)", "%"),
        "td_inegi": _serie(m["td_inegi"], "Mensual", "%"),
        "td_inegi_12m": _serie(m["td_inegi_12m"], "Promedio 12 meses", "%"),
        "til1": _serie(m["til1"], "Mensual", "% de ocupados"),
        "til1_12m": _serie(m["til1_12m"], "Promedio 12 meses", "% de ocupados"),
        "subocupacion": _serie(m["subocupacion"], "Mensual", "% de ocupados"),
        "subocupacion_12m": _serie(m["subocupacion_12m"], "Promedio 12 meses", "% de ocupados"),
        "tcco": _serie(m["tcco"], "Mensual", "% de ocupados"),
        "tcco_12m": _serie(m["tcco_12m"], "Promedio 12 meses", "% de ocupados"),
        "smg_real": _serie(pct12(m["smg_real"]), "Salario mínimo real (a/a)", "%"),
        "remuneracion_real": _serie(pct12(m["remuneracion_real"]), "Remuneraciones reales (a/a)", "%"),
        # fiscal
        "rfsp": _serie(q["rfsp_pib"], "Déficit amplio (RFSP 12 m)", "% del PIB"),
        "deuda_interna": _serie(q["deuda_interna_pib"], "Deuda interna neta", "% del PIB"),
        "deuda_externa": _serie(q["deuda_externa_pib"], "Deuda externa neta", "% del PIB"),
        "deuda_real": _serie(m["deuda_real_aa"], "Deuda neta real (a/a)", "%"),
        # externo
        "reservas": _serie(m["meses_reservas"], "Reservas", "meses de importación"),
        "reservas_mdd": _serie(m["reservas"] / 1000, "Reserva internacional", "miles de mdd"),
        "remesas_real_var": _serie(m["remesas_real_var_12m"], "En pesos constantes", "% (12 m vs 12 m)"),
        "remesas_usd_var": _serie(m["remesas_usd_var_12m"], "En dólares", "% (12 m vs 12 m)"),
        "remesas": _serie(m["remesas"], "Remesas mensuales", "mdd"),
        "balanza": _serie(m["balanza_mdd"], "Balanza de mercancías", "mdd"),
        # bienestar
        "pib_percapita": _serie(a["pib_percapita"], "PIB per cápita real", "MXN de 2018"),
        "pib_pc_var": _serie(a["pib_percapita"].pct_change() * 100, "PIB per cápita real (var. anual)", "%"),
        "pib_anual": _serie(a["pib_var"], "PIB real (var. anual)", "%"),
    }
    for k, v in expo["canales"].items():
        c = v["canal"]
        S[f"choque_{k}"] = _serie(expo["choques"][k], c.nombre, c.unidad)

    G = {
        "crecimiento": [
            _g("Crecimiento real y brecha de producción", ["pib_var", "brecha", "brecha_prov"],
               nota="La brecha compara el PIB con su tendencia; el tramo punteado es provisional "
                    "(fin de muestra, se revisa al llegar datos).", unidad="%"),
            _g("¿Quién empuja el crecimiento?",
               ["cont_privada", "cont_publica", "cont_externa", "cont_resto"],
               tipo="barras_apiladas", unidad="pp",
               nota="Aporte al crecimiento a/a de la demanda: privada interna (consumo + inversión privada), "
                    "gasto público (consumo de gobierno + inversión pública), externo neto (exportaciones − "
                    "importaciones) y resto (inventarios y discrepancia, muy ruidoso). Suma = crecimiento."),
            _g("Gasto público vs demanda privada", ["demanda_privada", "demanda_publica"], unidad="% a/a",
               referencia=[dict(valor=0, etiqueta="")],
               nota="Crecimiento sano: lo encabeza la demanda privada. Si el gasto público crece mucho más "
                    "rápido, el crecimiento depende del déficit."),
            _g("Exceso público: ¿el gobierno aporta más de lo que pesa?", ["exceso_publico"], unidad="pp",
               referencia=[dict(valor=0.25, etiqueta="vigilar"), dict(valor=0.5, etiqueta="alerta")],
               bandas=_bandas_calidad(q),
               nota="Aporte público al crecimiento menos el que le tocaría por su peso (~14 % de la demanda "
                    "interna), promedio de 4 trimestres. Sombreado: periodos en que la regla de calidad marcó "
                    "vigilar (ámbar) o alerta (rojo), incluida la contracción de la demanda privada."),
            _g("Inversión privada vs pública", ["inv_privada", "inv_publica"], unidad="%"),
        ],
        "precios": [
            _g("Inflación y meta de Banxico", ["inflacion", "inflacion_sub"], unidad="%",
               referencia=[dict(valor=3, etiqueta="Meta 3 %"),
                           dict(desde=2, hasta=4, etiqueta="Rango 2–4 %")]),
            _g("Tasa de interés: nominal y real", ["tiie28", "tasa_real"], unidad="%",
               nota="Tasa real = TIIE menos inflación pasada."),
            _g("Tipo de cambio", ["tipo_cambio"], unidad="MXN por USD"),
        ],
        "empleo": [
            _g("Informalidad laboral (TIL1)", ["til1", "til1_12m"], unidad="% de ocupados",
               nota="Ocupados sin seguridad social o en unidades económicas no registradas. Más de la mitad "
                    "de quienes trabajan en México. Fuente: ENOE, INEGI (serie original)."),
            _g("Desocupación oficial (OIT)", ["td_inegi", "td_inegi_12m"], unidad="% de la PEA",
               nota="Definición OIT, igual a la de otros países, pero NO comparable en significado: sin seguro "
                    "de desempleo, quien pierde el trabajo pasa a la informalidad o deja de buscar. La "
                    "desocupación ampliada (+ disponibles que no buscan, ~10 %) se agregará al tener la serie."),
            _g("Subocupación", ["subocupacion", "subocupacion_12m"], unidad="% de ocupados",
               nota="Ocupados que necesitan y pueden trabajar más horas de las que su trabajo les permite."),
            _g("Condiciones críticas de ocupación (TCCO)", ["tcco", "tcco_12m"], unidad="% de ocupados",
               nota="Ojo: incluye a quien gana menos de un salario mínimo; cuando el mínimo sube mucho, la TCCO "
                    "sube mecánicamente aunque nadie gane menos. No entra al semáforo."),
            _g("Salarios reales", ["remuneracion_real", "smg_real"], unidad="% a/a",
               referencia=[dict(valor=0, etiqueta="")]),
        ],
        "fiscal": [
            _g("Déficit amplio del sector público", ["rfsp"], tipo="barras", unidad="% del PIB",
               nota="RFSP: lo que el sector público necesita financiar en 12 meses."),
            _g("Deuda neta: interna y externa", ["deuda_interna", "deuda_externa"],
               tipo="area_apilada", unidad="% del PIB",
               referencia=[dict(valor=50, etiqueta="50 % del PIB")]),
            _g("Crecimiento real de la deuda", ["deuda_real"], unidad="% a/a",
               referencia=[dict(valor=0, etiqueta="")]),
        ],
        "externo": [
            _g("Cobertura de las reservas", ["reservas"], unidad="meses de importación",
               referencia=[dict(valor=3, etiqueta="alerta"), dict(valor=4, etiqueta="bien")],
               nota="Reservas / importación mensual promedio de 12 meses. Cae si las reservas bajan o si "
                    "las importaciones suben."),
            _g("¿Bajan las reservas?", ["reservas_mdd"], unidad="miles de mdd",
               nota="En dólares la reserva está en máximos, pero plana desde inicios de 2026."),
            _g("Remesas: dólares vs poder de compra", ["remesas_usd_var", "remesas_real_var"],
               unidad="% (12 m vs 12 m previos)", referencia=[dict(valor=-5, etiqueta="vigilar (pesos)")],
               nota="En dólares apenas crecen; en pesos constantes (lo que compra el hogar receptor) caen "
                    "por el peso fuerte y la inflación. El agregado no distingue ingreso familiar de dinero "
                    "ilícito: ver contexto."),
            _g("Remesas mensuales", ["remesas"], tipo="barras", unidad="mdd por mes"),
            _g("Balanza de mercancías", ["balanza"], tipo="barras", unidad="mdd por mes"),
        ],
        "bienestar": [
            _g("Crecimiento del PIB per cápita real", ["pib_pc_var", "pib_anual"], tipo="barras",
               unidad="% anual", nota="Solo años completos. Si el per cápita crece menos que el PIB, "
                                      "el crecimiento se diluye entre más personas."),
            _g("PIB per cápita real", ["pib_percapita"], unidad="MXN de 2018 por persona"),
        ],
    }

    for tema, gs in G.items():
        for g in gs:
            g["contexto"] = contexto.para(tema, g["titulo"])
    for h in contexto.huerfanos(G):
        print(f"  ⚠ contexto sin gráfica (¿se renombró?): {h}")

    ts = semaforo.temas(ficha)
    for t in ts:
        t["spark"] = S[t["serie"]]["datos"][-24:]

    est = expo["estatal"]
    claves = list(expo["canales"])
    territorio = dict(
        canales=[dict(clave=k, nombre=v["canal"].nombre, unidad=v["canal"].unidad,
                      valor=round(v["valor"], 2), z=round(v["z"], 2),
                      corte=exposicion._mes(v["periodo"]), alcance=v["canal"].alcance_txt,
                      alcance_medio=round(v["alcance_medio"], 3), lectura=exposicion._lectura(v["z"]),
                      serie=f"choque_{k}")
                 for k, v in expo["canales"].items()],
        estados=[dict(estado=e, poblacion=round(float(r["poblacion_mill"]), 2),
                      total=round(float(r["imp_total"]), 3),
                      **{f"alc_{k}": round(float(r[k]), 3) for k in claves},
                      **{f"imp_{k}": round(float(r[f"imp_{k}"]), 3) for k in claves})
                 for e, r in est.iterrows()],
        texto=exposicion.texto(expo),
    )

    return dict(
        meta=dict(emitido=date.today().isoformat(), corte_pib=ficha["q_ult"],
                  fuentes="Banxico (SIE), INEGI (ENOE y vía Banxico), OCDE (FRED), Banco Mundial (WDI); "
                          "índice territorial de desiertos-bancarios (CNBV/CONAPO 2020); límites estatales de Natural Earth"),
        veredicto=semaforo.veredicto(ts), temas=ts, series=S, graficas=G, territorio=territorio,
    )


def exportar(datos: dict[str, pd.DataFrame], ficha: dict[str, Any], expo: dict[str, Any],
             ruta: Path = RUTA) -> Path:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(construir(datos, ficha, expo), ensure_ascii=False,
                               separators=(",", ":")), encoding="utf-8")
    return ruta
