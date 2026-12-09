#!/usr/bin/env python3
"""v140c 검수 — 비서 전신 60장 흰 공백/흰 테 수치 검사 + 반신 12장 존재."""
import os, sys, glob
import numpy as np
import cv2
from PIL import Image

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEC = os.path.join(REPO, 'assets', 'secretaries')

NAMES = ['sec_junho', 'sec_haneul', 'sp_01', 'sp_02', 'sp_03', 'sp_04', 'sp_05', 'sp_06', 'sp_07', 'sp_08', 'sp_09', 'sp_10']


def fulls(base):
    if base == 'sec_haneul':
        return ['sec_haneul_full'] + ['sec_haneul_full_%d' % i for i in range(2, 6)]
    b = base + '_full'
    return ['%s_%d' % (b, i) for i in range(1, 6)]


def check(path):
    a = np.array(Image.open(path).convert('RGBA'))
    al = a[..., 3].astype(int)
    rgb = a[..., :3].astype(int)
    H, W = al.shape
    mn = rgb.min(axis=2); mx = rgb.max(axis=2); lum = rgb.mean(axis=2)
    fg = al > 8
    # 1) 경계 흰 테: 투명과 맞닿은 2px 안쪽에서 '픽셀 휘도 > 안쪽(4px)보다 25 이상 밝고 순백'인 수
    d = cv2.distanceTransform(fg.astype(np.uint8), cv2.DIST_L2, 5)
    inner = (d >= 4)
    if inner.sum() == 0:
        return dict(rim=0, gap=0, size=(W, H), alpha0=1.0)
    ind = cv2.distanceTransformWithLabels((~inner).astype(np.uint8), cv2.DIST_L2, 5,
                                          labelType=cv2.DIST_LABEL_PIXEL)[1]
    iy, ix = np.nonzero(inner)
    lut = np.zeros(ind.max() + 1, np.int32); lut[ind[iy, ix]] = np.arange(len(iy))
    band = fg & (d > 0.5) & (d < 2.2)
    by, bx = np.nonzero(band)
    src = lut[ind[by, bx]]
    ok = src < len(iy)
    ref = np.zeros(len(by)); cur = np.zeros(len(by))
    cur[ok] = lum[by[ok], bx[ok]]; ref[ok] = lum[iy[src[ok]], ix[src[ok]]]
    rim = int(((cur > ref + 25) & (cur > 225) & ok).sum())
    # 2) 배경 틈: 닫힌 순백 덩어리(면적>=150, 아주 순백 비율>=0.6, 둘레 어두움>=0.55)
    cand = ((mn >= 240) & ((mx - mn) <= 14) & fg).astype(np.uint8)
    pure = (mn >= 250) & ((mx - mn) <= 6) & fg
    n, lab, st, ct = cv2.connectedComponentsWithStats(cand, 8)
    gaps = 0
    k3 = np.ones((3, 3), np.uint8)
    for i in range(1, n):
        if st[i, 4] < 150:
            continue
        comp = lab == i
        if pure[comp].mean() < 0.6:
            continue
        ring = cv2.dilate(comp.astype(np.uint8), k3, iterations=2).astype(bool) & ~comp
        r = lum[ring]
        if r.size and (r < 190).mean() >= 0.55:
            gaps += 1
    # 3) 알파 0 픽셀 비율(투명도 확인)
    return dict(rim=rim, gap=gaps, size=(W, H), alpha0=float((al == 0).mean()))


def main():
    bad = 0
    tot = 0
    for base in NAMES:
        for stem in fulls(base):
            p = os.path.join(SEC, stem + '.webp')
            if not os.path.exists(p):
                print('MISSING', p); bad += 1; continue
            r = check(p)
            flag = '' if (r['rim'] <= 40 and r['gap'] == 0) else '  <-- 확인'
            if flag:
                bad += 1
            tot += 1
            print(f"{stem:26s} {r['size'][0]:4d}x{r['size'][1]:4d} 흰테 {r['rim']:4d} 틈 {r['gap']} 투명 {r['alpha0']*100:5.1f}%{flag}")
    half = [b + '.webp' for b in NAMES]
    miss = [b for b in half if not os.path.exists(os.path.join(SEC, b))]
    print(f'\n전신 {tot}장 · 반신 {len(half)-len(miss)}/12 있음 · 문제 {bad}장')
    if miss:
        print('반신 없음:', miss)


if __name__ == '__main__':
    main()
