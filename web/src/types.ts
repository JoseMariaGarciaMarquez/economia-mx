export type Estado = 'bien' | 'vigilar' | 'alerta'
export type Freq = 'M' | 'Q' | 'Y'
export type Punto = [string, number]

export interface Serie {
  nombre: string
  unidad: string
  freq: Freq
  datos: Punto[]
}

export interface Referencia {
  valor?: number
  desde?: number
  hasta?: number
  etiqueta: string
}

export type TipoGrafica = 'linea' | 'barras' | 'barras_apiladas' | 'area_apilada'

export interface Banda {
  desde: string
  hasta: string
  estado: Estado
}

export interface GraficaSpec {
  titulo: string
  bandas?: Banda[]
  series: string[]
  tipo: TipoGrafica
  nota: string
  referencia: Referencia[]
  unidad: string
  contexto?: Contexto[]
}

export interface Contexto {
  titulo: string
  texto: string
  fuente: string
  url?: string
}

export interface Tema {
  clave: string
  nombre: string
  estado: Estado
  valor: string
  etiqueta: string
  corte: string
  frase: string
  reglas: string[]
  serie: string
  spark: Punto[]
}

export interface Canal {
  clave: string
  nombre: string
  unidad: string
  valor: number
  z: number
  corte: string
  alcance: string
  alcance_medio: number
  lectura: string
  serie: string
}

export interface EstadoTerritorial {
  estado: string
  poblacion: number
  total: number
  [k: string]: string | number
}

export interface Datos {
  meta: { emitido: string; corte_pib: string; fuentes: string }
  veredicto: { estado: Estado; titular: string; detalle: string; regla: string }
  temas: Tema[]
  series: Record<string, Serie>
  graficas: Record<string, GraficaSpec[]>
  territorio: { canales: Canal[]; estados: EstadoTerritorial[]; texto: string }
}
