#!/bin/sh
# Java suite with and without the two environment variables that skip the browser check
# and the extraction of the bundled Node.js. Runs inside the pw-lang-bench image.
python3 -m http.server 8765 --bind 127.0.0.1 --directory site >/dev/null 2>&1 &
sleep 1
export BENCH_URL=http://127.0.0.1:8765/
cd java
run() {
  for i in 1 2 3 4 5; do
    s=$(date +%s%N)
    env "$@" mvn -o -q surefire:test -Djunit.jupiter.execution.parallel.config.fixed.parallelism=$W \
      -Djunit.jupiter.execution.parallel.config.fixed.max-pool-size=$W >/dev/null 2>&1 || echo FAIL
    echo $(( ($(date +%s%N) - s) / 1000000 ))
  done | sort -n | tr '\n' ' '
}
for W in 1 4; do
  echo "workers=$W default:      $(run X=1)"
  echo "workers=$W skip+system:  $(run PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1 PLAYWRIGHT_NODEJS_PATH=$(which node))"
done
