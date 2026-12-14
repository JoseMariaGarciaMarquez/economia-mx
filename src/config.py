"""Configuración del proyecto economia-mx: rutas, series, periodo, token."""
from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_RAW = ROOT / "data" / "raw"
DATA_PROC = ROOT / "data" / "processed"
OUT_CHARTS = ROOT / "outputs" / "charts"
OUT_REPORT = ROOT / "outputs" / "coyuntura_mex.html"
OUT_SUMMARY = ROOT / "outputs" / "resumen_coyuntura.txt"

for p in (DATA_RAW, DATA_PROC, OUT_CHARTS):
    p.mkdir(parents=True, exist_ok=True)

START = "1990-01-01"
DIA_INICIO_DAILY = "1990-01-01"

# Periodos de recesión/estabilización para sombrear en gráficas (INEGI/CEFP).
RECESIONES = [
    ("1994-12-01", "1995-12-31"),
    ("2001-08-01", "2002-06-30"),
    ("2008-11-01", "2009-05-31"),
    ("2020-02-01", "2020-06-30"),
]


def load_token() -> str | None:
    """Token SIE Banxico: variable BANXICO_TOKEN o archivo local .banxico.token."""
    token = os.environ.get("BANXICO_TOKEN", "").strip()
    if token:
        return token
    fichero = ROOT / ".banxico.token"
    if fichero.exists():
        token = fichero.read_text(encoding="utf-8").strip()
        if token:
            return token
    return None


# Fuente de cada serie (banxico = SIE API con token; fred = descarga pública; wdi = API pública).
# "resample" indica cómo pasar de la frecuencia original a mensual/trimestral si es diaria.
SERIES = {
    # --- Sector real: cuentas nacionales ---
    "SR17575": dict(name="pib_real",         freq="Q", src="banxico",
                    label="PIB real (base 2018, MDP)", row="pib_real_orig"),
    "SR17622": dict(name="pib_real_ds",      freq="Q", src="banxico",
                    label="PIB real desestacionalizado (base 2018, MDP)", row="pib_real_ds"),
    "SR17645": dict(name="pib_corriente",    freq="Q", src="banxico",
                    label="PIB a precios corrientes (MDP)", row="pib_corriente"),
    "SR17692": dict(name="igae",             freq="M", src="banxico",
                    label="IGAE base 2018, serie original (índice)", row="igae"),
    "SR17693": dict(name="igae_ds",          freq="M", src="banxico",
                    label="IGAE base 2018, desestacionalizado (índice)", row="igae_ds"),
    "SR17444": dict(name="imcp",             freq="M", src="banxico",
                    label="Indicador mensual de consumo privado (índice)", row="imcp"),
    "SR17459": dict(name="ifb",              freq="M", src="banxico",
                    label="Índice de volumen de la inversión fija bruta (índice)", row="ifb"),
    "SR17493": dict(name="pib_demanda",      freq="Q", src="banxico",
                    label="PIB por oferta-demanda (base 2018, MDP)", row="pib_demanda"),
    "SR17497": dict(name="cons_priv",        freq="Q", src="banxico",
                    label="Consumo privado (base 2018, MDP)", row="cons_priv"),
    "SR17498": dict(name="cons_gob",         freq="Q", src="banxico",
                    label="Consumo de gobierno (base 2018, MDP)", row="cons_gob"),
    "SR17499": dict(name="fbc",              freq="Q", src="banxico",
                    label="Formación bruta de capital fijo (base 2018, MDP)", row="fbc"),
    "SR17500": dict(name="fbkf_privada",    freq="Q", src="banxico",
                    label="Formación bruta de capital fijo privada (base 2018, MDP)", row="fbkf_privada"),
    "SR17501": dict(name="fbkf_publica",    freq="Q", src="banxico",
                    label="Formación bruta de capital fijo pública (base 2018, MDP)", row="fbkf_publica"),
    "SR17502": dict(name="exportaciones_dem", freq="Q", src="banxico",
                    label="Exportación de bienes y servicios (base 2018, MDP)", row="exportaciones_dem"),
    "SR17494": dict(name="importaciones_dem", freq="Q", src="banxico",
                    label="Importación de bienes y servicios (base 2018, MDP)", row="importaciones_dem"),
    # --- Precios y salarios ---
    "SP1":     dict(name="inpc",             freq="M", src="banxico",
                    label="INPC, índice general (2Q 2018=100)", row="inpc"),
    "SP74625": dict(name="inpc_subyacente",  freq="M", src="banxico",
                    label="INPC subyacente (índice)", row="inpc_subyacente"),
    "SL11298": dict(name="smg_nominal",      freq="M", src="banxico",
                    label="Salario mínimo general (pesos/día)", row="smg_nominal"),
    "SL11297": dict(name="smg_real",         freq="M", src="banxico",
                    label="Salario mínimo real (Dic 2018=100)", row="smg_real"),
    "SL11439": dict(name="remuneracion_real", freq="M", src="banxico",
                    label="Remuneraciones medias reales por persona ocupada (2018=100)", row="remuneracion_real"),
    # --- Sector externo y financiero ---
    "SE27803": dict(name="remesas",          freq="M", src="banxico",
                    label="Ingresos por remesas familiares (mdd)", row="remesas"),
    "SE36664": dict(name="exportaciones_m",  freq="M", src="banxico",
                    label="Exportaciones de mercancías, desestacionalizadas (mdd)", row="exportaciones_m"),
    "SE36672": dict(name="importaciones_m",  freq="M", src="banxico",
                    label="Importaciones de mercancías, desestacionalizadas (mdd)", row="importaciones_m"),
    "SF43718": dict(name="tipo_cambio",      freq="D", src="banxico", resample="mean",
                    label="Tipo de cambio FIX (pesos por USD)", row="tipo_cambio"),
    "SF60648": dict(name="tiie28",           freq="D", src="banxico", resample="mean",
                    label="TIIE 28 días (% anual)", row="tiie28"),
    "SF43707": dict(name="reservas",         freq="D", src="banxico", resample="last",
                    label="Reserva internacional (mdd)", row="reservas"),
    "SF311418": dict(name="m2",              freq="M", src="banxico",
                     label="Agregado monetario M2 (MDP)", row="m2"),
    "SG193":   dict(name="deuda_spf_neta",   freq="M", src="banxico",
                    label="Deuda neta del sector público económico amplio (miles de MDP)", row="deuda_spf"),
    "SG194":   dict(name="deuda_interna_spf", freq="M", src="banxico",
                    label="Deuda interna neta del sector público económico amplio (miles de MDP)", row="deuda_interna_spf"),
    "SG195":   dict(name="deuda_externa_spf", freq="M", src="banxico",
                    label="Deuda externa neta del sector público económico amplio (miles de MDP)", row="deuda_externa_spf"),
    "SG589":   dict(name="rfsp",             freq="M", src="banxico",
                    label="Requerimientos financieros del sector público, flujo mensual (MDP)", row="rfsp"),
}

# externas (descarga directa pública, sin token)
FRED_SERIES = {
    "LRHUTTTTMXM156S": dict(name="desocupacion", freq="M",
                            label="Tasa de desocupación nacional (ENOE/OECD, %, desestac.)", row="desocupacion"),
}
WDI_POBLACION = "SP.POP.TOTL"