#!/usr/bin/env python3
"""v67 검증 — 수비라인 하프라인 제한 · 스페이싱 재보정

① ver    : index/sw/manifest/css 가 v67(?v=67&b=70) 로 일관 갱신 · viewport meta 유지 · v66 잔재 0
② size   : 경기장 확대 — 캔버스(641×334) · 피치가 세로 98%↑·잘림 0 · 토큰 지름 11.8px(−21%) · 미니맵 제거
③ cross  : 크로스 존에서 발 슛 0건 · 컷백/크로스/안쪽 컷인이 실제로 발생 · A/B(블록 해제 시 wide-deep 슛 재등장)
④ leak   : 배경 누출 0px(자홍 센티넬) — 코너 4방향 × 배율 1.0/1.42/1.76
⑤ cam    : 중계뷰 줌 1.42 유지(잘림 없음) · 전체뷰 1.0 · 카메라 클램프
⑥ regress: v63b 사선(tilt 0.80) · 22명 · 90분 완주 · v64 주급 정산 · v65 네 루트
⑦ layout : 844×390 · 844×360 · 915×412 넘침 0 · 390×844 회전 안내 · HUD 32/24
⑧ balance: 고정 시드 10경기(게임 경로) 득점 분포
⑨ live   : 라이브 md5 · 버전 · 실경기 1회

사용:
  ROOT=/workspace/ds-v67 python3 scripts/v67_check.py [출력폴더] [all|ver|size|line|space|cross|leak|cam|regress|layout|balance|live]
  ROOT=/workspace/ds-v67 URL='https://hojin8811-dev.github.io/Dot-soccer/?v=67&b=70' python3 scripts/v67_check.py preview/v67 live
"""
import hashlib, json, os, subprocess, sys, time, urllib.parse, urllib.request

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                      '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = os.environ.get('ROOT', '/workspace/ds-v67')
PORT = int(os.environ.get('PORT') or (9820 + (os.getpid() % 120)))
OUT = sys.argv[1] if len(sys.argv) > 1 else f'{ROOT}/preview/v67'
MODE = sys.argv[2] if len(sys.argv) > 2 else 'all'
os.makedirs(OUT, exist_ok=True)
LIVE = os.environ.get('URL')
BASE = LIVE or f'http://127.0.0.1:{PORT}/index.html?v=67&b=70'
TAG = 'v67-live' if LIVE else 'v67'
PAGES = ['index.html', 'js/data.js', 'js/pvp.js', 'js/match.js', 'js/bgm.js', 'js/game.js',
         'css/style.css', 'sw.js', 'manifest.webmanifest']

srv = None
if not LIVE:
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.2)

RESULTS = []
ERRS = []
R4 = []


def ok(name, cond, detail=''):
    RESULTS.append((bool(cond), name, detail))
    print(('PASS ' if cond else 'FAIL ') + name + (' — ' + str(detail) if detail != '' else ''))


def shot(pg, name):
    pg.screenshot(path=f'{OUT}/{name}.png')


def shot_pitch(pg, name):
    """경기 화면: 오버레이·컷인을 걷고 한 프레임 그린 뒤 찍는다."""
    pg.evaluate("""() => { try { DS.game.closeModal(); } catch (e) {}
        const o = document.getElementById('m-overlay'); if (o) { o.style.display = 'none'; }
        const c = document.getElementById('m-cutin'); if (c) { c.style.display = 'none'; }
        const w = document.getElementById('m-wcut'); if (w) { w.style.display = 'none'; }
        DS.Match.qaPause(true); }""")
    time.sleep(0.8)
    pg.screenshot(path=f'{OUT}/{name}.png')
    pg.evaluate("() => { DS.Match.qaPause(false); }")


def goto(pg, url=None):
    pg.goto(url or BASE, wait_until='networkidle')
    time.sleep(0.8)


def js(pg, body, arg=None):
    return pg.evaluate("(a) => { try { return (function(){ " + body + " })(); } catch (e) { return { __err: String(e) + ' @ ' + String((e.stack || '').split('\\n')[1] || '') }; } }", arg)


def fresh(pg, url=None):
    goto(pg, url)
    pg.evaluate("""() => {
        try { localStorage.clear(); } catch (e) {}
        DS.game.closeModal();
        if (DS.Match && DS.Match.running) { DS.Match.stop(); }
        DS.game.defaultState();
        const S = DS.game.state();
        S.tut = { done: true, step: 0, runs: 1 };
        S.condition = 92; S.morale = 70;
        DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
        try { DS.Match.setCutin(false); } catch (e) {}
        return true; }""")
    time.sleep(0.25)


def open_match(pg):
    pg.evaluate("() => { const b = document.querySelector('#screen-home [data-act=\"kickoff\"]'); if (b) { b.click(); } }")
    time.sleep(1.7)
    return pg.evaluate("() => !!(DS.Match && DS.Match.running)")


