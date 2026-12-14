"""Genera una lámina infográfica (16:9) de la coyuntura para exponer.

Uso:
    python scripts/make_lamina.py [--output outputs/lamina_coyuntura.png]

Embebe gráficas ya generadas por main.py (pib_var, deuda, fiscal) con el
resumen de indicadores y la lectura de fase del ciclo.
"""
from __future__ import annotations

import argparse
import sys
import textwrap
from datetime import date
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

import analyze
import build
import config
import derive
import report
import semaforo

AZUL = report.AZUL
GRIS = report.GRIS
ROJO = report.COLROJO
VERDE = report.VERDE
NARANJA = report.NARANJA

FIG_W, FIG_H = 19.2, 10.8  # 16:9 @100dpi -> 1920x1080


def _env(texto: str, ancho_frac: float, fs: float = 9.2) -> list[str]:
    """Envuelve texto al ancho útil real (ancho_frac de figura * 19.2 in a ~14 car/in)."""
    usable_in = max((ancho_frac - 0.028) * FIG_W, 3.0)
    chars = max(int(usable_in * 14 * (9.2 / fs)), 20)
    return textwrap.wrap(texto, width=chars) or [""]


def _caja(ax, x, y, w, h, titulo, lineas, color_borde=AZUL, fs=9.2, paso=None):
    box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.004,rounding_size=0.006",
                         linewidth=1.4, edgecolor=color_borde, facecolor="white")
    ax.add_patch(box)
    ax.text(x + 0.012, y + h - 0.026, titulo, fontsize=fs + 1.6, fontweight="bold",
            color=color_borde, va="top")
    paso = paso or (0.021 if fs <= 9.2 else 0.024)
    for i, s in enumerate(lineas):
        ax.text(x + 0.014, y + h - 0.048 - i * paso, s, fontsize=fs,
                color="#1c2733", va="top", linespacing=1.2)


def _kpi(ax, x, y, w, h, label, value, color=AZUL, corte=""):
    box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.003,rounding_size=0.008",
                         linewidth=1.1, edgecolor="#d9e0e8", facecolor="white")
    ax.add_patch(box)
    ax.text(x + w / 2, y + h - 0.010, label, fontsize=8.2, ha="center",
            color=GRIS, va="top", linespacing=1.25)
    ax.text(x + w / 2, y + 0.024, value, fontsize=16, ha="center",
            color=color, fontweight="bold")
    if corte:
        ax.text(x + w / 2, y + 0.008, corte, fontsize=7.4, ha="center", color="#9aa8b6")


def _fila_charts(fig, ax, yc, cw, imgs):
    """Una fila de gráficas embebidas centradas, sin distorsión (aspecto nativo)."""
    ch = cw * FIG_W / FIG_H / 1.956
    xi = (1 - (len(imgs) * cw + (len(imgs) - 1) * 0.014)) / 2
    for i, (nom, tit) in enumerate(imgs):
        x = xi + i * (cw + 0.014)
        box = FancyBboxPatch((x, yc - ch / 2 - 0.010), cw, ch + 0.028,
                             boxstyle="round,pad=0.003", linewidth=1.1,
                             edgecolor="#d9e0e8", facecolor="white")
        ax.add_patch(box)
        ruta = config.OUT_CHARTS / nom
        if ruta.exists():
            iz = fig.add_axes([x, yc - ch / 2, cw, ch])
            iz.axis("off")
            iz.imshow(plt.imread(ruta), aspect="auto")
        ax.text(x + cw / 2, yc + ch / 2 + 0.004, tit, fontsize=10.5, ha="center", color=GRIS)


