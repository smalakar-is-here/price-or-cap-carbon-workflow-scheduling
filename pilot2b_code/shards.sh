#!/bin/bash
# usage: shards.sh PY CFG NWEEKS OFFSET NSHARDS
for k in $(seq 0 $(($5-1))); do SHARD=$k/$5 $1 p3_pilot2.py $2 $3 $4 > log_$2_$3_$4_$k.txt 2>&1 & done; wait; echo done > DONE_$2_$3_$4
