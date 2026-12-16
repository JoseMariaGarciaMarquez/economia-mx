# Especificación — Monitor de la economía mexicana

Documento de referencia del proyecto: qué es, con qué criterio juzga, de dónde salen los datos,
cómo se actualiza y qué se publica. Si algo aquí contradice al código, **manda el código**
(`src/semaforo.py` para las reglas, `src/config.py` y `src/inegi.py` para las series) y este
documento se corrige.

- Sitio público: https://josemariagarciamarquez.github.io/economia-mx/
- Repo: https://github.com/JoseMariaGarciaMarquez/economia-mx (público, rama `main`)
- Bitácora de trabajo: `NOTES.md` · Pendientes: Cueva Board, proyecto `economia-mx`

---

## 1. Propósito y público

Responder a **"¿cómo va la economía de México?"** para cualquier persona, sin instalar nada:
un veredicto, seis temas con semáforo y gráficas con su contexto. El público solo ve
resultados; no necesita tokens, Python ni los datos crudos.

No es consejo de inversión ni pronóstico: describe el último dato disponible de cada fuente.

**Otros usos de los datos:** el newsletter *El Punto* (proyecto aparte) toma de aquí las cifras y
el análisis de su sección económica semanal. Por eso un cambio de definición o de regla debe
anotarse en `NOTES.md` con fecha: las cifras ya publicadas allá dejan de ser comparables.

## 2. Principios editoriales

1. **Severidad.** Se juzga como lo haría un economista exigente (referencia: Juan Ramón Rallo):
   no se premia lo que solo parece bueno. Ejemplos: que suban las remesas no es fortaleza;
   la inversión extranjera récord puede ser reinversión; registrar a alguien en el IMSS por
   decreto no es crear empleo productivo; inflación "dentro del rango" pero lejos del 3 % no
   es éxito.
2. **La economía no son solo números.** Cada gráfica lleva notas de **"Lo que los números no
   dicen"**: instituciones, certeza jurídica, crimen, decisiones de política. Ver §7.
3. **Reglas explícitas y auditables.** Cada semáforo muestra sus reglas en "¿Por qué este
   semáforo?". Nada de juicios ocultos.
4. **Cada dato con su fecha de corte.** Las fuentes publican con rezagos distintos; nunca se
   presenta un dato viejo como actual.
5. **Nunca una cifra sin fuente**, y se contrasta con los datos propios antes de afirmar
   (ej.: la inflación cerró 2020 en 3.15 %; no se puede decir "sin tocar la meta desde 2019").
6. **Solo periodos completos en los agregados anuales** (4 trimestres / 12 meses).

## 3. Qué publica

| Pestaña | Contenido |
|---|---|
| Resumen | Veredicto general + 6 tarjetas con semáforo, dato clave, corte y minigráfica |
| Crecimiento | PIB y brecha, quién empuja el crecimiento, gasto público vs privado, exceso público, inversión |
| Precios | Inflación general y subyacente vs meta, tasa nominal y real, tipo de cambio |
| Empleo | Informalidad, desocupación OIT, subocupación, condiciones críticas, salarios reales |
| Finanzas públicas | Déficit amplio (RFSP), deuda neta interna/externa, crecimiento real de la deuda |
| Sector externo | Cobertura de reservas, reservas en USD, remesas (USD vs pesos reales), balanza |
| Bienestar | PIB per cápita real (variación y nivel) |
| Territorio | Exposición de los 32 estados a cada choque (mapa y ranking) |

Enlaces directos por pestaña: `…/economia-mx/#externo`, `#territorio`, etc.

## 4. Reglas del semáforo (resumen)

Estados: **bien / vigilar / alerta**. Cuando un tema tiene varios criterios, gana el peor.

