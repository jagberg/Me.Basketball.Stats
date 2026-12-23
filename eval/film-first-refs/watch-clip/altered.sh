#!/bin/bash
# Exp-266. usage: altered.sh GAME...  two at a time, low priority. Fresh outputs only.
set -u
here="$(cd "$(dirname "$0")/.." && pwd -P)"; app="$here/../.."; H=~/Movies/GloryLeague/Development/frame-shift; mkdir -p "$H/k3b"
one(){ local s d log; s=$(ls "$H/k3/$1"/*.mp4); d="$H/k3b/$1/$(basename "$s")"; log="$here/frame-shift/logs/altered/copy3-$1.log"; [ -e "$log" ] && { echo "$1 already run"; return 1; }
 mkdir -p "$H/k3b/$1"
 [ -e "$d" ] || nice -n 10 ffmpeg -nostdin -v error -n -i "$s" -map 0:v:0 -vf eq=contrast=1.06:brightness=0.02:saturation=0.95 -c:v libx264 -preset veryfast -crf 16 -pix_fmt yuvj420p -g 50 -threads 4 -fps_mode passthrough "$d" || return 1
 local a b; a=$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 "$s"); b=$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 "$d"); [ "${a%,}" = "${b%,}" ] || { echo "$1 frame count $a $b"; return 1; }
 /usr/bin/time -p nice -n 5 "$app/.venv/bin/python" -I -B -u "$here/floor-run/launch.py" "$d" > "$log" 2>&1; echo "$1 exit $? $(grep -m1 -oE 'New output .*' "$log") $(grep '^real' "$log")"; }
export -f one; export here app H
printf '%s\n' "$@" | xargs -P 2 -I{} bash -c 'one {}'