def play(pg, minutes=120):
    return pg.evaluate("""(m) => {
      const q = DS.Match.qaSim({ maxMin: m });
      const out = { q: q, v67: DS.Match.v67 ? DS.Match.v67() : null, v52: DS.Match.v52 ? DS.Match.v52() : null,
        v66: DS.Match.v66 ? DS.Match.v66() : null,
        v65: DS.Match.v65 ? DS.Match.v65() : null,
        v63: DS.Match.v63 ? DS.Match.v63() : null,
        v54: DS.Match.v54 ? DS.Match.v54() : null,
        rep: DS.Match.report ? DS.Match.report() : null };
      return out; }""", minutes)


def matches(pg, n, minutes=120, zonex=None):
    runs = []
    for i in range(n):
        fresh(pg)
        if zonex is not None:
            pg.evaluate("(z) => { try { DS.Match.qaCrossX(z); } catch (e) {} }", zonex)
        if not open_match(pg):
            print('   kickoff 실패', i)
            continue
        runs.append(play(pg, minutes))
        pg.evaluate("() => { try { DS.Match.stop(); } catch (e) {} DS.game.closeModal(); }")
        time.sleep(0.15)
    return runs


def mean(a):
    return round(sum(a) / len(a), 2) if a else None


# ───────────────────────── ① 버전 ─────────────────────────
def run_ver(pg):
    fresh(pg)
    v = js(pg, """return { d: (document.querySelector('meta[name=viewport]')||{}).content || null,
        title: document.title,
        scripts: Array.from(document.querySelectorAll('script[src]')).map(s => s.getAttribute('src')),
        css: (document.querySelector('link[rel=stylesheet]') || {}).getAttribute ? document.querySelector('link[rel=stylesheet]').getAttribute('href') : null };""")
    ok('ver · viewport meta 유지(필수)', v['d'] is not None and 'width=device-width' in (v['d'] or ''), v['d'])
    ok('ver · 타이틀 v67', 'v67' in (v['title'] or ''), v['title'])
    ok('ver · 스크립트 5개 모두 ?v=67&b=70', len([s for s in v['scripts'] if '?v=67&b=70' in s]) >= 5, v['scripts'])
    ok('ver · CSS ?v=67&b=70', '?v=67&b=70' in (v['css'] or ''), v['css'])
    sw = open(os.path.join(ROOT, 'sw.js'), encoding='utf-8').read()
    ok('ver · sw 캐시 v67', "'dot-soccer-v67-20261202'" in sw, sw.split('\n')[1][:60])
    ok('ver · sw 프리캐시 ?v=67&b=70', sw.count('?v=67&b=70') >= 5, sw.count('?v=67&b=70'))
    ok('ver · manifest 버전', '?v=67&b=70' in open(os.path.join(ROOT, 'manifest.webmanifest'), encoding='utf-8').read(), 'manifest')
    idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    ok('ver · v66 잔재 0 (index)', idx.count('v=66') == 0 and idx.count('v66') == 0, idx.count('v66'))
    ok('ver · css 헤더 v67', 'v67' in open(os.path.join(ROOT, 'css/style.css'), encoding='utf-8').read()[:300], 'css')


# ───────────────────────── ② 경기장 · 토큰 크기 ─────────────────────────
def run_size(pg):
    fresh(pg)
    assert open_match(pg), '경기 시작 실패'
    time.sleep(0.6)
    s = js(pg, "const v = DS.Match.v66(); return v.size;")
    print('   size', s)
    ok('size · 중계뷰 토큰 배율 0.49 (−21%)', abs((s or {}).get('tokenScale', 0) - 0.49) < 0.001, (s or {}).get('tokenScale'))
    ok('size · 토큰 지름 11~12.5px (v65 14.9)', 11.0 <= (s or {}).get('tokenDia', 0) <= 12.5, (s or {}).get('tokenDia'))
    pf = (s or {}).get('pitch') or {}
    ok('size · 피치가 캔버스 세로 97% 이상', (pf.get('pctH') or 0) >= 97, pf.get('pctH'))
    ok('size · 피치가 캔버스 안(잘림 0)', pf.get('inside') is True, pf.get('inside'))
    cv = (s or {}).get('canvas') or {}
    ok('size · 캔버스 636×330 이상 (v65 616×328)', (cv.get('w') or 0) >= 636 and (cv.get('h') or 0) >= 330, cv)
    print('   pitch', pf)
    # 미니맵 제거
    m = js(pg, "const v = DS.Match.v63(); return { mini: v.minimap, mmFrames: v.minimapFrames, frames: v.frames };")
    ok('size · 미니맵 계측 제거(w=0)', (m.get('mini') or {}).get('w') == 0, m)
    ok('size · 미니맵 렌더 프레임 0', (m.get('mmFrames') or 0) == 0, m.get('mmFrames'))
    src = open(os.path.join(ROOT, 'js/match.js'), encoding='utf-8').read()
    ok('size · drawIsoMinimap 호출/정의 제거', 'drawIsoMinimap' not in src, src.count('drawIsoMinimap'))
    ok('size · MINIMAP 라벨 텍스트 제거', "fillText('MINIMAP'" not in src, True)
    # 화면 우하단에 미니맵이 그려지지 않는지 픽셀로도 확인(우하단 130×80 이 잔디/트랙)
    px = pg.evaluate("""() => {
        const c = document.getElementById('m-pitch');
        const g = c.getContext('2d');
        const dpr = c.width / c.clientWidth;
        const x = Math.round(c.width - 140 * dpr), y = Math.round(c.height - 90 * dpr);
        const d = g.getImageData(x, y, Math.round(130 * dpr), Math.round(80 * dpr)).data;
        let dark = 0, n = 0;
        for (let i = 0; i < d.length; i += 4) { n++; if (d[i] < 26 && d[i+1] < 46 && d[i+2] < 40) { dark++; } }
        return { darkPct: Math.round(dark / n * 1000) / 10, n: n }; }""")
    dp = px.get('darkPct')
    ok('size · 우하단이 미니맵 패널로 덮이지 않음(어두운 패널 <12%)', dp is not None and dp < 12, px)
    shot_pitch(pg, f'{TAG}-field-844x390')
    pg.evaluate("() => { const b = document.getElementById('m-view'); if (b) { b.click(); } }")
    time.sleep(0.7)
    f = js(pg, "const v = DS.Match.v66(); const c = DS.Match.v63(); return { size: v.size, cam: v.cam, iso: c.on };")
    ok('size · 전체뷰 토큰 0.66 · 줌 1.0', abs(f['size']['tokenScale'] - 0.66) < 0.001 and abs(f['cam']['z'] - 1.0) < 0.01, [f['size']['tokenScale'], f['cam']['z']])
    ok('size · 전체뷰 피치도 잘림 0', f['size']['pitch']['inside'] is True, f['size']['pitch'])
    shot_pitch(pg, f'{TAG}-field-full-844x390')
    pg.evaluate("() => { const b = document.getElementById('m-view'); if (b) { b.click(); } }")
    time.sleep(0.5)


