#!/usr/bin/env bash
# AWS 서버를 향한 한 번의 부하 실행. 서버 쪽 CPU·메모리는 서버에서 따로 기록하고, 여기서는 시작·끝 시각만 남긴다.
# 사용: BASE=http://<IP> ./run_aws.sh <label> <mode> <vus> <duration> [think]
set -u
cd "$(dirname "$0")"
export PATH="$PATH:/c/Program Files/k6"
label=$1; mode=$2; vus=$3; dur=$4; think=${5:-1}
out="results-aws/${label}"
s=$(date +%s)
k6 run --quiet -e BASE="$BASE" -e MODE="$mode" -e VUS="$vus" -e DURATION="$dur" -e THINK="$think" -e RUN_ID="${label}_$s" -e OUT="${out}.json" scenario.js 2>"${out}.err" | tail -1
echo "${label},${s},$(date +%s)" >> results-aws/times.csv
