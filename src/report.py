"""Gráficas de coyuntura (matplotlib) y ensamblado del dashboard HTML autocontenido."""
from __future__ import annotations

import base64
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd

import config

COLROJO = "#c1272d"
COLROJO_SUAVE = "#e8a2a5"
COLROJO_PASADO = "#f5d9da"
AZUL = "#1f4e79"
AZUL_SUAVE = "#9db6cf"
VERDE = "#2e7d32"
GRIS = "#666666"
NARANJA = "#e07b00"

plt.rcParams.update({
    "figure.max_open_warning": 0,
    "font.size": 10,
    "axes.edgecolor": "#cccccc",
    "axes.labelcolor": GRIS,
    "xtick.color": GRIS,
    "ytick.color": GRIS,
    "axes.titlesize": 11,
    "axes.titleweight": "bold",
})

REC = [(pd.Timestamp(a), pd.Timestamp(b)) for a, b in config.RECESIONES]


def _sombra(ax) -> None:
    for a, b in REC:
        ax.axvspan(a, b, color=COLROJO_PASADO, alpha=0.05, linewidth=0)


def _ts(s: pd.Series) -> pd.Series:
    if isinstance(s.index, pd.PeriodIndex):
        return pd.Series(s.values, index=s.index.to_timestamp())
    return s


def _fecha_eta(ax) -> None:
    loc = mdates.AutoDateLocator(maxticks=12)
    ax.xaxis.set_major_locator(loc)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))


def grafica_pib_nivel(q: pd.DataFrame, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(9, 4.6), dpi=140)
    ax.plot(_ts(q["pib_real_ds"]), color=AZUL, lw=1.6, label="PIB real desestacionalizado (MPP de 2018)")
    ax.set_ylabel("Millones de pesos de 2018")
    ax.set_title("Producto Interno Bruto real, 1993–hoy")
    _sombra(ax); _fecha_eta(ax); ax.legend(loc="upper left"); ax.grid(alpha=0.2)
    fig.tight_layout(); fig.savefig(path, dpi=140); plt.close(fig)


def grafica_pib_var(q: pd.DataFrame, path: Path) -> None:
    s = _ts(q["pib_var_aa_ds"].dropna())
    bq = q[["brecha", "brecha_provisional"]].dropna(subset=["brecha"])
    b = _ts(bq["brecha"])
    prov = bq["brecha_provisional"].astype(bool).values
    fig, ax = plt.subplots(figsize=(9, 4.6), dpi=140)
    ax.bar(s.index, s.values, width=100, color=AZUL_SUAVE, label="Crecimiento real a/a (%)", zorder=2)
    firme = ~prov
    if prov.any():  # une el tramo provisional con el último punto firme
        firme_idx = max(i for i, f in enumerate(firme) if f) if firme.any() else 0
        tramo = b.iloc[firme_idx:]
        ax.plot(tramo.index, tramo.values, color=NARANJA, lw=1.4, ls="--", zorder=3,
                label="Brecha, provisional (fin de muestra)")
    ax.plot(b.index[firme], b.values[firme], color=NARANJA, lw=1.4,
            label="Brecha vs tendencia (%)", zorder=3)
    ax.axhline(0, color=GRIS, lw=0.8)
    ax.set_title("Crecimiento real y brecha de producción (desestacionalizado)")
    ax.yaxis.grid(True, alpha=0.2); _sombra(ax); _fecha_eta(ax)
    ax.legend(loc="upper left"); fig.tight_layout(); fig.savefig(path, dpi=140); plt.close(fig)


