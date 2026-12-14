"""Genera web/src/mexico.json: polígonos simplificados de las 32 entidades.

Fuente: Natural Earth 1:10m admin-1 (dominio público). Se corre una sola vez;
el resultado (~100 KB) se versiona porque la geometría no cambia.

    python scripts/geo_estados.py

Simplificación con shapely.coverage_simplify (respeta fronteras compartidas,
sin huecos ni traslapes). Se quitan islas diminutas y las lejanas
(Revillagigedo, Guadalupe) que solo estiran el encuadre del mapa.
"""
from __future__ import annotations

import json
import tempfile
import urllib.request
from pathlib import Path

import geopandas as gpd
import shapely

URL = ("https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/"
       "geojson/ne_10m_admin_1_states_provinces.geojson")
SALIDA = Path(__file__).resolve().parents[1] / "web" / "src" / "mexico.json"
TOLERANCIA = 0.02   # grados
AREA_MIN = 0.002    # grados²
LON_MIN = -117.5    # fuera: isla Guadalupe
LEJANAS = {"Colima": -106.0}  # Revillagigedo


def _limpia(nombre: str, geom):
    partes = list(geom.geoms) if geom.geom_type == "MultiPolygon" else [geom]
    corte = LEJANAS.get(nombre, LON_MIN)
    keep = [p for p in partes if p.area > AREA_MIN and p.centroid.x > corte]
    keep = keep or [max(partes, key=lambda p: p.area)]
    return shapely.MultiPolygon(keep) if len(keep) > 1 else keep[0]


def main() -> None:
    with tempfile.TemporaryDirectory() as d:
        ruta = Path(d) / "ne.geojson"
        print("Descargando Natural Earth admin-1 (~40 MB)…")
        urllib.request.urlretrieve(URL, ruta)
        g = gpd.read_file(ruta)
    m = g[(g.adm0_a3 == "MEX") & g.iso_3166_2.str.match(r"^MX-[A-Z]{3}$")].copy()
    m["name"] = m["name"].replace({"Distrito Federal": "Ciudad de México"})
    assert len(m) == 32, len(m)
    geoms = shapely.coverage_simplify(m.geometry.values, TOLERANCIA)
    feats = []
    for nombre, geom in zip(m["name"], geoms):
        geom = shapely.set_precision(_limpia(nombre, geom), 0.001)
        feats.append({"type": "Feature", "properties": {"name": nombre},
                      "geometry": shapely.geometry.mapping(geom)})
    SALIDA.write_text(json.dumps({"type": "FeatureCollection", "features": feats},
                                 ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"→ {SALIDA} ({SALIDA.stat().st_size // 1024} KB, {len(feats)} entidades)")


if __name__ == "__main__":
    main()
