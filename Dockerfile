# Node.js, Python and Java clients in one container, on the same Chromium build:
# the official image ships the browsers of Playwright 1.65.1 in /ms-playwright,
# and Python 1.65.2 and Java 1.65.1 both carry driver 1.65.1, so all three use them.
FROM mcr.microsoft.com/playwright:v1.65.1-noble

RUN apt-get update \
 && apt-get install -y --no-install-recommends python3 python3-venv openjdk-21-jdk-headless maven \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /bench

COPY node/package.json node/
RUN cd node && npm install --no-audit --no-fund

COPY python/requirements.txt python/
RUN python3 -m venv python/.venv && python/.venv/bin/pip install -q -r python/requirements.txt

COPY java/pom.xml java/
RUN cd java && mvn -q dependency:go-offline

COPY . .
RUN cd java && mvn -q test-compile dependency:build-classpath -Dmdep.outputFile=cp.txt
# One real test run at build time: Surefire resolves its JUnit provider only when tests run,
# and the measured runs are offline (-o).
RUN (python3 -m http.server 8765 --bind 127.0.0.1 --directory site >/dev/null 2>&1 &)  && sleep 1 && cd java && BENCH_URL=http://127.0.0.1:8765/ mvn -q test

ENTRYPOINT ["sh", "-c", "python3 -m http.server 8765 --bind 127.0.0.1 --directory site >/dev/null 2>&1 & sleep 1 && python3 run.py \"$@\"", "run"]
