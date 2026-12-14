"""Descarga reproducible de todas las fuentes públicas a data/raw/."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import config
import external
import inegi
from banxico import fetch_series, token_o_error
from datetime import date

hoy = date.today().isoformat()


def main(refresh: bool = False) -> None:
    token = token_o_error()

    out_bx = config.DATA_RAW / "banxico.csv"
    out_fr = config.DATA_RAW / "fred.csv"
    out_wd = config.DATA_RAW / "wdi_poblacion.csv"

    if refresh or not out_bx.exists():
        ids = sorted(config.SERIES)
        print(f"[1/3] SIE Banxico: {len(ids)} series en {config.START}..{hoy}")
        df = fetch_series(token, ids, config.START, hoy)
        df.to_csv(out_bx, index=False)
        print(f"      -> {len(df):,} observaciones en {out_bx.name}")
    else:
        print(f"[1/3] SIE Banxico: usa caché {out_bx.name} (usa --refresh para re-descargar)")

    if refresh or not out_fr.exists():
        print("[2/3] FRED: desempleo nacional")
        df = external.fetch_fred("LRHUTTTTMXM156S", config.START, hoy)
        df.to_csv(out_fr, index=False)
        print(f"      -> {len(df):,} observaciones en {out_fr.name}")
    else:
        print(f"[2/3] FRED: usa caché {out_fr.name}")

    if refresh or not out_wd.exists():
        print("[3/3] WDI: población total de México")
        df = external.fetch_wdi_poblacion(config.WDI_POBLACION, "1990-01-01", hoy)
        df.to_csv(out_wd, index=False)
        print(f"      -> {len(df):,} observaciones en {out_wd.name}")
    else:
        print(f"[3/3] WDI: usa caché {out_wd.name}")

    out_in = config.DATA_RAW / "inegi.csv"
    if refresh or not out_in.exists():
        print(f"[4/4] INEGI ENOE: {len(inegi.SERIES)} series")
        df = inegi.fetch(list(inegi.SERIES), inegi.token())
        df.to_csv(out_in, index=False)
        print(f"      -> {len(df):,} observaciones en {out_in.name}")
    else:
        print(f"[4/4] INEGI: usa caché {out_in.name}")


if __name__ == "__main__":
    main(refresh="--refresh" in sys.argv)