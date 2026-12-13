#!/usr/bin/env python3
"""v171 검수 — PC 큰 화면의 '모바일 가로(844×390) 비율 프레임'.

  A ver      — index.html ?v=171&b=202 · sw CACHE dot-soccer-v171-20261214-1 · manifest · css/v171.css · narrowB 보정
  B syntax   — js 전 파일 new Function 문법 검사 오류 0
  C pc-title — 1280×720: 프레임 = min(92vw,900px,88vh×844/390) · 가운데 · 844:390 · 둥근 모서리 ·
               #title-splash 가 #app 과 같은 사각형 · '게임 시작' 리본 위 히트 · 다른 작품 배너 겹침 0 ·
               링크 클릭이 시작으로 새지 않음 · [게임 시작] → 로비
  D pc-1920  — 1920×1080: 같은 프레임 규칙 · 타이틀/로비 · 스크린샷
  E pc-1080  — 1280×1080(세로로 긴 창): 프레임 규칙 그대로
  F pc-open  — 오프닝 4컷이 프레임과 같은 사각형에서 4장 넘어간다
  G pc-views — 로비 · 마이팀 · 이적시장: 주요 컨테이너가 프레임 밖으로 넘치지 않는다
  H pc-modal — 결과서(#modal) · 비서(#m-sec) · 상점(#m-iap) · 언어 시트(#ia-pick) · 경기 나가기(#m-exit)
               가 모두 프레임 사각형 안에서 뜬다
  I pc-match — 90분 완주 · PK 직접 차기 무대가 프레임 안 · 결과서 · 콘솔 0 · 404 0 · NaN 0
  J mobile   — 844×390 · 740×360: 프레임 미적용(꽉 찬 화면) · 90분 완주
  K 915×412  — 폰 가로: 프레임 미적용
  L portrait — 390×844: 가로 회전 안내

  python3 scripts/v171_check.py
  DS_ONLY=ver,pc-title python3 scripts/v171_check.py
"""
import os, sys, json, copy, functools, http.server, socketserver, threading, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/pwbrowsers')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/pwbrowsers/libs')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9571'))
ONLY = [s for s in os.environ.get('DS_ONLY', '').split(',') if s]
OUT = os.environ.get('OUT', '/workspace/downloads/v171_check')
os.makedirs(OUT, exist_ok=True)
BASE = 'http://127.0.0.1:%d/' % PORT
Q = '?v=171&b=202'
RES, ERRS, HERR = [], [], []
ASPECT = 844 / 390.0


def want(sec):
    return (not ONLY) or (sec in ONLY)


def ck(ok, name, detail=''):
    RES.append((name, bool(ok), str(detail)))
    print(('PASS ' if ok else 'FAIL ') + name + (('  [' + str(detail)[:300] + ']') if detail != '' else ''), flush=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()


def hook(pg):
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:240]))

    def _resp(r):
        try:
            if r.status >= 400 and 'favicon' not in r.url:
                HERR.append('%s %s' % (r.status, r.url))
        except Exception:
            pass
    pg.on('response', _resp)

    def _con(m):
        if m.type != 'error':
            return
        t = m.text[:200]
        if 'Failed to load resource' in t or 'favicon' in t or 'mangomarket' in t:
            return
        ERRS.append('console: ' + t)
    pg.on('console', _con)


def hud(pg):
    return pg.evaluate("() => (document.body.innerText || '').replace(/\\s+/g, ' ')")


def shot(pg, name):
    p = os.path.join(OUT, name + '.png')
    pg.screenshot(path=p)
    return p


def new_ctx(b, w=844, h=390, lang='ko'):
    ctx = b.new_context(viewport={'width': w, 'height': h}, locale='ko-KR' if lang == 'ko' else 'en-US')
    pg = ctx.new_page()
    hook(pg)
    return ctx, pg


BASE_MEM = json.load(open('/workspace/work/v169_fixture/base_save.json', encoding='utf-8'))
BASE_SAVE = json.loads(BASE_MEM['dot-soccer-v3-save'])


def make_save():
    s = copy.deepcopy(BASE_SAVE)
    s['division'] = 2
    s['startFix'] = 102
    s['totals']['matches'] = 1
    s['transfer'] = {'season': -1, 'round': -1, 'listings': [], 'myListings': [], 'sold': 0, 'bought': 0}
    for f in ('found', 'country', 'mgrPick', 'draft'):
        s.setdefault('secretary', {})[f] = True
    s['openLegend'] = {'seen': True, 'got': True, 'pic': 11, 'name': ''}
    sq = copy.deepcopy(s['squad'][:18])
    s['squad'] = sq
    s['lineup'] = [p['id'] for p in sq[:11]]
    s['bench'] = [p['id'] for p in sq[11:18]]
    y = s['youth']
    y['intake'] = []
    y['promoN'] = 0
    y['promoSeason'] = 0
    y['gradAsk'] = []
    s['v44'] = {'ceremony': None}
    s['condition'] = 100
    s['money'] = 20000
    return s


def seed(pg, extra=None):
    d = {'dot-soccer-v3-save': json.dumps(make_save(), ensure_ascii=False), 'dot-soccer-lang': 'ko',
         'dot-soccer-v135-legend-got': '1'}
    if extra:
        d.update(extra)
    pg.goto(BASE + 'manifest.webmanifest', wait_until='domcontentloaded')
    pg.evaluate("(js)=>{ localStorage.clear(); eval(js); }",
                ''.join('localStorage.setItem(%s,%s);' % (json.dumps(k), json.dumps(v)) for k, v in d.items()))


