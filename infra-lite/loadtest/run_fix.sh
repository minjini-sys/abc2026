#!/usr/bin/env bash
# 연결 풀 수정 후 재측정 + 백테스트 동시 실행(깨끗한 상태에서 다시).
cd "$(dirname "$0")"
for v in 1 2 5 10; do ./run.sh "BT_v${v}" backtest $v 2m 1; sleep 20; done
for v in 10 50 100 200; do ./run.sh "F_v${v}" flow $v 2m 1; sleep 30; done
echo ALL-DONE
