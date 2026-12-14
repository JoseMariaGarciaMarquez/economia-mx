"""Genera notebooks/analisis_coyuntura.ipynb a partir del pipeline.

Uso:
    python scripts/make_notebook.py
"""
from __future__ import annotations

from pathlib import Path

import nbformat as nbf

RAIZ = Path(__file__).resolve().parents[1]


def cell(tipo: str, src: str):
    src = src.lstrip("\n")
    if tipo == "markdown":
        return nbf.v4.new_markdown_cell(src)
    return nbf.v4.new_code_cell(src)


def main() -> None:
    nb = nbf.v4.new_notebook()
    nb.metadata = {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python"},
    }
    nb.cells = [
        cell("markdown", """
# Coyuntura de la economía mexicana (1990–hoy)

Análisis reproducible de la coyuntura macroeconómica de México: crecimiento, inflación,
salarios, empleo, sector externo, finanzas públicas y ciclo monetario, con una lectura
de fase de ciclo (austriaca-lite).

**Fuente principal:** SIE · Banco de México (API REST, token propio). Complementos:
FRED (desocupación nacional) y Banco Mundial (población).

Pipeline: `scripts/download_data.py` (descarga) → `src/build.py` (montaje) →
`src/derive.py` (derivados) → `src/analyze.py` (diagnóstico). Este notebook replica el
diagnóstico y deja las tablas listas para análisis propios.
"""),
        cell("code", """
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
sys.path.insert(0, str(Path.cwd() / "src"))

import analyze
import build
import derive
import report
"""),
        cell("code", """
datos = build.build()
datos = derive.derive(datos)
m, q, a = datos["monthly"], datos["quarterly"], datos["annual"]
m.tail(3)
"""),
        cell("markdown", """
## 1. Diagnóstico de coyuntura

`analyze.ficha()` condensa las últimas observaciones de cada bloque. `fase_ciclo()`
llama la fase expansión/desaceleración/recesión y `texto_resumen()` redacta el
resumen en español.
"""),
        cell("code", """
ficha = analyze.ficha(datos)
fase = analyze.fase_ciclo(ficha)
print(f"Fase de ciclo: {fase}")
texto = analyze.texto_resumen(ficha, fase)
print(texto)
"""),
        cell("markdown", """
## 2. Correlaciones de largo plazo

Correlación entre componentes (muestra común). La lectura austriaca mira
especialmente tasa real vs. crédito/consumo y la relación M2 real inflación.
"""),
        cell("code", """
corr = analyze.correlaciones(datos)
corr.round(2)
"""),
        cell("markdown", """
## 3. Componentes por demanda

Contribución en puntos porcentuales al crecimiento real del PIB por componente.
"""),
        cell("code", """
contrib = q.filter(regex="^(consumo_|gobierno_|inversion_|exportaciones_|importaciones_)_var$").tail(1).T
contrib.columns = ["último trimestre, var. real (%)"]
contrib.round(1)
"""),
        cell("markdown", """
## 4. Series clave en un vistazo

Se generan los mismos gráficos que alimentan el dashboard `outputs/coyuntura_mex.html`.
"""),
        cell("code", """
import matplotlib.pyplot as plt
out = Path("outputs/charts")
report.grafica_pib_nivel(q, out / "pib_nivel.png")
report.grafica_inflacion(m, out / "inflacion.png")
report.grafica_deuda(q, out / "deuda.png")
print("Gráficas actualizadas en outputs/charts/")
"""),
        cell("markdown", """
## 5. Geografía de la coyuntura (índice territorial)

La coyuntura no se distribuye igual: cruzamos la ficha macro con el índice de inclusión
financiera municipal de `desiertos-bancarios` (corte transversal).
"""),
        cell("code", """
import territorio
geo = territorio.leer()
estado = territorio.agregados_estatales(geo)
resumen_geo = territorio.resumen_nacional(geo)
print(territorio.cruce_coyuntura(resumen_geo, ficha))
estado[["IIF_pond", "hot_municipios", "poblacion_mill"]].head(8).round(2)
"""),
    ]
    destino = RAIZ / "notebooks" / "analisis_coyuntura.ipynb"
    destino.parent.mkdir(parents=True, exist_ok=True)
    nbf.write(nb, destino)
    print(f"Notebook escrito: {destino}")


if __name__ == "__main__":
    main()