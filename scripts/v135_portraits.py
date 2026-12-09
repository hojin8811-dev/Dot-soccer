#!/usr/bin/env python3
"""v135 — 초상화 700장 + head 썸네일 흰 테두리·흰 공백·가장자리 잘린 조각 정리.

호진님 제보: "초상화들 배경에 흰색이 껴있어 / 머리카락 사이가 하얗게 떠"
  원인 세 가지.
    ① 알파 경계 1~3px 의 흰 테(halo) — 어두운 배경에서 흰 선으로 뜬다.
    ② 실루엣이 감싼 틈(머리카락 가닥 사이·팔과 몸통 사이)에 배경 흰색이 남은 덩어리.
       알파가 255 라 잘리지 않았다. (예: p04 왼쪽 머리카락 사이)
    ③ 이미지 가장자리에 걸린 옆 그림(다른 캐릭) 잘린 조각.

  처리 순서
    1) fringe  — 알파 경계 2.2px 띠의 밝고 채도 낮은 픽셀만 3.4px 안쪽의 실제 색으로 바꾼다.
    2) gap     — 프레임 밖에서 '순백(min RGB≥248·채도≤14)'을 따라 번져 닿는 흰 덩어리를 배경 틈으로 보고
                 투명화한다. 눈 흰자·축구공 흰색·흰 유니폼은 실루엣 안쪽에서 끊겨 있어 번지지 않는다.
    3) edge    — 위/아래/좌/우 6px 안에 붙어 있고 실루엣과 분리된 작은 조각(옆 그림 잘린 것)을 지운다.
    4) finalize— 새로 생긴 경계의 흰 스펙클을 지우고 fringe 를 한 번 더.

  절대 원칙: 캐릭터 본래의 흰색(눈 흰자·축구공·흰 유니폼·흰 양말)은 건드리지 않는다.
  → gap 은 프레임 밖에서 이어진 순백만, edge 는 실루엣과 '분리된' 조각만 대상으로 한다.

  python3 scripts/v135_portraits.py            # 덮어쓰기
  python3 scripts/v135_portraits.py --dry      # 수치만
  python3 scripts/v135_portraits.py --sheet    # 처리 후 비교 시트
"""
import os, sys, glob, json
import numpy as np
from PIL import Image
from scipy import ndimage

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = os.path.join(REPO, 'assets', 'portraits')
HEAD = os.path.join(PORT, 'head')

RIM, INNER = 2.2, 3.4
LUM_T, SAT_T = 205, 40
GAP_WHITE_MIN, GAP_WHITE_SAT, GAP_SEED_ALPHA, GAP_MIN_PX = 248, 14, 10, 12
GAP_GROW, ZONE_LUM, ZONE_SAT = 1, 210, 50
# 한 덩어리 최대 크기: 본판은 육안 검수한 p143(3,566px)까지 허용,
# head 썸네일은 크롭이 빡빡해서 흰 유니폼·공이 물리는 사례가 있어 150px 깎은 조각만 지운다.
GAP_MAX_PORT = 4000
GAP_MAX_HEAD = 150
EDGE_BAND, EDGE_DEPTH, EDGE_MAX_SZ, EDGE_ACHRO = 6, 26, 2000, 0.85

# 육안 검수(2026-12-09)로 확정한 예외.
#  EDGE_EXTRA  — 자동 규칙(6px·깊이 26px)보다 조금 깊지만 옆 그림 잘린 조각으로 확인된 것.
#  EDGE_KEEP   — 프레임에 닿았지만 캐릭터 본인 것(공·장갑·흰 옷자락)이라 남길 것.
EDGE_EXTRA = {
    'assets/portraits/p08.png': [[262, 0, 325, 43]],
    'assets/portraits/p23.png': [[391, 300, 399, 351]],
    'assets/portraits/p26.png': [[100, 372, 219, 399]],
}
EDGE_KEEP = {
    'assets/portraits/p03.png': [[162, 288, 310, 399]],
    'assets/portraits/p05.png': [[34, 310, 125, 399]],
    'assets/portraits/p07.png': [[83, 327, 171, 399]],
    'assets/portraits/p08.png': [[39, 324, 130, 399]],
    'assets/portraits/p19.png': [[364, 246, 399, 320]],
    'assets/portraits/p28.png': [[91, 357, 303, 399]],
    'assets/portraits/p76.png': [[0, 141, 86, 234]],
    'assets/portraits/p176.png': [[221, 316, 313, 399]],
}


def arrays(im):
    a = np.array(im.convert('RGBA')).astype(np.int32)
    rgb = a[..., :3]
    lum = rgb.mean(axis=2)
    sat = rgb.max(axis=2) - rgb.min(axis=2)
    return a, rgb, lum, sat


