# economía-mx — Notas

## Estado (2026-12-15): criterios severos ("modo Rallo") + contexto cualitativo — RETOMAR AQUÍ

- **Público (2026-12-15):** repo https://github.com/JoseMariaGarciaMarquez/economia-mx (público, rama
  `main`) y sitio https://josemariagarciamarquez.github.io/economia-mx/ (GitHub Pages desde `docs/`).
  `main.py` copia `outputs/monitor.html` → `docs/index.html`; para actualizar el sitio: correr
  `python main.py --refresh`, commit de `docs/` y push. Tokens/datos crudos NUNCA van al repo (gitignored).
- **Semáforo más severo** (`src/semaforo.py`): crecimiento bien ≥ 2.5 % (alerta < 0.5, pob. ~0.8 %);
  precios = peor(general, subyacente), vigilar ≤ 1 pp; fiscal RFSP bien ≤ 2 / alerta > 4, deuda
  alerta ≥ 50 %, + regla r > g (tasa real vs PIB) → vigilar; bienestar per cápita bien ≥ 2 %
  (alerta < 0.5); veredicto alerta con ≥ 2 alertas, vigilar con 1 alerta o ≥ 2 vigilar.
  Hoy: ALERTA (fiscal 4.1 % RFSP, per cápita 2025 −0.16 %).
- **Sector externo:** las reservas NO bajan (256 mil mdd, +1.6 % 12 m, máximos); cae la cobertura
  porque importaciones +25 % (prom. 12 m). Cobertura ahora = reservas / importación prom. 12 m (antes
  un solo mes, y mezclaba reserva de dic con importación de oct). Reglas: cobertura ≥ 4 bien, < 3
  alerta; tendencia −0.5 m/año → vigilar; reservas USD −5/−10 %; remesas en pesos reales ≤ −5 % →
  vigilar (tope, no se premia que suban). Hoy VIGILAR (3.8 meses, −0.8; remesas −11.3 % reales).
- **"Lo que los números no dicen"** (a pedido del usuario: DEBAJO DE CADA GRÁFICA, en todos los
  temas): `src/contexto.py` → `CONTEXTO[tema][título exacto de la gráfica]` = notas con fuente/URL
  ("lectura del monitor" si es criterio propio). `export_web` lo pega en `graficas[].contexto` y
  avisa ⚠ si un título ya no existe. NO entra al semáforo; caduca → revisar en cada actualización
  (`REVISADO`). Temas: Moody's Baa3, Pemex, reforma judicial, IED, IEPS/aranceles, recorte Banxico
  6.25 %, SMG 2027 +10.5 %, 40 h, plataformas IMSS, pobreza 2024, costo violencia 11 % PIB. Externo: FCL del FMI 24→18 mil mdd (nov-2026), remesas con −2.7 % operaciones y envío
  promedio 391→411 USD + impuesto 1 %, remesas y crimen (Signos Vitales ~7.5 %, estudio SciELO
  +23 % vs 8.5 %, Bochil/Culiacán, Reuters sin casos judiciales, réplica IMEF).
- **Especificación:** `ESPECIFICACION.md` (criterios, reglas, fuentes, calendario, checklist de
  actualización). Actualización **mensual a fin de mes** (día 28–2); Cueva no repite mensual →
  al cerrar cada mes, crear la tarea del siguiente (ya creadas: dic-2026 y ene-2027 + PIB 4T26).
- **Consumidor: elpunto** (`~/Documentos/proyectos/elpunto`, newsletter semanal) usa estos datos
  y análisis; refresca los viernes. Cambios de definición/reglas → avisar en su NOTES.md
  (hecho 2026-12-15: cobertura de reservas y semáforo severo).
- **Criterio del usuario (mantener):** juzgar con severidad "a lo Rallo" (no premiar lo que solo
  parece bueno: remesas, IED, empleo formal por decreto) y "la economía no son solo números":
  todo dato acompañado de contexto institucional con fuente. Nunca cifras sin fuente; verificar
  contra los datos propios antes de afirmar (p. ej. inflación dic-2020 = 3.15 %, no "sin meta").
