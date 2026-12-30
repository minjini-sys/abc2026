#!/usr/bin/env bash
# 한 번의 부하 실행 + 그동안의 컨테이너 CPU·메모리 기록.
# 사용: ./run.sh <label> <mode> <vus> <duration> [think]
set -u
cd "$(dirname "$0")"
export PATH="$PATH:/c/Program Files/k6"
label=$1; mode=$2; vus=$3; dur=$4; think=${5:-1}
base=${BASE:-http://localhost:8080}
out="results/${label}"
( while true; do docker stats --no-stream --format '{{.Name}},{{.CPUPerc}},{{.MemUsage}}' | sed "s/^/$(date +%s),/"; done > "${out}.stats.csv" 2>/dev/null ) &
sp=$!
k6 run --quiet -e BASE="$base" -e MODE="$mode" -e VUS="$vus" -e DURATION="$dur" -e THINK="$think" -e RUN_ID="${label}_$(date +%s)" -e OUT="${out}.json" scenario.js 2>"${out}.err" | tail -1
kill $sp 2>/dev/null; wait $sp 2>/dev/null
exit 0
