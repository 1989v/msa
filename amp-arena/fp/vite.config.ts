import { defineConfig } from 'vite';

export default defineConfig({
  base: process.env.ARENA_FP_BASE ?? '/',
  build: { target: 'es2022', sourcemap: false, outDir: process.env.ARENA_FP_OUT ?? 'dist', emptyOutDir: true },
});
