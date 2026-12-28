"""
The game's lettering: Jersey 10 and Jersey 15 by The Soft Type Project (SIL Open Font License, tools/Jersey-OFL.txt), set on our own pixel grid:
one square of the small cut is one pixel at size 16, one square of the large cut is one pixel at size 24, and nothing is ever kerned off it.
Writes assets/fonts/Letters16.ttf and Letters24.ttf. Needs fonttools. Usage: python tools/build_font.py
"""
import os, sys
from fontTools import subset
from fontTools.ttLib import TTFont
H = os.path.dirname(os.path.abspath(__file__)); CH = ''.join(chr(c) for c in range(32, 127)) + '·—–’‘“”…×'
for src, em, sq in (('Jersey10', 16, 75), ('Jersey15', 24, 50)):
    f = TTFont(f'{H}/{src}.ttf'); s = subset.Subsetter(subset.Options(layout_features=[], name_IDs=['*'], notdef_outline=True)); s.populate(text=CH); s.subset(f)
    for t in ('GPOS', 'GSUB', 'GDEF', 'kern'): f.pop(t, None) if hasattr(f, 'pop') else (t in f and f.__delitem__(t))
    f['head'].unitsPerEm = em * sq; up, down = round(em * .75) * sq, -round(em * .25) * sq
    f['hhea'].ascent, f['hhea'].descent, f['hhea'].lineGap = up, down, 0; o = f['OS/2']; o.sTypoAscender, o.sTypoDescender, o.sTypoLineGap, o.usWinAscent, o.usWinDescent = up, down, 0, up, -down
    f.save(f'{H}/../assets/fonts/Letters{em}.ttf'); print(em, os.path.getsize(f'{H}/../assets/fonts/Letters{em}.ttf'))
