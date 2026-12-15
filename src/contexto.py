"""'Lo que los números no dicen': contexto cualitativo curado, debajo de cada gráfica del monitor.

Clave: tema → título exacto de la gráfica (export_web.G) → lista de notas. Cada nota lleva fuente
y, si hay, URL. NO entra en el semáforo. Es texto con fecha: CADUCA → revisar en cada actualización
(export_web avisa si un título ya no existe).

Tipos de nota: hecho con fuente (noticia, informe) o "lectura del monitor" (criterio propio,
marcado como tal). Nunca cifras sin fuente.
"""
from __future__ import annotations

REVISADO = "2026-12-15"

C = dict  # una nota: titulo, texto, fuente, url (opcional)

CONTEXTO: dict[str, dict[str, list[dict[str, str]]]] = {
    "crecimiento": {
        "Exceso público: ¿el gobierno aporta más de lo que pesa?": [
            C(titulo="El 'ajuste' de 2025 se hizo recortando obra",
              texto="El exceso negativo de 2025 vino sobre todo del desplome de la inversión pública (más de "
                    "−20 % anual): el rubro más fácil de recortar y el que construye capacidad futura. Bajar el "
                    "déficit así no es consolidación de calidad.",
              fuente="lectura del monitor con datos de Banxico SIE"),
        ],
        "Crecimiento real y brecha de producción": [
            C(titulo="Rebote sobre una base débil",
              texto="El PIB creció 0.9 % trimestral en 2026T3 (3.3 % anual), pero 2025 cerró en 0.66 % y "
                    "el ingreso por persona cayó. En mayo Moody's proyectaba menos de 1 % para 2026: crecer "
                    "rápido después de estancarse no es lo mismo que crecer sostenidamente.",
              fuente="INEGI vía Expansión, 30-oct-2026; Moody's, 20-may-2026",
              url="https://expansion.mx/economia/2026/10/30/pib-de-mexico-crece-0-9-en-tercer-trimestre-inegi"),
        ],
        "¿Quién empuja el crecimiento?": [
            C(titulo="Mucho comercio, poco valor agregado",
              texto="En 2026T2 las exportaciones aportaron +6.1 pp y las importaciones restaron −6.5 pp: se "
                    "mueve mucho volumen, pero gran parte es ensamble de insumos importados. El sector externo "
                    "neto resta. La pregunta no es cuánto se exporta sino cuánto valor se queda en México.",
              fuente="lectura del monitor con datos de Banxico SIE"),
        ],
        "Gasto público vs demanda privada": [
            C(titulo="Se acercan las intermedias de 2027",
              texto="En el histórico del monitor el gasto público se acelera en años electorales (2006, 2018, "
                    "2024 marcaron 'vigilar'). Con elecciones federales en junio de 2027, un repunte del gasto "
                    "en 2026–27 sería esperable y no indicaría salud de la economía privada.",
              fuente="lectura del monitor (backtest 2006–2026)"),
        ],
        "Inversión privada vs pública": [
            C(titulo="Certeza jurídica: el costo que no sale en la gráfica",
              texto="Tras la reforma judicial de 2024, empresas evitan los tribunales mexicanos y prefieren "
                    "arbitraje; algunas reconsideran planes de inversión. La inversión privada tocó mínimos de "
                    "tres años. El Plan México (ventanilla única, permisos en 30–90 días, may-2026) ataca "
                    "trámites, no la confianza en los jueces.",
              fuente="Bloomberg vía La República; El CEO; IMCO, may-2026",
              url="https://elceo.com/economia/inversion-privada-toca-minimo-de-3-anos-economia-de-mexico-requiere-de-nuevos-motores-de-crecimiento/"),
            C(titulo="IED récord no es lo mismo que inversión nueva",
              texto="La Secretaría de Economía reportó 34,968 mdd de inversión extranjera directa en 2026S1, "
                    "récord para un semestre. Pero buena parte de la IED en México suele ser reinversión de "
                    "utilidades de empresas ya instaladas, no plantas nuevas; y convive con inversión interna "
                    "en mínimos.",
              fuente="Secretaría de Economía vía El Imparcial, 12-oct-2026",
              url="https://www.elimparcial.com/mexico/2026/10/12/sheinbaum-apuesta-por-la-inversion-privada-para-reactivar-la-economia-de-mexico-destraban-21-proyectos-por-3-mil-750-millones-de-dolares/"),
        ],
    },
    "precios": {
        "Inflación y meta de Banxico": [
            C(titulo="Parte de la inflación la pone el propio gobierno",
              texto="A inicios de 2026 subieron IEPS a bebidas azucaradas y cigarros y aranceles a mercancías de "
                    "China; Banxico pausó sus recortes en febrero por esa presión. Son impuestos que se pagan en "
                    "el precio aunque no se llamen inflación monetaria.",
              fuente="Minuta de Banxico vía Bloomberg Línea, 2026",
              url="https://www.bloomberglinea.com/latinoamerica/mexico/minuta-banxico-mayoria-de-miembros-ve-mayor-cautela-en-recortes-ante-alza-de-impuestos-y-aranceles/"),
            C(titulo="Cinco años sin acercarse a la meta",
              texto="Cierres de año desde 2021: 7.4, 7.8, 4.7, 4.2 y 3.7 %; ninguno a menos de 0.5 pp del 3 %. "
                    "Vivir en 3.5–4 % 'dentro del rango' es aceptar ~1 % de poder de compra perdido de más "
                    "cada año.",
              fuente="lectura del monitor con INPC (INEGI)"),
        ],
        "Tasa de interés: nominal y real": [
            C(titulo="Recortes con la inflación lejos de la meta",
              texto="Banxico bajó la tasa objetivo a 6.25 % el 5-nov-2026 con inflación general cerca de 3.9 % y "
                    "subyacente 3.6 %. La tasa real (~2.7 %) quedó en zona neutral: ya no frena. Un banco central "
                    "estricto esperaría a ver la inflación en 3 % antes de seguir recortando.",
              fuente="Banxico, anuncio de política monetaria, nov-2026",
              url="https://www.banxico.org.mx/publicaciones-y-prensa/anuncios-de-las-decisiones-de-politica-monetaria/%7B43236252-D06E-5231-27E8-058810A86A52%7D.pdf"),
        ],
        "Tipo de cambio": [
            C(titulo="El 'súper peso' se desinfla",
              texto="De ~17.3 por dólar en septiembre a ~19.8 en diciembre (promedios mensuales; FIX del 9-dic: "
                    "19.76), ~15 % en un trimestre. Un peso fuerte "
                    "abarató importaciones y ayudó a la inflación, pero castigó a exportadores y a quienes "
                    "reciben remesas; su reversa hace lo contrario.",
              fuente="Banxico, tipo de cambio FIX",
              url="https://www.banxico.org.mx/apps/dao-web/4/52/Fix48.html?fecha=09-12-2026"),
        ],
    },
    "empleo": {
        "Desocupación oficial (OIT)": [
            C(titulo="El 3 % que esconde un 10 %",
              texto="Sumando a quienes no buscan trabajo pero están disponibles para trabajar, la desocupación "
                    "ampliada de 2025 fue ~10.3 % (U-5). No es maquillaje: la definición OIT se usa desde 2005; "
                    "simplemente mide otra cosa en un país sin seguro de desempleo.",
              fuente="ENOE 2025, boletines trimestrales de INEGI (cálculo del monitor)"),
        ],
        "Subocupación": [
            C(titulo="La única mejora del bloque",
              texto="Bajó ~0.4 pp en un año: hay menos ocupados que quieren más horas. Convive con más "
                    "informalidad: más gente trabaja, pero no en mejores empleos.",
              fuente="lectura del monitor con ENOE (INEGI)"),
        ],
        "Informalidad laboral (TIL1)": [
            C(titulo="Formalización por decreto",
              texto="Desde ene-2026 repartidores y conductores de plataformas deben estar en el IMSS (más de "
                    "1.25 millones de personas a marzo). Mejora el registro, pero la informalidad no baja: "
                    "subió +0.29 pp en un año. Formalizar papeles no es lo mismo que crear empleos productivos.",
              fuente="IMSS-STPS, boletín 002/2026",
              url="https://www.imss.gob.mx/sites/all/statics/i2f_news/BOLET%C3%8DN%20DE%20PRENSA.%20002.pdf"),
        ],
        "Salarios reales": [
            C(titulo="Salario mínimo 2027: +10.5 %",
              texto="Pasa de $315.04 a $348.12 diarios (+5 % en la frontera); es el menor aumento desde 2019 y "
                    "Scotiabank habla de un 'punto de inflexión'. Si el mínimo crece más que la productividad, "
                    "el costo se paga en precios o en más informalidad, sobre todo en pequeñas empresas.",
              fuente="Expansión, 7-dic-2026",
              url="https://politica.expansion.mx/mexico/2026/12/07/salario-minimo-2027-aumenta-10-5"),
            C(titulo="Jornada de 40 horas, en escalones",
              texto="48 h en 2026, 46 en 2027 y así hasta 40 en 2030, sin bajar el salario: cada escalón sube "
                    "~4 % el costo por hora trabajada. Se sumará al alza del mínimo.",
              fuente="EY / Expansión, reforma constitucional 2025–2026",
              url="https://expansion.mx/carrera/2025/12/04/ruta-oficial-semana-laboral-40-horas-que-cambiara"),
        ],
        "Condiciones críticas de ocupación (TCCO)": [
            C(titulo="Por qué sube aunque nadie gane menos",
              texto="La TCCO cuenta a quien gana menos de un salario mínimo. Con el mínimo subiendo 10–20 % "
                    "al año, más gente queda por debajo de la nueva línea sin haber perdido ingreso.",
              fuente="lectura del monitor; definición ENOE (INEGI)"),
        ],
    },
    "fiscal": {
        "Crecimiento real de la deuda": [
            C(titulo="r < g hoy, por poco y quizá por poco tiempo",
              texto="Con el PIB creciendo 3.3 % y una tasa real de ~2.7 %, la deuda no se alimenta sola este "
                    "trimestre. Si el crecimiento vuelve al ~1 % de la última década, con déficit de 4 % la "
                    "deuda/PIB sube de forma automática.",
              fuente="lectura del monitor"),
        ],
        "Déficit amplio del sector público": [
            C(titulo="Último escalón del grado de inversión",
              texto="Moody's bajó a México de Baa2 a Baa3 el 20-may-2026 por una consolidación fiscal más lenta "
                    "de lo prometido y el apoyo continuo a Pemex. Fitch ya estaba en BBB-. Un escalón más y la "
                    "deuda mexicana sería 'bono basura' para ambas.",
              fuente="Expansión, 20-may-2026",
              url="https://expansion.mx/economia/2026/05/20/moodys-baja-la-calificacion-crediticia-de-mexico-por-debilidad-fiscal"),
        ],
        "Deuda neta: interna y externa": [
            C(titulo="Pemex: el agujero que paga el contribuyente",
              texto="El gobierno apoyó a Pemex con más de 40 mil mdd en 2025 y destinó ~14 mil mdd en 2026 a "
                    "su deuda. Moody's (B1) prevé flujo libre negativo de ~7 mil mdd al año hasta 2029: los "
                    "apoyos seguirán al menos hasta 2028.",
              fuente="Moody's vía Expansión y El Financiero, 27-may-2026",
              url="https://expansion.mx/economia/2026/05/27/moodys-pemex-bajo-presion-pese-apoyo-millonario-gobierno"),
            C(titulo="Lo que no entra en la deuda neta",
              texto="Las cuentas por pagar de Pemex a proveedores y los pasivos de pensiones no aparecen en la "
                    "deuda neta oficial: el porcentaje del PIB es un piso, no un techo.",
              fuente="lectura del monitor"),
        ],
    },
    "externo": {
        "Cobertura de las reservas": [
            C(titulo="Las reservas no bajan: lo que baja es la cobertura",
              texto="En dólares la reserva está en máximos (~256 mil mdd) pero plana, mientras las importaciones "
                    "crecieron ~25 % (prom. 12 m). Buena parte de lo importado es insumo de maquila (IMMEX) que "
                    "se reexporta, así que 'meses de importación' exagera la necesidad; el FMI usa su métrica "
                    "ARA (adecuado entre 100 y 150 %).",
              fuente="Banxico SIE; FMI, metodología ARA",
              url="https://www.proyectosmexico.gob.mx/por-que-invertir-en-mexico/economia-solida/politica-monetaria/"),
        ],
        "¿Bajan las reservas?": [
            C(titulo="El seguro del FMI se achica",
              texto="En nov-2026 la Línea de Crédito Flexible bajó de 24 mil a 18 mil mdd (150 % de la cuota). "
                    "Las autoridades lo leen como menor riesgo; también es menos colchón. Y las reservas "
                    "apenas igualan la deuda externa neta del sector público.",
              fuente="Comunicado SHCP-Banxico, nov-2026; Expansión 12-nov-2026",
              url="https://expansion.mx/economia/2026/11/12/fmi-reduce-acceso-linea-credito-flexible-mexico"),
        ],
        "Remesas: dólares vs poder de compra": [
            C(titulo="Más dólares, menos envíos, menos pesos",
              texto="Ene–sep 2026: +2.1 % en dólares, pero −2.7 % en número de operaciones y envío promedio de "
                    "391 a 411 USD. Menos migrantes enviando montos mayores es compatible con ahorro repatriado "
                    "por miedo a deportaciones y con el impuesto de 1 % al envío en efectivo desde ene-2026.",
              fuente="Banxico vía Crónica/EFE, 3-nov-2026",
              url="https://www.cronica.com.mx/nacional/2026/11/03/las-remesas-que-recibe-mexico-crecen-un-21-en-los-primeros-nueve-meses-de-2026/"),
        ],
        "Remesas mensuales": [
            C(titulo="Remesas y crimen organizado: sospecha fundada, prueba escasa",
              texto="Signos Vitales estimó que ~7.5 % de las remesas de 2022 podría tener vínculo ilícito; un "
                    "estudio halló que en la pandemia crecieron 23 % en zonas metropolitanas con alta presencia "
                    "criminal vs 8.5 % en el resto; en Bochil (Chiapas) y Culiacán hubo remesas "
                    "desproporcionadas a su migración. Reuters documentó personas pagadas por el Cártel de "
                    "Sinaloa para cobrar 'remesas', sin casos judiciales; el IMEF advierte que correlación no es "
                    "lavado. Un municipio con remesas récord y pobreza intacta es bandera roja, no buena noticia.",
              fuente="Economía, Sociedad y Territorio (2024); IMEF; MVS 22-may-2024",
              url="https://www.scielo.org.mx/scielo.php?script=sci_arttext&pid=S1405-84212024000300011"),
            C(titulo="Las remesas no son fortaleza",
              texto="Son el ingreso de quienes la economía mexicana no pudo emplear bien. Su caída duele a los "
                    "hogares más pobres, pero su subida no indica una economía más sana.",
              fuente="lectura del monitor"),
        ],
    },
    "bienestar": {
        "Crecimiento del PIB per cápita real": [
            C(titulo="Menos pobreza sin crecer: redistribución, no prosperidad",
              texto="La pobreza bajó de 36.3 % (2022) a 29.6 % (2024) por transferencias y salario mínimo, "
                    "mientras el PIB por persona apenas se movió; la carencia de acceso a salud aumentó. Es "
                    "real para los hogares, pero depende de un presupuesto con déficit, no de mayor "
                    "productividad. Además, la medición pasó del Coneval (autónomo, desaparecido) al INEGI.",
              fuente="INEGI, medición de pobreza 2024, vía El Financiero, 13-ago-2025",
              url="https://www.elfinanciero.com.mx/economia/2025/08/13/sheinbaum-logra-reducir-la-pobreza-en-mexico-pero-crece-carencia-en-salud-revela-inegi/"),
        ],
        "PIB per cápita real": [
            C(titulo="La violencia cuesta 11 % del PIB",
              texto="El Índice de Paz México 2026 estima el impacto económico de la violencia en 4 billones de "
                    "pesos en 2025 (~30 mil por persona). Bajó 11.4 % por la caída de homicidios (−22.7 %), "
                    "pero crecen la extorsión y el narcomenudeo: un impuesto privado que no aparece en ninguna "
                    "estadística fiscal.",
              fuente="Instituto para la Economía y la Paz, may-2026",
              url="https://www.visionofhumanity.org/wp-content/uploads/2026/05/Mexico-Peace-Index-2026-Spanish-web-1.pdf"),
            C(titulo="Un promedio que no ve la economía ilegal",
              texto="El PIB per cápita no dice cómo se reparte el ingreso ni capta la economía criminal, que en "
                    "algunas regiones sustituye al Estado en cobros y 'permisos'.",
              fuente="lectura del monitor"),
        ],
    },
}


def para(tema: str, titulo: str) -> list[dict[str, str]]:
    return CONTEXTO.get(tema, {}).get(titulo, [])


def huerfanos(graficas: dict[str, list[dict]]) -> list[str]:
    """Notas cuyo título ya no corresponde a ninguna gráfica (se renombró): avisar, no perderlas."""
    existentes = {(t, g["titulo"]) for t, gs in graficas.items() for g in gs}
    return [f"{t} › {g}" for t, gs in CONTEXTO.items() for g in gs if (t, g) not in existentes]