- **Ojo:** NOTES.md está en el repo PÚBLICO — no escribir aquí nada privado.
- **Próximo:** (1) nota de contexto sobre la revisión del T-MEC 2026; (2) remesas por municipio vs
  intensidad migratoria (CONAPO) para detectar anomalías (Cueva); (3) remesas por entidad (SIE) para
  reemplazar el proxy de carencias del diseño A; (4) empleo ampliado (falta id INEGI de PNEA
  disponible); (5) revisar/actualizar `src/contexto.py` en cada refresh de datos.

## Estado (2026-12-14): datos 2026Q3, correcciones y diseño A

- **Territorio con mapa (2026-12-14):** coroplético de los 32 estados (ECharts `map`, zoom con rueda) + toggle Ranking (barra ordenada) + top-3 presión/alivio. Geometría `web/src/mexico.json` (97 KB, versionada) generada por `scripts/geo_estados.py` desde Natural Earth 1:10m (dominio público), `coverage_simplify` 0.02°. Deep link `?canal=remesas#territorio`. Color neutral gris en |impacto| ≤ 0.05.

**Hecho:** `git init` (3 commits), datos refrescados (`python main.py --refresh`; PIB a 2026Q3,
INPC nov, demanda/inversión pública-privada solo a 2026Q2 — rezago del SIE), y:
- **Bug años incompletos** (derive): los agregados anuales metían 2026 parcial como año
  cerrado → "PIB per cápita +0.12 %" de la lámina era falso. Ahora `_por_anio` exige 4 trim./12
  meses. Dato real 2025: PIB +0.66 %, **per cápita −0.16 %**.
- **Bug brecha**: media centrada de 12 trim. = NaN en los últimos 6 → la "brecha actual" era de
  2025Q2. Ahora ventana parcial (min 7) + `brecha_provisional` (línea punteada). Hoy +2.1 % prov.
- Cada indicador lleva su **fecha de corte** (`ficha["per"]`) en resumen, tarjetas y lámina.
- Lámina: cabecera, KPIs con corte, signo de tasa real, viñetas condicionadas al dato, criterios
  de fase auditables. Contador de pasos 1/7..7/7.
- **Diseño A** (`src/exposicion.py`): z del choque nacional (z>0 adverso, σ 2005–hoy) × alcance
  municipal (inflación↔1−IIF, SMG↔IUF, remesas↔carencias [proxy], tasa↔IAF; tasa neutral 2.7 %).
  Salidas: `charts/exposicion_mapa.png`, `charts/exposicion_canales.png`, sección en dashboard,
  `outputs/exposicion_estatal.csv`.

**Lectura dic-2026:** SMG real +8.9 % (favorable fuerte) domina y llega a los incluidos (CDMX,
BC, BCS); inflación +0.9 pp sobre meta y remesas reales −11.3 % (USD +1.9 %, pero súper peso +
inflación) pegan a los excluidos (Oaxaca, Chiapas, Guerrero). Tasa real ≈ neutral.

**Monitor interactivo (misma sesión):** `web/` React+TS+ECharts → `outputs/monitor.html` (un solo
HTML, abre con doble clic). Portada = veredicto + 6 semáforos (`src/semaforo.py`, reglas explícitas);
pestañas por tema y Territorio. Elegido por el usuario sobre Rust/Streamlit; local por ahora.
Verificación visual: `google-chrome-stable --headless=new --screenshot=... --window-size=1400,1800
--virtual-time-budget=4000 "file://.../dist/index.html#<tema>"` y leer el PNG. El viejo
`coyuntura_mex.html` sigue generándose (¿retirarlo?).

**Calidad del crecimiento (misma sesión, idea del usuario):** el PIB empujado por gasto público no es
sano. `derive`: aportes a/a pública (consumo gob + inversión pública) / privada interna / externa neta /
resto; `exceso_publico` = aporte público − peso (~14 %) × aporte interno (prom. 4 trim.; también
trimestral). `semaforo.calidad`: alerta si demanda privada se contrae (4t) o exceso4 > 0.5; vigilar si
exceso4 > 0.25 o (exceso trim > 0.25 y gasto público > 2× privado). Crecimiento = peor(nivel, calidad)
→ hoy VIGILAR (2026Q2: gasto público +5.3 % vs privada +2.2 %; pero 4t exceso −0.26 por recorte 2025).
Backtest 2006–2026 sensato: alerta 2008-10, 2020-21, 2024Q3-25Q3; vigilar en años electorales 2006,
2018, 2024 (2012 no). Monitor: 2 gráficas nuevas + bandas históricas sombreadas.

