#!/usr/bin/env python3
"""v62 검증 — 결정적 순간 완급(슬로우) · 헤더 경합 타격감 · 스포츠 웹툰 컷인 4종

① ver     : index/sw/manifest 가 v62(?v=62&b=64) 로 일관 갱신됐는지
② assets  : assets/cutin/*.webp 4종(해상도·용량·HTTP 200·image/webp) · 총 용량 · 브라우저 디코드
③ cutin   : 컷인 4종 실제 렌더(스크린샷) · 1초 뒤 자동 소멸 · 터치 스킵 · HUD ON/OFF · 새로고침 유지
④ slow    : ×3·×1 배속에서 완급이 실제로 느려지는지(경기 시계 진행량 측정) · 쿨다운
⑤ head    : 헤더 경합 솟구침(v62lift)·임팩트·미세 셰이크 · 공중 크로스 실제 발동
⑥ event   : PK(완급+컷인) · 골 매핑(일반/헤더/극장골) · 초상화 컷인 중복 없음
⑦ match   : 실제 루프 22초(×3) — 계측기 증가 · 페이지 오류 0
⑧ layout  : 844×390 넘침 0 · HUD 컷인 버튼 노출 · 390×844 회전 안내
⑨ live    : 라이브 URL md5 일치 · 라이브 컷인 4종 스크린샷

사용:
  python3 scripts/v62_check.py [출력폴더] [all|ver|assets|cutin|slow|head|event|match|layout|live]
  URL='https://hojin8811-dev.github.io/Dot-soccer/?v=62&b=64' python3 scripts/v62_check.py out live
"""
import hashlib, json, os, subprocess, sys, time, urllib.parse, urllib.request

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = ('/workspace/.libs-chromium:'
                                 + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = os.environ.get('ROOT', '/workspace/ds61')
PORT = int(os.environ.get('PORT') or (9720 + (os.getpid() % 200)))
OUT = sys.argv[1] if len(sys.argv) > 1 else f'{ROOT}/preview/v62'
MODE = sys.argv[2] if len(sys.argv) > 2 else 'all'
os.makedirs(OUT, exist_ok=True)
LIVE = os.environ.get('URL')
BASE = LIVE or f'http://127.0.0.1:{PORT}/index.html?v=62&b=64'
TAG = 'v62-live' if LIVE else 'v62'
VER = 'v=62&b=64'
PAGES = ['index.html', 'js/data.js', 'js/pvp.js', 'js/match.js', 'js/bgm.js', 'js/game.js',
         'css/style.css', 'sw.js', 'manifest.webmanifest',
         'assets/cutin/cutin-goal-shot.webp', 'assets/cutin/cutin-gk-save.webp',
         'assets/cutin/cutin-header.webp', 'assets/cutin/cutin-celebration.webp']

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


def goto(pg, url=None):
    pg.goto(url or BASE, wait_until='networkidle')
    time.sleep(0.8)


def js(pg, body, arg=None):
    return pg.evaluate("(a) => { try { return (function(){ " + body + " })(); } catch (e) { return { __err: String(e) + ' @ ' + String((e.stack || '').split('\\n')[1] || '') }; } }", arg)


def get(pg, body):
    return js(pg, 'return (' + body + ');')


def fresh(pg, url=None):
    goto(pg, url)
    pg.evaluate("""() => {
        try { localStorage.clear(); } catch (e) {}
        DS.game.closeModal();
        if (DS.Match && DS.Match.running) { DS.Match.stop(); }
        DS.game.defaultState();
        const S = DS.game.state();
        S.tut = { done: true, step: 0, runs: 1 };
        DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
        return true; }""")
    time.sleep(0.3)


def open_match(pg):
    pg.evaluate("() => { const b = document.querySelector('#screen-home [data-act=\"kickoff\"]'); if (b) { b.click(); } }")
    time.sleep(1.9)
    return pg.evaluate("() => !!(DS.Match && DS.Match.running)")


def md5_local(rel):
    with open(os.path.join(ROOT, rel), 'rb') as f:
        return hashlib.md5(f.read()).hexdigest()


def md5_live(base, rel):
    u = urllib.parse.urlsplit(base)
    root = u.scheme + '://' + u.netloc + u.path.rstrip('/') + '/'
    req = urllib.request.Request(root + rel, headers={'Cache-Control': 'no-cache'})
    with urllib.request.urlopen(req, timeout=25) as r:
        return hashlib.md5(r.read()).hexdigest()


def v62(pg):
    return get(pg, 'DS.Match.v62()')


def qa_slow(pg, tag='qa'):
    for _ in range(12):
        r = js(pg, "return DS.Match.qaSlow('" + tag + "');")
        if r is True:
            return True
        time.sleep(0.2)
    return False


# ───────────────────────── ① 버전 ─────────────────────────
def run_ver(pg):
    fresh(pg)
    idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    sw = open(os.path.join(ROOT, 'sw.js'), encoding='utf-8').read()
    mf = open(os.path.join(ROOT, 'manifest.webmanifest'), encoding='utf-8').read()
    title = idx.split('<title>')[1].split('</title>')[0]
    ok('ver · index 제목 v62', title.startswith('꼬마일레븐 FC v62'), title)
    ok('ver · index 모든 자원 ?v=62&b=64 (v61 잔재 0)', idx.count(VER) >= 9 and 'v=61' not in idx,
       [idx.count(VER), idx.count('v=61')])
    ok('ver · sw 캐시 이름 v62', 'dot-soccer-v62-' in sw and 'dot-soccer-v61' not in sw, sw.split('\n')[1][:48])
    ok('ver · sw 프리캐시에 컷인 4종', sw.count('assets/cutin/') == 4, sw.count('assets/cutin/'))
    ok('ver · manifest start_url v62 · 설명 v62', VER in mf and 'v62' in mf and 'v61' not in mf,
       [mf.count(VER), 'v61' in mf])
    vers = js(pg, "return { u: [...document.querySelectorAll('link[rel=stylesheet],script[src]')].map(e => e.getAttribute('href') || e.getAttribute('src')) };")
    bad = [u for u in vers.get('u', []) if isinstance(u, str) and u.startswith(('js/', 'css/')) and VER not in u]
    ok('ver · DOM 에 로드된 js/css 전부 ?v=62', bad == [], bad)


# ───────────────────────── ② 컷인 에셋 ─────────────────────────
def run_assets(pg):
    from PIL import Image
    want = ['cutin-goal-shot', 'cutin-gk-save', 'cutin-header', 'cutin-celebration']
    rows, total = [], 0
    for name in want:
        p = os.path.join(ROOT, 'assets/cutin', name + '.webp')
        if not os.path.exists(p):
            rows.append({'name': name, 'missing': True}); continue
        im = Image.open(p)
        sz = os.path.getsize(p); total += sz
        rows.append({'name': name, 'w': im.size[0], 'h': im.size[1], 'fmt': im.format,
                     'kb': round(sz / 1024, 1)})
    print('   assets — ' + json.dumps(rows, ensure_ascii=False))
    ok('assets · 컷인 4종 모두 존재', all('missing' not in r for r in rows) and len(rows) == 4, rows)
    ok('assets · WebP · 가로 720~800px', all(r.get('fmt') == 'WEBP' and 720 <= r.get('w', 0) <= 800 for r in rows), rows)
    ok('assets · 한 장 150KB 이하', all(r.get('kb', 999) <= 150 for r in rows), [r.get('kb') for r in rows])
    ok('assets · 4종 합계 600KB 이하(로딩 부담 없음)', total <= 600 * 1024, round(total / 1024, 1))
    res = pg.evaluate("""async () => {
        const out = [];
        for (const n of ['goal-shot', 'gk-save', 'header', 'celebration']) {
          const r = await fetch('assets/cutin/cutin-' + n + '.webp', { cache: 'no-cache' });
          const buf = new Uint8Array(await r.arrayBuffer());
          const magic = String.fromCharCode(buf[0], buf[1], buf[2], buf[3], buf[8], buf[9], buf[10], buf[11]);
          out.push({ n: n, status: r.status, type: r.headers.get('content-type'), len: buf.length, magic: magic });
        }
        return out; }""")
    print('   fetch — ' + json.dumps(res, ensure_ascii=False))
    ok('assets · 4종 HTTP 200 · WebP 바이트(RIFF/WEBP)',
       all(r.get('status') == 200 and r.get('magic') == 'RIFFWEBP' for r in res), res)
    dec = pg.evaluate("""async () => {
        const im = new Image();
        const p = new Promise(r => { im.onload = () => r({ w: im.naturalWidth, h: im.naturalHeight });
          im.onerror = () => r({ err: 1 }); });
        im.src = 'assets/cutin/cutin-header.webp';
        return await p; }""")
    ok('assets · 브라우저 디코드 성공(800×533)', dec.get('w') == 800 and dec.get('h') == 533, dec)


# ───────────────────────── ③ 컷인 렌더·스킵·토글 ─────────────────────────
KINDS = ['goal', 'save', 'header', 'cele']
IMG = {'goal': 'cutin-goal-shot', 'save': 'cutin-gk-save', 'header': 'cutin-header', 'cele': 'cutin-celebration'}


def run_cutin(pg):
    fresh(pg)
    assert open_match(pg), '경기 시작 실패'
    pg.evaluate("() => { DS.Match.qaPause(true); }")
    time.sleep(0.3)
    hud = get(pg, """(() => { const b = document.getElementById('m-cutin-on');
        return { txt: b ? b.textContent.trim() : null, on: b ? b.classList.contains('on') : null,
                 state: DS.Match.cutinState() }; })()""")
    print('   hud — ' + json.dumps(hud, ensure_ascii=False))
    ok('cutin · 경기 HUD 에 컷인 ON/OFF 토글 · 기본 ON', hud['txt'] == '컷인 ON' and hud['on'] is True and hud['state'] is True, hud)
    for k in KINDS:
        r = js(pg, "return DS.Match.qaCutin('" + k + "');")
        time.sleep(0.3)
        info = get(pg, """(() => { const h = document.getElementById('m-wcut');
            const img = h ? h.querySelector('.wcut-card img') : null;
            return { vis: DS.Match.v62().visible,
                     img: img ? img.getAttribute('src') : null,
                     iw: img ? img.naturalWidth : 0,
                     word: h && h.querySelector('.wcut-word') ? h.querySelector('.wcut-word').textContent : null,
                     tag: h && h.querySelector('.wcut-tag') ? h.querySelector('.wcut-tag').textContent : null,
                     sub: h && h.querySelector('.wcut-sub') ? h.querySelector('.wcut-sub').textContent : null,
                     tap: !!(h && h.querySelector('.wcut-tap')),
                     lines: !!(h && h.querySelector('.wcut-lines')) }; })()""")
        shot(pg, f'{TAG}-cutin-{k}-844x390')
        print(f'   cutin {k} — ' + json.dumps(info, ensure_ascii=False))
        ok(f'cutin · {k} 카드 렌더(이미지·단어·자막·효과선·터치안내)',
           r is True and info['vis'] and info['img'] and info['img'].endswith(IMG[k] + '.webp')
           and info['iw'] == 800 and info['word'] and info['sub'] and info['tap'] and info['lines'], info)
        time.sleep(0.9)
        ok(f'cutin · {k} 1초 뒤 자동 소멸', v62(pg)['visible'] is False, v62(pg)['wcutLast'])
    # 터치 스킵
    pg.evaluate("() => DS.Match.qaCutin('goal', 3000)")
    time.sleep(0.3)
    before = v62(pg)
    pg.mouse.click(422, 195)
    time.sleep(0.25)
    after = v62(pg)
    ok('cutin · 화면 터치로 즉시 스킵', before['visible'] is True and after['visible'] is False and after['skip'] > before['skip'],
       [before['visible'], after['visible'], before['skip'], after['skip']])
    # 토글 OFF
    pg.evaluate("() => document.getElementById('m-cutin-on').click()")
    time.sleep(0.35)
    off = get(pg, """(() => { const b = document.getElementById('m-cutin-on');
        return { txt: b.textContent.trim(), on: b.classList.contains('on'), state: DS.Match.cutinState(),
                 ls: (() => { try { return localStorage.getItem('ds62.cutin'); } catch (e) { return 'na'; } })() }; })()""")
    r0 = js(pg, "return DS.Match.qaCutin('goal');")
    time.sleep(0.3)
    vis0 = v62(pg)['visible']
    shot(pg, f'{TAG}-cutin-off-844x390')
    print('   toggle off — ' + json.dumps(off, ensure_ascii=False))
    ok('cutin · OFF 토글 시 상태·localStorage·카드 미표시',
       off['txt'] == '컷인 OFF' and off['state'] is False and off['ls'] == '0' and r0 is False and vis0 is False,
       [off, r0, vis0])
    goto(pg)
    time.sleep(0.6)
    keep = get(pg, "(() => ({ state: DS.Match.cutinState() }))()")
    ok('cutin · 새로고침 뒤에도 OFF 유지(사용자 설정 보존)', keep['state'] is False, keep)
    open_match(pg)
    pg.evaluate("() => document.getElementById('m-cutin-on').click()")
    time.sleep(0.3)
    back = get(pg, "(() => ({ state: DS.Match.cutinState(), txt: document.getElementById('m-cutin-on').textContent.trim() }))()")
    ok('cutin · 다시 ON 으로 복귀', back['state'] is True and back['txt'] == '컷인 ON', back)
    pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } }")
    time.sleep(0.2)