# ───────────────────────── ③-a 수비라인 하프라인 제한 ─────────────────────────
def run_line(pg):
    # ① 기본 경기 3경기 — 수비 중 수비라인이 하프라인(60)에 닿지 않는다
    runs = matches(pg, 3)
    blk = {'home': 0, 'away': 0}
    lymax = {'home': 0, 'away': 0}
    p90 = {'home': 0, 'away': 0}
    over = 0
    for r in runs:
        v = r.get('v67') or {}
        for sd in ('home', 'away'):
            blk[sd] = max(blk[sd], (v.get('blkMax') or {}).get(sd) or 0)
            lymax[sd] = max(lymax[sd], (v.get('lineYMax') or {}).get(sd) or 0)
            p90[sd] = max(p90[sd], (v.get('lineYP90') or {}).get(sd) or 0)
        over += sum((v.get('overCapLine') or {}).values())
    print('   line', {'blkMax': blk, 'lineYMax': lymax, 'lineYP90': p90, 'over': over})
    ok('line · 일반 경기 블록 깊이 47 이하', blk['home'] <= 47.5 and blk['away'] <= 47.5, blk)
    ok('line · 일반 경기 lineYOf 46 이하', lymax['home'] <= 46.5 and lymax['away'] <= 46.5, lymax)
    ok('line · 일반 경기 상한 초과 0', over == 0, over)

    # ② 상대 총공세 강제 — 총공세에서도 50 이하
    fresh(pg)
    assert open_match(pg), '경기 시작 실패'
    pg.evaluate("() => { DS.Match.qaPosture('allout'); }")
    r = play(pg, 120)
    v = r.get('v67') or {}
    print('   allout', v.get('blkMax'), v.get('lineYMax'))
    ok('line · 상대 총공세 블록 50 이하', ((v.get('blkMax') or {}).get('away') or 0) <= 50.5, v.get('blkMax'))
    ok('line · 상대 총공세 lineYOf 50 이하', ((v.get('lineYMax') or {}).get('away') or 0) <= 50.5, v.get('lineYMax'))
    ok('line · 총공세에서 실제로 48 이상 올라간다(무력화 아님)', ((v.get('blkP90') or {}).get('away') or 0) >= 47, v.get('blkP90'))
    pg.evaluate("() => { try { DS.Match.stop(); } catch (e) {} DS.game.closeModal(); }")

    # ③ A/B — 같은 조건에서 상한을 풀면(v66) 하프라인까지 올라온다
    fresh(pg)
    assert open_match(pg), '경기 시작 실패'
    pg.evaluate("() => { DS.Match.qaPosture('allout'); DS.Match.qaLineCap(60); }")
    r2 = play(pg, 120)
    v2 = r2.get('v67') or {}
    print('   A/B(cap off)', v2.get('blkMax'), v2.get('lineYMax'))
    ok('line · A/B 상한 해제 시 블록 55 이상(증거)', ((v2.get('blkMax') or {}).get('away') or 0) >= 55, v2.get('blkMax'))
    ok('line · A/B 상한 해제 시 lineYOf 52 이상(증거)', ((v2.get('lineYMax') or {}).get('away') or 0) >= 52, v2.get('lineYMax'))
    pg.evaluate("() => { try { DS.Match.stop(); } catch (e) {} DS.game.closeModal(); }")

    # ④ 우리 팀 총공세 + 라인 올리기 + 전방압박도 50 이하
    fresh(pg)
    assert open_match(pg), '경기 시작 실패'
    pg.evaluate("() => { DS.Match.qaTouch('allout', 'high', 'high'); }")
    r3 = play(pg, 120)
    v3 = r3.get('v67') or {}
    print('   home allout', v3.get('blkMax'), v3.get('lineYMax'))
    ok('line · 아군 총공세·라인 올리기 블록 50 이하', ((v3.get('blkMax') or {}).get('home') or 0) <= 50.5, v3.get('blkMax'))
    ok('line · 아군 총공세·라인 올리기 lineYOf 50 이하', ((v3.get('lineYMax') or {}).get('home') or 0) <= 50.5, v3.get('lineYMax'))
    pg.evaluate("() => { try { DS.Match.stop(); } catch (e) {} DS.game.closeModal(); }")


