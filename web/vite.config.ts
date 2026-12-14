import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import { viteSingleFile } from 'vite-plugin-singlefile'

// Un solo HTML autocontenido (JS, CSS y datos incrustados): abre con doble clic desde file://
export default defineConfig({
  plugins: [react(), viteSingleFile()],
  base: './',
})
