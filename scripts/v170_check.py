#!/usr/bin/env python3
"""v170 검수 — 844×390 실제 클릭(콘솔·HTTP 오류 수집).

  A ver   — index.html 쿼리 ?v=170&b=201 · sw CACHE dot-soccer-v170-20261213-1 · manifest start_url · css/v170.css
  B title — 메인 타이틀 '게임 시작' 리본 아래 다른 작품 1줄 배너:
            844×390 · 740×360 에서 리본(시작 버튼) 사각형과 겹침 0, 링크 2개(href/target/rel),
            링크를 눌러도 게임이 시작되지 않고(전파 차단), 화면 아무 곳/리본을 누르면 시작
  C match — 관리자 스킵으로 실제 경기를 끝까지 돌려 '승리' 결과서에만 [결과 공유하기]가 붙고,
            누르면 Web Share 가 없으니 클립보드 복사 + '공유 문구가 복사되었습니다!' 토스트,
            복사된 문구가 [우리 팀명/상대 팀명/점수/링크] 규격인지 확인. 무승부·패배 결과서에는 0개.
  D season— 압도적 전력으로 38라운드를 시뮬해 '2부 우승+승격' 시즌 → 시상식·결산 하단에 [결과 공유하기],
            누르면 '2부 리그 우승' 문구가 복사된다.
  E i18n  — 영어 화면: 배너 문구·공유 버튼·공유 문구가 영어(로마자 잔재 0)
  F vert  — 390×844 세로형: 가로 전환 안내가 덮고 콘솔 오류 0

  python3 scripts/v170_check.py
  DS_ONLY=ver,title python3 scripts/v170_check.py
"""
import os, sys, json, copy, functools, http.server, socketserver, threading, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/localdeb/root/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9571'))
ONLY = [s for s in os.environ.get('DS_ONLY', '').split(',') if s]
OUT = os.environ.get('OUT', '/workspace/downloads/v170')
os.makedirs(OUT, exist_ok=True)
BASE = 'http://127.0.0.1:%d/' % PORT
Q = '?v=170&b=201'
SHARE_URL = 'https://hojin8811-dev.github.io/Dot-soccer/'
RES, ERRS, HERR = [], [], []


def want(sec):
    return (not ONLY) or (sec in ONLY)


def ck(ok, name, detail=''):
    RES.append((name, bool(ok), str(detail)))
    print(('PASS ' if ok else 'FAIL ') + name + (('  [' + str(detail)[:280] + ']') if detail != '' else ''), flush=True)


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
            if r.status >= 400:
                HERR.append('%s %s' % (r.status, r.url))
        except Exception:
            pass
    pg.on('response', _resp)

    def _con(m):
        if m.type != 'error':
            return
        t = m.text[:200]
        if 'Failed to load resource' in t or 'favicon' in t:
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
    ctx = b.new_context(viewport={'width': w, 'height': h}, locale='ko-KR' if lang == 'ko' else 'en-US',
                        permissions=['clipboard-read', 'clipboard-write'])
    pg = ctx.new_page()
    hook(pg)
    return ctx, pg


BASE_SAVE = json.loads(json.load(open('/workspace/ds-v167-work/v167-save.json', encoding='utf-8'))['dot-soccer-v3-save'])


def make_save(boost=False):
    s = copy.deepcopy(BASE_SAVE)
    s['division'] = 2
    s['startFix'] = 102
    s['totals']['matches'] = 1
    s['transfer'] = {'season': -1, 'round': -1, 'listings': [], 'myListings': [], 'sold': 0, 'bought': 0}
    for f in ('found', 'country', 'mgrPick', 'draft'):
        s.setdefault('secretary', {})[f] = True
    s['openLegend'] = {'seen': True, 'got': True, 'pic': 11, 'name': ''}
    sq = copy.deepcopy(s['squad'][:18])
    if boost:
        for p in sq:
            p['s'] = 10
            p['t'] = 10
            p['p'] = 10
            p['level'] = 40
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


