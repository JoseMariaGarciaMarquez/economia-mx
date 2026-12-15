"""Pipeline end-to-end: descarga → montaje → derivados → diagnóstico → dashboard.

Uso:
    python main.py            # usa caché de data/raw si existe
    python main.py --refresh  # re-descarga todas las fuentes
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

import analyze
import build
import config
import derive
import exposicion
import export_web
import report
import territorio
from scripts.download_data import main as download_main


def main(refresh: bool = False) -> None:
    print("1/7  Descarga de fuentes...")
    download_main(refresh=refresh)

    print("2/7  Montaje de series procesadas...")
    datos = build.build()

    print("3/7  Cálculo de derivados...")
    datos = derive.derive(datos)

    print("4/7  Diagnóstico de coyuntura...")
    ficha = analyze.ficha(datos)
    fase = analyze.fase_ciclo(ficha)
    texto = analyze.texto_resumen(ficha, fase)
    corr = analyze.correlaciones(datos)
    print(texto)
    print("Correlaciones (muestra):")
    print(corr.to_string())
    config.OUT_SUMMARY.write_text(texto, encoding="utf-8")

    print("5/7  Gráficas...")
    m, q, a = datos["monthly"], datos["quarterly"], datos["annual"]
    spec = [
        (report.grafica_pib_nivel, (q,), "pib_nivel.png", "PIB real"),
        (report.grafica_pib_var, (q,), "pib_var.png", "Crecimiento y brecha"),
        (report.grafica_demanda, (q,), "demanda.png", "Demanda por componentes"),
        (report.grafica_inflacion, (m,), "inflacion.png", "Inflación"),
        (report.grafica_tasa_real, (m,), "tasa_real.png", "Tasas nominal y real"),
        (report.grafica_salarios, (m,), "salarios.png", "Salarios reales"),
        (report.grafica_empleo, (m,), "empleo.png", "Desocupación"),
        (report.grafica_externo, (m,), "externo.png", "Sector externo"),
        (report.grafica_reservas, (m,), "reservas.png", "Reservas y cobertura"),
        (report.grafica_monetario, (m,), "monetario.png", "Ciclo monetario"),
        (report.grafica_deuda, (m, q), "deuda.png", "Deuda pública"),
        (report.grafica_fiscal, (m, q), "fiscal.png", "Balance fiscal e inversión"),
        (report.grafica_percapita, (a,), "percapita.png", "PIB per cápita"),
    ]
    charts = []
    for fn, args, nom, titulo in spec:
        ruta = config.OUT_CHARTS / nom
        fn(*args, ruta)
        charts.append((ruta, titulo))
        print(f"     {nom}")

    print("6/7  Gráficas de correlaciones, territorio y exposición...")
    report.grafica_correlaciones(corr, config.OUT_CHARTS / "correlaciones.png")
    charts.append((config.OUT_CHARTS / "correlaciones.png", "Correlaciones"))

    print("     correlaciones.png, territorio.png")
    geo = territorio.leer()
    estado = territorio.agregados_estatales(geo)
    resumen_geo = territorio.resumen_nacional(geo)
    report.grafica_territorio(estado, config.OUT_CHARTS / "territorio.png")
    txt_geo = territorio.cruce_coyuntura(resumen_geo, ficha)

    print("     exposicion_mapa.png, exposicion_canales.png")
    expo = exposicion.resumen(m, geo)
    txt_expo = exposicion.texto(expo)
    rutas_expo = [config.OUT_CHARTS / "exposicion_mapa.png", config.OUT_CHARTS / "exposicion_canales.png"]
    report.grafica_exposicion_mapa(expo["estatal"], expo["canales"], rutas_expo[0])
    report.grafica_exposicion_canales(expo["choques"], expo["canales"], rutas_expo[1])
    expo["estatal"].round(4).to_csv(config.OUT_CHARTS.parent / "exposicion_estatal.csv")
    print(txt_expo)

    print("7/7  Dashboard HTML...")
    report.hacer_dashboard(texto, fase, charts, corr, ficha, territorio_txt=txt_geo,
                          exposicion=(txt_expo, rutas_expo))
    print(f"  Dashboard: {config.OUT_REPORT}")
    print(f"  Datos web: {export_web.exportar(datos, ficha, expo)}")
    construir_web()
    print("Pipeline completo.")


def construir_web() -> None:
    """Compila el dashboard interactivo (web/) en un solo HTML: outputs/monitor.html."""
    web = Path(__file__).resolve().parent / "web"
    if not (web / "node_modules").exists() or shutil.which("npm") is None:
        print("  (web/ sin dependencias: corre `npm install` en web/ para generar monitor.html)")
        return
    r = subprocess.run(["npm", "run", "build"], cwd=web, capture_output=True, text=True)
    if r.returncode != 0:
        print("  ERROR al compilar web/:\n" + r.stdout[-2000:] + r.stderr[-2000:])
        return
    destino = config.OUT_REPORT.parent / "monitor.html"
    shutil.copy(web / "dist" / "index.html", destino)
    print(f"  Monitor interactivo: {destino}")
    # Copia pública (GitHub Pages sirve docs/ de main): solo el HTML con los datos ya incrustados,
    # sin tokens ni datos crudos. Se publica al hacer commit + push de docs/.
    docs = Path(__file__).resolve().parent / "docs"
    docs.mkdir(exist_ok=True)
    shutil.copy(destino, docs / "index.html")
    (docs / ".nojekyll").touch()
    print(f"  Copia para GitHub Pages: {docs / 'index.html'}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Coyuntura económica de México")
    parser.add_argument("--refresh", action="store_true", help="Re-descargar fuentes")
    main(refresh=parser.parse_args().refresh)