#!/bin/bash
# parse.sh: reads every script, four at a time, and says only what is really wrong with one.
cd "$(dirname "$0")/../.."
one(){ timeout 40 bash tools/dev/godot.sh h --check-only -s "res://$1" 2>&1 | grep -a -A1 "Parse Error" | grep -v "^--" | paste - - | grep -v "Could not parse global\|Could not resolve\|Failed to compile\|depended" | cut -c1-260; }
export -f one; ls scripts/*.gd | xargs -P 4 -I{} bash -c 'one {}' | sort -u | head -20
