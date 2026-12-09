#!/usr/bin/env python3
"""v140c — 비서 전신 WebP 흰 공백·흰 테 정리.

① 배경 틈(닫힌 흰 덩어리) 제거 — 육안 검수로 확정한 목록만(REMOVE).
   대상: 한하늘 발목 사이, sp_05_3/sp_08_3/sp_09_3 겨드랑이·허리, sp_07_3 다리 사이, sp_08_3 다리 사이.
② 흰 테(halo) 정리 — 실루엣 경계 2.5px 띠에서 '안쪽 재질보다 밝은' 픽셀을 안쪽 색으로 바꾼다.
   (경계 법선 방향으로 3.5px 들어간 색을 쓴다 → 흰 셔츠·운동화는 안쪽도 흰색이라 그대로)
③ 경계에 붙은 작은 흰 반점(면적<=70) 제거.

  python3 scripts/v140c_clean.py --dry
  python3 scripts/v140c_clean.py [파일...]
"""
import os, sys, glob
import numpy as np
import cv2
from PIL import Image

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEC = os.path.join(REPO, 'assets', 'secretaries')

# (파일, 면적) — 육안 확정 배경 틈
REMOVE = {
    'sec_haneul_full.webp': [448, 432],
    'sp_05_full_3.webp': [4473],
    'sp_07_full_3.webp': [1789],
    'sp_08_full_3.webp': [431, 2500, 477, 475],
    'sp_09_full_3.webp': [4983],
    'sp_09_full_1.webp': [430],
    'sp_09_full_2.webp': [1129],
}

RIM = 2.6          # 경계 띠 두께
INNER = 3.8        # 안쪽 색 표본 거리
BRIGHT = 16        # 안쪽보다 이만큼 밝으면 흰 테로 본다


def loose_white(rgb, al, lo=228, sat=28):
    mn = rgb.min(axis=2).astype(np.int16)
    mx = rgb.max(axis=2).astype(np.int16)
    return (mn >= lo) & ((mx - mn) <= sat) & (al > 0)


def remove_gaps(rgb, al, areas):
    """면적이 맞는 흰 덩어리를 투명화(1px 흰 이웃까지 함께)."""
    if not areas:
        return rgb, al, 0
    m = loose_white(rgb, al).astype(np.uint8)
    n, lab, st, ct = cv2.connectedComponentsWithStats(m, 8)
    done = 0
    for i in range(1, n):
        a = st[i, 4]
        if not any(abs(a - t) <= max(6, t * 0.06) for t in areas):
            continue
        comp = (lab == i)
        # 흰 이웃 1px 확장
        grow = cv2.dilate(comp.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
        grow &= loose_white(rgb, al)
        al[grow] = 0
        done += 1
    return rgb, al, done


def despill_rim(rgb, al):
    """경계 흰 테 → 안쪽 재질 색. (법선 방향 3.8px 표본, 표본이 배경이면 건너뜀)"""
    H, W = al.shape
    fg = (al > 8)
    if not fg.any():
        return rgb, 0
    d2, idx2 = cv2.distanceTransformWithLabels(fg.astype(np.uint8), cv2.DIST_L2, 5,
                                               labelType=cv2.DIST_LABEL_PIXEL)
    labmap = np.zeros(idx2.max() + 1, np.int32)
    yy, xx = np.nonzero(~fg)
    px = np.zeros(idx2.max() + 1, np.int32)
    py = np.zeros(idx2.max() + 1, np.int32)
    px[idx2[yy, xx]] = xx
    py[idx2[yy, xx]] = yy
    band = fg & (d2 > 0) & (d2 <= RIM)
    by_, bx_ = np.nonzero(band)
    if not len(by_):
        return rgb, 0
    oy = py[idx2[by_, bx_]].astype(np.float32)
    ox = px[idx2[by_, bx_]].astype(np.float32)
    dy = by_ - oy
    dx = bx_ - ox
    ln = np.maximum(np.hypot(dy, dx), 1e-3)
    sy = np.clip((by_ + dy / ln * INNER).round().astype(int), 0, H - 1)
    sx = np.clip((bx_ + dx / ln * INNER).round().astype(int), 0, W - 1)
    lum = rgb.mean(axis=2)
    cur = lum[by_, bx_]
    ref = lum[sy, sx]
    safe = fg[sy, sx] & (d2[sy, sx] >= 1.0)
    hit = (cur > ref + BRIGHT) & safe
    rgb[by_[hit], bx_[hit]] = rgb[sy[hit], sx[hit]]
    return rgb, int(hit.sum())


def kill_specks(rgb, al, maxarea=70):
    m = loose_white(rgb, al).astype(np.uint8)
    trans = (al == 0).astype(np.uint8)
    near = cv2.dilate(trans, np.ones((5, 5), np.uint8)).astype(bool)
    n, lab, st, ct = cv2.connectedComponentsWithStats(m, 8)
    k = 0
    for i in range(1, n):
        if st[i, 4] > maxarea:
            continue
        comp = (lab == i)
        if (near & comp).any():
            al[comp] = 0
            k += 1
    return rgb, al, k


def process(path, dry=False):
    im = Image.open(path).convert('RGBA')
    a = np.array(im)
    rgb = a[..., :3].copy()
    al = a[..., 3].copy()
    name = os.path.basename(path)
    rgb, al, ng = remove_gaps(rgb, al, REMOVE.get(name, []))
    rgb, nd = despill_rim(rgb, al)
    rgb, al, ns = kill_specks(rgb, al)
    changed = int((al != a[..., 3]).sum())
    print(f'{name:26s} gaps {ng} rim {nd:5d} specks {ns:3d} alphaΔ {changed}')
    if dry:
        return
    out = np.dstack([rgb, al])
    Image.fromarray(out, 'RGBA').save(path, 'WEBP', quality=92, method=6)


if __name__ == '__main__':
    dry = '--dry' in sys.argv
    args = [x for x in sys.argv[1:] if not x.startswith('--')]
    files = args or sorted(glob.glob(os.path.join(SEC, '*_full*.webp')))
    for f in files:
        process(f, dry)