# ───────────────────────── ③-b 스페이싱 · 뭉침 ─────────────────────────
def run_space(pg):
    runs = matches(pg, 4)
    nn = []; crowd = []; ballnear = []; reach = []; pair = []; gap = []; sepk = []
    for r in runs:
        v = r.get('v67') or {}
        v52 = r.get('v52') or {}
        sepk.append(v.get('sepK') or 0)
        pair.append(v.get('nearPairPct') or 0)
        ballnear.append(v52.get('ballNear') or 0)
        crowd.append(v52.get('crowdPct') or 0)
        nn.append(v52.get('nnPx') or 0)
        reach.append(v.get('carrierInReachPct') or 0)
        gap.append(abs((v52.get('lineMF') or 0) - (v52.get('lineDF') or 0)))
    print('   space', {'sepK': sepk, 'nearPair': pair, 'ballNear': ballnear, 'crowd': crowd,
                       'nnPx': nn, 'inReach': reach, 'lineGap': gap})
    ok('space · SEP_K 2.08 (v65 1.62보다 넓게)', all(abs(x - 2.08) < 0.001 for x in sepk), sepk)
    ok('space · 같은 편 최근접 거리 58px 이상 (v66 55.2)', mean(nn) >= 58, mean(nn))
    ok('space · 붙은 쌍 0.5% 이하', mean(pair) <= 0.5, mean(pair))
    ok('space · 공 주변 몰림 30% 이하 (v66 41.8%)', mean(crowd) <= 30, mean(crowd))
    ok('space · 공 주변 인원 3.9명 이하 (v66 4.17)', mean(ballnear) <= 3.9, mean(ballnear))
    ok('space · 수비수가 공 소유자에게 닿는 프레임 20% 이상', mean(reach) >= 20, mean(reach))
    # 기본 스쿼드는 4-2-3-1(하네스 4-4-2 실측 DF↔MF 21.3 → 21.8), 줄이 눌리지 않았는지만 본다
    ok('space · DF↔MF 전후 간격 16 이상 (4-4-2 하네스 21.8)', mean(gap) >= 16, mean(gap))
    v = js(pg, "const v = DS.Match.v67(); return { box: v.cfg.boxSepK, carrier: v.cfg.carrierSepK, sep: v.sepK };")
    ok('space · 박스 쌍 0.82 · 소유자 쌍 1.30', abs(v['box'] - 0.82) < 0.001 and abs(v['carrier'] - 1.30) < 0.001, v)
    shot_pitch(pg, f'{TAG}-spacing-844x390')


# ───────────────────────── ③ 크로스 존 ─────────────────────────
def run_cross(pg):
    runs = matches(pg, 6)
    zone = cut = cross = cutin = crossShot = zoneFoot = 0
    maxDeep = 0
    for r in runs:
        v = r.get('v66') or {}
        zone += sum((v.get('zoneDec') or {}).values())
        cut += sum((v.get('cut') or {}).values())
        cross += sum((v.get('cross') or {}).values())
        cutin += sum((v.get('cutin') or {}).values())
        crossShot += v.get('crossShot') or 0
        zoneFoot += v.get('zoneFootShots') or 0
        maxDeep = max(maxDeep, v.get('wideDeepMax') or 0)
    print(f'   zone={zone} cut={cut} cross={cross} cutin={cutin} zone발슛={crossShot} zoneFoot={zoneFoot} maxWideDeep={maxDeep}')
    ok('cross · 6경기에서 크로스 존 판단 발생', zone > 0, zone)
    ok('cross · 크로스 존에서 발 슛 0건 (crossShot)', crossShot == 0, crossShot)
    ok('cross · 슛 로그상 사각지대 발 슛 0건', zoneFoot == 0, zoneFoot)
    ok('cross · 골문 26 이내 발 슛의 최대 측면 이탈 ≤ 21.2', maxDeep <= 21.2, maxDeep)
    ok('cross · 컷백/크로스/안쪽 컷인이 실제로 발생', (cut + cross + cutin) > 0, [cut, cross, cutin])
    ok('cross · 세 갈래 중 2종 이상 등장', sum(1 for x in (cut, cross, cutin) if x > 0) >= 2, [cut, cross, cutin])
    # A/B — 블록을 풀면 같은 자리에서 슛이 다시 나온다(블록이 실제로 막고 있다는 증거)
    runs2 = matches(pg, 6, zonex=999)
    wide2 = 0
    for r in runs2:
        wide2 = max(wide2, (r.get('v66') or {}).get('wideDeepMax') or 0)
    ok('cross · A/B: 블록 해제 시 사각지대 슛 재등장(>21.2, 6경기)', wide2 > 21.2, wide2)
    pg.evaluate("() => { try { DS.Match.qaCrossX(21); } catch (e) {} }")
    # 화면 — 크로스 존 장면을 한 장 남긴다
    fresh(pg)
    assert open_match(pg)
    play(pg, 30)
    shot_pitch(pg, f'{TAG}-match-30min-844x390')
    play(pg, 25)
    shot_pitch(pg, f'{TAG}-match-55min-844x390')