# ───────────────────────── ④ 완급 조절 ─────────────────────────
def run_slow(pg):
    fresh(pg)
    assert open_match(pg), '경기 시작 실패'
    time.sleep(1.4)
    pg.evaluate("() => { DS.Match.setSpeed(3); }")
    time.sleep(0.8)
    c0 = pg.evaluate("() => DS.Match.clock"); time.sleep(1.0)
    c1 = pg.evaluate("() => DS.Match.clock")
    rate3 = (c1 - c0) / 1.0                      # 경기 분 / 실제 초 (×3)
    trig = qa_slow(pg, 'qa')
    a = pg.evaluate("() => DS.Match.clock"); time.sleep(0.30)
    b = pg.evaluate("() => DS.Match.clock")
    st = v62(pg)
    shot(pg, f'{TAG}-slow-3x-844x390')
    slowRate = (b - a) / 0.30
    print(f'   slow ×3 — rate={rate3:.3f} min/s · slowRate={slowRate:.3f} min/s · state={json.dumps(st["slowNow"], ensure_ascii=False)}')
    ok('slow · ×3 배속에서도 완급이 실제로 느려진다(진행률 45% 이하)', trig and slowRate < rate3 * 0.45 and slowRate > 0,
       {'rate': round(rate3, 3), 'slowRate': round(slowRate, 3)})
    ok('slow · 슬로우 중 실효 배율 0.32~0.50 (k≈0.35 · 배속 보정)', 0.32 <= st['slowNow']['eff'] <= 0.50, st['slowNow'])
    ok('slow · 쿨다운(6초) 중 재발동 차단', js(pg, "return DS.Match.qaSlow('qa2');") is False, v62(pg)['slowCool'])
    pg.evaluate("() => { DS.Match.setSpeed(1); }")
    time.sleep(6.3)
    c2 = pg.evaluate("() => DS.Match.clock"); time.sleep(1.0)
    c3 = pg.evaluate("() => DS.Match.clock")
    rate1 = (c3 - c2) / 1.0
    trig1 = qa_slow(pg, 'qa1')
    time.sleep(0.12)
    s1 = v62(pg)['slowNow']
    print(f'   slow ×1 — rate={rate1:.3f} · state={json.dumps(s1, ensure_ascii=False)}')
    ok('slow · ×1 에서도 k≈0.35 로 동작', trig1 and 0.30 <= s1['eff'] <= 0.40, [round(rate1, 3), s1])
    ok('slow · 태그별 발동 기록(qa)', v62(pg)['slowTag'].get('qa', 0) >= 1 and v62(pg)['slowTag'].get('qa1', 0) >= 1,
       v62(pg)['slowTag'])
    pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } }")
    time.sleep(0.2)


