#!/bin/bash
cd /home/claude/review/repo
PY=/home/claude/kit/.venv/bin/python; BOT=/tmp/gate/main/my_bots/uo_monte; OUT=/tmp/gate/results; mkdir -p $OUT
run(){ d=$OUT/$1_$3; $PY -W ignore benchmarks/paired_eval.py $BOT $2 --seeds $4 $5 --jobs 2 --keep-logs --out-dir $d > $d.out 2>&1; echo "$1 $3 exit $?"; }
for o in bots/caller benchmarks/opponents/rangebot benchmarks/opponents/pressure benchmarks/opponents/bluffer_high benchmarks/opponents/trapper benchmarks/opponents/overfolder; do run standard $o $(basename $o) 801-810 "--blinds standard --stack 10000"; done
for o in benchmarks/opponents/rangebot benchmarks/opponents/pressure bots/caller; do run turbo $o $(basename $o) 801-805 "--blinds turbo --stack 10000"; run flat10bb $o $(basename $o) 801-805 "--blinds 100/200/20 --stack 2000"; done
echo ALLDONE