def _criterios(f: dict) -> list[str]:
    """Umbrales que usa analyze.fase_ciclo, con el valor actual: la lectura es auditable."""
    def ok(c: bool) -> str:
        return "sí" if c else "no"
    return [
        f"Criterios: crecimiento > 1 %: {ok(f['pib_var_aa'] > 1)} ({f['pib_var_aa']:+.1f} %) · "
        f"brecha > 0.5 %: {ok(f['brecha'] > 0.5)} ({f['brecha']:+.1f} %{', prov.' if f['brecha_prov'] else ''}) · "
        f"M2 real > 5 %: {ok(f['m2_real_aa'] > 5)} ({f['m2_real_aa']:+.1f} %) · "
        f"tasa real < 0.5 %: {ok(f['tasa_real'] < 0.5)} ({f['tasa_real']:+.1f} %).",
        "Boom de crédito = los cuatro en «sí». Con tasa real alta y M2 moderado, "
        "el crecimiento no se apoya en dinero barato.",
    ]


def _bullets(f: dict) -> list[str]:
    """Viñetas que se redactan según el dato (no afirmaciones fijas)."""
    p = f["per"]
    out = []
    # Actividad vs bienestar de fondo
    fondo = ("bienestar estancado" if f["pib_pc_var"] < 0.5 else "bienestar al alza")
    out.append(f"• Actividad: PIB {f['pib_var_aa']:+.1f}% a/a en {p['pib']}, pero {p['anual']} cerró con "
               f"PIB {f['pib_var_anual']:+.2f}% y per cápita {f['pib_pc_var']:+.2f}%: {fondo}.")
    e_cal, motivo = semaforo.calidad(f)
    out.append(f"• Calidad del crecimiento ({p['calidad']}, {e_cal}): {motivo}")
    # Precios y postura monetaria
    rango = "dentro" if 2 <= f["inflacion_aa"] <= 4 else "fuera"
    postura = ("restrictiva" if f["tasa_real"] > 1.5 else "laxa" if f["tasa_real"] < 0.5 else "neutral")
    out.append(f"• Precios: inflación {f['inflacion_aa']:.2f}% ({p['inflacion']}), {rango} del rango 2–4% "
               f"de Banxico; tasa real {f['tasa_real']:+.1f}%: postura {postura}.")
    # Fiscal e inversión
    if f["inv_privada_aa"] > 0 and f["inv_publica_aa"] > f["inv_privada_aa"]:
        inv = (f"la inversión pública (+{f['inv_publica_aa']:.1f}%) crece "
               f"~{f['inv_publica_aa'] / f['inv_privada_aa']:.1f}x la privada (+{f['inv_privada_aa']:.1f}%)")
    else:
        inv = (f"inversión privada {f['inv_privada_aa']:+.1f}% vs pública {f['inv_publica_aa']:+.1f}%")
    out.append(f"• Fiscal: RFSP {f['rfsp_pib']:.1f}% del PIB ({p['rfsp']}); {inv} ({p['demanda']}).")
    # Deuda vs crecimiento
    if f["deuda_real_aa"] > f["pib_var_aa"]:
        out.append(f"• Deuda real {f['deuda_real_aa']:+.1f}% > PIB real {f['pib_var_aa']:+.1f}%: la razón "
                   f"deuda/PIB ({f['deuda_pib']:.1f}%) sigue subiendo; sin consolidar, crece la fragilidad.")
    else:
        out.append(f"• Deuda real {f['deuda_real_aa']:+.1f}% ≤ PIB real {f['pib_var_aa']:+.1f}%: la razón "
                   f"deuda/PIB ({f['deuda_pib']:.1f}%) tiende a estabilizarse.")
    # Externo y laboral
    holgura = "holgado" if f["meses_reservas"] >= 3 else "ajustado"
    out.append(f"• Externo {holgura}: reservas {f['meses_reservas']:.1f} meses de importación; remesas 12m "
               f"{f['remesas_12m'] / 1000:,.1f} mil mdd.")
    return out