def white_rim_n(im):
    a, rgb, lum, sat = arrays(im)
    al = a[..., 3]
    fg = al > 128
    dist = ndimage.distance_transform_edt(al > 40)
    if not fg.any():
        return 0
    ind = ndimage.distance_transform_edt(~(dist >= 4.5), return_distances=False, return_indices=True)
    rim = (dist > 0) & (dist <= RIM) & fg & (lum > 230) & (sat < 25)
    ry, rx = np.nonzero(rim)
    if not len(ry):
        return 0
    il = lum[ind[0][ry, rx], ind[1][ry, rx]]
    is_ = sat[ind[0][ry, rx], ind[1][ry, rx]]
    return int(((il < 200) | (is_ > 40)).sum())


def defringe(im):
    a = np.array(im.convert('RGBA')).astype(np.uint8)
    rgb = a[..., :3].astype(np.float32)
    al = a[..., 3].astype(np.float32)
    lum = rgb.mean(axis=2)
    sat = rgb.max(axis=2) - rgb.min(axis=2)
    dist = ndimage.distance_transform_edt(al > 40)
    rimM = (dist > 0) & (dist <= RIM) & (lum > LUM_T) & (sat < SAT_T)
    ind = ndimage.distance_transform_edt(~(dist >= INNER), return_distances=False, return_indices=True)
    ry, rx = np.nonzero(rimM)
    if len(ry):
        rgb[ry, rx] = rgb[ind[0][ry, rx], ind[1][ry, rx]]
        al[ry, rx] = np.where(al[ry, rx] > 200, al[ry, rx], al[ry, rx] * 0.72)
    faint = (al > 0) & (al < 70) & (lum > 240) & (sat < 25)
    al[faint] = 0
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), np.clip(al, 0, 255)]).astype(np.uint8), 'RGBA')


def gap_mask(a, max_sz=GAP_MAX_PORT):
    al = a[..., 3]
    rgb = a[..., :3]
    mn = rgb.min(axis=2)
    sat = rgb.max(axis=2) - rgb.min(axis=2)
    trans = al <= GAP_SEED_ALPHA
    whitish = (al > GAP_SEED_ALPHA) & (mn >= GAP_WHITE_MIN) & (sat <= GAP_WHITE_SAT)
    # 프레임 밖으로 잘려 나간 흰색(흰 유니폼·축구공)은 배경이 아니다 → 번짐 금지.
    wl, wn = ndimage.label(whitish, structure=np.ones((3, 3)))
    if wn == 0:
        return None, []
    fb = set(np.unique(np.concatenate([wl[0, :], wl[-1, :], wl[:, 0], wl[:, -1]])))
    fb.discard(0)
    framewhite = np.isin(wl, list(fb)) if fb else np.zeros(whitish.shape, bool)
    passable = (trans | whitish) & ~framewhite
    lab, n = ndimage.label(passable, structure=np.ones((3, 3)))
    if n == 0:
        return None, []
    border = set(np.unique(np.concatenate([lab[0, :], lab[-1, :], lab[:, 0], lab[:, -1]])))
    border.discard(0)
    if not border:
        return None, []
    reach = np.isin(lab, list(border)) & whitish & ~framewhite
    if not reach.any():
        return None, []
    gl, gn = ndimage.label(reach, structure=np.ones((3, 3)))
    out = np.zeros(reach.shape, bool)
    comps = []
    for i in range(1, gn + 1):
        c = gl == i
        sz = int(c.sum())
        if sz < GAP_MIN_PX or sz > max_sz:
            continue
        ys, xs = np.nonzero(c)
        out |= c
        comps.append(dict(sz=sz, x0=int(xs.min()), x1=int(xs.max()), y0=int(ys.min()), y1=int(ys.max())))
    return out, comps


