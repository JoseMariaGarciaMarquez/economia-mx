import type { Datos } from './types'
import crudo from './data.json'

// data.json lo genera `python main.py` (src/export_web.py) y queda incrustado en el build.
export const datos = crudo as unknown as Datos
