"""
What the page shows while the game is on its way: assets/scenery/load.png. Six rows, one for each hero, eight pictures of them running, cut from
their own sheets (run tools/build_sprites.py first). The page (tools/build_page.py) draws everything else itself, so this is all there is to fetch.
"""
import json, os
from PIL import Image
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets'); W, H, N = 124, 104, 8
if __name__ == '__main__':
    info = json.load(open(f'{O}/sprites/sprites.json')); out = Image.new('RGBA', (W * N, H * 6))
    for r, who in enumerate(('ashka', 'maren', 'linden', 'kestrel', 'juno', 'morrow')):
        I = info[who]; at, n = I['moves']['run']; pics = [Image.open(f'{O}/sprites/{who}{q}.png').convert('RGBA') for q in ('', '_glow')]
        for k in range(N):
            for pic, fr in zip(pics, (I['lit'], I['shine'])):
                x, y, w, h, ox, oy = fr[at + k * n // N]
                if w > 1: cell = Image.new('RGBA', (W, H)); cell.paste(pic.crop((x, y, x + w, y + h)), (70 + ox, H - 5 + oy)); out.alpha_composite(cell, (k * W, r * H))
    out.quantize(128, method=2, dither=0).save(f'{O}/scenery/load.png', optimize=True); print(os.path.getsize(f'{O}/scenery/load.png') // 1024, 'KB')
