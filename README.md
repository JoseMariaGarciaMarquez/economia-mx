# Economía MX · Coyuntura

Panel reproducible de la coyuntura macroeconómica de México (serie larga 1990–hoy):
crecimiento, inflación, salarios, empleo, sector externo, finanzas públicas y ciclo
monetario, con lectura de fase de ciclo (austriaca-lite).

**👉 Ver el monitor: https://josemariagarciamarquez.github.io/economia-mx/** — no requiere instalar
nada ni tokens; es un solo HTML con los datos ya incluidos (`docs/index.html`).

Especificación completa (criterios, reglas del semáforo, fuentes, calendario y procedimiento de
actualización mensual): **[ESPECIFICACION.md](ESPECIFICACION.md)**.

## Ejecutar

```bash
python main.py            # usa caché de data/raw si existe
python main.py --refresh  # re-descarga SIE Banxico, FRED y Banco Mundial
```

Salidas:

- `outputs/resumen_coyuntura.txt` — diagnóstico en texto.
- `outputs/coyuntura_mex.html` — dashboard con 14 gráficas (abrir en navegador).
- `outputs/lamina_coyuntura.png` — infografía 16:9 para exponer
  (`python scripts/make_lamina.py`, reusa las gráficas de main.py).
- `outputs/charts/*.png` — cada gráfica por separado.
- `notebooks/analisis_coyuntura.ipynb` — análisis interactivo (`python scripts/make_notebook.py` lo regenera).

## Estructura

```
economia-mx/
├── scripts/download_data.py   # descarga SIE Banxico + FRED + WDI
├── scripts/make_notebook.py   # genera el notebook analítico
├── scripts/make_lamina.py     # lámina infográfica 16:9 para exponer
├── src/config.py              # registro de series, recesiones, token
├── src/banxico.py             # cliente API Rest SIE (batching 20 ids / ventanas 5 años)
├── src/external.py            # FRED y Banco Mundial
├── src/build.py               # montaje mensual / trimestral / anual
├── src/derive.py              # derivados: tasas a/a, reales, deuda/PIB, per cápita
├── src/analyze.py             # ficha, fase de ciclo, texto, correlaciones
├── src/report.py              # 14 gráficas + dashboard HTML
├── src/territorio.py          # geografía de la coyuntura (índice territorial)
├── data/raw/                  # caché de descargas
├── data/processed/            # panel procesado + índice territorial
└── outputs/                   # resultados
```

## Fuentes y unidades

- **SIE Banxico (token propio)**: PIB (anualizado, MDP · miles de millones de pesos
  no; las SR vienen en flujos anualizados en millones de pesos), IGAE, consumo e
  inversión, oferta/demanda, INPC, salarios mínimos y remuneraciones, remesas y
  balanza mercantil (miles de dólares), TIIE, reservas y agregados monetarios.
- **FRED**: desocupación nacional (ENOE/OECD, mensual desestacionalizada).
- **WDI (Banco Mundial)**: población anual (para PIB per cápita).

Deuda neta SPF amplio (`SG193`) y su desglose interno/externo (`SG194/SG195`) en miles
de millones de pesos; la razón deuda/PIB se calcula contra el PIB nominal anualizado.
La deuda externa neta se convierte a dólares con el FIX para leer la exposición cambiaria.

## Variables principales (SIE)

PIB real orig `SR17575` · PIB real desest. `SR17622` · PIB corrientes `SR17645` ·
IGAE orig/desest. `SR17692/93` · consumo privado `SR17444` · inversión fija
`SR17459` · demanda `SR17492–99, SR17502, SR17494` · INPC `SP1` / subyacente
`SP74625` · SMG nom/real `SL11298/97` · remuneraciones reales `SL11439` · remesas
`SE27803` · balanza mercantil desest. `SE36664/72` · FIX `SF43718` · TIIE28
`SF60648` · reservas `SF43707` · M1/M2/M3 `SF311408/418/433` · deuda `SG193` (neta total) · interna/externa `SG194/195` ·
RFSP (financ. balance público) `SG589` · FBKF pública/privada `SR17501/500`.

## Notas

- Solo para regenerar los datos: tokens propios en `.banxico.token` (SIE Banxico; también lee
  `BANXICO_TOKEN`) e `.inegi.token` (API INEGI), ambos gitignored. Cada corrida de `main.py` actualiza
  `docs/index.html`; con commit + push se publica la versión nueva en GitHub Pages.
- Límites SIE: 20 series por consulta, ventanas ≤ 5 años, ~80 consultas/minuto.
- Recesiones sombreadas: dic-1994–dic-1995, ago-2001–jun-2002, nov-2008–may-2009,
  feb-2020–jun-2020.

## Geografía de la coyuntura (módulo Territorio)

`src/territorio.py` cruza la ficha macro con el índice de inclusión financiera por
municipio de `desiertos-bancarios` (`data/processed/territorio_indices.csv`, un corte
transversal: IIF/IAF/IUF 0–100, `icarencias`, clúster GISTAR). Salidas en el dashboard:

- Resumen nacional: % de municipios con IIF bajo, Gini de inclusión, población en
  hot-spots.
- Agregados estatales (`agregados_estatales`): IIF simple y ponderado por población,
  Gini por estado, municipios en punto caliente.
- Bloque "Geografía de la coyuntura" en `coyuntura_mex.html` + gráfica
  `outputs/charts/territorio.png`.
## Exposición territorial por canal (diseño A, `src/exposicion.py`)

El índice territorial es una foto (2020), no una serie: no se fusiona en el tiempo. Define
cuánto **alcanza** a cada municipio el choque nacional de hoy (índice relativo 0–1):

| Canal | Choque nacional (mensual) | Alcance municipal |
|---|---|---|
| Inflación | inflación a/a − meta 3 % | 1 − IIF/100 (sin cobertura financiera) |
| Salario mínimo | SMG real, var. 12 m | IUF/100 (empleo formal) |
| Remesas | remesas reales en MXN (12 m), var. a/a | icarencias/100 (proxy de dependencia) |
| Crédito / tasa | tasa real − 2.7 % (neutral) | IAF/100 (acceso a banca) |

z = choque estandarizado contra su historia 2005–hoy, orientado (z > 0 = adverso).
Impacto estatal = z · alcance ponderado por población. Salidas: `charts/exposicion_mapa.png`
(estado × canal), `charts/exposicion_canales.png` (historia de cada choque), sección en el
dashboard y `outputs/exposicion_estatal.csv`. Limitación: IIF/IAF/IUF se correlacionan ~0.97,
así que el mapa es casi unidimensional (inclusión ↔ marginación).

## Monitor interactivo (`web/`, `outputs/monitor.html`)

Responde primero **¿cómo va la economía?**: veredicto + 6 temas con semáforo (✓ bien / ! vigilar /
✕ alerta) cuyas reglas están en `src/semaforo.py` y se muestran en "¿Por qué este semáforo?".
Cada tema abre sus gráficas interactivas (tooltip, zoom, periodo 5 a / 10 a / todo); pestaña
Territorio con el diseño A por canal.

- Datos: `src/export_web.py` → `web/src/data.json` (lo llama `main.py`).
- Front: React 18 + TS + Vite 5 + Tailwind 3 + Zustand + ECharts 5, compilado a **un solo HTML**
  (`vite-plugin-singlefile`) que abre con doble clic. `main.py` lo compila y copia a
  `outputs/monitor.html` si existe `web/node_modules` (primera vez: `cd web && npm install`).
- Desarrollo: `cd web && npm run dev`.
