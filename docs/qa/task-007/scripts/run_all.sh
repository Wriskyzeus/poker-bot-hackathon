#!/bin/bash
cd /home/claude/review/repo
PY=/home/claude/kit/.venv/bin/python; V34=/tmp/v34/uo_monte_v34; OUT=/tmp/t007/results; mkdir -p $OUT
declare -A SEEDS=( [dev]="761-780" [hold]="781-800" )
declare -A ARGS=( [standard]="--blinds standard --stack 10000" [turbo]="--blinds turbo --stack 10000" [flat10bb]="--blinds 100/200/20 --stack 2000" )
run() { d=$OUT/$1_$2_$3; echo "=== $1 $2 $3 $(date +%T)"; $PY -W ignore benchmarks/paired_eval.py $V34 benchmarks/opponents/$3 --seeds ${SEEDS[$1]} ${ARGS[$2]} --jobs 2 --keep-logs --out-dir $d > $d.out 2>/dev/null; echo "exit $?"; }
for block in dev hold; do run $block standard rangebot; done
for block in dev hold; do for opp in pressure bluffer_mid bluffer_high bluffer_low adaptive; do run $block standard $opp; done; done
for s in turbo flat10bb; do for block in dev hold; do run $block $s rangebot; done; done
echo ALLDONE
