import { useEffect } from 'react'
import Inicio from './components/Inicio'
import TemaVista from './components/TemaVista'
import Territorio from './components/Territorio'
import { datos } from './datos'
import { ESTADO } from './paleta'
import { useStore } from './store'

export default function App() {
  const { vista, setVista } = useStore()

  useEffect(() => {
    const f = () => useStore.setState({ vista: location.hash.slice(1) || 'inicio' })
    window.addEventListener('hashchange', f)
    return () => window.removeEventListener('hashchange', f)
  }, [])

  const pestañas = [
    { clave: 'inicio', nombre: 'Resumen' },
    ...datos.temas.map((t) => ({ clave: t.clave, nombre: t.nombre, estado: t.estado })),
    { clave: 'territorio', nombre: 'Territorio' },
  ]

  return (
    <div className="min-h-screen">
      <header className="bg-[#1f4e79] text-white">
        <div className="mx-auto max-w-6xl px-4 py-4">
          <h1 className="text-lg font-bold sm:text-xl">Monitor de la economía mexicana</h1>
          <p className="text-xs text-blue-100">Actualizado {datos.meta.emitido} · PIB a {datos.meta.corte_pib} · cada dato indica su fecha de corte</p>
        </div>
        <nav className="mx-auto max-w-6xl overflow-x-auto px-2">
          <ul className="flex gap-1 whitespace-nowrap">
            {pestañas.map((p) => (
              <li key={p.clave}>
                <button onClick={() => setVista(p.clave)} aria-current={vista === p.clave ? 'page' : undefined}
                  className={`flex items-center gap-1.5 rounded-t-lg px-3 py-2 text-sm ${vista === p.clave ? 'bg-slate-50 font-semibold text-slate-900' : 'text-blue-100 hover:bg-white/10'}`}>
                  {'estado' in p && p.estado && (
                    <span aria-label={ESTADO[p.estado].texto} className="h-2 w-2 rounded-full" style={{ background: ESTADO[p.estado].color }} />
                  )}
                  {p.nombre}
                </button>
              </li>
            ))}
          </ul>
        </nav>
      </header>

      <main className="mx-auto max-w-6xl px-4 py-6">
        {vista === 'inicio' ? <Inicio /> : vista === 'territorio' ? <Territorio /> : <TemaVista clave={vista} />}
      </main>

      <footer className="mx-auto max-w-6xl px-4 pb-8 text-xs text-slate-500">
        Fuentes: {datos.meta.fuentes}. Semáforos con reglas explícitas (ver “¿Por qué este semáforo?”). No es consejo de inversión.
      </footer>
    </div>
  )
}
