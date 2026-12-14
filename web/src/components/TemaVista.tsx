import { datos } from '../datos'
import Grafica from './Grafica'
import Insignia from './Insignia'
import SelectorRango from './SelectorRango'

export default function TemaVista({ clave }: { clave: string }) {
  const t = datos.temas.find((x) => x.clave === clave)
  if (!t) return <p>Tema no encontrado.</p>
  return (
    <div className="space-y-5">
      <section className="rounded-xl border border-slate-200 bg-white p-5">
        <div className="flex flex-wrap items-center gap-3">
          <h2 className="text-xl font-bold">{t.nombre}</h2>
          <Insignia estado={t.estado} grande />
          <span className="ml-auto text-sm text-slate-500">Corte: {t.corte}</span>
        </div>
        <p className="mt-2 text-slate-700">{t.frase}</p>
        <details className="mt-3 text-sm text-slate-500">
          <summary className="cursor-pointer select-none hover:text-slate-700">¿Por qué este semáforo?</summary>
          <ul className="mt-1 list-disc pl-5">{t.reglas.map((r) => <li key={r}>{r}</li>)}</ul>
        </details>
      </section>
      <div className="flex items-center justify-between gap-3">
        <p className="text-xs text-slate-500">Pasa el cursor para ver valores · rueda o pellizco para acercar</p>
        <SelectorRango />
      </div>
      <div className="grid gap-4 lg:grid-cols-2">
        {datos.graficas[clave]?.map((g) => <Grafica key={g.titulo} spec={g} />)}
      </div>
    </div>
  )
}
