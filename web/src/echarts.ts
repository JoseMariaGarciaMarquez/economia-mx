// Registro modular de ECharts: solo lo que se usa (bundle más ligero).
import * as echarts from 'echarts/core'
import { BarChart, LineChart, MapChart } from 'echarts/charts'
import {
  DataZoomComponent, GridComponent, LegendComponent, MarkAreaComponent,
  MarkLineComponent, TooltipComponent,
} from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'

import mexico from './mexico.json'

echarts.use([
  BarChart, LineChart, MapChart, GridComponent, TooltipComponent, LegendComponent,
  DataZoomComponent, MarkLineComponent, MarkAreaComponent, CanvasRenderer,
])

// Polígonos de las 32 entidades (scripts/geo_estados.py, Natural Earth).
echarts.registerMap('mexico', mexico as unknown as Parameters<typeof echarts.registerMap>[1])

export { echarts }
export type { EChartsCoreOption as Opciones } from 'echarts/core'
