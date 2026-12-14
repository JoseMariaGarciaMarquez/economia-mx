import { useMemo, useState } from 'react'
import Chart from './Chart'
import Grafica from './Grafica'
import SelectorRango from './SelectorRango'
import { datos } from '../datos'
import { num } from '../formato'
import { DIV_ADVERSO, DIV_FAVORABLE, DIV_NEUTRO, REJILLA, TEXTO_2 } from '../paleta'

const T = datos.territorio

/** Interpola neutro→polo según |v|/vmax (divergente de dos brazos, gris en la zona neutral ±0.05). */
function colorDiv(v: number, vmax: number): string {
  if (Math.abs(v) <= 0.05) return DIV_NEUTRO
  const t = Math.min(1, Math.abs(v) / vmax)
  const a = DIV_NEUTRO, b = v < 0 ? DIV_FAVORABLE : DIV_ADVERSO
  const h = (s: string, i: number) => parseInt(s.slice(1 + 2 * i, 3 + 2 * i), 16)
  const c = [0, 1, 2].map((i) => Math.round(h(a, i) + (h(b, i) - h(a, i)) * (0.25 + 0.75 * t)))
  return `rgb(${c.join(',')})`
}

function etiquetaImpacto(v: number): string {
  return v > 0.05 ? 'presión' : v < -0.05 ? 'alivio' : 'neutral'
}

export default function Territorio() {
  const [canal, setCanal] = useState<string>(new URLSearchParams(location.search).get('canal') ?? 'total')
  const [vista, setVista] = useState<'mapa' | 'ranking'>('mapa')
  const sel = T.canales.find((c) => c.clave === canal)
  const clave = canal === 'total' ? 'total' : `imp_${canal}`
  const vmax = Math.max(...T.estados.map((e) => Math.abs(e[clave] as number)), 0.01)

  const tooltip = useMemo(() => ({
    trigger: 'item',
    formatter: (p: { name: string }) => {
      const e = T.estados.find((x) => x.estado === p.name)
      if (!e) return p.name
      const v = e[clave] as number
      const alc = sel ? `<br/>Alcance (${sel.alcance}): ${num(e[`alc_${sel.clave}`] as number, 2)}` : ''
      return `<b>${p.name}</b><br/>Impacto: ${v > 0 ? '+' : ''}${num(v, 2)} σ (${etiquetaImpacto(v)})${alc}<br/>Población: ${num(e.poblacion, 1)} M`
    },
  }), [clave, sel])

  const opcMapa = useMemo(() => ({
    tooltip,
    series: [{
      type: 'map', map: 'mexico', roam: true, scaleLimit: { min: 1, max: 8 },
      left: 0, right: 0, top: 4, bottom: 4, selectedMode: false,
      label: { show: false },
      itemStyle: { borderColor: '#ffffff', borderWidth: 1 },
      emphasis: { label: { show: false }, itemStyle: { borderColor: '#191919', borderWidth: 1.5, areaColor: undefined } },
      data: T.estados.map((e) => ({ name: e.estado, value: e[clave] as number,
        itemStyle: { areaColor: colorDiv(e[clave] as number, vmax) },
        emphasis: { itemStyle: { areaColor: colorDiv(e[clave] as number, vmax) } } })),
    }],
  }), [clave, vmax, tooltip])

  const opcRanking = useMemo(() => {
    const filas = [...T.estados].sort((a, b) => (a[clave] as number) - (b[clave] as number))
    return {
      grid: { left: 8, right: 48, top: 8, bottom: 8, containLabel: true },
      tooltip,
      xAxis: { type: 'value', axisLabel: { color: TEXTO_2 }, splitLine: { lineStyle: { color: REJILLA } } },
      yAxis: { type: 'category', data: filas.map((f) => f.estado), axisLabel: { color: TEXTO_2, fontSize: 11 },
               axisTick: { show: false }, axisLine: { show: false } },
      series: [{
        type: 'bar', barWidth: '62%',
        data: filas.map((f) => ({ name: f.estado, value: f[clave] as number,
          itemStyle: { color: colorDiv(f[clave] as number, vmax), borderRadius: 2 } })),
        label: { show: true, position: 'right', color: TEXTO_2, fontSize: 10,
                 formatter: (p: { value: number }) => (p.value > 0 ? '+' : '') + num(p.value, 2) },
      }],
    }
  }, [clave, vmax, tooltip])

  // Los 3 más presionados y los 3 más aliviados: lectura rápida sin hover.
  const orden = [...T.estados].sort((a, b) => (b[clave] as number) - (a[clave] as number))
  const extremos = { presion: orden.slice(0, 3).filter((e) => (e[clave] as number) > 0.05),
                     alivio: orden.slice(-3).reverse().filter((e) => (e[clave] as number) < -0.05) }

  return (
    <div className="space-y-5">
      <section className="rounded-xl border border-slate-200 bg-white p-5">
        <h2 className="text-xl font-bold">¿A quién le pega la coyuntura?</h2>
        <p className="mt-2 text-slate-700">
          Cada choque nacional (inflación, salario mínimo, remesas, tasa) llega con distinta fuerza a cada
          estado según su inclusión financiera y sus carencias. Rojo = presión, azul = alivio.
        </p>
        <details className="mt-3 text-sm text-slate-500">
          <summary className="cursor-pointer select-none hover:text-slate-700">Cómo se calcula y limitaciones</summary>
          <pre className="mt-2 whitespace-pre-wrap font-sans">{T.texto}</pre>
        </details>
      </section>

      <div role="tablist" className="flex flex-wrap gap-2">
        {[{ clave: 'total', nombre: 'Neto (todos)' }, ...T.canales].map((c) => (
          <button key={c.clave} role="tab" aria-selected={canal === c.clave} onClick={() => setCanal(c.clave)}
            className={`rounded-full border px-3 py-1 text-sm ${canal === c.clave ? 'border-slate-800 bg-slate-800 text-white' : 'border-slate-300 bg-white text-slate-700 hover:border-slate-500'}`}>
            {c.nombre}
          </button>
        ))}
      </div>

      <div className="grid gap-4 lg:grid-cols-5">
        <figure className="min-w-0 rounded-xl border border-slate-200 bg-white p-4 lg:col-span-3">
          <div className="mb-2 flex flex-wrap items-start justify-between gap-2">
            <figcaption className="text-sm font-semibold">
              Impacto por estado {sel ? `— ${sel.nombre}` : '— suma de los cuatro canales'} (σ = z · alcance)
            </figcaption>
            <div role="tablist" className="flex shrink-0 overflow-hidden rounded-md border border-slate-300 text-xs">
              {(['mapa', 'ranking'] as const).map((v) => (
                <button key={v} role="tab" aria-selected={vista === v} onClick={() => setVista(v)}
                  className={`whitespace-nowrap px-2.5 py-1 ${vista === v ? 'bg-slate-800 text-white' : 'bg-white text-slate-600 hover:bg-slate-100'}`}>
                  {v === 'mapa' ? 'Mapa' : 'Ranking'}
                </button>
              ))}
            </div>
          </div>
          <Leyenda vmax={vmax} />
          {vista === 'mapa'
            ? <>
                <Chart opciones={opcMapa} alto={window.innerWidth < 640 ? 300 : 440} />
                <p className="text-xs text-slate-400">Pasa el cursor por un estado para ver el detalle; rueda o pellizco para acercar (útil en el centro del país).</p>
              </>
            : <Chart opciones={opcRanking} alto={760} />}
          <div className="mt-3 grid gap-3 text-sm sm:grid-cols-2">
            <Extremos titulo="Más presión" color={DIV_ADVERSO} filas={extremos.presion} clave={clave} />
            <Extremos titulo="Más alivio" color={DIV_FAVORABLE} filas={extremos.alivio} clave={clave} />
          </div>
        </figure>
        <div className="min-w-0 space-y-4 lg:col-span-2">
          {(sel ? [sel] : T.canales).map((c) => (
            <div key={c.clave} className="rounded-xl border border-slate-200 bg-white p-4">
              <div className="flex items-baseline justify-between gap-2">
                <h3 className="font-semibold">{c.nombre}</h3>
                <span className="text-xs text-slate-400">{c.corte}</span>
              </div>
              <p className="mt-1 text-2xl font-bold tabular-nums">{c.valor > 0 ? '+' : ''}{num(c.valor, 1)} <span className="text-sm font-normal text-slate-500">{c.unidad}</span></p>
              <p className="text-sm text-slate-600">z = {num(c.z, 2)} → <b>{c.lectura}</b></p>
              <p className="mt-1 text-xs text-slate-500">Llega vía: {c.alcance} (alcance medio {num(c.alcance_medio, 2)})</p>
            </div>
          ))}
          {sel && (
            <>
              <div className="flex justify-end"><SelectorRango /></div>
              <Grafica spec={{ titulo: `Historia del choque: ${sel.nombre}`, series: [sel.serie], tipo: 'linea',
                nota: 'Línea punteada = neutral.', referencia: [{ valor: 0, etiqueta: 'neutral' }], unidad: sel.unidad }} />
            </>
          )}
        </div>
      </div>
    </div>
  )
}

