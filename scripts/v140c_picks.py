#!/usr/bin/env python3
"""v140c — 지정 후보 확대 검토(원본 좌표계, 3배)."""
import os, sys
import numpy as np
import json
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v140c_detect import load, SEC

BG = np.array([10, 61, 45], np.float32)
WORK = os.path.join(os.path.dirname(SEC), '..', 'v140c_work')


def flat(a):
    al = a[..., 3:4].astype(np.float32) / 255
    return (a[..., :3].astype(np.float32) * al + BG * (1 - al)).astype(np.uint8)


def main():
    sel = json.load(open(os.path.join(WORK, 'picks.json')))
    tiles = []
    for name, areas in sel.items():
        a = load(os.path.join(SEC, name))
        base = flat(a)
        for area, cx, cy, hw, hh in areas:
            x0, y0 = max(0, int(cx - hw)), max(0, int(cy - hh))
            x1, y1 = min(a.shape[1], int(cx + hw)), min(a.shape[0], int(cy + hh))
            img = base[y0:y1, x0:x1]
            z = 3
            im = Image.fromarray(img).resize((img.shape[1] * z, img.shape[0] * z), Image.NEAREST)
            d = ImageDraw.Draw(im)
            d.text((3, 2), f'{name[:-5]} a{area}', fill=(255, 255, 0))
            tiles.append(im)
    cols = 4
    rows = (len(tiles) + cols - 1) // cols
    cw = max(t.width for t in tiles) + 8
    ch = max(t.height for t in tiles) + 8
    canvas = Image.new('RGB', (cw * cols, ch * rows), (12, 12, 12))
    for j, t in enumerate(tiles):
        r, c = divmod(j, cols)
        canvas.paste(t, (c * cw + 4, r * ch + 4))
    p = os.path.join(WORK, 'picks.png')
    canvas.save(p)
    print(p, canvas.size, len(tiles))


if __name__ == '__main__':
    main()
