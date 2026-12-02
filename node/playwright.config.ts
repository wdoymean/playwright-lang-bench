import { defineConfig } from '@playwright/test';

export default defineConfig({
  testDir: './tests',
  workers: Number(process.env.WORKERS ?? 1),
  reporter: 'dot',
  use: { baseURL: process.env.BENCH_URL ?? 'http://127.0.0.1:8765/' },
});