def grafica_demanda(q: pd.DataFrame, path: Path) -> None:
    cols = ["cont_cons_priv", "cont_cons_gob", "cont_fbc",
            "cont_exportaciones_dem", "cont_importaciones_dem"]
    colores = [VERDE, GRIS, NARANJA, AZUL, COLROJO]
    etiquetas = ["Consumo privado", "Gobierno", "Inversión", "Exportaciones", "Importaciones (-)"]
    df = q[cols].dropna().tail(24)
    idx = df.index.to_timestamp() if isinstance(df.index, pd.PeriodIndex) else df.index
    fig, ax = plt.subplots(figsize=(9, 4.6), dpi=140)
    acum = pd.Series(0.0, index=idx)
    for col, c, lab in zip(cols, colores, etiquetas):
        v = pd.Series(df[col].values, index=idx)
        ax.bar(idx, v.values, bottom=acum.values, color=c, alpha=0.85,
               label=lab, width=90, zorder=2)
        acum = acum + v
    ax.axhline(0, color=GRIS, lw=0.8)
    ax.set_title("Contribución al crecimiento anual del PIB (puntos porcentuales)")
    ax.yaxis.grid(True, alpha=0.2); ax.legend(loc="lower right", fontsize=8)
    _fecha_eta(ax); fig.tight_layout(); fig.savefig(path, dpi=140); plt.close(fig)


def grafica_inflacion(m: pd.DataFrame, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(9, 4.6), dpi=140)
    ax.plot(_ts(m["inflacion_aa"]), color=AZUL, lw=1.5, label="INPC general (a/a)")
    ax.plot(_ts(m["inflacion_sub_aa"]), color=NARANJA, lw=1.5, label="INPC subyacente (a/a)")
    ax.axhline(3, color=VERDE, lw=1.2, ls="--", label="Objetivo Banxico (3%)")
    ax.axhspan(2, 4, color=COLROJO_PASADO, alpha=0.5)
    ax.set_title("Inflación anual y objetivo del banco central")
    ax.yaxis.grid(True, alpha=0.2); _sombra(ax); _fecha_eta(ax)
    ax.legend(loc="upper right"); ax.set_ylim(bottom=-1)
    fig.tight_layout(); fig.savefig(path, dpi=140); plt.close(fig)


def grafica_tasa_real(m: pd.DataFrame, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(9, 4.6), dpi=140)
    ax.plot(_ts(m["tiie28"]), color=AZUL, lw=1.4, label="TIIE a 28 días")
    ax.plot(_ts(m["tasa_real"]), color=COLROJO, lw=1.5, label="Tasa real (TIIE − inflación pasada)")
    ax.axhline(0, color=GRIS, lw=0.8)
    ax.set_title("Tasas de interés: nominal y real")
    ax.yaxis.grid(True, alpha=0.2); _sombra(ax); _fecha_eta(ax)
    ax.legend(loc="upper left"); fig.tight_layout(); fig.savefig(path, dpi=140); plt.close(fig)


def grafica_salarios(m: pd.DataFrame, path: Path) -> None:
    base = m[["smg_real", "remuneracion_real"]].dropna(how="all")
    ax = base.plot.line(figsize=(9, 4.6), color=[AZUL, NARANJA],
                        style="-", lw=1.6)
    ax.set_title("Salarios reales (índices, base distintos)")
    ax.set_ylabel("Base 2018 = 100 (remuneraciones) · Dic 2018 = 100 (SMG)")
    ax.yaxis.grid(True, alpha=0.2); _sombra(ax); _fecha_eta(ax)
    ax.legend(labels=["Salario mínimo real", "Remuneraciones medias reales"], loc="upper left")
    fig = ax.figure; fig.set_size_inches(9, 4.6); fig.tight_layout(); fig.savefig(path, dpi=140)
    plt.close(fig)


def grafica_empleo(m: pd.DataFrame, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(9, 3.6), dpi=140)
    ax.plot(_ts(m["desocupacion"]), color=AZUL, lw=1.4)
    ax.set_title("Tasa de desocupación nacional (ENOE, desestacionalizada)")
    ax.yaxis.grid(True, alpha=0.2); _sombra(ax); _fecha_eta(ax)
    fig.tight_layout(); fig.savefig(path, dpi=140); plt.close(fig)


