#!/usr/bin/env python3
"""v140c — 시트: 에메랄드 배경 합성 + 후보(흰 덩어리) 마젠타 오버레이."""
import os, sys, glob, json
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEC = os.path.join(REPO, 'assets', 'secretaries')
OUT = os.path.join(REPO, 'v140c_work')
BG = (10, 61, 45)


def load(f):
    return np.array(Image.open(f).convert('RGBA'))


def whiteish(rgb, lo=235, sat=22):
    mx = rgb.max(axis=2).astype(np.int16)
    mn = rgb.min(axis=2).astype(np.int16)
    return (mn >= lo) & ((mx - mn) <= sat)


def comps(a, minarea=100):
    al = a[..., 3]
    cand = whiteish(a[..., :3]) & (al > 0)
    n, lab, stats, cent = cv2.connectedComponentsWithStats(cand.astype(np.uint8), 8)
    out = []
    for i in range(1, n):
        if stats[i, 4] >= minarea:
            out.append((i, stats[i, 4]))
    return lab, out


def over(a):
    lab, cs = comps(a)
    o = a.copy()
    for i, area in cs:
        o[lab == i] = (255, 0, 200, 255)
    return o


def flat(a, bg=BG):
    """RGBA → RGB (합성)."""
    al = a[..., 3:4].astype(np.float32) / 255.0
    rgb = a[..., :3].astype(np.float32)
    out = rgb * al + np.array(bg, np.float32) * (1 - al)
    return out.astype(np.uint8)


def sheet(files, path, cols=6, cell_h=340, show_over=True):
    ims = []
    for f in files:
        a = load(f)
        base = flat(a)
        ov = flat(over(a))
        pair = np.concatenate([base, np.full((base.shape[0], 8, 3), 255, np.uint8), ov], axis=1)
        im = Image.fromarray(pair)
        w = int(im.width * cell_h / im.height)
        ims.append((os.path.basename(f), im.resize((w, cell_h), Image.LANCZOS)))
    rows = (len(ims) + cols - 1) // cols
    cw = max(i[1].width for i in ims) + 10
    canvas = Image.new('RGB', (cw * min(cols, len(ims)), (cell_h + 26) * rows), (24, 24, 24))
    d = ImageDraw.Draw(canvas)
    for k, (name, im) in enumerate(ims):
        r, c = divmod(k, cols)
        x, y = c * cw + 5, r * (cell_h + 26) + 20
        canvas.paste(im, (x, y))
        d.text((x, y - 14), name.replace('_full', '').replace('.webp', ''), fill=(255, 255, 255))
    canvas.save(path)
    print(path, canvas.size)


if __name__ == '__main__':
    args = sys.argv[1:]
    if args and args[0] == 'groups':
        files = sorted(glob.glob(os.path.join(SEC, '*_full*.webp')))
        for i in range(0, len(files), 6):
            sheet(files[i:i + 6], os.path.join(OUT, 'sheet_%d.png' % (i // 6 + 1)))
    elif args:
        sheet([os.path.join(SEC, a) if not a.startswith('/') else a for a in args],
              os.path.join(OUT, 'one.png'), cols=1, cell_h=900)