def main(out: Path) -> None:
    datos = derive.derive(build.load())
    m, q = datos["monthly"], datos["quarterly"]
    ficha = analyze.ficha(datos)
    fase = analyze.fase_ciclo(ficha)

    fig = plt.figure(figsize=(FIG_W, FIG_H), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_facecolor("#f4f6f8")
    ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    ax.axis("off")
    fig.patch.set_facecolor("#f4f6f8")

    # Cabecera
    ax.add_patch(FancyBboxPatch((0, 0.938), 1.0, 0.062, boxstyle="round,pad=0.0",
                                facecolor=AZUL, edgecolor="none"))
    ax.text(0.03, 0.976, "Coyuntura de la economía mexicana", color="white",
            fontsize=23, fontweight="bold", va="center")
    ax.text(0.03, 0.950, "Panel 1990–hoy · datos públicos: Banxico (SIE) · INEGI · FRED/OECD · Banco Mundial",
            color="#cfe0f2", fontsize=9.5, va="center")
    ax.text(0.97, 0.966, f"PIB a {ficha['q_ult']} · emisión {date.today():%d/%m/%Y}",
            color="#e8f0fa", fontsize=11, ha="right", va="center")
    ax.text(0.97, 0.950, "cada indicador lleva su fecha de corte",
            color="#cfe0f2", fontsize=8.5, ha="right", va="center")

    # Indicadores clave
    per = ficha["per"]
    kpis = [
        ("Crecimiento real (a/a)", f"{ficha['pib_var_aa']:.1f}%", AZUL, per["pib"]),
        ("Inflación (a/a)", f"{ficha['inflacion_aa']:.2f}%", AZUL, per["inflacion"]),
        ("Tasa real", f"{ficha['tasa_real']:+.1f}%", NARANJA, per["tasa"]),
        ("Informalidad laboral", f"{ficha['til1']:.1f}%", NARANJA, per["empleo"]),
        ("Deuda neta / PIB", f"{ficha['deuda_pib']:.1f}%", ROJO, per["deuda_q"]),
        ("RFSP (12m, % PIB)", f"{ficha['rfsp_pib']:.1f}%", ROJO, per["rfsp"]),
        ("Inversión privada (a/a)", f"{ficha['inv_privada_aa']:+.1f}%", AZUL, per["demanda"]),
        ("Inversión pública (a/a)", f"{ficha['inv_publica_aa']:+.1f}%", NARANJA, per["demanda"]),
    ]
    n = len(kpis)
    w, gap, x0, h = 0.117, 0.0045, 0.02, 0.074
    y0 = 0.857
    for i, (lab, val, col, cor) in enumerate(kpis):
        _kpi(ax, x0 + i * (w + gap), y0, w, h, lab, val, col, cor)

    # Fila principal de gráficas (banda 0.537–0.847)
    _fila_charts(fig, ax, yc=0.688, cw=0.31,
                 imgs=[("pib_var.png", "Actividad y brecha"),
                       ("deuda.png", "Deuda pública: nivel y externa"),
                       ("fiscal.png", "Balance fiscal e inversión")])

    # Fila de contexto (banda 0.298–0.526)
    _fila_charts(fig, ax, yc=0.408, cw=0.22,
                 imgs=[("inflacion.png", "Precios e inflación"),
                       ("empleo.png", "Mercado laboral"),
                       ("externo.png", "Sector externo")])

    # Banda inferior: fase del ciclo + lo importante (0.07–0.275)
    box_y, box_h = 0.07, 0.205
    _caja(ax, 0.02, box_y, 0.45, box_h, "Fase del ciclo (lectura austriaca-lite)",
          [ln for b in [fase, ""] + _criterios(ficha) for ln in _env(b, 0.43)], AZUL)
    _caja(ax, 0.495, box_y, 0.485, box_h, "Lo importante (con datos del panel)",
          [ln for b in _bullets(ficha) for ln in _env(b, 0.46)], NARANJA)

    # Pie
    ax.text(0.02, 0.028, "Economía-MX · outputs/lamina_coyuntura.png · SIE Banxico (PIB, INPC, SMG, remesas, "
            "balanza, reservas, M2, deuda SG193/194/195, RFSP SG589, FBKF SR17500/501), ENOE (INEGI), FRED, WDI. "
            "Derivados propios. No es consejo de inversión.",
            fontsize=8.4, color="#8a99a8")

    fig.savefig(out, dpi=100)
    plt.close(fig)
    print(f"Lámina: {out}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Lámina infográfica de coyuntura")
    p.add_argument("--output", default=str(config.OUT_CHARTS.parent / "lamina_coyuntura.png"))
    main(Path(p.parse_args().output))