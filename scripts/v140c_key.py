#!/usr/bin/env python3
"""v140c — 생성 이미지(마젠타 배경) → 투명 WebP 누끼.

마젠타(#FF00FF) 키: t=(min(R,B)-G)/min(R,B) 로 배경 정도를 재고 0.25~0.55 구간을 부드럽게 알파로.
경계의 마젠타 번짐은 안쪽(alpha>0.9) 색으로 2px 이내 최근접 대체(despill).
마지막에 내용 bbox + 여백으로 잘라 높이 1071(기존 전신과 동일)로 저장.
"""
import os, sys, glob
import numpy as np
import cv2
from PIL import Image

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEN = os.path.join(REPO, 'v140c_gen')
OUTDIR = os.path.join(REPO, 'assets', 'secretaries')
H = 1071


def key(im):
    a = np.array(im.convert('RGB')).astype(np.float32)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    mn = np.minimum(R, B)
    t = (mn - G) / np.maximum(mn, 1.0)
    # 0.22 이하 = 완전 전경, 0.52 이상 = 완전 배경
    al = np.clip((0.52 - t) / 0.30, 0, 1)
    al[t < 0.16] = 1.0
    al[(t > 0.62)] = 0.0
    # 고립된 배경 반점(내부 흰 점 아님) 정리: 알파 0인 곳이 아니어도 색이 마젠타면 0
    return a.astype(np.uint8), (al * 255).astype(np.uint8)


def despill(rgb, al):
    fg = al > 235
    if not fg.any():
        return rgb
    # 가장 가까운 전경 색 인덱스 (2패스 근사)
    idx = cv2.distanceTransformWithLabels((~fg).astype(np.uint8), cv2.DIST_L2, 5,
                                          labelType=cv2.DIST_LABEL_PIXEL)[1]
    # 전경 픽셀에 1..N 라벨을 매기기 위해 좌표 맵 구성
    ys, xs = np.nonzero(fg)
    lut = np.zeros(idx.max() + 1, dtype=np.int32)
    lut[idx[fg]] = np.arange(len(ys))
    out = rgb.copy()
    edge = (al > 0) & (al < 250)
    ey, ex = np.nonzero(edge)
    src = lut[idx[ey, ex]]
    ok = src < len(ys)
    out[ey[ok], ex[ok]] = rgb[ys[src[ok]], xs[src[ok]]]
    return out


def process(src, dst, height=H, pad=0.025):
    rgb, al = key(Image.open(src))
    rgb = despill(rgb, al)
    rgba = np.dstack([rgb, al])
    ys, xs = np.nonzero(al > 8)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    ph = int((y1 - y0) * pad)
    y0, y1 = max(0, y0 - ph), min(rgba.shape[0], y1 + ph)
    x0, x1 = max(0, x0 - ph), min(rgba.shape[1], x1 + ph)
    crop = rgba[y0:y1, x0:x1]
    im = Image.fromarray(crop, 'RGBA')
    w = max(1, round(im.width * height / im.height))
    im = im.resize((w, height), Image.LANCZOS)
    im.save(dst, 'WEBP', quality=88, method=6)
    return im.size, os.path.getsize(dst)


if __name__ == '__main__':
    files = sys.argv[1:] or sorted(glob.glob(os.path.join(GEN, '*_full_*.png')))
    for f in files:
        base = os.path.basename(f).replace('.png', '.webp')
        dst = os.path.join(OUTDIR, base)
        size, n = process(f, dst)
        print(f'{base:28s} {size} {n/1024:.0f}KB')