def edge_mask(a, rel=None):
    """프레임 가장자리에 붙은, 실루엣과 분리된 작은 조각."""
    al = a[..., 3]
    rgb = a[..., :3]
    lum = rgb.mean(axis=2)
    sat = rgb.max(axis=2) - rgb.min(axis=2)
    fg = al > 40
    lab, n = ndimage.label(fg, structure=np.ones((3, 3)))
    if n <= 1:
        return None, []
    sizes = ndimage.sum(fg, lab, range(1, n + 1))
    main = int(np.argmax(sizes) + 1)
    H, W = al.shape
    band = np.zeros((H, W), bool)
    band[0:EDGE_BAND + 1, :] = True
    band[H - EDGE_BAND - 1:, :] = True
    band[:, 0:EDGE_BAND + 1] = True
    band[:, W - EDGE_BAND - 1:] = True
    out = np.zeros(fg.shape, bool)
    comps = []
    for i in range(1, n + 1):
        if i == main:
            continue
        c = lab == i
        sz = int(sizes[i - 1])
        if sz > EDGE_MAX_SZ:
            continue
        ys, xs = np.nonzero(c)
        x0, x1, y0, y1 = int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())
        edge_d = min(x0, y0, W - 1 - x1, H - 1 - y1)
        if edge_d > EDGE_BAND:
            continue
        depth = max(x1 - x0, y1 - y0) + 1
        inband = float((c & band).sum() / sz)
        if inband < 0.85 or depth > EDGE_DEPTH:
            continue
        achro = float(((sat[c] < 32) & ((lum[c] > 195) | (lum[c] < 70))).mean())
        if achro > EDGE_ACHRO:  # 축구공처럼 흑백 원형은 제외
            continue
        out |= c
        comps.append(dict(sz=sz, bbox=[x0, y0, x1, y1], edge_d=edge_d, band=round(inband, 2)))
    # 예외 목록
    if rel and rel in EDGE_KEEP:
        for kb in EDGE_KEEP[rel]:
            keep = np.zeros(fg.shape, bool)
            keep[kb[1]:kb[3] + 1, kb[0]:kb[2] + 1] = True
            out &= ~keep
        comps = [x for x in comps if x['bbox'] not in EDGE_KEEP[rel]]
    if rel and rel in EDGE_EXTRA:
        for eb in EDGE_EXTRA[rel]:
            cc = lab == lab[eb[1] + 1, eb[0] + 1]
            if cc.any():
                out |= cc
                comps.append(dict(sz=int(cc.sum()), bbox=eb, edge_d=0, band=1.0))
    if not comps:
        return None, []
    return out, comps


def blank(im, mask):
    a = np.array(im.convert('RGBA')).astype(np.float32)
    rgb, al = a[..., :3], a[..., 3]
    al[mask] = 0
    if GAP_GROW:
        al[ndimage.binary_dilation(mask, np.ones((GAP_GROW * 2 + 1, GAP_GROW * 2 + 1), bool))] = 0
    tr = al <= 2
    zone = ndimage.binary_dilation(tr, np.ones((5, 5), bool)) & ~tr
    lum = rgb.mean(axis=2)
    sat = rgb.max(axis=2) - rgb.min(axis=2)
    al[zone & (lum > ZONE_LUM) & (sat < ZONE_SAT)] = 0
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), np.clip(al, 0, 255)]).astype(np.uint8), 'RGBA')


def process(im, rel=None):
    a = np.array(im.convert('RGBA'))
    em, e_c = edge_mask(a, rel)
    out = im.convert('RGBA')
    if em is not None:
        out = blank(out, em)
    gm, g_c = gap_mask(a, GAP_MAX_HEAD if (rel and '/head/' in rel) else GAP_MAX_PORT)
    if gm is not None:
        out = blank(out, gm)
    out = defringe(out)
    out = defringe(out)
    return out, g_c, e_c


def run(files, dry, sheet, tag):
    rows = []
    for f in files:
        im = Image.open(f).convert('RGBA')
        rel = os.path.relpath(f, REPO)
        b = white_rim_n(im)
        out, g_c, e_c = process(im, rel)
        a2 = white_rim_n(out)
        stay = im.size
        rows.append(dict(f=os.path.relpath(f, REPO), rim0=b, rim1=a2, gaps=g_c, edges=e_c, size=stay))
        if not dry:
            out.save(f, 'PNG', optimize=True)
        print('%-28s rim %4d → %-4d gap %d(px %d) edge %d %s' % (
            os.path.basename(f), b, a2, len(g_c), sum(c['sz'] for c in g_c), len(e_c), '(dry)' if dry else ''))
    print('%s: rim %d → %d · gap imgs %d · edge imgs %d · files %d %s' % (
        tag, sum(r['rim0'] for r in rows), sum(r['rim1'] for r in rows),
        sum(1 for r in rows if r['gaps']), sum(1 for r in rows if r['edges']), len(rows),
        'dry' if dry else 'rewritten'))
    return rows


def main():
    dry = '--dry' in sys.argv
    sheet = '--sheet' in sys.argv
    port = sorted(glob.glob(os.path.join(PORT, 'p*.png')))
    head = sorted(glob.glob(os.path.join(HEAD, 'p*.png')))
    rows = run(port, dry, sheet, 'portraits')
    rows += run(head, dry, sheet, 'head')
    if not dry:
        os.makedirs(os.path.join(REPO, 'browser', 'v135'), exist_ok=True)
        json.dump(rows, open(os.path.join(REPO, 'browser', 'v135', 'v135-portraits.json'), 'w'), ensure_ascii=False, indent=0)
    return 0


if __name__ == '__main__':
    sys.exit(main())
