"""
Cuts the game's own pixel font out of MedievalSharp (SIL Open Font License, tools/MedievalSharp-OFL.txt):
every letter is laid on a coarse grid and rebuilt from whole squares, so it stays sharp at any whole size.
Writes assets/fonts/Runecut16.ttf and Runecut24.ttf. Needs fonttools. Usage: python tools/build_font.py
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
H = os.path.dirname(os.path.abspath(__file__)); CH = [chr(c) for c in range(32, 127)] + list('·—–’‘“”…×')
# the small cut's lower case is drawn by hand: at this size a letter cannot be left to chance. (rows above the line, rows)
HAND = {
    'a': (7, '.XXX..|X..XX.|..XXX.|.X.XX.|XX.XX.|XX.XX.|.XX.XX'),
    'b': (10, 'XX....|XX....|XX....|XX.XX.|XXX.XX|XX..XX|XX..XX|XX..XX|XXX.XX|X..XX.'),
    'c': (7, '..XXX.|.XX..X|XX....|XX....|XX....|.XX..X|..XXX.'),
    'd': (10, '....XX|....XX|....XX|.XX.XX|XX.XXX|XX..XX|XX..XX|XX..XX|XX.XXX|.XX.XX'),
    'e': (7, '..XXX.|.XX.XX|XX..XX|XXXXX.|XX....|.XX..X|..XXX.'),
    'f': (10, '..XXX|.XX.X|.XX..|XXXXX|.XX..|.XX..|.XX..|.XX..|.XX..|.X...'),
    'g': (7, '.XX.XX|XX.XXX|XX..XX|XX..XX|XX.XXX|.XX.XX|....XX|X..XX.|.XXX..'),
    'h': (10, 'XX....|XX....|XX....|XX.XX.|XXX.XX|XX..XX|XX..XX|XX..XX|XX..XX|XX..X.'),
    'i': (10, 'XX|XX|..|XX|XX|XX|XX|XX|XX|XX'),
    'j': (10, '..XX|..XX|....|..XX|..XX|..XX|..XX|..XX|..XX|..XX|X.XX|.XX.'),
    'k': (10, 'XX....|XX....|XX....|XX..XX|XX.XX.|XXXX..|XXX...|XXXX..|XX.XX.|XX..XX'),
    'l': (10, 'XX.|XX.|XX.|XX.|XX.|XX.|XX.|XX.|XX.|.XX'),
    'm': (7, 'X.XX.XX.|XXX.XX.X|XX..XX.X|XX..XX.X|XX..XX.X|XX..XX.X|XX..XX.X'),
    'n': (7, 'X.XXX.|XXX.XX|XX..XX|XX..XX|XX..XX|XX..XX|XX..X.'),
    'o': (7, '..XX..|.XXXX.|XX..XX|XX..XX|XX..XX|.XXXX.|..XX..'),
    'p': (7, 'X.XXX.|XXX.XX|XX..XX|XX..XX|XX..XX|XXX.X.|XX.X..|XX....|XX....|X.....'),
    'q': (7, '.XX.XX|XX.XXX|XX..XX|XX..XX|XX..XX|XX.XXX|.XX.XX|....XX|....XX|.....X'),
    'r': (7, 'X.XX|XXXX|XX..|XX..|XX..|XX..|X...'),
    's': (7, '.XXXX|XX..X|XXX..|.XXX.|..XXX|X..XX|XXXX.'),
    't': (9, '.X...|.XX..|XXXXX|.XX..|.XX..|.XX..|.XX..|.XX.X|..XX.'),
    'u': (7, 'XX..XX|XX..XX|XX..XX|XX..XX|XX..XX|XX.XXX|.XX.XX'),
    'v': (7, 'XX..XX|XX..XX|XX..XX|.X..X.|.XXXX.|..XX..|..XX..'),
    'w': (7, 'XX.X.XX|XX.X.XX|XX.X.XX|XX.X.XX|XXXXXXX|.XX.XX.|.X...X.'),
    'x': (7, 'XX..XX|XX..XX|.XXXX.|..XX..|.XXXX.|XX..XX|XX..XX'),
    'y': (7, 'XX..XX|XX..XX|XX..XX|XX..XX|.XX.XX|..XXXX|....XX|X..XX.|.XXX..'),
    'z': (7, 'XXXXXX|X...XX|...XX.|..XX..|.XX...|XX...X|XXXXXX'),
    '!': (10, 'XX|XX|XX|XX|XX|XX|.X|..|XX|XX'),
    'O': (10, '..XXX..|.XXXXX.|XX...XX|XX...XX|XX...XX|XX...XX|XX...XX|XX...XX|.XXXXX.|..XXX..'),
    'C': (10, '..XXXX.|.XX..XX|XX....X|XX.....|XX.....|XX.....|XX.....|XX....X|.XX..XX|..XXXX.'),
    'G': (10, '..XXXX.|.XX..XX|XX....X|XX.....|XX.....|XX..XXX|XX...XX|XX...XX|.XX.XXX|..XXX.X'),
    '0': (10, '.XXXX.|XX..XX|XX..XX|XX..XX|XX..XX|XX..XX|XX..XX|XX..XX|XX..XX|.XXXX.'),
}
TALL = {'t': (13, '..X....|.XX....|.XX....|XXXXXX.|.XX....|.XX....|.XX....|.XX....|.XX....|.XX....|.XX..X.|.XXXXX.|..XXX..'), '!': (14, '.XX|XXX|XXX|XXX|XXX|XX.|XX.|XX.|XX.|XX.|...|...|XX.|XX.'), 'l': (14, '|'.join(['XX.'] * 12 + ['XXX', '.XX']))}
for em, z, th in ((16, 13, 62), (24, 19, 84)):
    F = ImageFont.truetype(H + '/MedievalSharp.ttf', z * 8); up = int(z * .86); U = 64; names, glyphs, adv = ['.notdef'], {'.notdef': TTGlyphPen(None).glyph()}, {'.notdef': (em * 32, 0)}
    for c in CH:
        im = Image.new('L', (z * 16, z * 16), 0); ImageDraw.Draw(im).text((8 * 3, up * 8), c, font=F, fill=255, anchor='ls'); a = np.asarray(im, float).reshape(z * 2, 8, z * 2, 8).mean((1, 3)) > th; w = max(2, int(round(F.getlength(c) / 8 + .35))); hand = (HAND if em == 16 else TALL).get(c)
        if hand: a = np.zeros_like(a); q = np.array([[k == 'X' for k in row] for row in hand[1].split('|')]); a[up - hand[0]:up - hand[0] + len(q), 3:3 + q.shape[1]] = q
        pen = TTGlyphPen(None); xs = np.flatnonzero(a.any(0)); off = xs[0] - 1 if len(xs) else 0
        if len(xs): w = max(3, xs[-1] - xs[0] + 3)
        for y, x0, x1 in ((y, s, e) for y in range(a.shape[0]) for s, e in zip(np.flatnonzero(np.diff(np.r_[0, a[y].astype(int), 0]) == 1), np.flatnonzero(np.diff(np.r_[0, a[y].astype(int), 0]) == -1))):
            p = [((x0 - off) * U, (up - y - 1) * U), ((x0 - off) * U, (up - y) * U), ((x1 - off) * U, (up - y) * U), ((x1 - off) * U, (up - y - 1) * U)]; pen.moveTo(p[0]); [pen.lineTo(q) for q in p[1:]]; pen.closePath()
        n = 'g%04x' % ord(c); names.append(n); glyphs[n] = pen.glyph(); adv[n] = (int(w) * U, 0)
    fb = FontBuilder(em * U, isTTF=True); fb.setupGlyphOrder(names); fb.setupCharacterMap({ord(c): 'g%04x' % ord(c) for c in CH}); fb.setupGlyf(glyphs); fb.setupHorizontalMetrics({n: (adv[n][0], glyphs[n].xMin if hasattr(glyphs[n], 'xMin') else 0) for n in names}); fb.setupHorizontalHeader(ascent=up * U, descent=-(em - up) * U); fb.setupNameTable(dict(familyName='Runecut', styleName=str(em), licenseDescription='Cut from MedievalSharp, SIL Open Font License 1.1')); fb.setupOS2(sTypoAscender=up * U, sTypoDescender=-(em - up) * U, usWinAscent=up * U, usWinDescent=(em - up) * U); fb.setupPost(); fb.save(f'{H}/../assets/fonts/Runecut{em}.ttf')