def grafica_externo(m: pd.DataFrame, path: Path) -> None:
    b = m["balanza_mdd"].dropna()
    fig, ax = plt.subplots(figsize=(9, 4.6), dpi=140)
    ax.bar(_ts(b).index, b.values,
           color=[VERDE if v >= 0 else COLROJO for v in b.values],
           width=28, label="Balanza mercancías (mdd/mes)")
    ax.set_ylabel("mdd")
    ax2 = ax.twinx()
    ax2.plot(_ts(m["remesas"]), color=NARANJA, lw=1.5, label="Remesas (mdd/mes)")
    ax2.set_ylabel("mdd")
    ax.set_title("Comercio exterior y remesas (mensual)")
    ax.axhline(0, color=GRIS, lw=0.8)
    _sombra(ax); _fecha_eta(ax)
    h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=8)
    fig.tight_layout(); fig.savefig(path, dpi=140); plt.close(fig)


def grafica_reservas(m: pd.DataFrame, path: Path) -> None:
    r = m["reservas"].dropna()
    mr = m["meses_reservas"].dropna()
    fig, ax = plt.subplots(figsize=(9, 4.2), dpi=140)
    ax.bar(_ts(r).index, r.values / 1_000,
           color=AZUL_SUAVE, width=28, label="Reserva internacional (miles de mdd)")
    ax.set_ylabel("miles de mdd")
    ax2 = ax.twinx()
    ax2.plot(_ts(mr), color=NARANJA, lw=1.5,
             label="Cobertura (meses de importación)")
    ax2.set_ylabel("meses")
    ax.set_title("Reservas internacionales y cobertura importadora")
    _sombra(ax); _fecha_eta(ax)
    h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=8)
    fig.tight_layout(); fig.savefig(path, dpi=140); plt.close(fig)


def grafica_deuda(m: pd.DataFrame, q: pd.DataFrame, path: Path) -> None:
    """Dos paneles: composición interna/externa (% PIB) y exposición externa en USD."""
    int_ = _ts(q["deuda_interna_pib"].dropna())
    ext_ = _ts(q["deuda_externa_pib"].dropna())
    tot = _ts(q["deuda_pib"].dropna())

    fig, (ax, ax2) = plt.subplots(2, 1, figsize=(9, 7.4), dpi=140, sharex=True,
                                  gridspec_kw={"height_ratios": [1.15, 1]})

    # Panel superior: acervo neto total y su desglose como % del PIB
    idx = int_.index.union(ext_.index)
    ax.bar(int_.index, int_.values, color=AZUL_SUAVE, width=90,
           label="Deuda interna neta (% PIB)", zorder=2)
    ax.bar(ext_.index, ext_.values, bottom=int_.values, color=NARANJA, alpha=0.9, width=90,
           label="Deuda externa neta (% PIB)", zorder=2)
    ax.plot(tot.index, tot.values, color=COLROJO, lw=1.8,
            label="Deuda neta total SPF (% PIB)", zorder=3)
    ax.axhline(50, color=GRIS, lw=1.0, ls="--", alpha=0.8, label="Referencia 50%")
    ax.set_ylabel("% del PIB")
    ax.set_title("Deuda neta del sector público: nivel y composición interna/externa")
    ax.yaxis.grid(True, alpha=0.2); ax.legend(loc="upper left", fontsize=8)
    _sombra(ax)

    # Panel inferior: exposición externa en dólares y su peso en el acervo
    ext_mdd = _ts(m["deuda_externa_mdd"].dropna())
    ax2.fill_between(ext_mdd.index, ext_mdd.values, color=NARANJA, alpha=0.25, linewidth=0)
    ax2.plot(ext_mdd.index, ext_mdd.values, color=NARANJA, lw=1.6,
             label="Deuda externa neta (mdd)")
    ax2.set_ylabel("mdd")
    ax2b = ax2.twinx()
    ax2b.plot(_ts(m["deuda_ext_share_pct"]), color=AZUL, lw=1.2, ls="--",
              label="Participación externa (% acervo)")
    ax2b.set_ylabel("% del acervo")
    ax2.set_title("Exposición externa de la deuda pública (riesgo cambiario)")
    ax2.yaxis.grid(True, alpha=0.2); _sombra(ax2)
    h1, l1 = ax2.get_legend_handles_labels(); h2, l2 = ax2b.get_legend_handles_labels()
    ax2.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=8)
    _fecha_eta(ax2)

    fig.tight_layout(); fig.savefig(path, dpi=140); plt.close(fig)