| Tema | Criterios |
|---|---|
| Crecimiento | PIB real a/a: bien ≥ 2.5 %, vigilar 0.5–2.5 %, alerta < 0.5 % (la población crece ~0.8 %) · **calidad**: alerta si la demanda privada se contrae (4 trim.) o el exceso público > 0.5 pp; vigilar si > 0.25 pp |
| Precios | General y subyacente, distancia a la meta de 3 %: bien ≤ 0.5 pp, vigilar ≤ 1 pp, alerta > 1 pp |
| Empleo | Informalidad y subocupación (Δ 12 m): bien ≤ 0, vigilar ≤ +0.5 pp, alerta > +0.5 pp · desocupación OIT 12 m: bien ≤ 3.5 %, vigilar ≤ 4.5 % · remuneraciones reales: bien > 0, vigilar > −2 % |
| Finanzas públicas | RFSP 12 m: bien ≤ 2 % del PIB, vigilar ≤ 4 %, alerta > 4 % · deuda: bien si crece en términos reales ≤ PIB; si no, vigilar < 50 % del PIB, alerta ≥ 50 % · vigilar si tasa real > crecimiento (r > g) |
| Sector externo | Cobertura (reservas / importación promedio de 12 m): bien ≥ 4 meses, vigilar 3–4, alerta < 3 · vigilar si la cobertura cae ≥ 0.5 meses en un año · reservas USD 12 m: vigilar ≤ −5 %, alerta ≤ −10 % · remesas en pesos reales 12 m: vigilar ≤ −5 % (como máximo vigilar) |
| Bienestar | PIB per cápita real del último año completo: bien ≥ 2 %, vigilar 0.5–2 %, alerta < 0.5 % |
| **Veredicto** | alerta si ≥ 2 temas en alerta · vigilar si hay 1 en alerta o ≥ 2 en vigilar · bien en otro caso |

Cambiar una regla = editar `src/semaforo.py` (regla y su texto en `reglas`), anotar el porqué
en `NOTES.md` y actualizar esta tabla.

## 5. Fuentes de datos

| Fuente | Qué aporta | Acceso |
|---|---|---|
| Banxico SIE (API) | Cuentas nacionales, INPC, salarios, remesas, comercio, tipo de cambio, TIIE, reservas, M2, deuda, RFSP | Token propio `.banxico.token` |
| INEGI (API BIE-BISE) | ENOE mensual: participación, desocupación, subocupación, TCCO, informalidad | Token propio `.inegi.token` |
| FRED (OCDE) | Desocupación desestacionalizada | Pública |
| Banco Mundial (WDI) | Población (PIB per cápita) | Pública |
| desiertos-bancarios (CNBV/CONAPO 2020) | Índices territoriales de inclusión y carencias | Archivo local |
| Natural Earth | Límites estatales del mapa | Dominio público |

