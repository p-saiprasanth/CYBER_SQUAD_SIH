import tailwindcss from '@tailwindcss/vite';
import react from '@vitejs/plugin-react';
import { fileURLToPath } from 'node:url';
import { defineConfig, type ProxyOptions } from 'vite';

const apiTarget = 'http://127.0.0.1:8000';
const allowedDemoOrigins = new Set(['http://127.0.0.1:3000', 'http://localhost:3000']);
const apiProxy: ProxyOptions = {
  target: apiTarget,
  changeOrigin: true,
  configure(proxy) {
    proxy.on('proxyReq', (outgoing, incoming) => {
      // Only the exact loopback UI origins are allowed to represent the trusted
      // same-origin development proxy. Never rewrite arbitrary external origins.
      const origin = incoming.headers.origin;
      if (typeof origin === 'string' && allowedDemoOrigins.has(origin)) {
        outgoing.setHeader('Origin', apiTarget);
      }
    });
  },
};

export default defineConfig({
  plugins: [react(), tailwindcss()],
  resolve: { alias: { '@': fileURLToPath(new URL('.', import.meta.url)) } },
  server: {
    host: '127.0.0.1',
    port: 3000,
    strictPort: true,
    proxy: { '/api': apiProxy },
    hmr: process.env.DISABLE_HMR !== 'true',
    watch: process.env.DISABLE_HMR === 'true' ? null : {},
  },
  preview: {
    host: '127.0.0.1',
    port: 3000,
    strictPort: true,
    proxy: { '/api': apiProxy },
  },
});
