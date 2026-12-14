import { datos } from '../datos'
import { ESTADO } from '../paleta'
import { useStore } from '../store'
import Insignia from './Insignia'
import Spark from './Spark'

export default function Inicio() {
  const setVista = useStore((s) => s.setVista)
  const v = datos.veredicto
  return (
    <div className="space-y-6">
      <section className="rounded-2xl border bg-white p-5 sm:p-7"
        style={{ borderColor: ESTADO[v.estado].color, borderLeftWidth: 6 }}>
        <p className="text-sm font-medium text-slate-500">¿Cómo va la economía de México?</p>
        <div className="mt-2 flex flex-wrap items-center gap-3">
          <Insignia estado={v.estado} grande />
          <h2 className="text-xl font-bold sm:text-2xl">{v.titular}</h2>
        </div>
        <p className="mt-3 text-slate-700">{v.detalle}</p>
        <details className="mt-3 text-sm text-slate-500">
          <summary className="cursor-pointer select-none hover:text-slate-700">¿Por qué este semáforo?</summary>
          <p className="mt-1">Regla general: {v.regla}. Cada tema tiene sus propios umbrales (ábrelo para verlos).</p>
        </details>
      </section>

      <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {datos.temas.map((t) => (
          <button key={t.clave} onClick={() => setVista(t.clave)}
            className="group flex min-w-0 flex-col rounded-xl border border-slate-200 bg-white p-4 text-left transition hover:border-slate-400 hover:shadow-sm focus:outline-none focus-visible:ring-2 focus-visible:ring-blue-500">
            <div className="flex items-center justify-between gap-2">
              <h3 className="font-semibold">{t.nombre}</h3>
              <Insignia estado={t.estado} />
            </div>
            <div className="mt-3 flex items-baseline gap-2">
              <span className="text-3xl font-bold tabular-nums">{t.valor}</span>
              <span className="text-xs text-slate-500">{t.etiqueta}</span>
            </div>
            <Spark puntos={t.spark} color={ESTADO[t.estado].color} />
            <p className="mt-1 flex-1 text-sm text-slate-600">{t.frase}</p>
            <div className="mt-3 flex items-center justify-between text-xs text-slate-400">
              <span>Corte: {t.corte}</span>
              <span className="font-medium text-blue-600 group-hover:underline">Ver detalle →</span>
            </div>
          </button>
        ))}
      </section>

      <button onClick={() => setVista('territorio')}
        className="w-full rounded-xl border border-dashed border-slate-300 bg-white p-4 text-left hover:border-slate-500">
        <span className="font-semibold">¿A quién le pega? Territorio →</span>
        <span className="mt-1 block text-sm text-slate-600">
          Cómo llega a cada estado el choque de hoy en inflación, salario mínimo, remesas y crédito.
        </span>
      </button>
    </div>
  )
}
