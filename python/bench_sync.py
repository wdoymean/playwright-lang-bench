"""Micro-benchmarks for the Python sync client. Same scenarios as node/bench.mjs.

    python bench_sync.py startup   - launch, open the page, read the title, exit (timed from outside)
    python bench_sync.py           - all scenarios, prints one JSON line
"""
import json
import os
import sys
import time

from playwright.sync_api import expect, sync_playwright

URL = os.environ.get("BENCH_URL", "http://127.0.0.1:8765/")
WARM = int(os.environ.get("BENCH_WARM", "5"))


def startup():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(URL)
        page.title()
        browser.close()


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        context = browser.new_context()
        page = context.new_page()
        page.goto(URL)

        def launch():
            b = p.chromium.launch()
            b.close()

        def new_context():
            for _ in range(20):
                c = browser.new_context()
                pg = c.new_page()
                pg.goto(URL)
                c.close()

        def evaluate():
            for _ in range(1000):
                page.evaluate("1 + 1")

        def locator():
            title = page.locator("#title")
            for _ in range(500):
                title.text_content()

        def form():
            for i in range(50):
                page.locator("#email").fill(f"u{i}@example.com")
                page.locator("#password").fill("secret")
                page.locator("#submit").click()
                expect(page.locator("#greeting")).to_have_text(f"Hello, u{i}@example.com")
                page.locator("#reset").click()

        def table():
            for _ in range(20):
                rows = page.locator("#rows tr").all_text_contents()
                if len(rows) != 1000:
                    raise AssertionError(f"rows: {len(rows)}")

        def screenshot():
            for _ in range(10):
                page.screenshot(full_page=True)

        scenarios = {
            "launch": launch,
            "context": new_context,
            "evaluate": evaluate,
            "locator": locator,
            "form": form,
            "table": table,
            "screenshot": screenshot,
        }

        def time_it(fn):
            t0 = time.perf_counter()
            fn()
            return (time.perf_counter() - t0) * 1000

        results = {}
        for name, fn in scenarios.items():
            cold = time_it(fn)
            warm = [time_it(fn) for _ in range(WARM)]
            results[name] = {"cold": cold, "warm": warm}

        browser.close()
    print(json.dumps({"lang": "python-sync", "scenarios": results}))


if __name__ == "__main__":
    startup() if sys.argv[1:] == ["startup"] else main()