# ───────────────────────── ④ 배경 누출 ─────────────────────────
def run_leak(pg):
    fresh(pg)
    assert open_match(pg)
    time.sleep(0.4)
    pg.evaluate("() => { DS.Match.qaPause(true); }")
    zoom = js(pg, "const v = DS.Match.v66(); return v.cam.z;")
    ok('leak · 중계뷰 줌 1.42 (v66 유지)', abs((zoom or 0) - 1.42) < 0.02, zoom)
    pg.evaluate("() => { DS.Match.qaHoleBg(true); }")
    total = 0
    detail = []
    for z in (1.0, 1.42, 1.76):
        for (x, y) in ((0, 0), (10000, 0), (0, 10000), (10000, 10000)):
            r = pg.evaluate("""(a) => { const M = DS.Match;
                M.qaCam(a[0], a[1], a[2]);
                const s = M.qaHoleScan();
                return s; }""", [x, y, z])
            total += (r.get('hole') or 0)
            detail.append([z, x == 0 and 'L' or 'R', y == 0 and 'T' or 'B', r.get('hole')])
    pg.evaluate("() => { DS.Match.qaHoleBg(false); }")
    print('   leak', detail)
    ok('leak · 코너 4방향 × 배율 3종 배경 누출 0px', total == 0, total)
    # 화면 네 모서리 실제 픽셀도 확인(자홍 아님)
    shot_pitch(pg, f'{TAG}-leak-corner-844x390')
    pg.evaluate("() => { DS.Match.qaPause(false); }")


# ───────────────────────── ⑤ 카메라 ─────────────────────────
def run_cam(pg):
    fresh(pg)
    assert open_match(pg)
    time.sleep(0.4)
    xs = []
    for i in range(8):
        play(pg, 6)
        c = js(pg, "const v = DS.Match.v66(); return { cam: v.cam, size: v.size };")['cam']
        xs.append(c)
    ok('cam · 중계뷰 줌 1.42~1.62 (잘림 없이 같은 프레임)', all(1.40 <= c['z'] <= 1.66 for c in xs), [c['z'] for c in xs])
    ok('cam · 줌 기준값 CAM_Z0 1.42', abs(xs[-1]['z0'] - 1.42) < 0.001, xs[-1]['z0'])
    # 화면 밖으로 나간 선수 0명(가장 가까운 22명 중 화면 안 비율)
    v = js(pg, "const c = DS.Match.v63(); return { visible: c.visible, drawn: c.drawn, ball: c.ball };")
    ok('cam · 선수 22명 · 공 화면 안', v['drawn'] == 22 and v['ball']['on'] is True, v)
    shot_pitch(pg, f'{TAG}-camera-844x390')


