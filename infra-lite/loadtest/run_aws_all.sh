#!/usr/bin/env bash
# AWS 실험 E: (1) CPU 크레딧 standard(크레딧 0, 20% 제한) 상태에서 짧게, (2) unlimited 로 바꾼 뒤 전체.
cd "$(dirname "$0")"
export AWS_PROFILE=${AWS_PROFILE:-default}
export BASE=http://$(cat results/.ip)
iid=$(aws ec2 describe-instances --filters Name=tag:Stack,Values=lite Name=instance-state-name,Values=running --query 'Reservations[0].Instances[0].InstanceId' --output text)
./run_aws.sh SA_v1 flow 1 1m 1; sleep 5
./run_aws.sh SA_v10 flow 10 2m 1; sleep 5
./run_aws.sh SBT_v1 backtest 1 1m 1; sleep 5
aws ec2 modify-instance-credit-specification --instance-credit-specifications "InstanceId=$iid,CpuCredits=unlimited" --output text
echo "unlimited,$(date +%s),$(date +%s)" >> results-aws/times.csv
sleep 30
./run_aws.sh A_v1_r1 flow 1 2m 1; sleep 10
for r in 1 2; do ./run_aws.sh A_v10_r$r flow 10 2m 1; sleep 10; done
./run_aws.sh A_v20_r1 flow 20 2m 1; sleep 10
for r in 1 2; do ./run_aws.sh A_v50_r$r flow 50 2m 1; sleep 15; done
./run_aws.sh A_v100_r1 flow 100 2m 1; sleep 30
for v in 1 5 10; do ./run_aws.sh B_v$v write $v 1m 0; sleep 10; done
for v in 1 5 10; do ./run_aws.sh BT_v$v backtest $v 2m 1; sleep 10; done
echo ALL-DONE