/** Escala divergente simétrica: alivio (azul) ← 0 → presión (rojo). */
function Leyenda({ vmax }: { vmax: number }) {
  const pasos = Array.from({ length: 11 }, (_, i) => colorDiv(-vmax + (2 * vmax * i) / 10, vmax))
  return (
    <div className="mb-1 flex items-center gap-2 text-xs text-slate-500" aria-label="Escala de color">
      <span className="whitespace-nowrap">alivio −{num(vmax, 2)}</span>
      <span className="h-2.5 max-w-xs flex-1 rounded-sm" style={{ background: `linear-gradient(to right, ${pasos.join(',')})` }} />
      <span className="whitespace-nowrap">+{num(vmax, 2)} presión</span>
    </div>
  )
}

function Extremos({ titulo, color, filas, clave }:
  { titulo: string; color: string; filas: typeof T.estados; clave: string }) {
  return (
    <div>
      <p className="font-semibold" style={{ color: TEXTO_2 }}>
        <span className="mr-1.5 inline-block h-2.5 w-2.5 rounded-sm align-middle" style={{ background: color }} />{titulo}
      </p>
      {filas.length === 0
        ? <p className="text-slate-400">Ningún estado</p>
        : <ol className="mt-0.5 text-slate-700">
            {filas.map((e) => (
              <li key={e.estado} className="flex justify-between gap-2 tabular-nums">
                <span>{e.estado}</span><span>{(e[clave] as number) > 0 ? '+' : ''}{num(e[clave] as number, 2)} σ</span>
              </li>
            ))}
          </ol>}
    </div>
  )
}