def grafica_fiscal(m: pd.DataFrame, q: pd.DataFrame, path: Path) -> None:
    """Balance fiscal (RFSP) y composición pública/privada de la inversión."""
    fig, (ax, ax2) = plt.subplots(2, 1, figsize=(9, 6.6), dpi=140, sharex=True,
                                  gridspec_kw={"height_ratios": [1, 1]})

    # Panel superior: RFSP rodado de 12 meses como % del PIB (positivo = déficit)
    r = _ts(q["rfsp_pib"].dropna())
    ax.bar(r.index, r.values,
           color=[COLROJO if v > 0 else VERDE for v in r.values], width=90, zorder=2)
    ax.axhline(0, color=GRIS, lw=0.8)
    ax.set_ylabel("% del PIB")
    ax.set_title("Requerimientos financieros del sector público (RFSP, 12m rodante)")
    ax.yaxis.grid(True, alpha=0.2); _sombra(ax)

    # Panel inferior: dinámica de la inversión pública vs privada y peso público
    priv = _ts(q["inv_privada_aa"].dropna())
    publ = _ts(q["inv_publica_aa"].dropna())
    ax2.plot(priv.index, priv.values, color=AZUL, lw=1.4, label="Inversión privada (a/a)")
    ax2.plot(publ.index, publ.values, color=NARANJA, lw=1.4, label="Inversión pública (a/a)")
    ax2.axhline(0, color=GRIS, lw=0.7, ls=":")
    ax2.set_ylabel("% a/a")
    ax2b = ax2.twinx()
    ax2b.plot(_ts(q["inv_publica_share"]), color=COLROJO, lw=1.1, ls="--",
              label="Peso público en la FBCF (%)")
    ax2b.set_ylabel("% de la FBCF")
    ax2.set_title("Inversión: ¿quién invierte? Pública vs privada")
    ax2.yaxis.grid(True, alpha=0.2); _sombra(ax2)
    h1, l1 = ax2.get_legend_handles_labels(); h2, l2 = ax2b.get_legend_handles_labels()
    ax2.legend(h1 + h2, l1 + l2, loc="lower left", fontsize=8)
    _fecha_eta(ax2)

    fig.tight_layout(); fig.savefig(path, dpi=140); plt.close(fig)


def grafica_monetario(m: pd.DataFrame, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(9, 4.4), dpi=140)
    ax.plot(_ts(m["m2_real"]), color=AZUL, lw=1.5, label="M2 real (MDP 2018)")
    ax.set_ylabel("MDP a precios de 2018")
    ax2 = ax.twinx()
    ax2.plot(_ts(m["tasa_real"]), color=COLROJO, lw=1.4, ls="--", label="Tasa real (%)")
    ax2.axhline(0, color=GRIS, lw=0.7, ls=":")
    ax2.set_ylabel("%")
    ax.set_title("Ciclo monetario: dinero real y costo de financiamiento")
    _sombra(ax); _fecha_eta(ax)
    h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=8)
    fig.tight_layout(); fig.savefig(path, dpi=140); plt.close(fig)


def grafica_percapita(a: pd.DataFrame, path: Path) -> None:
    s = a["pib_percapita"].dropna()
    idx = pd.PeriodIndex(s.index, freq="Y").to_timestamp()
    fig, ax = plt.subplots(figsize=(9, 4.2), dpi=140)
    ax.plot(idx, s.values, color=AZUL, lw=1.8, marker="o", ms=3)
    ax.set_title("PIB real per cápita (MXN de 2018)")
    ax.yaxis.grid(True, alpha=0.2)
    for a_, b_ in REC:
        ax.axvspan(a_, b_, color=COLROJO_PASADO, alpha=0.5)
    fig.tight_layout(); fig.savefig(path, dpi=140); plt.close(fig)