def close_sec(pg):
    for sel in ['#m-sec .sc-x', '#m-sec [data-act="sectskip"]']:
        for _ in range(2):
            el = pg.query_selector(sel)
            if el and el.is_visible():
                try:
                    el.click()
                except Exception:
                    pass
                pg.wait_for_timeout(320)


def dismiss(pg):
    pg.wait_for_timeout(200)
    for sel in ['#modal [data-act="wktalkskip"]', '#modal [data-act="closemodal"]', '#modal .x']:
        for _ in range(3):
            el = pg.query_selector(sel)
            if el and el.is_visible():
                try:
                    el.click()
                except Exception:
                    pass
                pg.wait_for_timeout(400)


def to_lobby(pg, wait=2400):
    pg.goto(BASE + 'index.html?lang=ko&admin=1&' + Q[1:], wait_until='load')
    pg.wait_for_timeout(wait)
    if pg.query_selector('#title-start'):
        pg.click('#title-start')
        pg.wait_for_timeout(2000)
    close_sec(pg)
    dismiss(pg)
    close_sec(pg)
    return hud(pg)


def rect_of(pg, sel):
    return pg.evaluate("""(sel)=>{const e=document.querySelector(sel); if(!e) return null;
      const r=e.getBoundingClientRect(); const cs=getComputedStyle(e);
      return {x:+r.x.toFixed(1),y:+r.y.toFixed(1),w:+r.width.toFixed(1),h:+r.height.toFixed(1),
              right:+r.right.toFixed(1),bottom:+r.bottom.toFixed(1),radius:cs.borderRadius,
              ov:cs.overflow,disp:cs.display};}""", sel)


def overlap(a, b):
    if not a or not b:
        return 0
    ox = min(a['x'] + a['w'], b['x'] + b['w']) - max(a['x'], b['x'])
    oy = min(a['y'] + a['h'], b['y'] + b['h']) - max(a['y'], b['y'])
    if ox <= 0 or oy <= 0:
        return 0
    return round(ox * oy, 1)


def expect_frame(w, h):
    fw = min(0.92 * w, 900.0, 0.88 * h * ASPECT)
    return fw, fw / ASPECT


def frame_ok(pg, w, h, tag, splash=False):
    """프레임 기하 검사(가운데 · 844:390 · 크기식 · 둥근 모서리 · overflow hidden)."""
    fw, fh = expect_frame(w, h)
    a = rect_of(pg, '#app')
    ck(bool(a), '%s #app 존재' % tag, a)
    if not a:
        return None, fw, fh
    ck(abs(a['w'] - fw) <= 1.5 and abs(a['h'] - fh) <= 1.5,
       '%s 프레임 크기 = %.1f×%.1f (기대 %.1f×%.1f)' % (tag, a['w'], a['h'], fw, fh), a)
    ck(abs(a['w'] / a['h'] - ASPECT) <= 0.01, '%s 비율 844:390 (%.4f)' % (tag, a['w'] / a['h']), a['w'] / a['h'])
    ck(abs(a['x'] - (w - a['w']) / 2) <= 1.5 and abs(a['y'] - (h - a['h']) / 2) <= 1.5,
       '%s 화면 가운데 정렬' % tag, 'x=%.1f y=%.1f (기대 %.1f/%.1f)' % (a['x'], a['y'], (w - a['w']) / 2, (h - a['h']) / 2))
    ck(a['radius'] != '0px' and a['ov'] == 'hidden', '%s 둥근 모서리 + overflow hidden' % tag, '%s / %s' % (a['radius'], a['ov']))
    body_ai = pg.evaluate("()=>getComputedStyle(document.body).alignItems")
    ck(body_ai == 'center', '%s body 가운데 정렬(v171 프레임 규칙 켜짐)' % tag, body_ai)
    if splash:
        s = rect_of(pg, '#title-splash')
        ck(bool(s) and abs(s['x'] - a['x']) <= 1 and abs(s['y'] - a['y']) <= 1 and abs(s['w'] - a['w']) <= 1
           and abs(s['h'] - a['h']) <= 1, '%s 타이틀(#title-splash)이 #app 과 같은 사각형' % tag, s)
        if s:
            ck(s['radius'] != '0px' and s['ov'] == 'hidden', '%s 타이틀 둥근 모서리 + overflow hidden' % tag, '%s/%s' % (s['radius'], s['ov']))
    return a, fw, fh


def hit_test(pg, sel):
    """그 요소 한가운데를 실제로 눌렀을 때 최상단에 오는 요소가 무엇인지."""
    return pg.evaluate("""(sel)=>{const e=document.querySelector(sel); if(!e) return null;
      const r=e.getBoundingClientRect(); const x=Math.round(r.x+r.width/2), y=Math.round(r.y+r.height/2);
      const t=document.elementFromPoint(x,y);
      if(!t) return null;
      let path=[], n=t, guard=0;
      while(n && guard++<4){ path.push((n.id?'#'+n.id:'')+(n.className&&typeof n.className==='string'?'.'+n.className.trim().split(/\\s+/)[0]:'')); n=n.parentNode; }
      return {x:x,y:y,tag:t.tagName,top:path};}""", sel)


def toast_text(pg):
    return pg.evaluate("()=>{const t=document.getElementById('toast'); return t?t.innerText.replace(/\\s+/g,' '):'';}")