**Empleo (pendiente, requiere token INEGI BIE del usuario → `.inegi.token`):** la desocupación
OIT (2.6 %) no sirve sola en México (sin seguro de desempleo → informalidad/desaliento). Plan: capas
lado a lado — desocupación, brecha laboral tipo U-6 (desocupados + disponibles + subocupados),
informalidad TIL1, IMSS asegurados (formal privado), empleo público (ENOE). Crítica a Lacalle
discutida: correcto que la TD sola engaña; incorrecto que sea maquillaje (ENOE/OIT desde 2005) y
que los informales sean "desempleados".
**Verificado:** el 10.3 % de Lacalle = (desocupados + PNEA disponible) / (PEA + disponible), ENOE
2025 (T1 1.5+5.3 → 10.3 %; T2 10.1 %; T4 1.6+5.3 / 61.3+5.3 → 10.4 %). Equivale a U-5, NO incluye
informales (con ellos sería >55 %). Usar esta "desocupación ampliada" como métrica del semáforo de
Empleo; brecha tipo U-6 (+ subocupados) aparte. Fuente: boletines ENOE INEGI 2025.

**API INEGI (token en `.inegi.token`, funciona):** URL
`.../app/api/indicadores/desarrolladores/jsonxml/INDICATOR/{ids}/es/00/false/BIE-BISE/2.0/{token}?type=json`
(área `00`, fuente `BIE-BISE`; con `BIE`/`0700` da 400). Observaciones vienen de la más reciente a la
más antigua. Catálogo: `CL_INDICATOR/{id}`; si un id de una lista no existe, falla toda la consulta.
IDs ENOE nacional mensual (serie original, desde 2005-01; validados vs boletín: TIL1 oct-26 55.68,
sep-26 54.29): 444557–444560 son ESTRUCTURA en % (PEA+PNEA=100), NO niveles · 444602 participación ·
444603 TD · 444604 TOPD1 · 444605 TPRG · 444606 asalariados · 444607 subocupación · 444608 TCCO ·
444609 TOSI1 · 444610 TIL1. (444611–19 = urbano; 444665+/444719+ parecen por sexo.)
FALTA: id de **PNEA disponible**: el usuario la ubicó en BISE (Demografía y Sociedad > Empleo y
Ocupación, "Población no económicamente activa disponible - 15 años y más", número de personas,
act. 2025-11-26 → trimestral) pero falta el número de indicador. Ampliada con proporciones:
(td·part + d·(100−part)) / (part + d·(100−part)), d = disponibles/PNEA.

**Empleo en el monitor (hecho):** `src/inegi.py` + paso [4/4] de descarga; semáforo Empleo = peor de
informalidad Δ12m, subocupación Δ12m, TD 12m y remuneraciones reales → VIGILAR (TIL1 55.7 %, +0.29 pp).
TCCO +4.8 pp a/a se muestra pero NO entra (sube mecánicamente con el SMG). Lámina: KPI Informalidad.

**Próximo:** (0) revisión del usuario del monitor; (0b) empleo ampliado con INEGI; (1) remesas por entidad federativa (SIE Banxico) para reemplazar el proxy de
carencias — también sirve para B; (2) diseño B (panel estado×año); (3) ¿meter el mapa de
exposición en la lámina?

**Nota:** el modelo SÍ puede ver PNG con Read — revisar la lámina visualmente, no por píxeles.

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

**Decidido 2026-12-14:** A (hecho); B después. Además:
ampliar el dashboard con el diseño elegido. También pendiente: el usuario debe verificar
visualmente `lamina_coyuntura.png` (hecho 2026-12-14).

## Ojo / deuda técnica
- Índice copiado de `desiertos-bancarios` (fuente única: ese repo; sync manual).
- El endpoint de búsqueda del SIE devuelve error de WAF ("Ha tecleado un carácter no
  válido…"); las series se descubren/ojean sondeando IDs con `/series/{ids}/datos/...`
  en lotes de ≤20 IDs y ventanas de ≤5 años.