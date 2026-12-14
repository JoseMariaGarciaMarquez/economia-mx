import type { Estado } from './types'

// Paleta de referencia (skill dataviz): orden categórico fijo, nunca ciclado.
export const SERIE = ['#257de0', '#f47230', '#00b894', '#f2a600', '#ee7fac', '#008a17']
export const TEXTO = '#191919'
export const TEXTO_2 = '#666666'
export const REJILLA = '#ececec'
// Divergente azul ↔ gris ↔ rojo (favorable ↔ neutral ↔ adverso)
export const DIV_FAVORABLE = '#1b64be'
export const DIV_NEUTRO = '#efefef'
export const DIV_ADVERSO = '#dc3c3d'

export const ESTADO: Record<Estado, { color: string; fondo: string; icono: string; texto: string }> = {
  bien: { color: '#0aac23', fondo: '#e7f7ea', icono: '✓', texto: 'Bien' },
  vigilar: { color: '#b57d00', fondo: '#fff4d6', icono: '!', texto: 'Vigilar' },
  alerta: { color: '#dc3c3d', fondo: '#fde8e8', icono: '✕', texto: 'Alerta' },
}
