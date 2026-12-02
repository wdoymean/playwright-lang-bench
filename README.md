# Playwright: Node.js, Python and Java compared

The same scenarios and the same 40-test suite on the three Playwright clients, all on driver 1.65.1
and one Chromium build. Results and the write-up: https://dbogdanov.dev/blog/playwright-languages-compared/

## Run

```sh
docker build -t pw-lang-bench .
docker run --rm --init --ipc=host -v "$PWD/results/linux:/bench/results" pw-lang-bench \
  --rounds 3 --startup-runs 15 --suite-runs 5
```

The container serves `site/index.html` on 127.0.0.1:8765 and runs `run.py`, which writes
`results/linux/raw.json` and `results/linux/summary.md`. About 30 minutes; keep the machine idle,
the process and suite timings are wall-clock.

`java-suite-env.sh` measures the Java suite with and without `PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1`
and `PLAYWRIGHT_NODEJS_PATH`:

```sh
docker run --rm --init --ipc=host -v "$PWD/java-suite-env.sh:/bench/java-suite-env.sh" \
  --entrypoint sh pw-lang-bench /bench/java-suite-env.sh
```

## What is measured

| | |
|---|---|
| startup | a new process: create the client, launch the browser, open the page, read the title, close |
| launch | launch and close a browser |
| context | 20 times: new context, new page, navigate, close the context |
| evaluate | 1000 calls of `evaluate('1 + 1')` |
| locator | 500 calls of `textContent()` |
| form | 50 times: fill two fields, click, assert the greeting with `expect`, click reset |
| table | 20 times read 1000 rows with `allTextContents()` |
| screenshot | 10 full-page screenshots |
| suite | 40 tests in 4 files through `@playwright/test`, pytest (+ pytest-xdist) and JUnit 5 via Maven, 1 and 4 workers |

Scenarios: `node/bench.mjs`, `python/bench_sync.py`, `python/bench_async.py`,
`java/src/main/java/bench/Bench.java`. Suites: `node/tests`, `python/suite`, `java/src/test`.

## Versions

- Node.js 26.13, `playwright` and `@playwright/test` 1.65.1
- Python 3.12, `playwright` 1.65.2 (the 1.65.1 wheel carries driver 1.65.0 and Chromium 158; 1.65.2 carries driver 1.65.1)
- Java 21, `com.microsoft.playwright:playwright` 1.65.1, JUnit 5.11, Maven 3.8

`results/summary.md` and `results/raw.json` are an earlier run on Windows on a busy machine, kept
for the Java startup figure only.