# ───────────────────────── ⑤ 헤더 경합 ─────────────────────────
def run_head(pg):
    fresh(pg)
    assert open_match(pg), '경기 시작 실패'
    time.sleep(1.0)
    pg.evaluate("() => { DS.Match.qaPause(true); }")
    time.sleep(0.2)
    air = None; hit = None
    for attempt in range(5):
        h0 = v62(pg)['head']
        air = js(pg, "return DS.Match.qaAir(1.2);")     # 낮은 크로스 → 헤더/발리 마무리
        for i in range(420):
            pg.evaluate("() => DS.Match.qaStep(1)")
            if v62(pg)['head'] > h0:
                hit = i; break
        if hit is not None:
            break
        for i in range(120):
            pg.evaluate("() => DS.Match.qaStep(1)")
    print('   air — ' + json.dumps(air, ensure_ascii=False))
    pg.evaluate("() => DS.Match.qaStep(15)")        # 솟구침 정점(약 0.25초)
    st = v62(pg)
    print('   air-head — ' + json.dumps({'hit': hit, 'head': st['head'], 'lifters': st['lifters']}, ensure_ascii=False))
    ok('head · 인플레이 공중 크로스에서 헤더 경합 타격감 발동', bool(air) and air.get('kind') == 'contest' and hit is not None and st['head'] >= 1, [air, hit])
    ok('head · 공격수가 공중으로 솟구침(v62lift · 그림자는 잔디에)', len(st['lifters']) >= 1 and st['lifters'][0]['t'] > 0, st['lifters'])
    # 코너킥 = 세트피스 헤더 경합 → 공격수·수비수 둘 다 솟구침(실제 이벤트)
    two = None
    for attempt in range(4):
        b0 = v62(pg)['head']
        js(pg, "return DS.Match.debugSetpiece('corner', 'home');")
        for i in range(600):
            pg.evaluate("() => DS.Match.qaStep(1)")
            s = v62(pg)
            if s['head'] > b0:
                pg.evaluate("() => DS.Match.qaStep(6)")
                s = v62(pg)
                two = {'i': i, 'lifters': s['lifters'], 'head': s['head']}
                break
        if two and len(two['lifters']) >= 2:
            break
        for i in range(240):
            pg.evaluate("() => DS.Match.qaStep(1)")
    shot(pg, f'{TAG}-header-clash-844x390')
    # 경합 지점 클로즈업(솟구침 전/정점 두 장)
    clip = None
    if two and two.get('lifters'):
        box = js(pg, """return (function(){ const M = DS.Match, i = M.inspect();
            const names = %s;
            const ps = i.p.filter(p => names.indexOf(p.name) >= 0);
            if (!ps.length) { return null; }
            const xs = ps.map(p => p.sx), ys = ps.map(p => p.sy);
            const cx = (Math.min(...xs) + Math.max(...xs)) / 2, cy = (Math.min(...ys) + Math.max(...ys)) / 2;
            return { x: Math.round(cx), y: Math.round(cy), r: ps[0].r }; })();""" % json.dumps([l['name'] for l in two['lifters']]))
        if box:
            w = max(320, box['r'] * 16)
            h = w * 0.62
            clip = {'x': max(0, box['x'] - w / 2), 'y': max(0, box['y'] - h * 0.72), 'width': w, 'height': h}
            pg.screenshot(path=f'{OUT}/{TAG}-header-clash-rise-844x390.png', clip=clip)
            print('   closeup — ' + json.dumps({'box': box, 'clip': clip}, ensure_ascii=False))
    pg.evaluate("() => DS.Match.qaStep(9)")          # 솟구침 정점
    st_peak = v62(pg)
    shot(pg, f'{TAG}-header-clash-peak-844x390')
    if clip:
        pg.screenshot(path=f'{OUT}/{TAG}-header-clash-closeup-844x390.png', clip=clip)
    print('   peak — ' + json.dumps(st_peak['lifters'], ensure_ascii=False))
    print('   corner-head — ' + json.dumps(two, ensure_ascii=False))
    ok('head · 코너킥 경합에서 공·수 두 선수 모두 솟구침', two and len(two['lifters']) >= 2 and all(l['t'] > 0 for l in two['lifters']), two)
    cl = js(pg, "return DS.Match.qaHeadClash();")
    time.sleep(0.06)
    imp = js(pg, """return (function(){ const v = DS.Match.v30(); return { shake: v.goalImpact ? v.goalImpact.shake : null }; })();""")
    parts = js(pg, """return (function(){ const r = DS.Match.v25 ? DS.Match.v25() : null;
        return r ? { kinds: r.kinds || null, maxParts: r.maxParts || 0 } : null; })();""")
    print('   clash — ' + json.dumps([cl, imp], ensure_ascii=False))
    ok('head · 머리 맞대는 순간 미세한 카메라 셰이크', cl and cl.get('lift') is True and cl.get('shake', 0) > 0, cl)
    ok('head · 임팩트 링·스파크 파티클 스폰', bool(parts) and (parts.get('kinds', {}).get('ring', 0) >= 1 and parts.get('kinds', {}).get('spark', 0) >= 1), parts)
    pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } }")
    time.sleep(0.2)


