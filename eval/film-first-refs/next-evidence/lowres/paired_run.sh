#!/bin/bash
set -eu
here=$(dirname "$0")
root="$HOME/Movies/GloryLeague/Development/ruzzty"
mode=paired
if [[ "$1" = "--recover" ]]; then mode=recover; shift; fi
for game in "$@"; do
    case "$game" in
        rq) input="film-720-control/2026-10-22 Ruzzty Old Boys v QBC Dolphins.mp4"; fold=0 ;;
        rs) input="film-720-control/2026-10-08 Ruzzty Old Boys v Spars.mp4"; fold=1 ;;
        j2) input="film-1080-from-720/2026-07-02 Ruzzty Old Boys v Runamuk.mp4"; fold=both ;;
        j9) input="film-1080-from-720/2026-07-09 Ruzzty Old Boys v QBC Team Wolves.mp4"; fold=both ;;
        *) exit 2 ;;
    esac
    log="$here/fresh-$game-$mode.log"
    test ! -e "$log"
    /usr/bin/time -l caffeinate -i .venv/bin/python -I -B -u "$here/fresh.py" "$root/$input" "$fold" "--$mode" >"$log" 2>&1
    grep 'Verified exports' "$log"
done
