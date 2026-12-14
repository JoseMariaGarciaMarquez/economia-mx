import { ESTADO } from '../paleta'
import type { Estado } from '../types'

/** Estado con ícono + texto: el color nunca va solo. */
export default function Insignia({ estado, grande = false }: { estado: Estado; grande?: boolean }) {
  const e = ESTADO[estado]
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full font-semibold ${grande ? 'px-3 py-1 text-sm' : 'px-2 py-0.5 text-xs'}`}
      style={{ color: e.color, background: e.fondo }}
    >
      <span aria-hidden className={`grid place-items-center rounded-full text-white ${grande ? 'h-5 w-5 text-xs' : 'h-4 w-4 text-[10px]'}`}
        style={{ background: e.color }}>{e.icono}</span>
      {e.texto}
    </span>
  )
}
