#!/usr/bin/env bash
# 로컬 실험 A(단계별 부하), B(쓰기 집중), C(한계 찾기), 백테스트 동시 실행을 차례로 돌린다. 약 50분.
cd "$(dirname "$0")"
for run in 1 2 3; do for v in 1 10 20 50 100; do ./run.sh "A_v${v}_r${run}" flow $v 2m 1; sleep 10; done; done
for v in 1 5 10 20 50; do ./run.sh "B_v${v}" write $v 1m 0; sleep 10; done
for v in 200 300 400; do ./run.sh "C_v${v}" flow $v 2m 1; sleep 15; done
for v in 1 2 5 10; do ./run.sh "BT_v${v}" backtest $v 1m 1; sleep 10; done
echo ALL-DONE
