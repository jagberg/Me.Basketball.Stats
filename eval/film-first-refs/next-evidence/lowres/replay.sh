#!/bin/bash
set -eu
here=$(dirname "$0")
for game in sl ql s q; do
    for ((i=0; i<300; i++)); do
        if [[ -f "$here/features-$game.npz" ]]; then break; fi
        sleep 5
    done
    test -f "$here/features-$game.npz"
done
.venv/bin/python -I -B "$here/experiment.py"
.venv/bin/python -I -B "$here/score.py"
