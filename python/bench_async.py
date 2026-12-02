"""Micro-benchmarks for the Python async client. Same scenarios as node/bench.mjs.

    python bench_async.py startup   - launch, open the page, read the title, exit (timed from outside)
    python bench_async.py           - all scenarios, prints one JSON line
"""
import asyncio
import json
import os
import sys
import time

from playwright.async_api import async_playwright, expect

URL = os.environ.get("BENCH_URL", "http://127.0.0.1:8765/")
WARM = int(os.environ.get("BENCH_WARM", "5"))


async def startup():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        await page.goto(URL)
        await page.title()
        await browser.close()


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        context = await browser.new_context()
        page = await context.new_page()
        await page.goto(URL)

        async def launch():
            b = await p.chromium.launch()
            await b.close()

        async def new_context():
            for _ in range(20):
                c = await browser.new_context()
                pg = await c.new_page()
                await pg.goto(URL)
                await c.close()

        async def evaluate():
            for _ in range(1000):
                await page.evaluate("1 + 1")

        async def locator():
            title = page.locator("#title")
            for _ in range(500):
                await title.text_content()

        async def form():
            for i in range(50):
                await page.locator("#email").fill(f"u{i}@example.com")
                await page.locator("#password").fill("secret")
                await page.locator("#submit").click()
                await expect(page.locator("#greeting")).to_have_text(f"Hello, u{i}@example.com")
                await page.locator("#reset").click()

        async def table():
            for _ in range(20):
                rows = await page.locator("#rows tr").all_text_contents()
                if len(rows) != 1000:
                    raise AssertionError(f"rows: {len(rows)}")

        async def screenshot():
            for _ in range(10):
                await page.screenshot(full_page=True)

        scenarios = {
            "launch": launch,
            "context": new_context,
            "evaluate": evaluate,
            "locator": locator,
            "form": form,
            "table": table,
            "screenshot": screenshot,
        }

        async def time_it(fn):
            t0 = time.perf_counter()
            await fn()
            return (time.perf_counter() - t0) * 1000

        results = {}
        for name, fn in scenarios.items():
            cold = await time_it(fn)
            warm = [await time_it(fn) for _ in range(WARM)]
            results[name] = {"cold": cold, "warm": warm}

        await browser.close()
    print(json.dumps({"lang": "python-async", "scenarios": results}))


if __name__ == "__main__":
    asyncio.run(startup() if sys.argv[1:] == ["startup"] else main())
