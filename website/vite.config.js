import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Relative paths, so the built dist folder works from any folder or simple file server.
export default defineConfig({ base: './', plugins: [react()] })
