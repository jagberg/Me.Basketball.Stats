#!/bin/bash
# usage: run.sh K LAUNCHER LABEL GAME... Two jobs at a time. Makes missing shifted films first.
set -u
k=$1; launcher=$2; label=$3; shift 3
here="$(cd "$(dirname "$0")" && pwd -P)"; app="$here/../../.."; H=~/Movies/GloryLeague; out="$H/Development/frame-shift/k$k"
src(){ case $1 in
 N) echo "$H/Benchmarks/20261213T030147Z-cd15d7e6/Reports/film-64ae8a458f91/film.mp4";;
 D) echo "$H/Benchmarks/20261213T033521Z-efb97051/Reports/2026-12-06 Maccabi Benny's Ball v Inner City Dave's Army-7ce37ca7ebc0/film.mp4";;
 S) echo "$H/Development/ruzzty/film/2026-10-08 Ruzzty Old Boys v Spars.mp4";;
 Q) echo "$H/Development/ruzzty/film/2026-10-22 Ruzzty Old Boys v QBC Dolphins.mp4";; esac; }
one(){ local s d log; s="$(src "$1")"; d="$out/$1/$(basename "$s")"; log="$here/logs/$label-k$k-$1.log"; mkdir -p "$here/logs"
 [ -e "$log" ] && { echo "$1 already run"; return 1; }
 "$app/.venv/bin/python" -I -B "$here/shift.py" "$s" "$k" "$d" || return 1
 /usr/bin/time -p "$app/.venv/bin/python" -I -B -u "$here/../$launcher" "$d" > "$log" 2>&1; echo "$1 exit $? $(grep -m1 -oE 'New output .*' "$log") $(grep '^real' "$log")"; }
export -f src one; export k launcher label here app H out
printf '%s\n' "$@" | xargs -P 2 -I{} bash -c 'one {}'
