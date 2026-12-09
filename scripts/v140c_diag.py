#!/usr/bin/env python3
"""v140c 진단 — 비서 전신 WebP(36장) 흰 공백 후보 전수 측정 + 시트."""
import os, sys, glob, json
import numpy as np
import cv2
from PIL import Image

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEC = os.path.join(REPO, 'assets', 'secretaries')
OUT = os.path.join(REPO, 'v140c_work')


def load(f):
    im = Image.open(f).convert('RGBA')
    return np.array(im)


def whiteish(rgb, lo=235, sat=22):
    mx = rgb.max(axis=2).astype(np.int16)
    mn = rgb.min(axis=2).astype(np.int16)
    return (mn >= lo) & ((mx - mn) <= sat)


def analyze(a):
    H, W = a.shape[:2]
    al = a[..., 3]
    rgb = a[..., :3]
    w = whiteish(rgb)
    fg = al > 0
    cand = w & fg
    # alpha=0 영역과 8-이웃으로 닿는지
    trans = (~fg).astype(np.uint8)
    n, lab, stats, cent = cv2.connectedComponentsWithStats(cand.astype(np.uint8), 8)
    touch_trans = cv2.dilate(trans, np.ones((3, 3), np.uint8))
    res = []
    for i in range(1, n):
        x, y, ww, hh, area = stats[i]
        if area < 20:
            continue
        m = lab == i
        tt = bool((touch_trans[m] > 0).any())
        border = (x == 0 or y == 0 or x + ww >= W or y + hh >= H)
        vals = rgb[m].reshape(-1, 3)
        mnv = vals.min(axis=1)
        res.append(dict(cx=int(cent[i][0]), cy=int(cent[i][1]), area=int(area),
                        box=[int(x), int(y), int(ww), int(hh)], touch_trans=tt, border=bool(border),
                        mean=[float(v) for v in vals.mean(axis=0)],
                        minmean=float(mnv.mean()), std=float(vals.std()),
                        p95=float(np.percentile(mnv, 95))))
    res.sort(key=lambda r: -r['area'])
    return res


def main():
    os.makedirs(OUT, exist_ok=True)
    files = sorted(glob.glob(os.path.join(SEC, '*.webp')))
    total = 0
    report = {}
    for f in files:
        b = os.path.basename(f)
        a = load(f)
        if a.shape[2] < 4 or (a[..., 3] == 255).all():
            report[b] = dict(alpha=False, blobs=[])
            continue
        r = analyze(a)
        report[b] = dict(alpha=True, blobs=r)
        big = [x for x in r if x['area'] >= 100]
        total += len(big)
        print(f"{b:26s} blobs>=100: {len(big):3d}  areas: {[x['area'] for x in big][:8]}  tt: {[x['touch_trans'] for x in big][:8]}")
    json.dump(report, open(os.path.join(OUT, 'diag.json'), 'w'), indent=1)
    print('총 후보', total)


if __name__ == '__main__':
    main()
