import {defineConfig} from 'vite'
import react from '@vitejs/plugin-react'
export default defineConfig({
  plugins:[react()],
  server:{proxy:{'/api':'http://127.0.0.1:5000'}},
  build:{rollupOptions:{output:{manualChunks(id){
    if(id.includes('/node_modules/')) {
      if(id.includes('/recharts/')||id.includes('/d3-')||id.includes('/victory-vendor/'))return 'charts'
      if(id.includes('/framer-motion/')||id.includes('/motion-'))return 'motion'
      if(id.includes('/react-dom/')||id.includes('/react/')||id.includes('/react-router'))return 'react'
    }
  }}}}
})