# ───────────────────────── ⑥ 실제 이벤트 연결 ─────────────────────────
def run_event(pg):
    fresh(pg)
    assert open_match(pg), '경기 시작 실패'
    time.sleep(1.0)
    pg.evaluate("() => { DS.Match.qaPause(true); }")
    time.sleep(0.2)
    res = []
    for attempt in range(3):
        base = v62(pg)
        js(pg, "return DS.Match.debugSetpiece('pk', 'home');")
        seen = None
        for i in range(900):
            pg.evaluate("() => DS.Match.qaStep(1)")
            s = v62(pg)
            if s['wcut'] > base['wcut'] and seen is None:
                seen = {'i': i, 'last': s['wcutLast']}
                shot(pg, f'{TAG}-pk-cutin-{attempt}-844x390')
                break
        after = v62(pg)
        res.append({'slowTag': after['slowTag'], 'wcutTag': after['wcutTag'], 'seen': seen})
        for i in range(220):
            pg.evaluate("() => DS.Match.qaStep(1)")
        time.sleep(1.1)
        pg.evaluate("""() => { const h = document.getElementById('m-wcut'); if (h) { h.className = ''; h.innerHTML = ''; }
            DS.Match.setCutin(true); }""")
        time.sleep(0.2)
    print('   pk — ' + json.dumps(res, ensure_ascii=False)[:700])
    ok('event · PK 순간 완급(slowTag.pk) 발동', any(r['slowTag'].get('pk', 0) >= 1 for r in res), [r['slowTag'] for r in res])
    ok('event · PK 골/선방에 웹툰 컷인 발동(goal 또는 save)',
       any((r['wcutTag'].get('goal', 0) + r['wcutTag'].get('save', 0)) >= 1 for r in res) and any(r['seen'] for r in res),
       [r['wcutTag'] for r in res])
    g1 = js(pg, "return DS.Match.qaGoal('home', null);")
    time.sleep(0.32)
    shot(pg, f'{TAG}-goal-card-844x390')
    time.sleep(1.0)
    g2 = js(pg, "return DS.Match.qaGoal('home', 'header');")
    time.sleep(0.32)
    shot(pg, f'{TAG}-goal-header-card-844x390')
    time.sleep(1.0)
    g3 = js(pg, "return DS.Match.qaGoal('home', 'late');")
    time.sleep(0.3)
    shot(pg, f'{TAG}-goal-late-card-844x390')
    print('   goals — ' + json.dumps([g1, g2, g3], ensure_ascii=False))
    ok('event · 일반 골 → GOAL 카드', g1 and g1['kind'] == 'goal', g1)
    ok('event · 헤더 골 → HEADER 카드', g2 and g2['kind'] == 'header', g2)
    ok('event · 85분 이후 골 → 세리머니(극장골) 카드', g3 and g3['kind'] == 'cele', g3)
    mcut = pg.evaluate("() => { const h = document.getElementById('m-cutin'); return h ? h.className : ''; }")
    ok('event · 웹툰 카드가 뜬 골에서는 초상화 골 컷인이 겹치지 않음', 'on' not in (mcut or ''), mcut)
    pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } }")
    time.sleep(0.2)