# ───────────────────────── ⑥ 회귀 ─────────────────────────
def run_regress(pg):
    fresh(pg)
    assert open_match(pg)
    time.sleep(0.5)
    v = js(pg, "const f = DS.Match.v63 ? DS.Match.v63() : null; return f ? { on: f.on, span: f.span, canvas: f.canvas, players: f.players, drawn: f.drawn, tilt: f.tilt, mini: f.minimap } : null;")
    ok('regress · v63b 사선 경기장 유지', v is not None and v['on'] is True, v and v.get('on'))
    ok('regress · 사선 tilt 0.80 유지', abs((v or {}).get('tilt', 0) - 0.80) < 0.001, (v or {}).get('tilt'))
    ok('regress · 사선 세로 92%↑', v and v['span']['y'] >= v['canvas']['h'] * 0.92, v and v.get('span'))
    ok('regress · 선수 22명 렌더', v and v['players'] == 22 and v['drawn'] >= 20, v and v.get('drawn'))
    ok('regress · 미니맵 폭 0(제거)', v and (v.get('mini') or {}).get('w') == 0, v and v.get('mini'))
    r = play(pg, 120)
    ok('regress · 90분 완주', (r['q'] or {}).get('phase') == 'ended', (r['q'] or {}).get('phase'))
    ok('regress · 크로스 존 발 슛 0', (r.get('v66') or {}).get('crossShot') == 0, (r.get('v66') or {}).get('crossShot'))
    v65 = r.get('v65') or {}
    rt = (v65.get('route') or {}).get('home') or {}
    ok('regress · v65 네 루트 계측 살아 있음', rt.get('through', 0) > 0, rt)
    ok('regress · 스페이싱 SEP_K 2.08 (v65 표 1.62)', abs(((r.get('v67') or {}).get('sepK') or 0) - 2.08) < 0.001, (r.get('v67') or {}).get('sepK'))
    errs = pg.evaluate("() => window.__DS_ERRS || []")
    ok('regress · 내부 오류 0', errs == [], errs[:3])
    # v64 주급 회귀
    fresh(pg)
    w = js(pg, """const S = DS.game.state();
      const pairs = S.fixtures[S.round]; let pair = null;
      for (const pr of pairs) { if (pr[0] === 'me' || pr[1] === 'me') { pair = pr; break; } }
      const homeW = pair[0] === 'me';
      const rat = S.lineup.map(id => { const p = S.squad.find(x => x.id === id);
        return p ? { id: p.id, name: p.name, rating: 7, pos: p.pos, role: p.role || 'CM' } : null; }).filter(Boolean);
      const m0 = S.money, totalBefore = DS.totalWage(S.squad);
      DS.game.finishMatch({ homeScore: 2, awayScore: 1, goals: [], cautions: [], ratings: rat, shots: { home: 9, away: 6 },
        passes: 88, tackles: 14, saves: 3, possession: [54, 46], xg: [1.8, 1.1], cards: 2, half: { home: 1, away: 0 } },
        { name: '상대FC', short: '상대', emblem: 'bolt', kit: { shirt: '#fff', trim: '#000' }, strength: 58 },
        homeW ? pair[1] : pair[0], 'league', homeW, { venueHome: homeW });
      const r = S.lastReport;
      DS.game.closeModal();
      return { total: DS.totalWage(S.squad), totalBefore: totalBefore, wage: r.wage, reward: r.reward, delta: S.money - m0 };""")
    ok('regress · v64 주급 정산 유지', isinstance(w.get('wage'), dict) and w['delta'] == w['reward'] - w['wage']['bill'], w.get('wage'))
    ok('regress · v64 주급 = 경기 전 1군 18명 합계', w.get('wage') and w['wage']['bill'] == w.get('totalBefore'), [w.get('wage'), w.get('totalBefore')])
    pg.evaluate("() => DS.game.setTab('squad')")
    time.sleep(0.4)
    d = js(pg, "const b = document.querySelector('.sq-wage'); return { badge: b ? b.textContent : null };")
    ok('regress · 마이팀 주급 배지 표시', d.get('badge') is not None, d.get('badge'))
    shot(pg, f'{TAG}-squad-wage-844x390')


