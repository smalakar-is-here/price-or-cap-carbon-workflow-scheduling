#!/bin/bash
PY=../../CARBONLGMH_R7/.venv/bin/python
$PY p3_pilot1.py main > main.log 2>&1
for z in 50Hertz Amprion TransnetBW; do $PY p3_pilot1.py only_$z 12 > only_$z.log 2>&1; done
echo done > DONE
