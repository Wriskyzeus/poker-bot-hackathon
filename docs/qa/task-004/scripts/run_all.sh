#!/bin/bash
# TASK-CLAUDE-004 benchmark matrix. V3.4 = disposable copy of commit a5ea561 at /tmp/v34/uo_monte_v34
cd "${REPO_ROOT:-$PWD}"
PY=${PY:-python}
V34=${V34:-/tmp/v34/uo_monte_v34}   # disposable copy of commit a5ea561 (my_bots/uo_monte only)
OUT=${OUT:-/tmp/t004/results}
mkdir -p $OUT
declare -A SEEDS=( [dev]="301-320" [hold]="321-340" )
declare -A ARGS=( [standard]="--blinds standard --stack 10000" [turbo]="--blinds turbo --stack 10000" [flat10bb]="--blinds 100/200/20 --stack 2000" )
for block in dev hold; do
  for setting in standard turbo flat10bb; do
    for opp in overfolder trapper; do
      d=$OUT/${block}_${setting}_${opp}
      echo "=== $block $setting $opp $(date +%T)"
      $PY -W ignore benchmarks/paired_eval.py $V34 benchmarks/opponents/$opp --seeds ${SEEDS[$block]} ${ARGS[$setting]} --keep-logs --out-dir $d > $d.out 2>/dev/null
      echo "exit $?"
    done
  done
done
echo ALLDONE
