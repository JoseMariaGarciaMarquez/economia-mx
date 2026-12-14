import { useMemo, useState } from 'react'
import Chart from './Chart'
import Grafica from './Grafica'
import SelectorRango from './SelectorRango'
import { datos } from '../datos'
import { num } from '../formato'
import { DIV_ADVERSO, DIV_FAVORABLE, DIV_NEUTRO, REJILLA, TEXTO_2 } from '../paleta'

const T = datos.territorio

/** Interpola neutro→polo según |v|/vmax (divergente de dos brazos, gris en cero). */
function colorDiv(v: number, vmax: number): string {
  const t = Math.min(1, Math.abs(v) / vmax)
  const a = DIV_NEUTRO, b = v < 0 ? DIV_FAVORABLE : DIV_ADVERSO
  const h = (s: string, i: number) => parseInt(s.slice(1 + 2 * i, 3 + 2 * i), 16)
  const c = [0, 1, 2].map((i) => Math.round(h(a, i) + (h(b, i) - h(a, i)) * (0.25 + 0.75 * t)))
  return `rgb(${c.join(',')})`
}

export default function Territorio() {
  const [canal, setCanal] = useState<string>('total')
  const sel = T.canales.find((c) => c.clave === canal)
  const clave = canal === 'total' ? 'total' : `imp_${canal}`

  const opciones = useMemo(() => {
    const filas = [...T.estados].sort((a, b) => (b[clave] as number) - (a[clave] as number)).reverse()
    const vmax = Math.max(...T.estados.map((e) => Math.abs(e[clave] as number)), 0.01)
    return {
      grid: { left: 8, right: 48, top: 8, bottom: 8, containLabel: true },
      tooltip: {
        trigger: 'item',
        formatter: (p: { name: string; value: number }) => {
          const e = T.estados.find((x) => x.estado === p.name)!
          const alc = sel ? `<br/>Alcance (${sel.alcance}): ${num(e[`alc_${sel.clave}`] as number, 2)}` : ''
          return `<b>${p.name}</b><br/>Impacto: ${num(p.value, 2)} σ ${p.value > 0.05 ? '(adverso)' : p.value < -0.05 ? '(favorable)' : '(neutral)'}${alc}<br/>Población: ${num(e.poblacion, 1)} M`
        },
      },
      xAxis: { type: 'value', axisLabel: { color: TEXTO_2 }, splitLine: { lineStyle: { color: REJILLA } },
},
      yAxis: { type: 'category', data: filas.map((f) => f.estado), axisLabel: { color: TEXTO_2, fontSize: 11 },
               axisTick: { show: false }, axisLine: { show: false } },
      series: [{
        type: 'bar', barWidth: '62%',
        data: filas.map((f) => ({ value: f[clave] as number,
          itemStyle: { color: colorDiv(f[clave] as number, vmax), borderRadius: 2 } })),
        label: { show: true, position: 'right', color: TEXTO_2, fontSize: 10,
                 formatter: (p: { value: number }) => (p.value > 0 ? '+' : '') + num(p.value, 2) },
      }],
    }
  }, [clave, sel])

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
        <figure className="rounded-xl border border-slate-200 bg-white p-4 lg:col-span-3">
          <figcaption className="mb-2 text-sm font-semibold">
            Impacto por estado {sel ? `— ${sel.nombre}` : '— suma de los cuatro canales'} (σ = z · alcance)
          </figcaption>
          <Chart opciones={opciones} alto={760} />
        </figure>
        <div className="space-y-4 lg:col-span-2">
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
