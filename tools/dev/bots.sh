#!/bin/bash
# bots.sh "hero seed [option option]" ...: runs played by the bot, side by side (three at most). LIM is seconds for each, 75 if not said.
# Prints how each went, the rooms with time and health, words written over words, and script errors.
cd "$(dirname "$0")/../.."; mkdir -p shots
for q in "$@"; do set -- $q; (n=$1_$2; L=shots/bot_$n.txt; timeout ${LIM:-75} bash tools/dev/godot.sh h --fixed-fps 60 -- "hero=$1" trip bot log overlap "seed=$2" ${3:-x=1} ${4:-x=1} > "$L" 2>&1
echo "== $n: $(grep -aE '^RUN|DIED' "$L" | cut -c1-420)"; grep -aE "^ROOM" "$L" | awk '{print $2 $3 "@" $6 $7}' | sed 's/t=//;s/hp=/ /' | paste -sd'|' | cut -c1-600; grep -a OVERLAP "$L" | sort -u | head -5 | cut -c1-200; grep -aA2 "SCRIPT ERROR" "$L" | grep -v "^--" | sort | uniq -c | sort -rn | head -6 | cut -c1-300) & done; wait
