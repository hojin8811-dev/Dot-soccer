#!/usr/bin/env python3
"""v141e — 배경 사진 assets/stadium-pitch.png(960×540)의 실제 흰 선·골대 좌표를 픽셀 단위로 잰다.
   match.js 의 FLAT_P 상수(먼/가까운 터치라인 · 좌우 골라인 · 골문 밑동 · 센터서클 중심 · 페널티 스팟)의 근거.

   python3 scripts/v141e_photo.py            # 실측표 출력
   python3 scripts/v141e_photo.py --check     # FLAT_P 와 대조(오차 4px 이내인지)
"""
import sys
import numpy as np
import cv2
from PIL import Image

REPO = __file__.rsplit('/scripts/', 1)[0]
IMG = REPO + '/assets/stadium-pitch.png'

# match.js FLAT_P 와 같은 값
FLAT = dict(farY=174, midY=248, nearY=466,
            glL=(-0.7089, 283.00), glR=(0.7076, -395.18), sag=16.7,
            spotL=(133.5, 257.0), spotR=(824.5, 257.0),
            circle=(480.0, 264.7), centerX=479.5)


def lines_mask(g):
    med = cv2.medianBlur(g.astype(np.uint8), 9).astype(np.float32)
    return (g - med > 9) & (g > 60)


def fit_line(m, x0, x1, y0, y1, seed=1):
    pts = np.array([(x, y) for y in range(y0, y1) for x in range(x0, x1) if m[y, x]], float)
    rng = np.random.default_rng(seed)
    best = None
    for _ in range(5000):
        i, j = rng.integers(0, len(pts), 2)
        if i == j:
            continue
        p, q = pts[i], pts[j]
        d = q - p
        L = np.hypot(*d)
        if L < 40:
            continue
        n = np.array([-d[1], d[0]]) / L
        cnt = (np.abs((pts - p) @ n) < 1.2).sum()
        if best is None or cnt > best[0]:
            best = (cnt, p, n)
    _, p, n = best
    sel = pts[np.abs((pts - p) @ n) < 1.5]
    k, b = np.linalg.lstsq(np.c_[sel[:, 0], np.ones(len(sel))], sel[:, 1], rcond=None)[0]
    return float(k), float(b), len(sel), len(pts)


def measure():
    im = np.asarray(Image.open(IMG).convert('RGB')).astype(np.float32)
    g = im.mean(2)
    m = lines_mask(g)
    out = {}
    # 터치라인: 사진 폭 전체에서 가장 긴 수평선
    rows = m[:, 20:940].sum(1)
    out['near_row'] = int(np.argmax(rows[440:480]) + 440)
    band = rows[160:180]
    out['far_row'] = int(np.argmax(band) + 160)
    # 골라인(사선) 피팅
    out['glL'] = fit_line(m, 0, 175, 180, 400)
    out['glR'] = fit_line(m, 790, 960, 180, 400, seed=7)
    # 센터서클: 세로 지름 → 중심 y · 가로 지름 → rx
    ys = []
    for x in range(400, 562):
        col = [y for y in range(220, 310) if m[y, x]]
        if len(col) >= 2:
            ys.append((col[0] + col[-1]) / 2)
    out['circle_cy'] = round(float(np.median(ys)), 1) if ys else None
    out['center_x'] = round(float(np.mean([x for x in range(470, 490) if m[300, x]])), 1) if any(m[300, 470:490]) else None
    # 페널티 스팟(밝은 점) — 선이 아니라 '2×2 안팎의 고립된 밝은 덩어리'만 고른다
    for key, x0, x1, y0, y1 in (('spotL', 110, 160, 250, 266), ('spotR', 805, 845, 250, 266)):
        cand = [(x, y) for y in range(y0, y1) for x in range(x0, x1) if g[y, x] > 145]
        if cand:
            cx = float(np.mean([p[0] for p in cand])); cy = float(np.mean([p[1] for p in cand]))
            out[key] = (round(cx, 1), round(cy, 1))
    return out


def ybase(v):
    """match.js 와 같은 유리식 — FLAT 의 세 앵커로 a·c 를 푼다."""
    f, mm, n = FLAT['farY'], FLAT['midY'], FLAT['nearY']
    c = (n + f - 2 * mm) / (mm - n)
    a = n * c + n - f
    return (a * v + f) / (c * v + 1), a, c


def main():
    o = measure()
    print('사진 실측 —', IMG)
    print('  먼 터치라인 y      =', o['far_row'], ' (FLAT %d)' % FLAT['farY'])
    print('  가까운 터치라인 y  =', o['near_row'], ' (FLAT %d)' % FLAT['nearY'])
    k, b, ni, nt = o['glL']
    print('  왼쪽 골라인  k=%.4f b=%.2f  (inlier %d/%d)' % (k, b, ni, nt))
    k2, b2, ni2, nt2 = o['glR']
    print('  오른쪽 골라인 k=%.4f b=%.2f  (inlier %d/%d)' % (k2, b2, ni2, nt2))
    print('  센터서클 중심 y    =', o['circle_cy'], ' 센터라인 x =', o['center_x'])
    print('  페널티 스팟 L/R    =', o.get('spotL'), o.get('spotR'))
    yb, a, c = ybase(0.5)
    print('Y(v) = (%.3f v + 174)/(%.5f v + 1)  →  Y(.5)=%.1f  Y(1)=%.1f' % (a, c, yb, ybase(1)[0]))
    if '--check' in sys.argv:
        bad = 0
        def ck(name, got, want, tol=4.0):
            nonlocal bad
            ok = got is not None and abs(got - want) <= tol
            bad += 0 if ok else 1
            print(('  PASS ' if ok else '  FAIL ') + '%s 실측 %.1f vs FLAT %.1f' % (name, got if got is not None else -999, want))
        ck('먼 터치라인', o['far_row'], FLAT['farY'], 2)
        ck('가까운 터치라인', o['near_row'], FLAT['nearY'], 2)
        ck('왼쪽 골라인(FLAT 식 y@x=100)', -.7089 * 100 + 283.0, o['glL'][0] * 100 + o['glL'][1], 4)
        ck('오른쪽 골라인(FLAT 식 y@x=880)', .7076 * 880 - 395.18, o['glR'][0] * 880 + o['glR'][1], 4)
        ck('센터서클 중심 y', o['circle_cy'], FLAT['midY'] + FLAT['sag'], 3)
        # 페널티 스팟: u=16.1/154, v=0.5 → y = Ybase(.5) + sag·4u(1-u)
        u = 16.1 / 154
        pred = ybase(0.5)[0] + FLAT['sag'] * 4 * u * (1 - u)
        ck('왼쪽 페널티 스팟 y', o['spotL'][1], pred, 4)
        ck('오른쪽 페널티 스팟 y', o['spotR'][1], pred, 4)
        print('\n대조 %s — 불일치 %d건' % ('PASS' if bad == 0 else 'FAIL', bad))
        return 1 if bad else 0
    return 0


if __name__ == '__main__':
    sys.exit(main())
