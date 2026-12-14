import { useStore, type Rango } from '../store'

const OPS: [Rango, string][] = [['5a', '5 años'], ['10a', '10 años'], ['todo', 'Todo']]

export default function SelectorRango() {
  const { rango, setRango } = useStore()
  return (
    <div role="group" aria-label="Periodo" className="inline-flex shrink-0 rounded-lg border border-slate-200 bg-white p-0.5 text-sm">
      {OPS.map(([r, t]) => (
        <button key={r} onClick={() => setRango(r)} aria-pressed={rango === r}
          className={`whitespace-nowrap rounded-md px-3 py-1 ${rango === r ? 'bg-slate-800 text-white' : 'text-slate-600 hover:bg-slate-100'}`}>
          {t}
        </button>
      ))}
    </div>
  )
}
