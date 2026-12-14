"""Diseño A — exposición territorial por canal.

La serie temporal nacional sigue siendo temporal; el índice territorial (corte 2020,
NO es serie) solo define CUÁNTO LLEGA cada choque a cada municipio ("alcance", 0–1).

Canal           choque nacional (mensual)              alcance municipal
--------------  -------------------------------------  -------------------------------------
Inflación       inflación a/a − meta 3 %               1 − IIF/100 (sin instrumentos que
                                                       protejan el ahorro)
Salario mínimo  SMG real, var. 12 m                    IUF/100 (empleo formal / nómina
                                                       bancarizada: donde el SMG sí se cobra)
Remesas         remesas reales (MXN) 12 m, var. a/a    icarencias/100 (PROXY de dependencia:
                                                       no hay remesas municipales en el panel)
Crédito/tasa    tasa real − neutral (2.7 %)            IAF/100 (donde hay banca, la tasa
                                                       se transmite)

Choque estandarizado y orientado: z = signo · (choque − neutral) / σ(2005–hoy), con
z > 0 = ADVERSO para el hogar. Impacto territorial = z · alcance (en σ).

Limitación: IIF/IAF/IUF se correlacionan ~0.97 y −0.75 con carencias; el mapa es casi
unidimensional (inclusión ↔ marginación). Lo que cambia entre canales es el SIGNO y la
intensidad del choque, y si el canal llega a los incluidos (crédito, salario) o a los
excluidos (inflación, remesas).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import pandas as pd

DESDE = "2005-01"          # historia para σ: posterior a la estabilización inflacionaria
TASA_NEUTRAL = 2.7         # punto medio del rango de tasa real neutral estimado por Banxico


def _remesas_reales_aa(m: pd.DataFrame) -> pd.Series:
    real = (m["remesas_mdp"] / m["inpc"]).rolling(12, min_periods=12).sum()
    return real.pct_change(12, fill_method=None) * 100


@dataclass(frozen=True)
class Canal:
    clave: str
    nombre: str
    unidad: str
    choque: Callable[[pd.DataFrame], pd.Series]
    neutral: float
    signo: int                     # +1: subir es adverso; −1: subir es favorable
    alcance: Callable[[pd.DataFrame], pd.Series]
    alcance_txt: str


CANALES: list[Canal] = [
    Canal("inflacion", "Inflación", "pp sobre meta",
          lambda m: m["inflacion_aa"] - 3.0, 0.0, +1,
          lambda d: 1 - d["IIF"] / 100, "1 − IIF: sin cobertura financiera"),
    Canal("salario", "Salario mínimo real", "% a/a",
          lambda m: m["smg_real"].pct_change(12, fill_method=None) * 100, 0.0, -1,
          lambda d: d["IUF"] / 100, "IUF: empleo formal"),
    Canal("remesas", "Remesas reales", "% a/a",
          _remesas_reales_aa, 0.0, -1,
          lambda d: d["icarencias"] / 100, "carencias (proxy de dependencia)"),
    Canal("credito", "Crédito / tasa real", "pp sobre neutral",
          lambda m: m["tasa_real"] - TASA_NEUTRAL, 0.0, +1,
          lambda d: d["IAF"] / 100, "IAF: acceso a banca"),
]


def choques(m: pd.DataFrame) -> pd.DataFrame:
    """Choque crudo y z orientado (z>0 adverso) por canal, mensual."""
    out = {}
    for c in CANALES:
        s = c.choque(m).astype(float)
        sd = s.loc[DESDE:].std()
        out[c.clave] = s
        out[f"z_{c.clave}"] = c.signo * (s - c.neutral) / sd
    return pd.DataFrame(out)


def alcance_municipal(geo: pd.DataFrame) -> pd.DataFrame:
    a = geo[["cvegeo", "Estado", "Municipio", "Poblacion"]].copy()
    for c in CANALES:
        a[c.clave] = c.alcance(geo).clip(0, 1)
    return a


def _pond(g: pd.DataFrame, col: str) -> float:
    return float((g[col] * g["Poblacion"]).sum() / g["Poblacion"].sum())


def impacto_estatal(alc: pd.DataFrame, z_hoy: dict[str, float]) -> pd.DataFrame:
    """Alcance estatal (ponderado por población) e impacto = z_hoy · alcance."""
    claves = [c.clave for c in CANALES]
    est = alc.groupby("Estado").apply(
        lambda g: pd.Series({k: _pond(g, k) for k in claves}), include_groups=False)
    for k in claves:
        est[f"imp_{k}"] = est[k] * z_hoy[k]
    est["imp_total"] = est[[f"imp_{k}" for k in claves]].sum(axis=1)
    est["poblacion_mill"] = alc.groupby("Estado")["Poblacion"].sum() / 1e6
    return est.sort_values("imp_total", ascending=False)


def resumen(m: pd.DataFrame, geo: pd.DataFrame) -> dict[str, object]:
    ch = choques(m)
    alc = alcance_municipal(geo)
    canales = {}
    z_hoy = {}
    for c in CANALES:
        s = ch[c.clave].dropna()
        per = s.index[-1]
        z = float(ch[f"z_{c.clave}"].loc[per])
        z_hoy[c.clave] = z
        umbral = alc[c.clave].quantile(2 / 3)          # tercil superior de municipios
        alto = alc[alc[c.clave] >= umbral]
        canales[c.clave] = dict(
            canal=c, valor=float(s.iloc[-1]), periodo=per, z=z,
            umbral=float(umbral), n_alto=len(alto), pob_alto=float(alto["Poblacion"].sum() / 1e6),
            alcance_medio=_pond(alc, c.clave),
        )
    usd = m["remesas"].rolling(12, min_periods=12).sum().pct_change(12, fill_method=None) * 100
    canales["remesas"]["usd_aa"] = float(usd.dropna().iloc[-1])
    est = impacto_estatal(alc, z_hoy)
    for k, v in canales.items():
        v["top_estados"] = list(est.sort_values(f"imp_{k}", ascending=v["z"] < 0).index[:3])
    return dict(choques=ch, alcance=alc, estatal=est, canales=canales)


def _lectura(z: float) -> str:
    if abs(z) < 0.25:
        return "neutral"
    intensidad = "fuerte" if abs(z) >= 1 else "moderado"
    return f"adverso {intensidad}" if z > 0 else f"favorable {intensidad}"


def _mes(p: pd.Period) -> str:
    return f"{'ene feb mar abr may jun jul ago sep oct nov dic'.split()[p.month - 1]} {p.year}"


def texto(res: dict[str, object]) -> str:
    lineas = ["Exposición territorial por canal (diseño A). El índice territorial es una foto "
              "de 2020: no cambia en el tiempo; define cuánto llega a cada municipio el choque "
              "nacional de hoy. z = choque estandarizado vs su historia 2005–hoy (z>0 = adverso).", ""]
    for v in res["canales"].values():
        c: Canal = v["canal"]
        dir_estados = "más golpeados" if v["z"] > 0.25 else "más beneficiados" if v["z"] < -0.25 else "más expuestos"
        lineas.append(
            f"· {c.nombre}: {v['valor']:+.1f} {c.unidad} ({_mes(v['periodo'])}), z = {v['z']:+.2f} → "
            f"{_lectura(v['z'])}. Alcance [{c.alcance_txt}]: medio nacional {v['alcance_medio']:.2f}; "
            f"tercil alto = {v['n_alto']} municipios con {v['pob_alto']:.1f} M personas. "
            f"Estados {dir_estados}: {', '.join(v['top_estados'])}.")
        if "usd_aa" in v:
            lineas.append(f"    (en dólares las remesas van {v['usd_aa']:+.1f} % a/a; la apreciación del peso "
                          f"y la inflación las convierten en {v['valor']:+.1f} % de poder de compra)")
    est = res["estatal"]
    signo = ("todos los estados quedan con balance neto favorable" if (est["imp_total"] < 0).all()
             else "todos los estados quedan con balance neto adverso" if (est["imp_total"] > 0).all()
             else "el balance neto cambia de signo entre estados")
    top, fin = est.iloc[0], est.iloc[-1]
    lineas += ["",
               f"Balance neto (suma simple de impactos, σ; orientativo): {signo}. Menos favorecido: "
               f"{est.index[0]} ({top['imp_total']:+.2f}); más favorecido: {est.index[-1]} "
               f"({fin['imp_total']:+.2f}). La coyuntura favorable (salario real) llega sobre todo a "
               f"los territorios incluidos; las presiones (inflación, remesas) caen en los excluidos.",
               "Ojo: IIF/IAF/IUF se correlacionan ~0.97 (y −0.75 con carencias): el mapa es casi "
               "una sola dimensión (inclusión ↔ marginación). Lo que distingue a los canales es si el "
               "choque llega a los incluidos (crédito, salario formal) o a los excluidos (inflación, "
               "remesas). El alcance es un índice RELATIVO (0–1), no una proporción de población "
               "(p. ej. IUF 0.80 no significa 80 % de empleo formal). Remesas usa carencias como "
               "proxy: falta la serie estatal de Banxico."]
    return "\n".join(lineas)
