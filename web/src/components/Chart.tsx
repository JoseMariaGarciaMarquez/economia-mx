import { useEffect, useRef } from 'react'
import { echarts, type Opciones } from '../echarts'

interface Props {
  opciones: Opciones
  alto?: number
  className?: string
}

/** Contenedor genérico: crea la instancia, aplica opciones y se redimensiona con su caja. */
export default function Chart({ opciones, alto = 320, className = '' }: Props) {
  const ref = useRef<HTMLDivElement>(null)
  const inst = useRef<ReturnType<typeof echarts.init> | null>(null)

  useEffect(() => {
    if (!ref.current) return
    inst.current = echarts.init(ref.current, undefined, { renderer: 'canvas' })
    const ro = new ResizeObserver(() => inst.current?.resize())
    ro.observe(ref.current)
    return () => {
      ro.disconnect()
      inst.current?.dispose()
      inst.current = null
    }
  }, [])

  useEffect(() => {
    inst.current?.setOption(opciones, { notMerge: true })
  }, [opciones])

  return <div ref={ref} style={{ height: alto }} className={`w-full min-w-0 overflow-hidden ${className}`} />
}
