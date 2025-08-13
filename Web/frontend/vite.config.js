// vite.config.js
import { fileURLToPath, URL } from 'node:url'
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import vueDevTools from 'vite-plugin-vue-devtools'

// ⚠️ dev 전용 프록시:
// - REST: /parking → http://127.0.0.1:8000
// - Socket.IO: /socket.io/ → http://127.0.0.1:8000/socket.io/
//   (슬래시 유무 모두 매칭하고, 웹소켓 업그레이드 허용)
export default defineConfig({
  base: './',
  plugins: [vue(), vueDevTools()],
  resolve: {
    alias: { '@': fileURLToPath(new URL('./src', import.meta.url)) },
  },
  server: {
    host: true,
    port: 5173,
    proxy: {
      // REST API 프록시
      '/parking': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
      // Socket.IO 프록시 (폴링/웹소켓 모두)
      // 정규식 키: 슬래시 유무 모두 매칭
      '^/socket\\.io/?': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
        ws: true, // 웹소켓 업그레이드 허용
        // /socket.io  (무슬래시)로 오면 /socket.io/ (슬래시)로 보정
        rewrite: (path) => path.replace(/^\/socket\.io$/, '/socket.io/'),
      },
    },
  },
})
