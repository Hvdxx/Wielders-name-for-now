"""
The game's lettering, cut from open typefaces into real pixels at the two sizes the game uses: every square of a letter is one pixel and nothing is
ever smoothed. Letters16 / Letters24 (Barlow Semi Condensed Bold) is for everything there is to read. Names_<element>16 / 24 is only for the name of
an element and of whoever wields it, and each has its own. All of them are under the SIL Open Font License: see tools/faces/.
Needs fonttools and Pillow. Usage: python tools/build_font.py
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
H = os.path.dirname(os.path.abspath(__file__)); CH = ''.join(chr(c) for c in range(32, 127)) + '·—–’‘“”…×'; SQ = 64
FACES = [('Letters', 'BarlowSemiCondensed-Bold', 15, 22, 100), ('Names_fire', 'NewRocker', 15, 23, 98), ('Names_water', 'Fondamento', 17, 25, 92), ('Names_grass', 'Rakkas', 17, 25, 104), ('Names_wind', 'Metamorphous', 14, 20, 88), ('Names_volt', 'GermaniaOne', 16, 24, 104), ('Names_dark', 'Jacquard24', 24, 24, 100)]
E_ = '.######. .##..##. .##...#. .##.#... .####... .####... .##.#... .##...#. .##..##. .#######' # Rakkas's own is a C at this size
def cut(ch, f, em, th, own): # which squares are full, how far left it starts, how far it moves on
    im = Image.new('L', (em * 3, em * 3)); ImageDraw.Draw(im).text((em, em * 2), ch, font=f, fill=255, anchor='ls'); a = np.array(im) > th; go = max(1, round(f.getlength(ch))); b = em * 2
    if ch == 'E' and em == 16 and 'Rakkas' in f.path: a[:] = False; go = 9; [a.__setitem__((b - 10 + y, em + x), True) for y, r in enumerate(E_.split()) for x, k in enumerate(r) if k == '#']
    if ch == 'Q' and 'Barlow' in f.path: x = np.flatnonzero(a[b - em // 3]).max(); q = em // 8; [a.__setitem__((slice(b - q * 2 + i, b - q + i + 1), slice(x - q - 1 + i, x + i)), True) for i in range(q + 1)]
    if not own: return a, em, b, go
    if ch in '.:;,…': # a stop is a square, and a comma has a tail: they must not be taken for one another
        a[:] = False; q = em // 8
        for k in range(3 if ch == '…' else 1): a[b - q:b, em + 1 + k * (q + 2):em + 1 + q + k * (q + 2)] = True
        if ch in ':;': a[b - q * 4 + 1:b - q * 3 + 1, em + 1:em + 1 + q] = True
        if ch in ',;': a[b:b + q, em + q:em + 1 + q] = True; a[b + q - 1:b + q + 1, em + q - 1:em + q] = True
        go = (q + 2) * (3 if ch == '…' else 1) + 1
    if ch in 'LN': a[b:] = False # no tails: they would push whole words apart
    if ch == 'N': a[:, em + go:] = False
    if ch == 'L': x = np.flatnonzero(a[b - em // 3]); a[:, x.max() + 1:] = False; q = em // 12 + 1; a[b - q:b, x.min():x.min() + em * 3 // 8] = True; a[b - q - 1, x.min() + em * 3 // 8 - 1] = True; go = em * 3 // 8 + 2
    OWN = {('8', 16): '.####. ###### ##..## ##..## .####. ###### ##..## ##..## ###### .####.', # the small cut closes its upper half up
           ('K', 16): '###..### .##..##. .##.##.. .####... .###.... .####... .##.##.. .##..##. .##..##. .##...## ###..###', # and its K is an H, and its C an E
           ('C', 16): '...###.. ..#####. .###..## .##....# .##..... .##..... .##..... .##....# .###..## ..#####. ...###..'}
    if ch == 'K' and em == 24:
        R = [['.'] * 16 for _ in range(17)]
        for r in range(17):
            d = abs(r - 7) * .86 if r < 7 else (r - 7) * .82; x = 6 + d
            for k in range(3): R[r][2 + k] = '#'
            for k in range(4): R[r][min(15, int(x) - 1 + k)] = '#'
        for r in (0, 16): R[r][:6] = list('.#####')
        OWN[('K', 24)] = ' '.join(''.join(r) for r in R)
    if ch == 'C' and em == 24: a[b - 14:b - 4, em + 6:] = False # its two hooks nearly meet, and then it is an E
    if (ch, em) in OWN: q = OWN[(ch, em)].split(); a[:] = False; go = len(q[0]) + 2; [a.__setitem__((b - len(q) + y, em + 1 + x), True) for y, r in enumerate(q) for x, k in enumerate(r) if k == '#']
    return a, em, b, go
for name, face, small, large, th in FACES:
  for em, size in ((16, small), (24, large)):
    f = ImageFont.truetype(f'{H}/faces/{face}.ttf', size); names, glyphs, adv, cmap = ['.notdef'], {}, {}, {}; p = TTGlyphPen(None); glyphs['.notdef'] = p.glyph(); adv['.notdef'] = (em // 2 * SQ, 0)
    for ch in (CH if name == 'Letters' else ''.join(c for c in CH if c.isalpha() or c in " .,'-")):
        n = f'u{ord(ch):04X}'; names.append(n); cmap[ord(ch)] = n; a, ox, oy, go = cut(ch, f, em, th, face == 'NewRocker'); p = TTGlyphPen(None); ys, xs = np.nonzero(a)
        if len(xs): go = max(go, xs.max() - ox + 2)
        for y in sorted(set(ys)): # each row, in runs: a run is one box
            row = np.flatnonzero(a[y]); st = [row[0]]; runs = []
            for x0, x1 in zip(row, row[1:]):
                if x1 != x0 + 1: runs.append((st[0], x0)); st = [x1]
            runs.append((st[0], row[-1]))
            for x0, x1 in runs: l, r, b, t = (x0 - ox) * SQ, (x1 + 1 - ox) * SQ, (oy - y - 1) * SQ, (oy - y) * SQ; p.moveTo((l, b)); p.lineTo((l, t)); p.lineTo((r, t)); p.lineTo((r, b)); p.closePath()
        glyphs[n] = p.glyph(); adv[n] = (int(go) * SQ, 0)
    up, down = round(em * .75) * SQ, -round(em * .25) * SQ; B = FontBuilder(em * SQ, isTTF=True); B.setupGlyphOrder(names); B.setupCharacterMap(cmap); B.setupGlyf(glyphs); B.setupHorizontalMetrics({n: (w, getattr(glyphs[n], 'xMin', 0) or 0) for n, (w, _) in adv.items()})
    B.setupHorizontalHeader(ascent=up, descent=down, lineGap=0); B.setupNameTable(dict(familyName='Wielders ' + name, styleName='Regular', copyright=f'Cut into pixels from {face}. SIL Open Font License 1.1, see assets/fonts/LICENSE.txt.')); B.setupOS2(sTypoAscender=up, sTypoDescender=down, sTypoLineGap=0, usWinAscent=up, usWinDescent=-down); B.setupPost(); B.save(f'{H}/../assets/fonts/{name}{em}.ttf'); print(name, em, os.path.getsize(f'{H}/../assets/fonts/{name}{em}.ttf'))
