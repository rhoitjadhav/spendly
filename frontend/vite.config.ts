import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/api/v1/chat': { target: 'http://ai:8100', changeOrigin: true },
      '/api': { target: 'http://backend:8000', changeOrigin: true },
    },
  },
})
