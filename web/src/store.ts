import { create } from 'zustand'

export type Rango = '5a' | '10a' | 'todo'
export type Vista = 'inicio' | 'territorio' | string // string = clave de tema

interface Store {
  vista: Vista
  rango: Rango
  setVista: (v: Vista) => void
  setRango: (r: Rango) => void
}

const RANGO_KEY = 'economia-mx:rango'

export const useStore = create<Store>((set) => ({
  vista: location.hash.slice(1) || 'inicio',
  rango: (localStorage.getItem(RANGO_KEY) as Rango) || '10a',
  setVista: (vista) => {
    location.hash = vista === 'inicio' ? '' : vista
    window.scrollTo({ top: 0 })
    set({ vista })
  },
  setRango: (rango) => {
    localStorage.setItem(RANGO_KEY, rango)
    set({ rango })
  },
}))
