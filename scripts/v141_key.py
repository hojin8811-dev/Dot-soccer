#!/usr/bin/env python3
"""v141 — 생성 이미지 → 게임 자산.

 · v141_gen/sp_11_full_N.png / sp_12_full_N.png  (마젠타 #FF00FF) → assets/secretaries/sp_11_full_N.webp (RGBA, 높이 1071)
 · v141_gen/sp_11_bust.png / sp_12_bust.png (배경 있는 반신)  → assets/secretaries/sp_11.webp / sp_12.webp (512²)

누끼 방식은 v140c_key2.py 와 같다: α 추정 + 언프리멀티플라이 F=(C-(1-α)B)/α + 경계부 마젠타 despill.
"""
import os, sys, glob
import numpy as np
import cv2
from PIL import Image

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEN = os.path.join(REPO, 'v141_gen')
OUTDIR = os.path.join(REPO, 'assets', 'secretaries')
H = 1071
BG = np.array([242.0, 8.0, 240.0], np.float32)


def key(im):
    a = np.array(im.convert('RGB')).astype(np.float32)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    mn = np.minimum(R, B)
    t = (mn - G) / np.maximum(mn, 1.0)
    al = np.clip((0.60 - t) / 0.44, 0.0, 1.0)
    al[t < 0.10] = 1.0
    al[t > 0.72] = 0.0
    aa = np.repeat(al[..., None], 3, axis=2)
    with np.errstate(divide='ignore', invalid='ignore'):
        F = (a - (1 - aa) * BG) / np.maximum(aa, 1e-3)
    F = np.clip(F, 0, 255)
    F = np.where(aa >= 0.999, a, F)
    R2, G2, B2 = F[..., 0], F[..., 1], F[..., 2]
    soft = al < 0.94
    near = cv2.dilate((al < 0.02).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    edge = soft | near
    cast = np.minimum(R2, B2) - G2
    m = (cast > 6) & edge
    if m.any():
        cap = G2 + 8
        R2 = np.where(m, np.minimum(R2, cap), R2)
        B2 = np.where(m, np.minimum(B2, cap), B2)
        F = np.dstack([R2, G2, B2])
    return F.astype(np.uint8), (al * 255).astype(np.uint8)


def process_full(src, dst, height=H, pad=0.025):
    rgb, al = key(Image.open(src))
    rgba = np.dstack([rgb, al])
    ys, xs = np.nonzero(al > 8)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    ph = int((y1 - y0) * pad)
    y0, y1 = max(0, y0 - ph), min(rgba.shape[0], y1 + ph)
    x0, x1 = max(0, x0 - ph), min(rgba.shape[1], x1 + ph)
    im = Image.fromarray(rgba[y0:y1, x0:x1], 'RGBA')
    w = max(1, round(im.width * height / im.height))
    im = im.resize((w, height), Image.LANCZOS)
    im.save(dst, 'WEBP', quality=88, method=6)
    return im.size, os.path.getsize(dst)


def process_bust(src, dst, size=512):
    im = Image.open(src).convert('RGB')
    side = min(im.size)
    x0 = (im.width - side) // 2
    y0 = (im.height - side) // 2
    im = im.crop((x0, y0, x0 + side, y0 + side)).resize((size, size), Image.LANCZOS)
    im.save(dst, 'WEBP', quality=90, method=6)
    return im.size, os.path.getsize(dst)


if __name__ == '__main__':
    files = sorted(glob.glob(os.path.join(GEN, 'sp_1*_full_*.png')))
    for f in files:
        base = os.path.basename(f).replace('.png', '.webp')
        size, n = process_full(f, os.path.join(OUTDIR, base))
        print('%-24s %s %5.0fKB' % (base, size, n / 1024))
    for sid in ('sp_11', 'sp_12'):
        f = os.path.join(GEN, sid + '_bust.png')
        if os.path.exists(f):
            size, n = process_bust(f, os.path.join(OUTDIR, sid + '.webp'))
            print('%-24s %s %5.0fKB' % (sid + '.webp', size, n / 1024))
