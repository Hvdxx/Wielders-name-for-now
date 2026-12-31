#!/bin/bash
# godot.sh h ...  without a window | godot.sh w ...  in an unseen window, so that pictures can be taken
# GODOT is the Godot 4.7.2 program (or have `godot` on the path).
cd "$(dirname "$0")/../.."; m=$1; shift; G=${GODOT:-godot}
if [ "$m" = h ]; then exec "$G" --headless --path . "$@"; else exec xvfb-run -a -s "-screen 0 1280x720x24" "$G" --path . --audio-driver Dummy --resolution 1280x720 "$@"; fi