# ───────────────────────── ⑦ 실제 루프 ─────────────────────────
def run_match(pg):
    fresh(pg)
    assert open_match(pg), '경기 시작 실패'
    pg.evaluate("() => DS.Match.setSpeed(3)")
    start = time.time()
    while time.time() - start < 22:
        time.sleep(1.0)
        if not pg.evaluate("() => DS.Match.running"):
            break
    s = v62(pg)
    clk = pg.evaluate("() => DS.Match.clock")
    shot(pg, f'{TAG}-liveplay-844x390')
    print('   match — ' + json.dumps({'clock': clk, 'v62': s}, ensure_ascii=False)[:800])
    ok('match · 실제 루프에서 완급/헤더/컷인 중 2종 이상 발동',
       sum([1 if s['slow'] else 0, 1 if s['head'] else 0, 1 if s['wcut'] else 0]) >= 2,
       {'slow': s['slow'], 'head': s['head'], 'wcut': s['wcut']})
    ok('match · 경기 시계 정상 진행(22초 이상 오류 없이)', isinstance(clk, (int, float)) and clk > 5, clk)
    errs = pg.evaluate("() => (window.__DS_ERRS || []).slice(0, 5)")
    ok('match · 페이지 내부 오류 0', errs == [], errs)
    try:
        pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } }")
    except Exception:
        pass