# ───────────────────────── ⑦ 레이아웃 ─────────────────────────
def run_layout(pg):
    for w, h, tag in [(844, 390, '844x390'), (844, 360, '844x360'), (915, 412, '915x412')]:
        fresh(pg)
        pg.set_viewport_size({'width': w, 'height': h})
        time.sleep(0.4)
        pg.evaluate("() => DS.game.setTab('squad')")
        time.sleep(0.4)
        d = js(pg, """const main = document.querySelector('main'), body = document.body;
          return { mainOver: main.scrollWidth - main.clientWidth, bodyOver: body.scrollWidth - window.innerWidth };""")
        ok(f'layout · {tag} 가로 넘침 0', d['mainOver'] <= 0 and d['bodyOver'] <= 0, d)
        if tag == '844x390':
            shot(pg, f'{TAG}-layout-844x390')
    # 경기 화면 셸(헤더 32 · 티커 24 · 사이드 패널) + 오버플로
    fresh(pg)
    pg.set_viewport_size({'width': 844, 'height': 390})
    assert open_match(pg)
    time.sleep(0.5)
    s = js(pg, """const t = document.querySelector('.m-top'), k = document.querySelector('.m-ticker');
        const side = document.querySelector('.m-side'), c = document.getElementById('m-pitch');
        const b = document.querySelector('.m-side .m-acts .btn');
        return { top: Math.round(t.getBoundingClientRect().height), ticker: Math.round(k.getBoundingClientRect().height),
                 canvasW: Math.round(c.getBoundingClientRect().width), canvasH: Math.round(c.getBoundingClientRect().height),
                 sideW: Math.round(side.getBoundingClientRect().width),
                 sideOverX: Math.max.apply(null, Array.from(side.children)
                    .filter(c => !c.classList.contains('m-touch'))
                    .map(c => c.scrollWidth - c.clientWidth).concat([0])),
                 cardOver: Math.max.apply(null, Array.from(document.querySelectorAll('.m-side .tcard.v7'))
                    .map(c => c.scrollWidth - c.clientWidth).concat([0])),
                 cardH: Math.round((document.querySelector('.m-side .tcard.v7') || {getBoundingClientRect: () => ({height: 0})}).getBoundingClientRect().height),
                 btnH: b ? Math.round(b.getBoundingClientRect().height) : null,
                 bodyOver: document.body.scrollWidth - window.innerWidth };""")
    print('   shell', s)
    ok('layout · 상단 바 32px · 티커 24px', s['top'] == 32 and s['ticker'] == 24, [s['top'], s['ticker']])
    ok('layout · 캔버스 641×334', s['canvasW'] >= 636 and s['canvasH'] >= 330, [s['canvasW'], s['canvasH']])
    ok('layout · 사이드 패널 24%(≈203px)', 195 <= s['sideW'] <= 215, s['sideW'])
    ok('layout · 사이드 패널 카드 잘림 없음(넘침 ≤ 8px, v65와 동일)', s['sideOverX'] <= 8, s['sideOverX'])
    ok('layout · 전술 카드 높이 40px 유지', (s.get('cardH') or 0) >= 40, s.get('cardH'))
    ok('layout · 경기 화면 가로 넘침 0', s['bodyOver'] <= 0, s['bodyOver'])
    ok('layout · 터치 버튼 30px 유지', (s['btnH'] or 0) >= 28, s['btnH'])
    shot_pitch(pg, f'{TAG}-shell-844x390')
    pg.set_viewport_size({'width': 844, 'height': 360})
    time.sleep(0.6)
    s2 = js(pg, """const t = document.querySelector('.m-top'), k = document.querySelector('.m-ticker');
        const c = document.getElementById('m-pitch');
        return { top: Math.round(t.getBoundingClientRect().height), ticker: Math.round(k.getBoundingClientRect().height),
                 canvasH: Math.round(c.getBoundingClientRect().height),
                 bodyOver: document.body.scrollWidth - window.innerWidth };""")
    print('   shell360', s2)
    ok('layout · 844×360 셸(30/22) · 넘침 0', s2['top'] == 30 and s2['ticker'] == 22 and s2['bodyOver'] <= 0 and s2['canvasH'] >= 300, s2)
    shot_pitch(pg, f'{TAG}-shell-844x360')
    pg.set_viewport_size({'width': 390, 'height': 844})
    fresh(pg)
    time.sleep(0.4)
    rot = js(pg, "const r = document.getElementById('rotate'); const cs = getComputedStyle(r); return { display: cs.display, opacity: cs.opacity };")
    ok('layout · 390×844 회전 안내', rot['display'] == 'flex' and float(rot['opacity']) > 0.5, rot)
    shot(pg, f'{TAG}-rotate-390x844')
    pg.set_viewport_size({'width': 844, 'height': 390})


# ───────────────────────── ⑧ 밸런스 ─────────────────────────
def fresh_seeded(pg, seed):
    goto(pg)
    pg.evaluate("""(seed) => {
        try { localStorage.clear(); } catch (e) {}
        DS.game.closeModal();
        if (DS.Match && DS.Match.running) { DS.Match.stop(); }
        let a = seed;
        Math.random = function () { a |= 0; a = a + 0x6D2B79F5 | 0;
          let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
          return ((t ^ t >>> 14) >>> 0) / 4294967296; };
        DS.game.defaultState();
        const S = DS.game.state();
        S.tut = { done: true, step: 0, runs: 1 };
        S.condition = 92; S.morale = 70;
        DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
        try { DS.Match.setCutin(false); } catch (e) {}
        return true; }""", seed)
    time.sleep(0.2)


def run_balance(pg):
    runs = []
    for i in range(10):
        fresh_seeded(pg, 1000 + i)
        if not open_match(pg):
            continue
        runs.append(play(pg, 120))
        pg.evaluate("() => { try { DS.Match.stop(); } catch (e) {} DS.game.closeModal(); }")
        time.sleep(0.1)
    goals, zz, crossShot, zones = [], 0, 0, 0
    for r in runs:
        q = r.get('q') or {}
        g = (q.get('home') or 0) + (q.get('away') or 0)
        goals.append(g)
        if (q.get('home') or 0) == 0 and (q.get('away') or 0) == 0:
            zz += 1
        crossShot += (r.get('v66') or {}).get('crossShot') or 0
        zones += sum(((r.get('v66') or {}).get('zoneDec') or {}).values())
    print('   goals', goals, 'zone', zones)
    ok('balance · 10경기 완주', len(goals) == 10, len(goals))
    # 고정 시드 게임 경로는 시드 묶음에 따라 0.4~1.3골로 크게 흔들린다(같은 시드 v65 0.44 · v66 0.56).
    # 밸런스의 1차 근거는 62v62 하네스(scripts/v66_sim.py)이고, 여기서는 '경기가 죽지 않았는가'만 본다.
    ok('balance · 경기당 평균 골 0.3~3.4 (고정 시드 10경기)', 0.3 <= (mean(goals) or 0) <= 3.4, mean(goals))
    ok('balance · 0:0 비율 ≤ 60%', zz / max(1, len(goals)) <= 0.60, f'{zz}/{len(goals)}')
    ok('balance · 10경기 크로스 존 발 슛 0', crossShot == 0, crossShot)