def inside(rect, frame, tol=1.5):
    if not rect or not frame:
        return False
    return (rect['x'] >= frame['x'] - tol and rect['y'] >= frame['y'] - tol
            and rect['right'] <= frame['right'] + tol and rect['bottom'] <= frame['bottom'] + tol)


CONTAINERS = ['#app #topbar', '#app .tabbar', '#screen-home.on', '#screen-squad.on', '#screen-shop.on',
              '#screen-club.on', '.lobby', '.cp-wrap', '.sq', '#screen-match .m-top', '.m-side', '.m-ticker',
              '.visit', '.card']


def overflow_check(pg, frame, tag):
    bad = []
    for sel in CONTAINERS:
        r = rect_of(pg, sel)
        if r and r['w'] > 0 and not inside(r, frame):
            bad.append((sel, r))
    ck(not bad, '%s 주요 컨테이너 프레임 밖 넘침 0' % tag, json.dumps(bad, ensure_ascii=False)[:280])


def kickoff(pg):
    pg.click('[data-act="kickoff"]')
    pg.wait_for_timeout(1600)
    for sel in ['#m-sec .sc-x', '#modal [data-act="closemodal"]', '#modal .x']:
        el = pg.query_selector(sel)
        if el and el.is_visible():
            try:
                el.click()
            except Exception:
                pass
            pg.wait_for_timeout(400)
    pg.wait_for_timeout(500)


def play_90(pg, shotname=None):
    """2배속 → (하프타임) 추천서 [그대로 후반 시작] → 90분 완주. 끝나면 결과서가 열린다.

    qaSim 은 하프타임을 지나면 수석코치 교체 추천서를 띄운 채로 계속 돈다(#m-overlay, z 55 > #modal 40).
    실제 플레이처럼 전반 45분에서 멈춰 추천서를 [그대로 후반 시작]으로 넘긴 뒤 후반을 끝까지 돌린다."""
    sp = pg.query_selector('[data-act="speed"][data-v="2"]')
    if sp:
        sp.click()
        pg.wait_for_timeout(400)
    pg.evaluate("()=>{try{DS.Match.qaSim({maxMin:46});}catch(e){}}")
    pg.wait_for_timeout(1000)
    half = False
    t1 = time.time()
    while time.time() - t1 < 10:
        hb = pg.query_selector('[data-act="advstart"]')
        if hb and hb.is_visible():
            hb.click()
            half = True
            pg.wait_for_timeout(1000)
            break
        pg.wait_for_timeout(300)
    if shotname:
        shot(pg, shotname)
    sim = pg.evaluate("()=>{try{return DS.Match.qaSim({maxMin:110});}catch(e){return {err:String(e)};}}")
    pg.wait_for_timeout(1200)
    st = pg.evaluate("()=>{try{return DS.Match.qaInfo();}catch(e){return null;}}")
    t0 = time.time()
    rtxt = ''
    while time.time() - t0 < 30:
        rtxt = pg.evaluate("()=>{const m=document.getElementById('modal'); return (m&&m.className.indexOf('on')>=0)?m.innerText.replace(/\\s+/g,' '):'';}")
        if '경기 결과' in rtxt:
            break
        pg.wait_for_timeout(600)
    return sim, st, rtxt, half


def nan_check(pg):
    return pg.evaluate("""()=>{
      const bad=[]; const body=(document.body.innerText||'');
      if (/NaN|undefined%|Infinity/.test(body)) bad.push('body');
      try { const s=JSON.stringify(DS.game.state()); if (/NaN/.test(s)) bad.push('state'); } catch(e){}
      return bad;
    }""")