# ───────────────────────── ⑧ 레이아웃 ─────────────────────────
def run_layout(pg):
    fresh(pg)
    open_match(pg)
    ov = pg.evaluate("""() => { const e = document.documentElement;
        return { sw: e.scrollWidth, w: innerWidth, over: e.scrollWidth > innerWidth + 1 }; }""")
    hud = pg.evaluate("""() => { const b = document.getElementById('m-cutin-on'); if (!b) { return null; }
        const r = b.getBoundingClientRect();
        return { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height),
                 inTop: r.top >= 0 && r.bottom <= 56 }; }""")
    print('   layout — ' + json.dumps({'ov': ov, 'hud': hud}, ensure_ascii=False))
    ok('layout · 844×390 가로 넘침 0', ov['over'] is False, ov)
    ok('layout · HUD 컷인 토글이 상단 바 안에 보인다', hud and hud['w'] > 24 and hud['inTop'], hud)
    shot(pg, f'{TAG}-hud-844x390')
    pg.set_viewport_size({'width': 390, 'height': 844})
    time.sleep(0.7)
    rot = pg.evaluate("""() => { const r = document.querySelector('#rotate');
        return { shown: !!r && getComputedStyle(r).display !== 'none' }; }""")
    shot(pg, f'{TAG}-rotate-390x844')
    ok('layout · 세로 390×844 회전 안내 표시', rot['shown'] is True, rot)
    pg.set_viewport_size({'width': 844, 'height': 390})
    time.sleep(0.4)
    pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } }")