def seed(pg, s, extra=None):
    d = {'dot-soccer-v3-save': json.dumps(s, ensure_ascii=False), 'dot-soccer-lang': 'ko',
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
                pg.wait_for_timeout(350)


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
                pg.wait_for_timeout(420)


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


def modal_on(pg):
    return pg.evaluate("()=>{const m=document.getElementById('modal'); return !!(m&&m.className.indexOf('on')>=0);}")


def modal_text(pg):
    return pg.evaluate("()=>{const m=document.getElementById('modal'); return m?m.innerText.replace(/\\s+/g,' '):'';}")


def rect_of(pg, sel):
    return pg.evaluate("""(sel)=>{const e=document.querySelector(sel); if(!e) return null;
      const r=e.getBoundingClientRect(); return {x:r.x,y:r.y,w:r.width,h:r.height};}""", sel)


def overlap(a, b):
    if not a or not b:
        return 0
    ox = min(a['x'] + a['w'], b['x'] + b['w']) - max(a['x'], b['x'])
    oy = min(a['y'] + a['h'], b['y'] + b['h']) - max(a['y'], b['y'])
    if ox <= 0 or oy <= 0:
        return 0
    return round(ox * oy, 1)


def clip_text(pg):
    try:
        return pg.evaluate("()=>navigator.clipboard.readText()")
    except Exception as e:
        return 'ERR:' + str(e)[:80]


def toast_text(pg):
    return pg.evaluate("()=>{const t=document.getElementById('toast'); return t?t.innerText.replace(/\\s+/g,' '):'';}")


def play_skip(pg, n=1):
    """관리자 스킵으로 90분 경기를 즉시 결산 → 결과서가 열린다(showReport 는 data-report=1)."""
    for _ in range(n):
        b = pg.query_selector('[data-act="adminskip"]')
        if not b:
            return False
        b.click()
        t0 = time.time()
        while time.time() - t0 < 40:
            pg.wait_for_timeout(400)
            if pg.evaluate("()=>{const m=document.getElementById('modal'); return !!(m&&m.className.indexOf('on')>=0&&m.getAttribute('data-report')==='1');}"):
                return True
        return False
    return True


# ═══════════════════════════ 실행 ═══════════════════════════
with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--no-sandbox'])

    # ── A. 버전·캐시 ──────────────────────────────────────────
    if want('ver'):
        idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
        sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
        man = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
        ck(idx.count('?v=170&b=201') >= 240, 'A1 index.html 쿼리 ?v=170&b=201', idx.count('?v=170&b=201'))
        ck('?v=169&b=200' not in idx, 'A2 옛 쿼리 b=200 잔재 0', idx.count('?v=169&b=200'))
        ck("CACHE = 'dot-soccer-v170-20261213-1'" in sw, 'A3 sw CACHE v170', '')
        ck("'./css/v170.css?v=170&b=201'" in sw and "'./js/i18n/v170-en.js?v=170&b=201'" in sw, 'A4 sw 프리캐시 v170 css·사전', '')
        ck('?v=170&b=201' in man, 'A5 manifest start_url', '')
        ck(os.path.exists(os.path.join(REPO, 'css/v170.css')), 'A6 css/v170.css 존재', '')
        ck(all(os.path.exists(os.path.join(REPO, 'js/i18n/v170-%s.js' % l)) for l in ('en', 'ja', 'zhtw', 'vi', 'es', 'pt')),
           'A7 js/i18n/v170-*.js 6개', '')

    # ── B. 타이틀 교차 홍보 배너 ──────────────────────────────
    if want('title'):
        ERRS.clear(); HERR.clear()
        for (w, h, tag) in [(844, 390, 'land'), (740, 360, 'small')]:
            ctx, pg = new_ctx(br, w, h)
            seed(pg, make_save())
            pg.goto(BASE + 'index.html?lang=ko&' + Q[1:], wait_until='load')
            pg.wait_for_timeout(2600)
            sm = rect_of(pg, '#title-more')
            st = rect_of(pg, '#title-start')
            ck(bool(sm), 'B1-%s 배너 존재(%d×%d)' % (tag, w, h), sm)
            ck(overlap(sm, st) == 0, 'B2-%s 시작 리본과 겹침 0' % tag, 'overlap=%s' % overlap(sm, st))
            ck(bool(sm) and sm['y'] >= st['y'] + st['h'] - 0.5, 'B3-%s 배너가 리본 아래' % tag,
               'strip y=%.1f / 리본 bottom=%.1f / 화면 %d' % (sm['y'] if sm else -1, (st['y'] + st['h']) if st else -1, h))
            ck(bool(sm) and sm['y'] + sm['h'] <= h, 'B4-%s 화면 밖 잘림 0' % tag, '')
            links = pg.evaluate("""()=>[...document.querySelectorAll('#title-more .ts-more-a')].map(a=>({
                t:a.innerText.trim(), href:a.getAttribute('href'), target:a.getAttribute('target'),
                rel:a.getAttribute('rel'), w:Math.round(a.getBoundingClientRect().width)}))""")
            ck(len(links) == 2, 'B5-%s 링크 2개' % tag, links)
            ck(any('samgukji-jojo1' in l['href'] for l in links) and any('Dot-baseball' in l['href'] for l in links),
               'B6-%s 두 링크 주소' % tag, [l['href'] for l in links])
            ck(all(l['target'] == '_blank' and 'noopener' in (l['rel'] or '') for l in links),
               'B7-%s 새 창 + noopener' % tag, [(l['target'], l['rel']) for l in links])
            # 한 줄 유지(링크가 두 줄로 접히지 않음)
            ck(pg.evaluate("""()=>{const es=[...document.querySelectorAll('#title-more .ts-more-a')];
                if(es.length<2) return false; const a=es[0].getBoundingClientRect(), b=es[1].getBoundingClientRect();
                return Math.abs(a.top-b.top) < 3 && b.left > a.right - 1;}"""),
               'B8-%s 링크 한 줄(줄바꿈 없음)' % tag, '')
            if tag == 'land':
                ck('같은 개발자의 다른 작품도 해보세요' in hud(pg), 'B9 안내 문구', '')
                # 링크 클릭은 게임 시작으로 새지 않는다
                pg.evaluate("()=>{const a=document.querySelector('#title-more .ts-more-a'); a.addEventListener('click',e=>e.preventDefault()); a.click();}")
                pg.wait_for_timeout(300)
                ck(pg.evaluate("()=>window.__DS_TITLE_STATE") == 'shown', 'B10 링크 클릭 → 타이틀 유지(시작 안 됨)', '')
                shot(pg, 'v170-01-title-more')
                # 이제 실제로 시작
                pg.click('#title-start')
                pg.wait_for_timeout(1800)
                ck(pg.evaluate("()=>window.__DS_TITLE_STATE") == 'hidden', 'B11 [게임 시작] → 로비 진입', '')
            ck(not ERRS, 'B12-%s 콘솔 오류 0' % tag, ' | '.join(ERRS[:2]))
            ck(not [x for x in HERR if 'favicon' not in x], 'B13-%s HTTP 4xx/404 0' % tag, ' | '.join(HERR[:2]))
            ctx.close()

    # ── C. 경기 결과서 [결과 공유하기] ────────────────────────
    if want('match'):
        ERRS.clear(); HERR.clear()
        ctx, pg = new_ctx(br)
        seed(pg, make_save())
        to_lobby(pg)
        got_win = got_other = False
        for i in range(8):
            if not play_skip(pg):
                break
            txt = modal_text(pg)
            has = pg.evaluate("()=>!!document.querySelector('#modal [data-act=\\\"share\\\"][data-kind=\\\"match\\\"]')")
            res = pg.evaluate("()=>{const r=DS.game.state().lastReport; return r&&r.cond?r.cond.result:'';}")
            if res == 'W':
                got_win = True
                ck(has, 'C1 승리 결과서에 [결과 공유하기]', txt[:60])
                s = pg.evaluate("""()=>{const b=document.querySelector('#modal [data-act=\\\"share\\\"][data-kind=\\\"match\\\"]');
                    const r=b.getBoundingClientRect(); const f=b.parentNode.getBoundingClientRect();
                    return {t:b.innerText.trim(), x:Math.round(r.x), right:Math.round(r.right), fy:Math.round(f.y),
                            fh:Math.round(f.h), ok:r.top>=f.top-1 && r.bottom<=f.bottom+1};}""")
                ck('결과 공유하기' in s['t'], 'C2 버튼 라벨', s['t'])
                ck(s['ok'], 'C3 버튼이 하단 줄 안에(잘림 0)', s)
                shot(pg, 'v170-02-win-report')
                rep = pg.evaluate("()=>{const r=DS.game.state().lastReport; return {g:r.homeScore,a:r.awayScore,opp:r.awayName,kind:r.kind};}")
                pg.evaluate("()=>navigator.clipboard.writeText('')")
                pg.click('#modal [data-act="share"][data-kind="match"]')
                pg.wait_for_timeout(900)
                tt = toast_text(pg)
                ct = clip_text(pg)
                ck('공유 문구가 복사되었습니다' in tt, 'C4 복사 토스트', tt[:80])
                ck(SHARE_URL in ct and '감독 도전하기' in ct, 'C5 클립보드 = 공유 문구 + 링크', ct[:160])
                ck(('꺾었습니다' in ct) and (str(rep['g']) + ':' + str(rep['a']) in ct), 'C6 점수 규격', ct[:120])
                # 구단명이 기본값(꼬마일레븐 FC)이면 같은 이름을 두 번 쓰지 않는다
                ck(ct.count('꼬마일레븐 FC') == 1, 'C7 기본 구단명 중복 0', ct[:120])
                # 점수 뒤 조사 — 2:0 → '으로' (0=영) / 2:2 → '로'
                lastd = str(rep['a'])[-1]
                ck(('으로' if lastd in '013678' else '로') in ct[:60], 'C8 점수 뒤 조사(으로/로)', ct[:60])
                print('   SHARE TEXT:', ct)
                shot(pg, 'v170-03-win-share-toast')
                # 다른 경기(무·패) 결과서에는 버튼이 없다 — 다음 스킵에서 확인
            else:
                got_other = True
                ck(not has, 'C9 무승부/패배(%s) 결과서에는 공유 버튼 0' % res, txt[:50])
            # 결과서 닫기 → 로비
            btn = pg.query_selector('#modal [data-act="closemodal"]')
            if btn:
                btn.click()
                pg.wait_for_timeout(900)
            close_sec(pg)
            dismiss(pg)
            close_sec(pg)
            if got_win and got_other:
                break
            if pg.evaluate("()=>DS.game.state().seasonOver"):
                break
        ck(got_win, 'C10 실제 승리 결과서 확보', '')
        # ── C-보강: 구단명을 직접 지은 경우 '…{club} 감독으로 …' 문형 ──
        ctx.close()
        ctx, pg = new_ctx(br)
        s2 = make_save()
        s2['club']['name'] = '강준호 FC'
        seed(pg, s2)
        to_lobby(pg)
        for i in range(8):
            if not play_skip(pg):
                break
            if pg.evaluate("()=>{const r=DS.game.state().lastReport; return !!(r&&r.cond&&r.cond.result==='W');}"):
                pg.evaluate("()=>navigator.clipboard.writeText('')")
                pg.click('#modal [data-act="share"][data-kind="match"]')
                pg.wait_for_timeout(900)
                ct = clip_text(pg)
                ck('강준호 FC 감독으로' in ct, 'C11 직접 지은 구단명이 들어간 문형', ct[:110])
                print('   SHARE TEXT(직접 지은 이름):', ct)
                break
            btn = pg.query_selector('#modal [data-act="closemodal"]')
            if btn:
                btn.click()
                pg.wait_for_timeout(800)
            close_sec(pg); dismiss(pg); close_sec(pg)
        ck(not ERRS, 'C12 콘솔 오류 0', ' | '.join(ERRS[:2]))
        ck(not [x for x in HERR if 'favicon' not in x], 'C13 HTTP 4xx/404 0', ' | '.join(HERR[:2]))
        ctx.close()

    # ── C2. Web Share API 경로(정상 · 유저 취소 · 실패 → 클립보드) ──
    if want('webshare'):
        ERRS.clear(); HERR.clear()
        ctx, pg = new_ctx(br)
        seed(pg, make_save())
        to_lobby(pg)
        got = False
        for i in range(8):
            if not play_skip(pg):
                break
            if pg.evaluate("()=>{const r=DS.game.state().lastReport; return !!(r&&r.cond&&r.cond.result==='W');}"):
                got = True
                break
            btn = pg.query_selector('#modal [data-act="closemodal"]')
            if btn:
                btn.click(); pg.wait_for_timeout(800)
            close_sec(pg); dismiss(pg); close_sec(pg)
        ck(got, 'S1 Web Share 검수용 승리 결과서 확보', '')
        # ① 지원됨 — title·text·url 로 호출되고 토스트는 뜨지 않는다
        pg.evaluate("""()=>{ window.__SHARED=[];
            Object.defineProperty(navigator,'share',{configurable:true,value:(d)=>{window.__SHARED.push(d); return Promise.resolve();}}); }""")
        pg.click('#modal [data-act="share"][data-kind="match"]')
        pg.wait_for_timeout(700)
        sh = pg.evaluate("()=>window.__SHARED")
        tt = toast_text(pg)
        ck(len(sh) == 1, 'S2 navigator.share 1회 호출', json.dumps(sh, ensure_ascii=False)[:160])
        ck(sh and 'Dot-soccer' in (sh[0].get('url') or '') and '감독 도전하기' in (sh[0].get('text') or '') and sh[0].get('title'),
           'S3 title·text·url 전달', json.dumps(sh[0], ensure_ascii=False)[:160] if sh else '')
        ck('공유 문구가 복사' not in tt, 'S4 공유 성공 시 복사 토스트 없음', tt[:50])
        # ② 유저 취소(AbortError) — 아무 것도 띄우지 않는다
        pg.evaluate("""()=>{ window.__SHARED=[];
            Object.defineProperty(navigator,'share',{configurable:true,value:()=>Promise.reject(Object.assign(new Error('cancel'),{name:'AbortError'}))}); }""")
        pg.evaluate("()=>{const t=document.getElementById('toast'); if(t) t.innerText='';}")
        pg.click('#modal [data-act="share"][data-kind="match"]')
        pg.wait_for_timeout(700)
        tt = toast_text(pg)
        ck(('복사' not in tt) and not ERRS, 'S5 유저 취소(AbortError) — 토스트·오류 0', (tt or '')[:60])
        # ③ 공유 실패 — 클립보드 복사로 넘어간다
        pg.evaluate("""()=>{ window.__SHARED=[];
            Object.defineProperty(navigator,'share',{configurable:true,value:()=>Promise.reject(new Error('denied'))}); }""")
        pg.evaluate("()=>navigator.clipboard.writeText('')")
        pg.click('#modal [data-act="share"][data-kind="match"]')
        pg.wait_for_timeout(900)
        ck('공유 문구가 복사되었습니다' in toast_text(pg), 'S6 공유 실패 → 클립보드 복사 토스트', toast_text(pg)[:60])
        ck(SHARE_URL in clip_text(pg), 'S7 공유 실패 → 클립보드에 문구', clip_text(pg)[:90])
        ck(not ERRS, 'S8 콘솔 오류 0', ' | '.join(ERRS[:2]))
        ctx.close()

    # ── D. 시즌 승격/우승 시상식·결산 [결과 공유하기] ─────────
    if want('season'):
        ERRS.clear(); HERR.clear()
        ctx, pg = new_ctx(br)
        seed(pg, make_save(boost=True))
        to_lobby(pg)
        pg.evaluate("()=>{const g=DS.game; for(let i=0;i<42;i++){ if(!g.simRound()) break; } g.renderAll(); }")
        pg.wait_for_timeout(1400)
        close_sec(pg); dismiss(pg); close_sec(pg)
        pg.click('[data-act="tab"][data-tab="home"]')
        pg.wait_for_timeout(1000)
        close_sec(pg); dismiss(pg)
        rv = pg.evaluate("()=>{const r=DS.game.state().seasonReview; return r?{rank:r.rank,div:r.division,out:r.outcome}:null;}")
        print('   season review:', rv)
        b = pg.query_selector('[data-act="seasonreview"]')
        if b:
            b.click()
            pg.wait_for_timeout(1500)
        mt = modal_text(pg)
        share = pg.evaluate("()=>!!document.querySelector('#modal [data-act=\\\"share\\\"][data-kind=\\\"season\\\"]')")
        ck(('시상식' in mt), 'D1 시즌 시상식 열림', mt[:70])
        ck(share, 'D2 승격/우승 시상식에 [결과 공유하기]', '')
        if share:
            sb = pg.evaluate("""()=>{const b=document.querySelector('#modal [data-act=\\\"share\\\"][data-kind=\\\"season\\\"]');
                const r=b.getBoundingClientRect(); const f=b.parentNode.getBoundingClientRect();
                return {t:b.innerText.trim(), ok:r.top>=f.top-1 && r.bottom<=f.bottom+1 && r.right<=innerWidth+1};}""")
            ck('결과 공유하기' in sb['t'] and sb['ok'], 'D3 시상식 공유 버튼이 하단 바 안에', sb)
            shot(pg, 'v170-04-ceremony')
            pg.evaluate("()=>navigator.clipboard.writeText('')")
            pg.click('#modal [data-act="share"][data-kind="season"]')
            pg.wait_for_timeout(900)
            ct = clip_text(pg)
            tt = toast_text(pg)
            ck('공유 문구가 복사되었습니다' in tt, 'D4 시상식 복사 토스트', tt[:60])
            ck(('우승' in ct or '승격' in ct) and SHARE_URL in ct, 'D5 시즌 문구(우승/승격 + 링크)', ct[:160])
            ck('달성했습니다' in ct, 'D6 시즌 문구 규격', '')
            print('   SEASON TEXT:', ct)
            shot(pg, 'v170-05-ceremony-toast')
        # 결산 화면 하단 바에도 같은 버튼
        go = pg.query_selector('#modal [data-act="awtoreview"]')
        if go:
            go.click()
            pg.wait_for_timeout(1400)
        rvshare = pg.evaluate("()=>!!document.querySelector('#modal [data-act=\\\"share\\\"][data-kind=\\\"season\\\"]')")
        ck(rvshare, 'D7 구단 결산 하단 바에도 [결과 공유하기]', modal_text(pg)[:60])
        if rvshare:
            box = pg.evaluate("""()=>{const f=document.querySelector('#modal .sheet-foot');
                const bs=[...f.children].map(e=>{const r=e.getBoundingClientRect(); return {t:(e.innerText||'').slice(0,12), x:Math.round(r.x), r:Math.round(r.right), y:Math.round(r.y)};});
                return {box:[Math.round(f.getBoundingClientRect().x),Math.round(f.getBoundingClientRect().right)], items:bs, vw:innerWidth};}""")
            ck(all(i['r'] <= box['vw'] for i in box['items']) and all(i['x'] >= box['box'][0] - 1 for i in box['items']),
               'D8 결산 하단 바 3버튼 화면 안', box)
            shot(pg, 'v170-06-season-review')
        ck(not ERRS, 'D9 콘솔 오류 0', ' | '.join(ERRS[:2]))
        ck(not [x for x in HERR if 'favicon' not in x], 'D10 HTTP 4xx/404 0', ' | '.join(HERR[:2]))
        ctx.close()
        # ── D-반대 사례: 트로피 없는 잔류 시즌에는 공유 버튼이 없어야 한다 ──
        ctx, pg = new_ctx(br)
        seed(pg, make_save())          # 기본 전력(승격 기대 없음)
        to_lobby(pg)
        pg.evaluate("()=>{const g=DS.game; for(let i=0;i<42;i++){ if(!g.simRound()) break; } g.renderAll(); }")
        pg.wait_for_timeout(1200)
        close_sec(pg); dismiss(pg); close_sec(pg)
        pg.click('[data-act="tab"][data-tab="home"]')
        pg.wait_for_timeout(900)
        close_sec(pg); dismiss(pg)
        rv2 = pg.evaluate("()=>{const r=DS.game.state().seasonReview; return r?{rank:r.rank,out:r.outcome}:null;}")
        print('   negative season:', rv2)
        b2 = pg.query_selector('[data-act="seasonreview"]')
        if b2:
            b2.click()
            pg.wait_for_timeout(1500)
        s1 = pg.evaluate("()=>!!document.querySelector('#modal [data-act=\"share\"]')")
        go2 = pg.query_selector('#modal [data-act="awtoreview"]')
        if go2:
            go2.click()
            pg.wait_for_timeout(1400)
        s2 = pg.evaluate("()=>!!document.querySelector('#modal [data-act=\"share\"]')")
        ck((rv2 and (rv2['out'] != '승격' and rv2['rank'] != 1)) and not s1 and not s2,
           'D11 잔류 시즌(트로피 0)에는 시상식·결산 공유 버튼 0', '%s / ceremony=%s review=%s' % (rv2, s1, s2))
        shot(pg, 'v170-21-ceremony-no-share')
        ctx.close()

    # ── E. 영어 화면 ─────────────────────────────────────────
    if want('i18n'):
        ERRS.clear(); HERR.clear()
        ctx, pg = new_ctx(br, lang='en')
        seed(pg, make_save(), {'dot-soccer-lang': 'en'})
        pg.goto(BASE + 'index.html?lang=en&' + Q[1:], wait_until='load')
        pg.wait_for_timeout(2400)
        tb = pg.evaluate("()=>{const e=document.getElementById('title-more'); return e?e.innerText.replace(/\\s+/g,' '):'';}")
        ck('More games from the same developer' in tb, 'E1 영어 배너 문구', tb)
        ck('게' not in tb and '삼국지' not in tb, 'E2 영어 배너에 한글 잔재 0', tb)
        shot(pg, 'v170-07-title-en')
        pg.click('#title-start')
        pg.wait_for_timeout(1800)
        close_sec(pg); dismiss(pg)
        ctx.close()
        # 영어 결과서
        ctx, pg = new_ctx(br, lang='en')
        seed(pg, make_save(), {'dot-soccer-lang': 'en'})
        pg.goto(BASE + 'index.html?lang=en&admin=1&' + Q[1:], wait_until='load')
        pg.wait_for_timeout(2200)
        if pg.query_selector('#title-start'):
            pg.click('#title-start')
            pg.wait_for_timeout(1800)
        close_sec(pg); dismiss(pg); close_sec(pg)
        got = False
        for i in range(8):
            if not play_skip(pg):
                break
            if pg.evaluate("()=>{const r=DS.game.state().lastReport; return !!(r&&r.cond&&r.cond.result==='W');}"):
                got = True
                b = pg.evaluate("()=>{const b=document.querySelector('#modal [data-act=\\\"share\\\"][data-kind=\\\"match\\\"]'); return b?b.innerText.trim():'';}")
                ck('Share result' in b, 'E3 영어 공유 버튼 라벨', b)
                pg.evaluate("()=>navigator.clipboard.writeText('')")
                pg.click('#modal [data-act="share"][data-kind="match"]')
                pg.wait_for_timeout(900)
                ct = clip_text(pg)
                ck('Little Eleven FC' in ct and SHARE_URL in ct, 'E4 영어 공유 문구', ct[:150])
                ck(not any('\uac00' <= ch <= '\ud7a3' for ch in ct), 'E5 영어 문구에 한글 0', ct[:60])
                print('   EN SHARE:', ct)
                shot(pg, 'v170-08-win-en')
                break
            btn = pg.query_selector('#modal [data-act="closemodal"]')
            if btn:
                btn.click()
                pg.wait_for_timeout(800)
            close_sec(pg); dismiss(pg); close_sec(pg)
        ck(got, 'E6 영어 승리 결과서 확보', '')
        ck(not ERRS, 'E7 콘솔 오류 0', ' | '.join(ERRS[:2]))
        ctx.close()

    # ── F. 세로형 ────────────────────────────────────────────
    if want('vert'):
        ERRS.clear(); HERR.clear()
        ctx, pg = new_ctx(br, 390, 844)
        seed(pg, make_save())
        pg.goto(BASE + 'index.html?lang=ko&' + Q[1:], wait_until='load')
        pg.wait_for_timeout(2200)
        rot = pg.evaluate("()=>{const r=document.getElementById('rotate'); return r?getComputedStyle(r).display:'none';}")
        ck(rot == 'flex', 'F1 390×844 세로 — 가로 전환 안내', rot)
        shot(pg, 'v170-09-portrait')
        ck(not ERRS, 'F2 콘솔 오류 0', ' | '.join(ERRS[:2]))
        ctx.close()

    br.close()

# ── 요약 ──────────────────────────────────────────────────
bad = [r for r in RES if not r[1]]
print('\n== v170 check: %d PASS / %d FAIL ==' % (len(RES) - len(bad), len(bad)))
for r in bad:
    print('   FAIL', r[0], r[2][:180])
sys.exit(0 if not bad else 1)
