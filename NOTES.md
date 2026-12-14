# economía-mx — Notas

## Estado (2026-09-21)

Panel 1990–hoy de coyuntura macro de México, reproducible. Pipeline verde.

**Salidas:**
- `outputs/coyuntura_mex.html` — dashboard (13 gráficas + sección Territorio).
- `outputs/resumen_coyuntura.txt` — diagnóstico en texto.
- `notebooks/analisis_coyuntura.ipynb` — análisis interactivo (regenerar: `python scripts/make_notebook.py`).

**Fuentes:** SIE Banxico (token en `.banxico.token`), FRED (`LRHUTTTTMXM156S`,
desocupación nacional), WDI (población). Límites SIE: 20 ids/consulta, ventanas ≤5 años.

**Unidades clave:** PIB trimestral Banxico viene ANUALIZADO (promedio de 4 trimestres =
año); balanza mercantil en miles de USD (÷1000 → mdd); reservas = último día del mes;
deuda neta `SG193` en miles de MDP (×1000); razón deuda/PIB vs PIB nominal anualizado.
Desglose deuda interna `SG194` / externa `SG195` (mismo formato; suma = total).

## Estado (2026-09-24): profundización de deuda + balance fiscal + inversión

- Nuevas series: `SG194`/`SG195` (deuda interna/externa neta del SPF amplio).
- `derive`: deuda externa en mdd (`tipo_cambio` FIX), participación externa del acervo,
  acervo real deflactado y su crecimiento a/a; ratios interna/externa vs PIB trimestral.
- `grafica_deuda`: 2 paneles — composición interna/externa (%PIB) con línea de referencia
  50%, y exposición externa en mdd + participación.
- `ficha`/resumen: Finanzas públicas ahora reporta deuda/PIB total, interna/PIB, externa/PIB,
  deuda externa en mdd, % del acervo y crecimiento real del acervo (12m). Tarjetas nuevas en
  dashboard: "Deuda externa (mdd)" y "Deuda ext. (% acervo)".
- Dato de interés: la participación externa del acervo pasó de ~47% (2005) a ~24% (2026).

### Balance fiscal e inversión (misma sesión)

- `SG589` = RFSP (financiamiento del balance público). **OJO: viene como acumulado del año
  (enero = arranque)**; el flujo mensual se deriva por diferencia dentro del año
  (`rfsp_flujo`) y el rodado de 12 meses (`rfsp_ttm`) se compara vs PIB corriente
  (trimestral `rfsp_pib`, anual alcance: valor de diciembre / PIB nominal).
- `SR17500/17501` = FBKF privada/pública (base 2018, MDP constantes); suma = `SR17499` (fbc).
  Derivados: shares (`inv_privada_share`, `inv_publica_share`) y crecimiento a/a por sector.
- `grafica_fiscal` (fiscal.png): RFSP 12m en % PIB (barras) + dinámica inversión pública
  vs privada con peso público en la FBCF.

### Lámina para exponer

`scripts/make_lamina.py` genera `outputs/lamina_coyuntura.png` (1920×1080, 16:9).
Reproducible tras cada `main.py`.

## Estado (2026-09-25): lámina, layout y lecciones

La lámina sufrió DOS bugs que el usuario detectó en revisión ("todo empalmado xd" y
"medio cartel vacío") y ya están corregidos:

1. **Solapamiento geométrico**: las cajas de abajo se montaban sobre las gráficas.
2. **Envoltura de texto rota** en `_env`: tomaba la fracción de figura como si fueran
   pulgadas → envolvía a ~24 caracteres/línea (columnitas diminutas que se desbordaban
   del recuadro hacia abajo). Fix: `chars = (ancho_frac - 0.028) * FIG_W * 14`.

**Layout final (en fracciones, desde abajo)** — con `_fila_charts` (sin distorsión;
`ch = cw * 19.2/10.8/1.956`, cajas centradas):
- Cabecera banda azul: 0.945–1.0 (título, subtítulo, fecha de corte derecha).
- KPI 8 tarjetas: `y=0.862, h=0.08` → 0.862–0.942.
- Fila 1 (grandes): `yc=0.696, cw=0.31` → imagen 0.555–0.837; pib_var, deuda, fiscal.
- Fila 2 (contexto): `yc=0.42, cw=0.22` → imagen 0.320–0.520; inflacion, empleo, externo.
- Banda inferior: `box_y=0.07, h=0.19`; fase del ciclo (azul) + lo importante (naranja).
- Footer a `y=0.028`. Pieza con fuentes.

Números que entran en la lámina (2026Q2): PIB real 1.93%, inflación 3.26%, tasa real
+3.49%, desocupación 2.71%, deuda neta/PIB 47.9% (prom. anual 49.1%), RFSP 12m 4.0% PIB,
inversión privada +2.3% vs pública +15.1% (~6.4×, 13.6% de la FBCF), deuda real +5.7% a/a.

**Verificación sin vista previa** (el modelo no ve imágenes): barrer columnas/píxeles con
PIL buscando `BG=(244,246,248)` en las fronteras entre zonas y censando tinta dentro de
las cajas. En la sesión se confirmó: huecos limpios en KPI↔fila1↔fila2↔banda↔footer,
texto dentro de las cajas y 0 px de desborde bajo las cajas.

**Lección anotada**: al componer un layout con `matplotlib`, definir TODAS las bandas
verticales antes de dibujar (no colocar cajas a la ligera), y en helpers de texto usar
el ancho real en pulgadas (`fig_x * FIG_W`), no fracciones.

## Pendiente: relación espacial ↔ temporal (con desiertos-bancarios)

El índice `territorio_indices.csv` (IIF/IAF/IUF, icarencias, GISTAR) es CORTE TRANSVERSAL
(CNBV ~2020 + CONAPO marginación 2020 = foto en la recesión COVID). NO es serie temporal:
no fusionar temporalmente. Los diseños válidos son:

- **A. Exposición por canal** — la serie temporal sigue temporal; el índice define
  pesos/umbrales: SMG real (informalidad donde IIF bajo), inflación (sin hedge),
  remesas, crédito. Sin datos nuevos.
- **B. Panel estado×año** — PIBE/INPC/desempleo estatal (INEGI) + índice estatal
  agregado: efectos fijos, ¿los estados de baja inclusión reaccionan distinto al ciclo?
  Requiere datos estatales nuevos.
- **C. Anclaje temporal de la foto** — enmarcar el corte 2020 en su coyuntura
  (recesión COVID, shock 2022-23, SMG real récord). Framing.

**Decisión pendiente del usuario (próxima sesión):** cuál construir (A/B/C). Además:
ampliar el dashboard con el diseño elegido. También pendiente: el usuario debe verificar
visualmente `lamina_coyuntura.png` (yo no puedo previsualizar imágenes).

## Ojo / deuda técnica
- `report.hacer_dashboard` marca "6/6" antes de generar las últimas gráficas (cosmético).
- No hay `git init` ni commit inicial en economia-mx (~.banxico.token quedará ignorado).
- Índice copiado de `desiertos-bancarios` (fuente única: ese repo; sync manual).
- El endpoint de búsqueda del SIE devuelve error de WAF ("Ha tecleado un carácter no
  válido…"); las series se descubren/ojean sondeando IDs con `/series/{ids}/datos/...`
  en lotes de ≤20 IDs y ventanas de ≤5 años.