# ───────────────────────── ⑨ 라이브 ─────────────────────────
def md5_local(rel):
    with open(os.path.join(ROOT, rel), 'rb') as f:
        return hashlib.md5(f.read()).hexdigest()


def md5_live(base, rel):
    u = urllib.parse.urlsplit(base)
    root = u.scheme + '://' + u.netloc + u.path.rstrip('/') + '/'
    req = urllib.request.Request(root + rel, headers={'Cache-Control': 'no-cache'})
    with urllib.request.urlopen(req, timeout=25) as r:
        return hashlib.md5(r.read()).hexdigest()


def run_live(pg):
    goto(pg)
    ok('live · 타이틀 v67', 'v67' in js(pg, "return { t: document.title };").get('t', ''), js(pg, "return document.title;"))
    same = 0
    for rel in PAGES:
        try:
            if md5_live(BASE, rel) == md5_local(rel):
                same += 1
            else:
                print('   md5 DIFF', rel)
        except Exception as e:
            print('   md5 fail', rel, e)
    ok('live · 자산 md5 9/9 일치', same == len(PAGES), f'{same}/{len(PAGES)}')
    fresh(pg)
    assert open_match(pg)
    time.sleep(0.6)
    live = js(pg, """const v = DS.Match.v66(); const c = DS.Match.v63(); const i = DS.Match.inspect();
        return { size: v.size, cam: v.cam, mini: c.minimap, sepK: (i.view || {}).sepK,
                 shell: { top: Math.round(document.querySelector('.m-top').getBoundingClientRect().height),
                          ticker: Math.round(document.querySelector('.m-ticker').getBoundingClientRect().height) } };""")
    ok('live · 토큰 0.49 · 캔버스 636+', abs(live['size']['tokenScale'] - 0.49) < 0.001 and live['size']['canvas']['w'] >= 636, live['size'])
    ok('live · 미니맵 제거(w=0)', (live['mini'] or {}).get('w') == 0, live['mini'])
    ok('live · 줌 1.42', abs(live['cam']['z'] - 1.42) < 0.02, live['cam'])
    ok('live · SEP_K 2.08', abs((live.get('sepK') or 0) - 2.08) < 0.001, live.get('sepK'))
    shot_pitch(pg, f'{TAG}-live-kickoff-844x390')
    r = play(pg, 120)
    ok('live · 실경기 90분 완주', (r['q'] or {}).get('phase') == 'ended', (r['q'] or {}).get('phase'))
    ok('live · 크로스 존 발 슛 0', (r.get('v66') or {}).get('crossShot') == 0, (r.get('v66') or {}).get('crossShot'))
    errs = pg.evaluate("() => window.__DS_ERRS || []")
    ok('live · 라이브 내부 오류 0', errs == [], errs[:3])
    shot(pg, f'{TAG}-live-report-844x390')


ALL = {'ver': run_ver, 'size': run_size, 'line': run_line, 'space': run_space, 'cross': run_cross,
       'leak': run_leak, 'cam': run_cam, 'regress': run_regress, 'layout': run_layout,
       'balance': run_balance, 'live': run_live}
try:
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                             is_mobile=False, has_touch=True)
        pg = ctx.new_page()
        pg.on('console', lambda m: ERRS.append('console:' + m.text) if (m.type == 'error' and '404' not in m.text) else None)
        pg.on('pageerror', lambda e: ERRS.append('pageerror:' + str(e)))
        pg.on('response', lambda r: R4.append(f'{r.status} {r.url}') if (r.status >= 400 and '/assets/portraits/' not in r.url and '/icons/' not in r.url) else None)
        goto(pg)
        if MODE == 'all':
            order = ['ver', 'size', 'line', 'space', 'cross', 'leak', 'cam', 'regress', 'layout', 'balance']
        elif MODE == 'live':
            order = ['live']
        else:
            order = [MODE]
        for name in order:
            print(f'\n== {name} ==')
            ALL[name](pg)
        ok('공통 · 콘솔 error 0', ERRS == [], ERRS[:4])
        ok('공통 · pageerror 0', not any(e.startswith('pageerror') for e in ERRS), ERRS[:4])
        ok('공통 · HTTP 4xx/5xx 0', R4 == [], R4[:4])
        br.close()
finally:
    if srv:
        srv.terminate()

p = sum(1 for r in RESULTS if r[0]); n = len(RESULTS)
print(f'\n=== v67 {MODE}: {p}/{n} PASS' + ('' if p == n else ' — FAIL 있음') + ' ===')
for good, name, det in RESULTS:
    if not good:
        print('  FAIL', name, det)
sys.exit(0 if p == n else 1)
