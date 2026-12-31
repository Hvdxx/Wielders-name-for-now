#!/bin/bash
# shots.sh NAME "SECOND options" ["SECOND options" ...]: one picture of each, two to a row, in shots/NAME.png (needs PYTHON with Pillow)
# e.g. tools/dev/shots.sh look "4 screen=title pickhero=1" "9 hero=maren trip room=8 kind=hard seed=9 bot god"
cd "$(dirname "$0")/../.."; out=$1; shift; i=0; mkdir -p shots
for q in "$@"; do i=$((i+1)); (set -- $q; f=$1; shift; d="$PWD/shots/$out-$i"; mkdir -p "$d"; find "$d" -name '*.png' -delete; timeout 90 bash tools/dev/godot.sh w --fixed-fps 30 -- "shots=$d" "from=$f" every=0.5 max=1 "$@" 2>&1 | grep -A2 "SCRIPT ERROR" | head -5) & [ $((i%2)) = 0 ] && wait; done; wait
${PYTHON:-python3} - "$i" "$out" <<'P'
import sys, glob
from PIL import Image
n, out = int(sys.argv[1]), sys.argv[2]; o = Image.new('RGB', (1280 * min(n, 2), 720 * ((n + 1) // 2)))
for i in range(n):
    f = sorted(glob.glob(f'shots/{out}-{i + 1}/*.png'))
    if f: o.paste(Image.open(f[0]).convert('RGB'), (i % 2 * 1280, i // 2 * 720))
    else: print('no picture', i + 1)
o.save(f'shots/{out}.png'); print(f'shots/{out}.png')
P
