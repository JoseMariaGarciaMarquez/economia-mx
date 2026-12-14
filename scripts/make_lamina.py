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


def _kpi(ax, x, y, w, h, label, value, color=AZUL):
    box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.003,rounding_size=0.008",
                         linewidth=1.1, edgecolor="#d9e0e8", facecolor="white")
    ax.add_patch(box)
    ax.text(x + w / 2, y + h - 0.030, label, fontsize=8.2, ha="center",
            color=GRIS, va="top", linespacing=1.25)
    ax.text(x + w / 2, y + h * 0.24, value, fontsize=16, ha="center",
            color=color, fontweight="bold")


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
    ax.add_patch(FancyBboxPatch((0, 0.945), 1.0, 0.055, boxstyle="round,pad=0.0",
                                facecolor=AZUL, edgecolor="none"))
    ax.text(0.03, 0.970, "Coyuntura de la economía mexicana", color="white",
            fontsize=23, fontweight="bold", va="center")
    ax.text(0.03, 0.949, "Panel 1990–hoy · datos públicos: Banxico (SIE) · INEGI · FRED/OECD · Banco Mundial",
            color="#cfe0f2", fontsize=9.5, va="center")
    ax.text(0.97, 0.958, f"Corte: {ficha['q_ult']} · emisión {date.today():%d/%m/%Y}",
            color="#e8f0fa", fontsize=11, ha="right", va="center")

    # Indicadores clave
    kpis = [
        ("Crecimiento real", f"{ficha['pib_var_aa']:.1f}%", AZUL),
        ("Inflación (a/a)", f"{ficha['inflacion_aa']:.2f}%", AZUL),
        ("Tasa real", f"+{ficha['tasa_real']:.1f}%", NARANJA),
        ("Desocupación", f"{ficha['desocupacion']:.2f}%", VERDE),
        ("Deuda neta / PIB", f"{ficha['deuda_pib']:.1f}%", ROJO),
        ("RFSP (12m, % PIB)", f"{ficha['rfsp_pib']:.1f}%", ROJO),
        ("Inversión privada", f"{ficha['inv_privada_aa']:+.1f}%", AZUL),
        ("Inversión pública", f"{ficha['inv_publica_aa']:+.1f}%", NARANJA),
    ]
    n = len(kpis)
    w, gap, x0, h = 0.117, 0.0045, 0.02, 0.08
    y0 = 0.862
    for i, (lab, val, col) in enumerate(kpis):
        _kpi(ax, x0 + i * (w + gap), y0, w, h, lab, val, col)

    # Fila principal de gráficas (banda 0.545–0.855)
    _fila_charts(fig, ax, yc=0.696, cw=0.31,
                 imgs=[("pib_var.png", "Actividad y brecha"),
                       ("deuda.png", "Deuda pública: nivel y externa"),
                       ("fiscal.png", "Balance fiscal e inversión")])

    # Fila de contexto (banda 0.310–0.538) para usar todo el alto del lienzo
    _fila_charts(fig, ax, yc=0.42, cw=0.22,
                 imgs=[("inflacion.png", "Precios e inflación"),
                       ("empleo.png", "Mercado laboral"),
                       ("externo.png", "Sector externo")])

    # Banda inferior: fase del ciclo + lo importante (0.07–0.26)
    box_y, box_h = 0.07, 0.19
    _caja(ax, 0.02, box_y, 0.45, box_h, "Fase del ciclo (lectura austriaca-lite)",
          _env(fase, 0.43), AZUL)

    # Lo importante
    ratio = ficha['inv_publica_aa'] / ficha['inv_privada_aa'] if ficha['inv_privada_aa'] else 0
    bullets = [
        f"• Sin crisis de colapso: inflación {ficha['inflacion_aa']:.1f}% y sector externo holgado.",
        f"• Estancamiento de fondo: PIB per cápita +{ficha.get('pib_var_anual', 0):.2f}% anual: bienestar casi plano.",
        f"• La expansión es fiscal: RFSP {ficha['rfsp_pib']:.1f}% del PIB y la inversión pública "
        f"(+{ficha['inv_publica_aa']:.1f}%) crece ~{ratio:.1f}x la privada (+{ficha['inv_privada_aa']:.1f}%).",
        f"• Deuda real +{ficha['deuda_real_aa']:.1f}% > PIB real: si no se consolida el gasto, "
        f"la fragilidad fiscal gesta la próxima crisis.",
    ]
    _caja(ax, 0.495, box_y, 0.485, box_h, "Lo importante (con datos del panel)",
          [ln for b in bullets for ln in _env(b, 0.46)], NARANJA)

    # Pie
    ax.text(0.02, 0.028, "Economía-MX · outputs/lamina_coyuntura.png · SIE Banxico (PIB, INPC, SMG, remesas, "
            "balanza, reservas, M2, deuda SG193/194/195, RFSP SG589, FBKF SR17500/501), ENOE/OECD (FRED), WDI. "
            "Derivados propios. No es consejo de inversión.",
            fontsize=8.4, color="#8a99a8")

    fig.savefig(out, dpi=100)
    plt.close(fig)
    print(f"Lámina: {out}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Lámina infográfica de coyuntura")
    p.add_argument("--output", default=str(config.OUT_CHARTS.parent / "lamina_coyuntura.png"))
    main(Path(p.parse_args().output))