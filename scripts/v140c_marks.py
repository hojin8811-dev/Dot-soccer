#!/usr/bin/env python3
"""v140c — 분류 결과 검토 시트: 초록=의상(남김), 빨강=배경 틈(지움)."""
import os, sys, glob
import numpy as np
import cv2
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v140c_detect import load, components, classify, SEC

BG = np.array([10, 61, 45], np.float32)


def flat(a):
    al = a[..., 3:4].astype(np.float32) / 255
    return (a[..., :3].astype(np.float32) * al + BG * (1 - al)).astype(np.uint8)


def mark(a, lab, cs):
    o = flat(a).copy()
    for c in cs:
        m = lab == c['i']
        col = (255, 0, 0) if classify(c) else (0, 255, 80)
        o[m] = col
    return o


def main():
    files = sorted(glob.glob(os.path.join(SEC, '*_full*.webp')))
    per, H = 6, 430
    for k in range(0, len(files), per):
        ims = []
        for f in files[k:k + per]:
            a = load(f)
            lab, cs = components(a)
            im = Image.fromarray(mark(a, lab, cs))
            w = int(im.width * H / im.height)
            ims.append((os.path.basename(f), im.resize((w, H), Image.LANCZOS)))
        cw = max(i.width for _, i in ims) + 12
        canvas = Image.new('RGB', (cw * len(ims), H + 22), (18, 18, 18))
        d = ImageDraw.Draw(canvas)
        for j, (n, im) in enumerate(ims):
            canvas.paste(im, (j * cw + 4, 20))
            d.text((j * cw + 5, 4), n.replace('_full', '').replace('.webp', ''), fill=(255, 255, 255))
        p = os.path.join(os.path.dirname(SEC), '..', 'v140c_work', f'm_{k//per+1:02d}.png')
        canvas.save(os.path.abspath(p))
        print(p, canvas.size)


if __name__ == '__main__':
    main()