# ───────────────────────── ⑨ 라이브 ─────────────────────────
def run_live(pg):
    print('   live — ' + BASE)
    goto(pg, BASE)
    time.sleep(1.0)
    title = pg.title()
    diff = []
    for rel in PAGES:
        try:
            l = md5_live(BASE, rel)
        except Exception as e:
            diff.append(f'{rel}: {e}'); continue
        if l != md5_local(rel):
            diff.append(rel)
    ok('live · 라이브 파일 전부 로컬과 md5 일치(?v=62&b=64)', diff == [], diff)
    ok('live · 라이브 타이틀 v62', 'v62' in title and '꼬마일레븐' in title, title)
    fresh(pg, BASE)
    open_match(pg)
    pg.evaluate("() => { DS.Match.qaPause(true); }")
    time.sleep(0.2)
    for k in KINDS:
        r = js(pg, "return DS.Match.qaCutin('" + k + "');")
        time.sleep(0.32)
        info = pg.evaluate("""() => { const h = document.getElementById('m-wcut');
            const img = h ? h.querySelector('.wcut-card img') : null;
            return { vis: DS.Match.v62().visible, src: img ? img.getAttribute('src') : null,
                     iw: img ? img.naturalWidth : 0 }; }""")
        shot(pg, f'{TAG}-cutin-{k}-844x390')
        ok(f'live · {k} 컷인 카드 실제 표시(이미지 800px 로드)', r is True and info['vis'] and info['iw'] == 800, info)
        time.sleep(1.0)
    s = v62(pg)
    ok('live · 라이브 계측기 로드(v62 훅 존재)', isinstance(s, dict) and 'slow' in s and 'wcut' in s, list(s)[:6] if isinstance(s, dict) else s)
    pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } }")