def grafica_correlaciones(tabla: pd.DataFrame, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(6.6, 5.4), dpi=140)
    im = ax.imshow(tabla.values, cmap="RdBu_r", vmin=-1, vmax=1)
    ax.set_xticks(range(len(tabla.columns)), tabla.columns, rotation=40, ha="right")
    ax.set_yticks(range(len(tabla.index)), tabla.index)
    for i in range(len(tabla.index)):
        for j in range(len(tabla.columns)):
            v = tabla.values[i, j]
            if pd.notna(v):
                ax.text(j, i, f"{v:+.2f}", ha="center", va="center",
                        color="white" if abs(v) > 0.6 else "black", fontsize=8)
    fig.colorbar(im, shrink=0.8)
    ax.set_title("Correlaciones (trimestrales, datos superpuestos)")
    fig.tight_layout(); fig.savefig(path, dpi=140); plt.close(fig)


def grafica_territorio(estado: pd.DataFrame, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(9, 7), dpi=140)
    est = estado.head(16).iloc[::-1]
    y = range(len(est))
    ax.barh(list(y), est["IIF_pond"], color=AZUL_SUAVE)
    ax.set_yticks(list(y))
    ax.set_yticklabels(est.index, fontsize=8)
    ax.set_xlabel("Índice de inclusión financiera (IIF, 0–100), ponderado por población")
    ax.set_title("Geografía de la inclusión financiera por estado (corte transversal)")
    ax.axvline(estado["IIF_pond"].median(), color=GRIS, ls="--", lw=1)
    for i, v, p in zip(y, est["IIF_pond"], est["poblacion_mill"]):
        ax.text(v + 0.4, i, f"{v:.1f} · {p:.1f}M", va="center", fontsize=7.5)
    fig.tight_layout(); fig.savefig(path, dpi=140); plt.close(fig)


