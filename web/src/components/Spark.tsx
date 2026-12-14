import { useMemo } from 'react'
import Chart from './Chart'
import type { Punto } from '../types'

/** Minigráfica de tendencia: sin ejes; el último punto marcado. */
export default function Spark({ puntos, color }: { puntos: Punto[]; color: string }) {
  const opciones = useMemo(() => ({
    grid: { left: 2, right: 6, top: 6, bottom: 4 },
    xAxis: { type: 'time', show: false },
    yAxis: { type: 'value', show: false, scale: true },
    series: [{
      type: 'line', data: puntos, showSymbol: false, silent: true,
      lineStyle: { width: 2, color }, areaStyle: { color, opacity: 0.08 },
      markPoint: undefined,
      endLabel: { show: false },
    }, {
      type: 'line', data: puntos.slice(-1), symbolSize: 7, silent: true,
      itemStyle: { color, borderColor: '#fff', borderWidth: 2 },
    }],
    animation: false,
  }), [puntos, color])
  return <Chart opciones={opciones} alto={56} />
}
