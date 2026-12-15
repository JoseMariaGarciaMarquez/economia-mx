import { useMemo } from 'react'
import Chart from './Chart'
import { datos } from '../datos'
import { fecha, num } from '../formato'
import { ESTADO, REJILLA, SERIE, TEXTO, TEXTO_2 } from '../paleta'
import { useStore, type Rango } from '../store'
import type { GraficaSpec, Punto, Serie } from '../types'

const ANIOS: Record<Rango, number | null> = { '5a': 5, '10a': 10, todo: null }

/** Fecha de inicio común a todas las series de la gráfica (n años antes del dato más reciente). */
function inicio(ss: Serie[], rango: Rango): string {
  const n = ANIOS[rango]
  const ult = ss.map((s) => s.datos.at(-1)?.[0] ?? '').sort().at(-1) ?? ''
  if (n === null || !ult) return ''
  const [a, m] = ult.split('-').map(Number)
  return `${a - n}-${String(m).padStart(2, '0')}-01`
}

/** Una serie "_prov" se dibuja con el color de su serie base, punteada y sin entrada propia de color. */
function colorDe(ids: string[], id: string): string {
  const base = id.endsWith('_prov') ? id.slice(0, -5) : id
  const visibles = ids.filter((i) => !i.endsWith('_prov'))
  return SERIE[Math.max(0, visibles.indexOf(base)) % SERIE.length]
}

export function opcionesGrafica(spec: GraficaSpec, rango: Rango) {
  const ss: [string, Serie][] = spec.series.map((id) => [id, datos.series[id]])
  const freq = ss[0][1].freq
  const unidad = spec.unidad || ss[0][1].unidad
  const desde = inicio(ss.map(([, s]) => s), rango)
  const nVisibles = spec.series.filter((i) => !i.endsWith('_prov')).length
  const barras = spec.tipo === 'barras' || spec.tipo === 'barras_apiladas'
  const apilar = spec.tipo === 'barras_apiladas' || spec.tipo === 'area_apilada'

  const series = ss.map(([id, s], i) => {
    const color = colorDe(spec.series, id)
    const prov = id.endsWith('_prov')
    const base = {
      name: s.nombre,
      data: s.datos.filter(([f]) => f >= desde) as Punto[],
      itemStyle: { color, borderRadius: barras ? (apilar ? 0 : [2, 2, 0, 0]) : 0 },
      emphasis: { focus: 'series' as const },
      ...(apilar ? { stack: 'total' } : {}),
    }
    // Solo la primera serie lleva las marcas (referencias horizontales y bandas de estado)
    const lineas = i === 0 ? spec.referencia.filter((r) => r.valor !== undefined) : []
    const rangosY = i === 0 ? spec.referencia.filter((r) => r.desde !== undefined) : []
    const bandas = i === 0 ? (spec.bandas ?? []).filter((b) => b.hasta >= desde) : []
    const extra = {
      ...(lineas.length ? {
        markLine: {
          silent: true, symbol: 'none',
          lineStyle: { color: TEXTO_2, type: 'dashed' as const, width: 1 },
          label: { color: TEXTO_2, fontSize: 11, position: 'insideEndTop' as const },
          data: lineas.map((r) => ({ yAxis: r.valor, label: { formatter: r.etiqueta } })),
        },
      } : {}),
      ...(rangosY.length || bandas.length ? {
        markArea: {
          silent: true,
          label: { color: TEXTO_2, fontSize: 11, position: 'insideTopLeft' as const },
          data: [
            ...rangosY.map((r) => [
              { yAxis: r.desde, name: r.etiqueta, itemStyle: { color: 'rgba(10,172,35,0.07)' } },
              { yAxis: r.hasta },
            ]),
            // Bandas en el eje x: periodos que una regla marcó vigilar/alerta
            ...bandas.map((b) => [
              { xAxis: b.desde < desde ? desde : b.desde,
                itemStyle: { color: ESTADO[b.estado].color, opacity: 0.12 } },
              { xAxis: b.hasta },
            ]),
          ],
        },
      } : {}),
    }
    if (barras) return { ...base, ...extra, type: 'bar' as const, barMaxWidth: 14 }
    return {
      ...base, ...extra, type: 'line' as const, showSymbol: false, symbolSize: 8,
      lineStyle: { width: 2, color, type: prov ? ('dashed' as const) : ('solid' as const) },
      ...(spec.tipo === 'area_apilada' ? { areaStyle: { color, opacity: 0.85 } } : {}),
    }
  })

  return {
    textStyle: { color: TEXTO },
    grid: { left: 8, right: 16, top: nVisibles > 1 ? 40 : 16, bottom: 8, containLabel: true },
    legend: nVisibles > 1
      ? { type: 'scroll', top: 0, left: 0, right: 0, icon: 'roundRect', itemWidth: 12, itemHeight: 4,
          textStyle: { color: TEXTO_2, fontSize: 12 } }
      : undefined,
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: barras ? 'shadow' : 'line', lineStyle: { color: TEXTO_2 } },
      valueFormatter: (v: unknown) => (typeof v === 'number' ? `${num(v, 2)} ${unidad}` : '—'),
      formatter: undefined,
    },
    xAxis: {
      type: 'time',
      axisLine: { lineStyle: { color: REJILLA } },
      axisLabel: { color: TEXTO_2, hideOverlap: true },
      axisPointer: { label: { formatter: (p: { value: number }) =>
        fecha(new Date(p.value).toISOString().slice(0, 10), freq) } },
    },
    yAxis: {
      type: 'value', scale: !barras,
      axisLabel: { color: TEXTO_2 },
      splitLine: { lineStyle: { color: REJILLA } },
    },
    dataZoom: [{ type: 'inside', filterMode: 'none' as const }],
    series,
  }
}

export default function Grafica({ spec }: { spec: GraficaSpec }) {
  const rango = useStore((s) => s.rango)
  const opciones = useMemo(() => opcionesGrafica(spec, rango), [spec, rango])
  return (
    <figure className="min-w-0 rounded-xl border border-slate-200 bg-white p-4">
      <figcaption className="mb-2 text-sm font-semibold text-slate-800">
        {spec.titulo} <span className="font-normal text-slate-500">· {spec.unidad || datos.series[spec.series[0]].unidad}</span>
      </figcaption>
      <Chart opciones={opciones} />
      {spec.nota && <p className="mt-2 text-xs text-slate-500">{spec.nota}</p>}
      {spec.contexto && spec.contexto.length > 0 && (
        <div className="mt-3 rounded-lg border border-amber-200 bg-amber-50/60 p-3">
          <p className="text-[11px] font-semibold uppercase tracking-wide text-amber-800">
            Lo que los números no dicen
          </p>
          <ul className="mt-1.5 space-y-2.5">
            {spec.contexto.map((c) => (
              <li key={c.titulo} className="text-sm">
                <p className="font-medium text-slate-800">{c.titulo}</p>
                <p className="mt-0.5 text-slate-600">{c.texto}</p>
                <p className="mt-1 text-xs text-slate-400">
                  {c.url ? (
                    <a href={c.url} target="_blank" rel="noreferrer" className="underline hover:text-slate-600">
                      {c.fuente}
                    </a>
                  ) : (
                    c.fuente
                  )}
                </p>
              </li>
            ))}
          </ul>
        </div>
      )}
    </figure>
  )
}
