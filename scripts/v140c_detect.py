#!/usr/bin/env python3
"""v140c — 흰 배경 공백(닫힌 틈) 탐지기.

분리 기준(실측 튜닝):
  A) 색: min(RGB) >= 235 · 채도(max-min) <= 24  → '흰 후보'
  B) 평탄도: 후보 덩어리 안에서 '아주 순백'(min>=248 · sat<=6) 비율 r_pure
     · 휘도 표준편차 std
  C) 둘레: 덩어리를 3px 부풀린 띠에서 '어두운(휘도<200) 실루엣' 비율 r_dark
     배경 틈 = 대부분 어두운 외곽선으로 둘러싸임(r_dark 높음)
     흰 의상 = 다른 흰 옷/피부와 이어져 둘레가 밝음(r_dark 낮음)
"""
import os, sys, glob, json
import numpy as np
import cv2
from PIL import Image

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEC = os.path.join(REPO, 'assets', 'secretaries')


def load(f):
    return np.array(Image.open(f).convert('RGBA'))


def masks(a):
    al = a[..., 3]
    rgb = a[..., :3].astype(np.int16)
    mn = rgb.min(axis=2)
    mx = rgb.max(axis=2)
    lum = rgb.mean(axis=2)
    sat = mx - mn
    cand = (mn >= 235) & (sat <= 24) & (al > 0)
    pure = (mn >= 248) & (sat <= 6) & (al > 0)
    return cand, pure, lum, al


def components(a, minarea=60):
    cand, pure, lum, al = masks(a)
    n, lab, st, ct = cv2.connectedComponentsWithStats(cand.astype(np.uint8), 8)
    out = []
    k3 = np.ones((3, 3), np.uint8)
    fg = (al > 0)
    for i in range(1, n):
        area = st[i, 4]
        if area < minarea:
            continue
        m = lab == i
        r_pure = float(pure[m].mean())
        std = float(a[..., :3][m].std())
        ring = cv2.dilate(m.astype(np.uint8), k3, iterations=3).astype(bool) & ~m
        rl = lum[ring]
        r_dark = float((rl < 200).mean()) if rl.size else 0.0
        out.append(dict(i=i, area=int(area), box=[int(v) for v in st[i]], cx=float(ct[i][0]), cy=float(ct[i][1]),
                        r_pure=r_pure, std=std, r_dark=r_dark))
    return lab, out


def classify(c, r_pure_th=0.55, std_th=6.0, dark_th=0.60):
    return c['r_pure'] >= r_pure_th and c['std'] < std_th and c['r_dark'] >= dark_th


if __name__ == '__main__':
    files = sys.argv[1:] or sorted(glob.glob(os.path.join(SEC, '*_full*.webp')))
    for f in files:
        a = load(f)
        lab, cs = components(a)
        gaps = [c for c in cs if classify(c)]
        print(f"{os.path.basename(f):26s} comps {len(cs):3d} gaps {len(gaps):3d}",
              [(c['area'], round(c['r_pure'], 2), round(c['r_dark'], 2)) for c in gaps][:6])
