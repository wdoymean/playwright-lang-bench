// Micro-benchmarks for the Node.js client. The same scenarios, with the same iteration counts,
// live in python/bench_sync.py, python/bench_async.py and java/src/main/java/bench/Bench.java.
//
//   node bench.mjs startup   - launch, open the page, read the title, exit (timed from outside)
//   node bench.mjs           - all scenarios, prints one JSON line
import { chromium } from 'playwright';
import { expect } from '@playwright/test';

const URL = process.env.BENCH_URL ?? 'http://127.0.0.1:8765/';
const WARM = Number(process.env.BENCH_WARM ?? 5);

async function startup() {
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto(URL);
  await page.title();
  await browser.close();
}

async function main() {
  const browser = await chromium.launch();
  const context = await browser.newContext();
  const page = await context.newPage();
  await page.goto(URL);

  const scenarios = {
    launch: async () => {
      const b = await chromium.launch();
      await b.close();
    },
    context: async () => {
      for (let i = 0; i < 20; i++) {
        const c = await browser.newContext();
        const p = await c.newPage();
        await p.goto(URL);
        await c.close();
      }
    },
    evaluate: async () => {
      for (let i = 0; i < 1000; i++) await page.evaluate('1 + 1');
    },
    locator: async () => {
      const title = page.locator('#title');
      for (let i = 0; i < 500; i++) await title.textContent();
    },
    form: async () => {
      for (let i = 0; i < 50; i++) {
        await page.locator('#email').fill(`u${i}@example.com`);
        await page.locator('#password').fill('secret');
        await page.locator('#submit').click();
        await expect(page.locator('#greeting')).toHaveText(`Hello, u${i}@example.com`);
        await page.locator('#reset').click();
      }
    },
    table: async () => {
      for (let i = 0; i < 20; i++) {
        const rows = await page.locator('#rows tr').allTextContents();
        if (rows.length !== 1000) throw new Error(`rows: ${rows.length}`);
      }
    },
    screenshot: async () => {
      for (let i = 0; i < 10; i++) await page.screenshot({ fullPage: true });
    },
  };

  const results = {};
  for (const [name, fn] of Object.entries(scenarios)) {
    const timeIt = async () => {
      const t0 = performance.now();
      await fn();
      return performance.now() - t0;
    };
    const cold = await timeIt();
    const warm = [];
    for (let i = 0; i < WARM; i++) warm.push(await timeIt());
    results[name] = { cold, warm };
  }

  await browser.close();
  console.log(JSON.stringify({ lang: 'node', scenarios: results }));
}

await (process.argv[2] === 'startup' ? startup() : main());