ALL = {'ver': run_ver, 'assets': run_assets, 'cutin': run_cutin, 'slow': run_slow,
       'head': run_head, 'event': run_event, 'match': run_match, 'layout': run_layout, 'live': run_live}
try:
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                             is_mobile=False, has_touch=True)
        pg = ctx.new_page()
        pg.on('console', lambda m: ERRS.append('console:' + m.text) if (m.type == 'error' and '404' not in m.text) else None)
        pg.on('pageerror', lambda e: ERRS.append('pageerror:' + str(e)))
        pg.on('response', lambda r: R4.append(f'{r.status} {r.url}') if (r.status >= 400 and '/assets/portraits/' not in r.url) else None)
        goto(pg)
        if MODE == 'all':
            order = ['ver', 'assets', 'cutin', 'slow', 'head', 'event', 'match', 'layout']
        elif MODE == 'live':
            order = ['live']
        else:
            order = [MODE]
        for name in order:
            print(f'\n== {name} ==')
            ALL[name](pg)
        ok('공통 · 콘솔 error 0', ERRS == [], ERRS[:4])
        ok('공통 · pageerror 0', not any(e.startswith('pageerror') for e in ERRS), ERRS[:4])
        ok('공통 · HTTP 4xx/5xx 0 (초상화 스파스 체크아웃 제외)', R4 == [], R4[:4])
        br.close()
finally:
    if srv:
        srv.terminate()

p = sum(1 for r in RESULTS if r[0]); n = len(RESULTS)
print(f'\n=== v62 {MODE}: {p}/{n} PASS' + ('' if p == n else ' — FAIL 있음') + ' ===')
for good, name, det in RESULTS:
    if not good:
        print('  FAIL', name, det)
sys.exit(0 if p == n else 1)
