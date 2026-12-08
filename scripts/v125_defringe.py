#!/usr/bin/env python3
"""v125 — 비서 전신 투명 WebP 36장 '흰색 잔여물' 정리.

호진님 제보: "비서들 배경에 흰색이 껴있어"
  원인은 두 가지였다.
    ① 알파 경계 바깥 1~3px 에 흰 배경이 섞인 **흰 테(halo)** — 어두운 무대에서 흰 선으로 보인다.
    ② 팔과 몸통·다리 사이처럼 **실루엣이 감싼 틈에 배경 흰색이 그대로 남은 덩어리**
       (예: sp_03_full_1 허리 옆 쐐기, sp_04_full_2 다리 사이). 알파가 255 라 잘라지지 않았다.
  처리 순서(원본에 한 번만 적용):
    1) defringe — 경계 2.2px 띠의 밝고 채도 낮은(흰) 픽셀만 3.4px 안쪽의 실제 색으로 바꾼다.
    2) gap     — '완전히 평평한 순백'(min RGB≥246 · 휘도 표준편차 ≤3 · 둘레가 어두움 ≤130) 덩어리를
                 배경 틈으로 보고 투명화한다. (흰 셔츠·블라우스·장갑·드레스는 그늘·주름 때문에
                 平평하지 않고 둘레도 밝아서 남는다 — 실측으로 확인)
    3) finalize — 새로 생긴 경계의 흰 스펙클(휘도>225·채도<40)을 지운다.
    4) defringe 한 번 더 — 남은 경계 흰 테 정리.
  크기·파일명·포맷(WebP RGBA)·코드·index.html 은 그대로.

  python3 scripts/v125_defringe.py            # 덮어쓰기
  python3 scripts/v125_defringe.py --dry      # 수치만
  python3 scripts/v125_defringe.py --sheet    # 처리 후 비교 시트
"""
import os, sys, glob
import numpy as np
from PIL import Image
from scipy import ndimage

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEC = os.path.join(REPO, 'assets', 'secretaries')
RIM, INNER = 2.2, 3.4
LUM_T, SAT_T = 205, 40
GAP_MIN_SZ, GAP_STD, GAP_RING = 250, 3.0, 130


def white_rim_n(im):
    """경계 2.2px 안쪽인데 흰색이고, 4.5px 안쪽 색은 흰색이 아닌 픽셀 수(어긋난 흰 테)."""
    a = np.array(im).astype(np.int32)
    al, rgb = a[..., 3], a[..., :3]
    lum = rgb.mean(axis=2); sat = rgb.max(axis=2) - rgb.min(axis=2)
    fg = al > 128
    dist = ndimage.distance_transform_edt(al > 40)
    ind = ndimage.distance_transform_edt(~(dist >= 4.5), return_distances=False, return_indices=True)
    rim = (dist > 0) & (dist <= RIM) & fg & (lum > 230) & (sat < 25)
    ry, rx = np.nonzero(rim)
    if not len(ry):
        return 0
    il = lum[ind[0][ry, rx], ind[1][ry, rx]]; is_ = sat[ind[0][ry, rx], ind[1][ry, rx]]
    return int((((il < 200) | (is_ > 40))).sum())


def defringe(im):
    a = np.array(im).astype(np.uint8)
    rgb = a[..., :3].astype(np.float32); al = a[..., 3].astype(np.float32)
    fg = al > 40
    dist = ndimage.distance_transform_edt(fg)
    lum = rgb.mean(axis=2); sat = rgb.max(axis=2) - rgb.min(axis=2)
    rimM = (dist > 0) & (dist <= RIM) & (lum > LUM_T) & (sat < SAT_T)
    ind = ndimage.distance_transform_edt(~(dist >= INNER), return_distances=False, return_indices=True)
    ry, rx = np.nonzero(rimM)
    if len(ry):
        rgb[ry, rx] = rgb[ind[0][ry, rx], ind[1][ry, rx]]
        al[ry, rx] = np.where(al[ry, rx] > 200, al[ry, rx], al[ry, rx] * 0.72)
    faint = (al > 0) & (al < 70) & (lum > 240) & (sat < 25)
    al[faint] = 0
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), np.clip(al, 0, 255)]).astype(np.uint8), 'RGBA')


def gap_mask(im, grow=1):
    a = np.array(im).astype(np.int32)
    al, rgb = a[..., 3], a[..., :3]
    lum = rgb.mean(axis=2); mn = rgb.min(axis=2)
    m = (al > 128) & (mn >= 246) & (lum >= 248)
    lab, n = ndimage.label(m)
    out = np.zeros_like(m); picked = []
    for i in range(1, n + 1):
        comp = lab == i
        sz = int(comp.sum())
        if sz < GAP_MIN_SZ:
            continue
        if float(lum[comp].std()) > GAP_STD:
            continue
        ring = ndimage.binary_dilation(comp, np.ones((5, 5), bool)) & ~comp & (al > 128)
        if not ring.any() or float(lum[ring].mean()) > GAP_RING:
            continue
        out |= comp; picked.append(sz)
    if grow:
        out = ndimage.binary_dilation(out, np.ones((grow * 2 + 1, grow * 2 + 1), bool))
    return out, picked


def finalize(im, blanked):
    a = np.array(im).astype(np.float32)
    rgb, al = a[..., :3], a[..., 3]
    lum = rgb.mean(axis=2); sat = rgb.max(axis=2) - rgb.min(axis=2)
    al[blanked] = 0
    trans = al <= 2
    zone = ndimage.binary_dilation(trans, np.ones((5, 5), bool)) & ~trans
    al[zone & (lum > 225) & (sat < 40)] = 0
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), np.clip(al, 0, 255)]).astype(np.uint8), 'RGBA')


def process(im):
    o1 = defringe(im)
    m, picked = gap_mask(o1)
    o2 = finalize(o1, m)
    o3 = defringe(o2)
    return o3, picked


def main():
    dry = '--dry' in sys.argv
    sheet = '--sheet' in sys.argv
    files = sorted(glob.glob(os.path.join(SEC, '*_full*.webp')))
    if not files:
        print('no files'); return 1
    b_tot = a_tot = 0
    for f in files:
        im = Image.open(f).convert('RGBA')
        b = white_rim_n(im)
        out, picked = process(im)
        a = white_rim_n(out)
        b_tot += b; a_tot += a
        print('%-26s rim %4d → %-4d  gap %s %s' % (os.path.basename(f), b, a, picked or '-', '(dry)' if dry else ''))
        if not dry:
            out.save(f, 'WEBP', quality=92, method=6, exact=True)
    print('white-rim TOTAL %d → %d · images %d %s' % (b_tot, a_tot, len(files), 'dry' if dry else 'rewritten'))
    if sheet and not dry:
        os.makedirs(os.path.join(REPO, 'browser', 'v125'), exist_ok=True)
        thumbs = []
        for f in files:
            im = Image.open(f).convert('RGBA')
            bg = Image.new('RGBA', im.size, (13, 43, 29, 255)); bg.alpha_composite(im)
            thumbs.append(bg.convert('RGB').resize((120, 320)))
        cols = 9; rows = (len(thumbs) + cols - 1) // cols
        sh = Image.new('RGB', (cols * 126, rows * 326), (30, 30, 30))
        for i, t in enumerate(thumbs):
            sh.paste(t, ((i % cols) * 126, (i // cols) * 326))
        p = os.path.join(REPO, 'browser', 'v125', 'v125-sec-full-36.png')
        sh.save(p); print('sheet', p)
    return 0


if __name__ == '__main__':
    sys.exit(main())
