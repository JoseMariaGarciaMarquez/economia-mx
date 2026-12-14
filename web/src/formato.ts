import type { Freq } from './types'

const MESES = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic']

export function fecha(iso: string, freq: Freq): string {
  const [a, m] = iso.split('-').map(Number)
  if (freq === 'Y') return String(a)
  if (freq === 'Q') return `T${Math.floor((m - 1) / 3) + 1} ${a}`
  return `${MESES[m - 1]} ${a}`
}

export function num(v: number, dec = 1): string {
  return v.toLocaleString('es-MX', { minimumFractionDigits: dec, maximumFractionDigits: dec })
}
