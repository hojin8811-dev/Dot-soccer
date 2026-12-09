#!/usr/bin/env python3
"""v140c — 배경 틈 후보 검토 시트(덩어리별 크롭, 빨간 테두리)."""
import os, sys, glob
import numpy as np
import cv2
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v140c_detect import load, components, SEC

BG = np.array([10, 61, 45], np.float32)


def flat(a):
    al = a[..., 3:4].astype(np.float32) / 255
    return (a[..., :3].astype(np.float32) * al + BG * (1 - al)).astype(np.uint8)


def main():
    files = sorted(glob.glob(os.path.join(SEC, '*_full*.webp')))
    crops = []
    for f in files:
        a = load(f)
        lab, cs = components(a, minarea=80)
        sel = [c for c in cs if c['r_pure'] >= 0.35 and c['r_dark'] >= 0.45]
        base = flat(a)
        for c in sel:
            x, y, w, h = c['box'][:4]
            p = max(18, int(max(w, h) * 0.9))
            x0, y0 = max(0, x - p), max(0, y - p)
            x1, y1 = min(a.shape[1], x + w + p), min(a.shape[0], y + h + p)
            img = base[y0:y1, x0:x1].copy()
            m = (lab == c['i'])[y0:y1, x0:x1].astype(np.uint8)
            cont, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            cv2.drawContours(img, cont, -1, (255, 0, 0), 1)
            crops.append((f"{os.path.basename(f)[:-5]} a{c['area']} p{c['r_pure']:.2f} d{c['r_dark']:.2f}", img))
    per, H = 12, 175
    for k in range(0, len(crops), per):
        ims = []
        for n, im in crops[k:k + per]:
            s = min(H / im.shape[0], 1.6)
            pim = Image.fromarray(im).resize((max(1, int(im.shape[1] * s)), max(1, int(im.shape[0] * s))), Image.LANCZOS)
            ims.append((n, pim))
        cols = 6
        rows = (len(ims) + cols - 1) // cols
        cw = max(i.width for _, i in ims) + 8
        ch = max(i.height for _, i in ims) + 16
        canvas = Image.new('RGB', (cw * cols, ch * rows), (16, 16, 16))
        d = ImageDraw.Draw(canvas)
        for j, (n, im) in enumerate(ims):
            r, c = divmod(j, cols)
            canvas.paste(im, (c * cw + 4, r * ch + 14))
            d.text((c * cw + 4, r * ch + 2), n, fill=(255, 255, 255))
        p = os.path.join(os.path.dirname(SEC), '..', 'v140c_work', f'r_{k//per+1:02d}.png')
        canvas.save(os.path.abspath(p))
        print(p, canvas.size, len(ims))


if __name__ == '__main__':
    main()