Las notas de contexto citan además prensa e informes (Expansión, El Financiero, Bloomberg Línea,
IMCO, IEP, Moody's, SciELO, IMEF…), con enlace en cada nota.

## 6. Arquitectura

```
python main.py [--refresh]
  1/7 descarga (scripts/download_data.py → data/raw, caché)
  2/7 montaje mensual/trimestral/anual (src/build.py → data/processed)
  3/7 derivados: tasas, reales, cobertura, deuda/PIB, calidad (src/derive.py)
  4/7 ficha + fase del ciclo (src/analyze.py) → outputs/resumen_coyuntura.txt
  5/7–6/7 gráficas PNG, territorio y exposición (src/report.py, territorio.py, exposicion.py)
  7/7 dashboard HTML + datos web (src/export_web.py → web/src/data.json)
      → compila web/ (React + TS + Vite + ECharts) en UN solo HTML
      → outputs/monitor.html  y  docs/index.html (copia pública para GitHub Pages)
```

- Semáforo y veredicto: `src/semaforo.py`.
- Contexto cualitativo: `src/contexto.py` (§7).
- Front: `web/src/` (`components/Grafica.tsx` dibuja cada gráfica y sus notas).
- Primera vez en una máquina nueva: `pip install -r requirements.txt`, `cd web && npm install`,
  y los dos archivos de token.

## 7. Contexto: "Lo que los números no dicen"

- Archivo: `src/contexto.py` → `CONTEXTO[tema][título exacto de la gráfica] = [notas]`.
  Cada nota: `titulo`, `texto`, `fuente`, `url` (opcional). Se muestra debajo de su gráfica.
- **No entra en el semáforo**: los números se juzgan con reglas; el contexto informa al lector.
- Dos tipos de nota: **hecho con fuente** (noticia, informe, dato oficial) o **"lectura del
  monitor"** (criterio propio, marcado como tal).
- Si se renombra una gráfica, `main.py` avisa con `⚠ contexto sin gráfica`: mover la nota al
  título nuevo.
- **Caduca.** Cada actualización mensual se revisa nota por nota (§8) y se actualiza la constante
  `REVISADO`.
- Tono: directo y crítico, sin afirmar más de lo que dice la fuente (ej.: remesas y crimen →
  "sospecha fundada, prueba escasa").

## 8. Calendario y procedimiento de actualización

### Cuándo

**Una vez al mes, a fin de mes (entre el día 28 y el 2 del mes siguiente).** En esa ventana ya
salió casi todo lo del mes anterior. Fechas aproximadas (confirmar en los calendarios de difusión
de INEGI y Banxico):

| Dato | Frecuencia | Sale aprox. |
|---|---|---|
| Inflación (INPC) | quincenal / mensual | días 9 y 24 |
| ENOE (empleo) | mensual | ~día 26–28 del mes siguiente |
| Balanza comercial | mensual | ~día 26–28 del mes siguiente |
| Finanzas públicas y deuda (SHCP) | mensual | ~día 30 del mes siguiente |
| Remesas | mensual | primeros días del segundo mes después |
| IGAE | mensual | ~7 semanas después |
| PIB oportuno | trimestral | último día hábil de ene / abr / jul / oct |
| PIB por componentes de demanda | trimestral | ~8 semanas tras el trimestre |
| Reservas | semanal | martes |
| Tasa de Banxico | 8 decisiones al año | jueves, según su calendario |

**Actualizaciones extra:** tras el PIB oportuno, si no coincide con la mensual (en enero
coincide y además cierra el año, lo que cambia Bienestar), y ante eventos que vuelvan obsoleta
una nota de contexto (cambio de calificación, decisión de Banxico, T-MEC, etc.).

### Cómo (lista de verificación)

1. `python main.py --refresh` → debe terminar con "Pipeline completo" y sin `⚠` ni `ERROR`.
2. **Cortes:** cada tema debe avanzar su fecha de corte. Si una fuente no se actualizó (rezago del
   SIE), anotarlo; no inventar datos.
3. **Semáforos:** comparar con el mes anterior. Si un tema cambió de estado, entender por qué
   antes de publicar.
4. **Contexto:** revisar `src/contexto.py` nota por nota: ¿sigue siendo cierta? ¿hay cifras más
   recientes? ¿pasó algo nuevo que merezca nota? Actualizar `REVISADO`.
5. **Revisión visual:** abrir `outputs/monitor.html` (o captura headless) y recorrer las pestañas.
6. **Publicar:** `git add -A && git commit -m "Datos <mes> <año>" && git push` → el sitio se
   actualiza en 1–2 minutos; comprobar el enlace público.
7. **Cerrar:** una línea en `NOTES.md` y en Cueva marcar la tarea del mes como hecha y **crear la
   del mes siguiente** (Cueva no tiene repetición mensual).

## 9. Publicación y seguridad

- **Se publica:** el código, `docs/index.html` (el monitor con los datos ya incrustados),
  `NOTES.md`, este documento.
- **Nunca se publica:** `.banxico.token`, `.inegi.token`, `data/raw`, `data/processed`,
  `outputs/` (todo en `.gitignore`).
- `NOTES.md` es **público**: no escribir ahí nada personal ni privado.
- Antes de un push con archivos nuevos, revisar que no contengan tokens ni rutas personales.

## 10. Limitaciones conocidas

- "Meses de importación" exagera la necesidad de reservas por la maquila; la métrica ARA del FMI
  no tiene frecuencia mensual.
- La deuda neta oficial no incluye deudas de Pemex con proveedores ni pasivos de pensiones.
- La brecha de producción al final de la muestra es provisional (se revisa con datos nuevos).
- El PIB per cápita es un promedio: no dice cómo se reparte ni capta la economía ilegal.
- Territorio usa índices de 2020 y, para remesas, carencias como aproximación (falta la serie
  estatal de Banxico).
- Empleo: falta la desocupación ampliada (PNEA disponible) como serie.