# ═══════════════════════════ 실행 ═══════════════════════════
with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--no-sandbox'])

    # ── A. 버전·캐시 ──────────────────────────────────────────
    if want('ver'):
        idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
        sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
        man = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
        gj = open(os.path.join(REPO, 'js/game.js'), encoding='utf-8').read()
        css = open(os.path.join(REPO, 'css/v171.css'), encoding='utf-8').read()
        ck(idx.count('?v=171&b=202') >= 244, 'A1 index.html 쿼리 ?v=171&b=202', idx.count('?v=171&b=202'))
        ck('?v=170&b=201' not in idx, 'A2 옛 쿼리 b=201 잔재 0', idx.count('?v=170&b=201'))
        ck("var CACHE = 'dot-soccer-v171-20261214-1';" in sw, 'A3 sw CACHE dot-soccer-v171-20261214-1', '')
        ck("'./css/v171.css?v=171&b=202'" in sw, 'A4 sw 프리캐시 v171 css', '')
        ck('?v=171&b=202' in man, 'A5 manifest start_url v171', '')
        ck('css/v171.css?v=171&b=202' in idx, 'A6 index 가 css/v171.css 를 마지막에 로드', '')
        ck('@media (min-width: 960px) and (min-height: 520px)' in css, 'A7 v171.css PC 프레임 미디어 쿼리', '')
        ck('narrowB = ((appH || global.innerHeight || 900) <= 470)' in gj, 'A8 game.js narrowB = #app 높이 기준', '')
        ck('#title-splash' in css and '.opening' in css and '#m-sec' in css and '#m-exit' in css,
           'A9 프레임 규칙에 타이틀·오프닝·오버레이 포함', '')

    # ── B. 문법 ──────────────────────────────────────────────
    if want('syntax'):
        import re as _re
        idxsrc = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
        srcs = [m.split('?')[0] for m in _re.findall(r'<script[^>]+src="([^"]+)"', idxsrc)
                if not m.startswith('http')]
        ctx, pg = new_ctx(br, 844, 390)
        pg.goto(BASE + 'manifest.webmanifest', wait_until='domcontentloaded')
        bad = []
        for s2 in srcs:
            fp = os.path.join(REPO, s2)
            if not os.path.exists(fp):
                bad.append((s2, 'missing'))
                continue
            code = open(fp, encoding='utf-8').read()
            err = pg.evaluate("(code)=>{try{ new Function(code); return ''; }catch(e){ return String(e.message||e); }}", code)
            if err:
                bad.append((s2, err))
        ck(not bad, 'B1 js 문법 검사(new Function) 오류 0 (%d개 파일)' % len(srcs), bad[:3])
        ctx.close()

    # ── C. PC 1280×720 타이틀 ────────────────────────────────
    if want('pc-title'):
        ERRS.clear(); HERR.clear()
        ctx, pg = new_ctx(br, 1280, 720)
        seed(pg)
        pg.goto(BASE + 'index.html?lang=ko&' + Q[1:], wait_until='load')
        pg.wait_for_timeout(2600)
        a, fw, fh = frame_ok(pg, 1280, 720, 'C', splash=True)
        sm = rect_of(pg, '#title-more')
        st = rect_of(pg, '#title-start')
        bd = rect_of(pg, '#title-badge')
        ck(bool(st) and inside(st, a), 'C8 [게임 시작] 리본 프레임 안', st)
        ck(bool(sm) and inside(sm, a), 'C9 다른 작품 배너 프레임 안', sm)
        ck(bool(bd) and inside(bd, a), 'C10 검은망고 배지 프레임 안', bd)
        ck(overlap(sm, st) == 0, 'C11 배너 ↔ 시작 리본 겹침 0', 'overlap=%s' % overlap(sm, st))
        ck(bool(sm) and bool(st) and sm['y'] >= st['y'] + st['h'] - 0.5, 'C12 배너가 리본 아래', '')
        # 그림 위 정확한 자리 — 리본 한가운데를 누르면 #title-start 가 최상단
        h1 = hit_test(pg, '#title-start')
        h2 = hit_test(pg, '#title-more .ts-more-a')
        ck(bool(h1) and any('title-start' in x for x in h1['top']), 'C13 리본 한가운데 히트 = #title-start', h1)
        ck(bool(h2) and any('ts-more-a' in x for x in h2['top']), 'C14 배너 링크 한가운데 히트 = 링크', h2)
        # 배너 링크는 시작으로 새지 않는다
        pg.evaluate("()=>{const a=document.querySelector('#title-more .ts-more-a'); a.addEventListener('click',e=>e.preventDefault()); a.click();}")
        pg.wait_for_timeout(300)
        ck(pg.evaluate("()=>window.__DS_TITLE_STATE") == 'shown', 'C15 배너 링크 클릭 → 타이틀 유지', '')
        shot(pg, 'v171-pc-1280-title')
        pg.click('#title-start')
        pg.wait_for_timeout(2000)
        ck(pg.evaluate("()=>window.__DS_TITLE_STATE") in ('hidden', None), 'C16 [게임 시작] → 로비', pg.evaluate("()=>window.__DS_TITLE_STATE"))
        close_sec(pg); dismiss(pg); close_sec(pg)
        pg.wait_for_timeout(600)
        shot(pg, 'v171-pc-1280-lobby')
        ck(not ERRS, 'C17 콘솔 오류 0', ' | '.join(ERRS[:2]))
        ck(not HERR, 'C18 HTTP 4xx/404 0', ' | '.join(HERR[:2]))
        ctx.close()

    # ── D. PC 1920×1080 — 같은 6화면 ─────────────────────────
    if want('pc-1920'):
        ERRS.clear(); HERR.clear()
        ctx, pg = new_ctx(br, 1920, 1080)
        seed(pg)
        pg.goto(BASE + 'index.html?lang=ko&admin=1&' + Q[1:], wait_until='load')
        pg.wait_for_timeout(2600)
        a, fw, fh = frame_ok(pg, 1920, 1080, 'D', splash=True)
        shot(pg, 'v171-pc-1920-title')
        pg.evaluate("()=>window.__DS_OPENING_SHOW && window.__DS_OPENING_SHOW()")
        pg.wait_for_timeout(900)
        op = rect_of(pg, '#opening')
        ck(bool(op) and op['disp'] == 'flex' and inside(op, a, 1.0), 'D7 1920 오프닝이 프레임 사각형', op)
        shot(pg, 'v171-pc-1920-opening')
        pg.evaluate("()=>window.__DS_OPENING_HIDE && window.__DS_OPENING_HIDE()")
        pg.wait_for_timeout(700)
        if pg.query_selector('#title-start'):
            pg.click('#title-start')
            pg.wait_for_timeout(2000)
        close_sec(pg); dismiss(pg); close_sec(pg)
        pg.wait_for_timeout(700)
        shot(pg, 'v171-pc-1920-lobby')
        overflow_check(pg, a, 'D-lobby')
        for tab, nm in (('squad', 'squad'), ('shop', 'market')):
            pg.click('[data-act="tab"][data-tab="%s"]' % tab)
            pg.wait_for_timeout(1400)
            shot(pg, 'v171-pc-1920-' + nm)
            overflow_check(pg, a, 'D-' + tab)
        pg.click('[data-act="tab"][data-tab="home"]')
        pg.wait_for_timeout(900)
        close_sec(pg); dismiss(pg)
        kickoff(pg)
        sim, st, rtxt, half100 = play_90(pg, 'v171-pc-1920-match')
        ck(bool(sim) and sim.get('phase') == 'ended' and float(sim.get('clock', 0)) >= 90,
           'D8 1920 90분 완주', {'sim': sim})
        ck('결과' in rtxt, 'D9 1920 결과서 표시', rtxt[:70])
        shot(pg, 'v171-pc-1920-result')
        nan = nan_check(pg)
        ck(not nan, 'D10 1920 화면·세이브 NaN 0', nan)
        ck(not ERRS, 'D11 1920 콘솔 오류 0', ' | '.join(ERRS[:2]))
        ck(not HERR, 'D12 1920 HTTP 4xx/404 0', ' | '.join(HERR[:2]))
        ctx.close()

    # ── E. PC 1280×1080 (세로로 긴 창) ───────────────────────
    if want('pc-1080'):
        ERRS.clear(); HERR.clear()
        ctx, pg = new_ctx(br, 1280, 1080)
        seed(pg)
        pg.goto(BASE + 'index.html?lang=ko&' + Q[1:], wait_until='load')
        pg.wait_for_timeout(2400)
        frame_ok(pg, 1280, 1080, 'E', splash=True)
        ck(not ERRS, 'E4 콘솔 오류 0', ' | '.join(ERRS[:2]))
        ctx.close()

    # ── F. PC 오프닝 4컷 ─────────────────────────────────────
    if want('pc-open'):
        ERRS.clear(); HERR.clear()
        ctx, pg = new_ctx(br, 1280, 720)
        seed(pg)
        pg.goto(BASE + 'index.html?lang=ko&' + Q[1:], wait_until='load')
        pg.wait_for_timeout(2400)
        app = rect_of(pg, '#app')
        pg.evaluate("()=>window.__DS_OPENING_SHOW && window.__DS_OPENING_SHOW()")
        pg.wait_for_timeout(900)
        op = rect_of(pg, '#opening')
        ck(bool(op) and op['disp'] == 'flex', 'F1 오프닝 열림', op and op['disp'])
        ck(bool(op) and abs(op['x'] - app['x']) <= 1 and abs(op['y'] - app['y']) <= 1
           and abs(op['w'] - app['w']) <= 1 and abs(op['h'] - app['h']) <= 1,
           'F2 오프닝이 #app 과 같은 사각형', op)
        ck(bool(op) and op['radius'] != '0px' and op['ov'] == 'hidden', 'F3 오프닝 둥근 모서리 + 잘림', op and (op['radius'], op['ov']))
        st1 = pg.evaluate("()=>window.__DS_OPENING_STATE")
        shot(pg, 'v171-pc-1280-opening-1')
        steps = [st1]
        for i in range(3):
            b = pg.query_selector('#op-next')
            if not b or not b.is_visible():
                break
            b.click()
            pg.wait_for_timeout(700)
            steps.append(pg.evaluate("()=>window.__DS_OPENING_STATE"))
        shot(pg, 'v171-pc-1280-opening-4')
        ck(steps[0] == 'shown:1' and steps[-1] == 'shown:4', 'F4 4컷 진행 1→4', steps)
        nb = pg.query_selector('#op-next')
        ck(bool(nb) and inside(rect_of(pg, '#op-next'), app), 'F5 [다음] 버튼 프레임 안', rect_of(pg, '#op-next'))
        sk = pg.query_selector('#op-skip')
        if sk and sk.is_visible():
            sk.click()
            pg.wait_for_timeout(800)
        ck(pg.evaluate("()=>window.__DS_OPENING_STATE") == 'hidden', 'F6 [건너뛰기] → 오프닝 닫힘', '')
        ck(not ERRS, 'F7 콘솔 오류 0', ' | '.join(ERRS[:2]))
        ctx.close()

    # ── G. PC 로비 · 마이팀 · 이적시장 ───────────────────────
    if want('pc-views'):
        ERRS.clear(); HERR.clear()
        ctx, pg = new_ctx(br, 1280, 720)
        seed(pg)
        to_lobby(pg)
        app = rect_of(pg, '#app')
        shot(pg, 'v171-pc-1280-lobby')
        overflow_check(pg, app, 'G-lobby')
        for tab, nm, cap in (('squad', 'squad', '마이팀'), ('shop', 'market', '이적시장')):
            pg.click('[data-act="tab"][data-tab="%s"]' % tab)
            pg.wait_for_timeout(1400)
            shot(pg, 'v171-pc-1280-' + nm)
            overflow_check(pg, app, 'G-' + tab)
            if tab == 'shop':
                cp = rect_of(pg, '.cp-wrap')
                ck(bool(cp) and inside(cp, app), 'G6 건물 허브(.cp-wrap)가 프레임 안', '%s / frame %s' % (cp and cp['h'], app['h']))
        ck(not ERRS, 'G7 콘솔 오류 0', ' | '.join(ERRS[:2]))
        ck(not HERR, 'G8 HTTP 4xx/404 0', ' | '.join(HERR[:2]))
        ctx.close()

    # ── H. PC 모달 · 시트 · 전면 레이어 ──────────────────────
    if want('pc-modal'):
        ERRS.clear(); HERR.clear()
        ctx, pg = new_ctx(br, 1280, 720)
        seed(pg)
        to_lobby(pg)
        app = rect_of(pg, '#app')
        # ⓿ #app 안 absolute 레이어(모달·오버레이·컷인·토스트)는 프레임에 잘린다
        lay = pg.evaluate("""()=>{const ids=['modal','m-overlay','m-cutin','toast']; const out={};
            for(const id of ids){const e=document.getElementById(id); if(!e){out[id]='none'; continue;}
              const cs=getComputedStyle(e); out[id]={pos:cs.position, parent:(e.parentElement&&e.parentElement.id)||null};}
            return out;}""")
        ck(all(v != 'none' and v['pos'] == 'absolute' and v['parent'] == 'app' for v in lay.values()),
           'H0 #modal·#m-overlay·#m-cutin·#toast = #app 안 absolute(프레임에 잘림)', lay)
        # 토스트 — 관리자 칩을 눌러 띄운 뒤 프레임 안인지
        sb = pg.query_selector('#app [data-act="snd"]')
        if sb:
            sb.click()
            pg.wait_for_timeout(450)
        tt = rect_of(pg, '#toast')
        ttext = pg.evaluate("()=>{const t=document.getElementById('toast'); return t?(t.innerText||'').trim():'';}")
        ck(bool(sb) and bool(tt) and ('소리' in ttext) and inside(tt, app),
           'H1 토스트(소리 켜기/끄기)가 프레임 안', {'rect': tt, 'text': ttext})
        shot(pg, 'v171-pc-1280-toast')
        # ① #modal 비서 시트 — 프레임 안에 뜬다
        pg.evaluate("()=>{try{DS.game.secretary.open();}catch(e){}}")
        pg.wait_for_timeout(900)
        ms = rect_of(pg, '#modal .sheet')
        ck(bool(ms) and inside(ms, app), 'H2 비서 시트(#modal)가 프레임 안', ms)
        shot(pg, 'v171-pc-1280-secretary')
        dismiss(pg)
        pg.wait_for_timeout(600)
        # ② 비서 전신 오버레이(#m-sec, 원래 position:fixed)
        pg.evaluate("()=>{try{DS.game.secretary.tut(0);}catch(e){}}")
        pg.wait_for_timeout(900)
        sec = rect_of(pg, '#m-sec')
        ck(bool(sec) and sec['disp'] != 'none' and inside(sec, app, 1.0) and abs(sec['w'] - app['w']) <= 1,
           'H3 비서 전신(#m-sec)이 프레임 사각형', sec)
        if sec:
            sh = pg.evaluate("()=>{const e=document.querySelector('#m-sec .sec-panel'); if(!e) return null; const r=e.getBoundingClientRect(); const m=document.getElementById('m-sec').getBoundingClientRect(); return {ok:r.top>=m.top-1&&r.bottom<=m.bottom+1&&r.right<=m.right+1, x:Math.round(r.x-m.x), y:Math.round(r.y-m.y), w:Math.round(r.width), h:Math.round(r.height)};}")
            ck(bool(sh) and sh['ok'], 'H4 비서 패널이 프레임 안', sh)
        shot(pg, 'v171-pc-1280-msec')
        close_sec(pg)
        pg.wait_for_timeout(700)
        # ② 상점(#m-iap, 원래 position:fixed)
        pg.evaluate("()=>{try{DS.IAP.open('gold');}catch(e){}}")
        pg.wait_for_timeout(900)
        iap = rect_of(pg, '#m-iap')
        ck(bool(iap) and iap['disp'] != 'none' and inside(iap, app, 1.0) and abs(iap['w'] - app['w']) <= 1,
           'H5 상점(#m-iap)이 프레임 사각형', iap)
        pn = pg.evaluate("()=>{const e=document.querySelector('#m-iap .iap-panel'); if(!e) return null; const r=e.getBoundingClientRect(); const m=document.getElementById('app').getBoundingClientRect(); return {ok:r.top>=m.top-1&&r.bottom<=m.bottom+1&&r.left>=m.left-1&&r.right<=m.right+1, w:Math.round(r.width), h:Math.round(r.height)};}")
        ck(bool(pn) and pn['ok'], 'H6 상점 패널이 프레임 안', pn)
        shot(pg, 'v171-pc-1280-shop-iap')
        pg.evaluate("()=>{try{DS.IAP.close();}catch(e){}}")
        pg.wait_for_timeout(600)
        dismiss(pg)          # 상점을 열며 뜬 안내 모달 정리
        # ③ 언어 시트(#ia-pick, body 에 붙는 position:fixed)
        pg.click('#app .tb-lang')
        pg.wait_for_timeout(800)
        ia = rect_of(pg, '#ia-pick')
        ck(bool(ia) and inside(ia, app, 1.0), 'H7 언어 시트(#ia-pick)가 프레임 안', ia)
        sh2 = pg.evaluate("()=>{const e=document.querySelector('#ia-pick .ia-sheet'); if(!e) return null; const r=e.getBoundingClientRect(); const m=document.getElementById('app').getBoundingClientRect(); return {ok:r.top>=m.top-1&&r.bottom<=m.bottom+1&&r.left>=m.left-1&&r.right<=m.right+1, h:Math.round(r.height)};}")
        ck(bool(sh2) and sh2['ok'], 'H8 언어 시트 내용이 프레임 안', sh2)
        shot(pg, 'v171-pc-1280-lang')
        c = pg.query_selector('#ia-close')
        if c:
            c.click()
            pg.wait_for_timeout(500)
        # ④ 경기 나가기 확인(#m-exit, body 에 붙는 position:fixed)
        kickoff(pg)
        ex = pg.query_selector('[data-act="exitmatch"]')
        if ex:
            ex.click()
            pg.wait_for_timeout(800)
        mx = rect_of(pg, '#m-exit')
        ck(bool(mx) and mx['disp'] != 'none' and inside(mx, app, 1.0) and abs(mx['w'] - app['w']) <= 1,
           'H9 경기 나가기(#m-exit)가 프레임 사각형', mx)
        sh3 = pg.evaluate("()=>{const e=document.querySelector('#m-exit .m-exit-panel'); if(!e) return null; const r=e.getBoundingClientRect(); const m=document.getElementById('app').getBoundingClientRect(); return {ok:r.top>=m.top-1&&r.bottom<=m.bottom+1&&r.left>=m.left-1&&r.right<=m.right+1};}")
        ck(bool(sh3) and sh3['ok'], 'H10 나가기 확인 패널이 프레임 안', sh3)
        shot(pg, 'v171-pc-1280-exit')
        st = pg.query_selector('[data-act="mexitstay"]')
        if st:
            st.click()
            pg.wait_for_timeout(600)
        ck(not ERRS, 'H11 콘솔 오류 0', ' | '.join(ERRS[:2]))
        ck(not HERR, 'H12 HTTP 4xx/404 0', ' | '.join(HERR[:2]))
        ctx.close()

    # ── I. PC 90분 완주 + PK 무대 ────────────────────────────
    if want('pc-match'):
        ERRS.clear(); HERR.clear()
        ctx, pg = new_ctx(br, 1280, 720)
        seed(pg)
        # PK '직접 차기'는 관리자 모드에서 자동 처리되므로 이 구간은 일반 모드로 연다
        to_lobby(pg)  # 관리자 모드로 먼저 정리(튜토리얼·비서)
        pg.goto(BASE + 'index.html?lang=ko&' + Q[1:], wait_until='load')
        pg.wait_for_timeout(2400)
        if pg.query_selector('#title-start'):
            pg.click('#title-start')
            pg.wait_for_timeout(2000)
        close_sec(pg); dismiss(pg); close_sec(pg)
        pg.wait_for_timeout(700)
        app = rect_of(pg, '#app')
        kickoff(pg)
        ck(pg.evaluate("()=>{try{return DS.Match.qaInfo().phase;}catch(e){return 'err';}}") == 'play', 'I1 킥오프 → 경기 진행', '')
        # PK 직접 차기 — 박스 안 반칙으로 무대를 연다(일반 모드에서만 직접 차기)
        r1 = pg.evaluate("()=>{try{return DS.Match.qaFoulAt('home',50,6);}catch(e){return {err:String(e)};}}")
        ck(bool(r1) and r1.get('sp') and r1['sp'].get('type') == 'pk' and r1.get('pkDelta') == 1,
           'I2 박스 안 반칙 → PK 판정', json.dumps(r1, ensure_ascii=False)[:180])
        pks = None
        for _ in range(6):
            pg.evaluate("()=>{try{DS.Match.qaStep(90);}catch(e){}}")
            pg.wait_for_timeout(500)
            pks = pg.evaluate("()=>{try{return DS.Match.pkState();}catch(e){return {err:String(e)};}}")
            if pks and pks.get('on'):
                break
        ck(bool(pks) and pks.get('on') and pks.get('mode') == 'match', 'I3 PK 직접 차기 무대 열림', pks)
        pk = pg.evaluate("""()=>{const h=document.querySelector('.m-pk'); if(!h) return null;
            const r=h.getBoundingClientRect(); const a=document.getElementById('app').getBoundingClientRect();
            const cs=getComputedStyle(h);
            return {disp:cs.display, x:Math.round(r.x), y:Math.round(r.y), w:Math.round(r.width), h:Math.round(r.height),
                    ok:r.left>=a.left-1 && r.top>=a.top-1 && r.right<=a.right+1 && r.bottom<=a.bottom+1};}""")
        ck(bool(pk) and pk['disp'] != 'none' and pk['ok'], 'I4 PK 무대가 프레임 안', pk)
        shot(pg, 'v171-pc-1280-pk')
        pg.evaluate("()=>{try{DS.Match.pkAuto();}catch(e){}}")
        pg.wait_for_timeout(1500)
        pg.evaluate("()=>{try{DS.Match.pkClose();}catch(e){}}")
        pg.wait_for_timeout(700)
        # 90분 완주
        sim, st, rtxt, half90 = play_90(pg, 'v171-pc-1280-match')
        ck(half90, 'I5a 하프타임 추천서 [그대로 후반 시작] 클릭', half90)
        ck(bool(sim) and sim.get('phase') == 'ended' and float(sim.get('clock', 0)) >= 90,
           'I5 90분 완주(엔진 종료 · 시계 90분)', {'sim': sim, 'after': st})
        ck('결과' in rtxt, 'I6 결과서 표시', rtxt[:80])
        shot(pg, 'v171-pc-1280-result')
        md = rect_of(pg, '#modal .sheet')
        ck(bool(md) and inside(md, app), 'I7 결과서가 프레임 안', md)
        ovl = pg.evaluate("""()=>{const o=document.getElementById('m-overlay'); const p=document.querySelector('.adv-panel');
            const on=!!(o&&o.className.indexOf('on')>=0);
            return {overlayOn:on, panelInDom:!!p, panelVisible:!!(on&&p&&p.getClientRects().length) };}""")
        ck(not ovl['panelVisible'], 'I8 결과서 위에 하프타임 추천서가 덮여 있지 않음', ovl)
        nan = nan_check(pg)
        ck(not nan, 'I9 화면·세이브 NaN 0', nan)
        ck(not ERRS, 'I10 콘솔 오류 0', ' | '.join(ERRS[:2]))
        ck(not HERR, 'I11 HTTP 4xx/404 0', ' | '.join(HERR[:2]))
        ctx.close()

    # ── J. 모바일 가로 844×390 · 740×360 — 프레임 미적용 ─────
    if want('mobile'):
        for (w, h, tag) in [(844, 390, '844'), (740, 360, '740')]:
            ERRS.clear(); HERR.clear()
            ctx, pg = new_ctx(br, w, h)
            seed(pg)
            pg.goto(BASE + 'index.html?lang=ko&admin=1&' + Q[1:], wait_until='load')
            pg.wait_for_timeout(2400)
            a = rect_of(pg, '#app')
            ck(bool(a) and abs(a['w'] - w) <= 1 and abs(a['h'] - h) <= 1,
               'J%s-1 #app 이 화면을 꽉 채운다(프레임 미적용)' % tag, a)
            ck(bool(a) and a['radius'] == '0px', 'J%s-2 둥근 모서리 0(모바일 그대로)' % tag, a and a['radius'])
            ck(pg.evaluate("()=>getComputedStyle(document.body).alignItems") != 'center',
               'J%s-2b v171 프레임 규칙 미적용(body align-items)' % tag, pg.evaluate("()=>getComputedStyle(document.body).alignItems"))
            s = rect_of(pg, '#title-splash')
            ck(bool(s) and abs(s['w'] - w) <= 1 and abs(s['h'] - h) <= 1, 'J%s-3 타이틀이 화면 전체' % tag, s)
            shot(pg, 'v171-mobile-%s-title' % tag)
            pg.click('#title-start')
            pg.wait_for_timeout(2000)
            close_sec(pg); dismiss(pg); close_sec(pg)
            pg.wait_for_timeout(700)
            shot(pg, 'v171-mobile-%s-lobby' % tag)
            if tag == '844':
                sm = rect_of(pg, '#title-more')
                ck(bool(sm) and sm['y'] + sm['h'] <= h, 'J844-4 배너가 화면 안', sm)
            kickoff(pg)
            sim, st, rtxt, half_m = play_90(pg, 'v171-mobile-%s-match' % tag)
            ck(bool(sim) and sim.get('phase') == 'ended' and float(sim.get('clock', 0)) >= 90,
               'J%s-5 90분 완주' % tag, {'sim': sim})
            ck('결과' in rtxt, 'J%s-6 결과서 표시' % tag, rtxt[:70])
            ck(not ERRS, 'J%s-7 콘솔 오류 0' % tag, ' | '.join(ERRS[:2]))
            ck(not [x for x in HERR if 'favicon' not in x], 'J%s-8 HTTP 4xx/404 0' % tag, ' | '.join(HERR[:2]))
            ctx.close()

    # ── K. 폰 가로 915×412 — 프레임 미적용 ───────────────────
    if want('phone'):
        ERRS.clear(); HERR.clear()
        ctx, pg = new_ctx(br, 915, 412)
        seed(pg)
        pg.goto(BASE + 'index.html?lang=ko&' + Q[1:], wait_until='load')
        pg.wait_for_timeout(2400)
        a = rect_of(pg, '#app')
        s = rect_of(pg, '#title-splash')
        ck(bool(a) and abs(a['w'] - 915) <= 1 and abs(a['h'] - 412) <= 1 and a['radius'] == '0px',
           'K1 915×412 — 프레임 미적용(꽉 찬 화면)', a)
        ck(bool(s) and abs(s['w'] - 915) <= 1 and abs(s['h'] - 412) <= 1, 'K2 915×412 타이틀 화면 전체', s)
        shot(pg, 'v171-mobile-915-title')
        ck(not ERRS, 'K3 콘솔 오류 0', ' | '.join(ERRS[:2]))
        ctx.close()

    # ── L. 세로 390×844 — 회전 안내 ──────────────────────────
    if want('portrait'):
        ERRS.clear(); HERR.clear()
        ctx, pg = new_ctx(br, 390, 844)
        seed(pg)
        pg.goto(BASE + 'index.html?lang=ko&' + Q[1:], wait_until='load')
        pg.wait_for_timeout(2400)
        rot = pg.evaluate("()=>{const r=document.getElementById('rotate'); return r?getComputedStyle(r).display:'none';}")
        ck(rot == 'flex', 'L1 390×844 — 가로 전환 안내 표시', rot)
        shot(pg, 'v171-mobile-390x844-rotate')
        a = rect_of(pg, '#app')
        ck(bool(a) and abs(a['w'] - 390) <= 1 and abs(a['h'] - 844) <= 1, 'L2 390×844 — #app 화면 전체(프레임 미적용)', a)
        ck(not ERRS, 'L3 콘솔 오류 0', ' | '.join(ERRS[:2]))
        ctx.close()

    br.close()

# ── 요약 ──────────────────────────────────────────────────
bad = [r for r in RES if not r[1]]
print('\n== v171 check: %d PASS / %d FAIL ==' % (len(RES) - len(bad), len(bad)))
for r in bad:
    print('   FAIL', r[0], r[2][:200])
sys.exit(0 if not bad else 1)