def grafica_exposicion_mapa(est: pd.DataFrame, canales: dict, path: Path) -> None:
    """Estado × canal: impacto = z del choque · alcance (σ). Divergente: azul favorable, rojo adverso."""
    from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
    claves = list(canales)
    df = est[[f"imp_{k}" for k in claves] + ["imp_total"]]
    cmap = LinearSegmentedColormap.from_list("div", [AZUL, "#e9ecef", COLROJO])
    vmax = float(df.abs().max().max()) or 1.0
    fig, ax = plt.subplots(figsize=(9, 10.5), dpi=140)
    ax.imshow(df.values, cmap=cmap, norm=TwoSlopeNorm(0, -vmax, vmax), aspect="auto")
    for i in range(df.shape[0]):
        for j in range(df.shape[1]):
            v = df.iat[i, j]
            ax.text(j, i, f"{v:+.2f}", ha="center", va="center", fontsize=7,
                    color="white" if abs(v) > 0.55 * vmax else "#1c2733")
    cols = [f"{canales[k]['canal'].nombre}\nz = {canales[k]['z']:+.2f}" for k in claves] + ["Neto\n(suma)"]
    ax.set_xticks(range(len(cols))); ax.set_xticklabels(cols, fontsize=8)
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(df))); ax.set_yticklabels(df.index, fontsize=7.5)
    ax.axvline(len(claves) - 0.5, color="white", lw=3)
    ax.tick_params(length=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_title("Impacto territorial del choque de hoy, por canal (σ = z · alcance)\n"
                 "rojo = adverso · azul = favorable · estados ordenados por impacto neto",
                 fontsize=10.5, pad=34)
    fig.tight_layout(); fig.savefig(path, dpi=140); plt.close(fig)


def grafica_exposicion_canales(ch: pd.DataFrame, canales: dict, path: Path) -> None:
    """Múltiplos pequeños: historia del choque de cada canal con su nivel neutral."""
    fig, axs = plt.subplots(2, 2, figsize=(9, 5.8), dpi=140)
    for ax, (k, v) in zip(axs.flat, canales.items()):
        c = v["canal"]
        s = _ts(ch[k].loc["2005":].dropna())
        ax.axhline(c.neutral, color=GRIS, lw=0.9, ls="--")
        ax.plot(s.index, s.values, color=AZUL, lw=1.4)
        ax.plot(s.index[-1], s.values[-1], "o", ms=6, color=COLROJO if v["z"] > 0.25
                else AZUL if v["z"] < -0.25 else GRIS, mec="white", mew=1.5, zorder=4)
        ax.annotate(f"{s.values[-1]:+.1f}", (s.index[-1], s.values[-1]), xytext=(6, 0),
                    textcoords="offset points", va="center", fontsize=8, color="#1c2733")
        ax.set_title(f"{c.nombre} ({c.unidad})", fontsize=9.5)
        ax.text(0.01, 0.97, f"z = {v['z']:+.2f} · alcance medio nacional {v['alcance_medio']:.2f}",
                transform=ax.transAxes, fontsize=7.5, color=GRIS, va="top")
        ax.yaxis.grid(True, alpha=0.2); _sombra(ax); _fecha_eta(ax)
        ax.set_xlim(s.index[0], s.index[-1] + pd.Timedelta(days=700))
        ax.tick_params(labelsize=7.5)
    fig.suptitle("Choques nacionales por canal, 2005–hoy (línea punteada = neutral)", fontsize=11,
                 fontweight="bold")
    fig.tight_layout(); fig.savefig(path, dpi=140); plt.close(fig)


def _img64(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode()


def hacer_dashboard(texto: str, fase: str, charts: list[tuple[str, str]],
                    correlaciones_df: pd.DataFrame | None,
                    ficha: dict[str, float | str],
                    territorio_txt: str | None = None,
                    exposicion: tuple[str, list[Path]] | None = None) -> None:
    tarjetas = "\n".join(
        f'<div class="t"><img src="data:image/png;base64,{_img64(c)}" alt="{t}"/></div>'
        for c, t in charts)
    corr_html = ""
    if correlaciones_df is not None:
        corr_html = "".join(
            "<tr>" + "".join(f"<td>{v if pd.notna(v) else ''}</td>" for v in r) + "</tr>"
            for _, r in correlaciones_df.iterrows())
        corr_html = (f'<h2>Matriz de correlaciones</h2><table>'
                     f'<tr><th>{"</th><th>".join(correlaciones_df.columns)}</th></tr>'
                     f'{corr_html}</table>')

    html = f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Coyuntura económica de México</title>
<style>
 body {{ font-family: system-ui, Segoe UI, Roboto, sans-serif; margin: 0; background:#f4f6f8; color:#1c2733; }}
 header {{ background:#1f4e79; color:#fff; padding: 22px 26px; }}
 header h1 {{ margin:0; font-size:22px; }}
 header p {{ margin:4px 0 0; opacity:.85; font-size:13px; }}
 main {{ max-width: 1080px; margin: 0 auto; padding: 22px; }}
 .ficha {{ display:grid; grid-template-columns: repeat(auto-fit, minmax(150px,1fr)); gap:10px; }}
 .card {{ background:#fff; border:1px solid #e0e6ec; border-radius:8px; padding:10px 12px; }}
 .card .k {{ font-size:11px; color:#5b6b7a; text-transform:uppercase; letter-spacing:.4px; }}
 .card .v {{ font-size:17px; font-weight:700; margin-top:2px; }}
 pre {{ background:#fff; border:1px solid #e0e6ec; border-radius:8px; padding:14px; overflow-x:auto; font-size:12.5px; line-height:1.5; }}
 h2 {{ font-size:16px; margin:26px 0 10px; color:#1f4e79; }}
 .t {{ background:#fff; border:1px solid #e0e6ec; border-radius:8px; margin:12px 0; overflow:hidden; }}
 .t img {{ width:100%; display:block; }}
 table {{ border-collapse:collapse; background:#fff; font-size:11.5px; }}
 th, td {{ border:1px solid #dde3e9; padding:4px 8px; }}
 th {{ background:#eef2f6; }}
 footer {{ color:#5b6b7a; font-size:11px; padding: 10px 26px 24px; max-width:1080px; margin:0 auto; }}
 .fase {{ background:#eaf2fb; border-left:4px solid #1f4e79; padding:12px 14px; border-radius:6px; margin:14px 0; }}
</style></head><body>
<header><h1>Coyuntura de la economía mexicana</h1>
<p>Serie 1990–2026 · datos públicos: Banxico (SIE), INEGI vía Banxico, SHCP, OECD/ENOE (FRED), Banco Mundial (WDI)</p></header>
<main>
<h2>Resumen</h2>
<div class="ficha">
""" + "".join(
        f'<div class="card"><div class="k">{k}</div><div class="v">{_fmt(v)}</div></div>'
        for k, v in _tarjetas(ficha).items()) + f"""</div>
<div class="fase"><b>Fase del ciclo:</b><br>{fase}</div>
<h2>Salud general</h2>
<pre>{texto}</pre>
{'' if territorio_txt is None else f'<h2>Geografía de la coyuntura</h2><pre>{territorio_txt}</pre>'}
{'' if exposicion is None else '<h2>Exposición territorial por canal</h2><pre>' + exposicion[0] + '</pre>' + ''.join(f'<div class="t"><img src="data:image/png;base64,{_img64(c)}" alt="Exposición territorial"/></div>' for c in exposicion[1])}
<h2>Gráficas</h2>
{tarjetas}
{corr_html}
</main>
<footer>
Fuentes: Banxico SKD/SIE (PIB, IGAE, IMCP, IFB pública/privada, INPC, SMG, remuneraciones, remesas,
balanza mercancías, TIIE, tipo de cambio, reservas, M2, deuda neta SPF interna/externa, RFSP);
desocupación: INEGI/ENOE vía OECD (FRED); población:
Banco Mundial (WDI). Derivados calculados en el pipeline (ver README). No es consejo de inversión.
</footer>
</body></html>"""
    config.OUT_REPORT.write_text(html, encoding="utf-8")


def _tarjetas(f: dict[str, float | str]) -> dict[str, str]:
    clave = {
        "pib_var_aa": "Crecimiento real (a/a)", "inflacion_aa": "Inflación (a/a)",
        "tasa_real": "Tasa real", "desocupacion": "Desocupación", "deuda_pib": "Deuda/PIB",
        "reservas_mdd": "Reservas (mdd)", "remesas_12m": "Remesas 12m (mdd)",
        "smg_real_var_12m": "SMG real (12m)", "pib_percapita": "PIB per cápita",
        "deuda_externa_mdd": "Deuda externa (mdd)", "deuda_ext_share_pct": "Deuda ext. (% acervo)",
    }
    corte = {
        "pib_var_aa": "pib", "inflacion_aa": "inflacion", "tasa_real": "tasa",
        "desocupacion": "empleo", "deuda_pib": "deuda_q", "reservas_mdd": "reservas",
        "remesas_12m": "remesas", "smg_real_var_12m": "smg", "pib_percapita": "anual",
        "deuda_externa_mdd": "deuda", "deuda_ext_share_pct": "deuda",
    }
    per = f.get("per", {})
    out: dict[str, str] = {}
    for k, v in f.items():
        if k in clave:
            etiqueta = clave[k] + (f" · {per[corte[k]]}" if corte[k] in per else "")
            out[etiqueta] = _fmt(v)
    return out


def _fmt(v: object) -> str:
    if isinstance(v, (int, float)):
        if abs(v) >= 1_000:
            return f"{v:,.0f}"
        return f"{float(v):.2f}"
    return str(v)