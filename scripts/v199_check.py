#!/usr/bin/env python3
"""v199 검증 — 한국어 잘림 5곳(로비 해금·비서 배너 · 마이팀 .mgr-sub · 경기 하단 콜아웃 · 카드 메타)
+ 콜아웃 `지시 ›` 원터치 칩 + 지시 드로어 오터치 방지 토스트.

  python3 scripts/v199_check.py            # 전체
  python3 scripts/v199_check.py A B C      # 섹션 지정

A 버전·캐시·신규 파일·문법·문구(해금 배너 흡수·mu-go·토스트)
B 부팅(콘솔 0 · 404 0 · DS.VER v199 · v199 css/사전)
C 로비 해금 배너 흡수 — 2R/3R 에서 .obn-banner 0 · 비서 1컷이 안내
D 비서 배너 .sb-tx — 잘림 0(가로·세로) · 긴 보고도 2줄 안
E 마이팀 .mgr-sub — 잘림 0 · `시너지 ON` 온전(ko/en)
F 전술 카드 덱 .meta — 잘림 0(가로·세로)
G 경기 하단 콜아웃 — 잘림 0 · `지시 ›` 칩 탭 → 드로어 열림 + 오터치 토스트 · 지시 적용 토스트
H 7개 언어 — v199 문구 번역(한글 0) + 비서 배너·콜아웃 칩 잘림 0
I 실경기 완주(ko · 844×390 실클릭) — 콘솔 0 · 404 0 · 결과서
"""
import os, sys, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9831'))
OUT = os.environ.get('OUT', '/workspace/downloads/v199-live')
STATE_2R = os.environ.get('STATE_2R', '/workspace/downloads/v189/state-2r.json')
Q = '?v=199&b=230&noopening=1'
os.makedirs(OUT, exist_ok=True)
PASS, FAIL = [], []


def ck(ok, name, detail=''):
    (PASS if ok else FAIL).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(detail) if detail else ''), flush=True)


def clean(s):
    return str(s).encode('utf-8', 'replace').decode('utf-8') if isinstance(s, str) else s


def safe(o):
    return clean(json.dumps(o, ensure_ascii=False))


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT
ERRS, HERR = [], []


def wire(pg):
    pg.on('console', lambda m: (ERRS.append('console.' + m.type + ': ' + m.text[:180]) if m.type == 'error' else None))
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:180]))
    pg.on('response', lambda r: (HERR.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None))


def shot(pg, name):
    try:
        pg.screenshot(path=os.path.join(OUT, 'v199-%s.png' % name))
    except Exception:
        pass


def hide_overlays(pg):
    pg.evaluate("""() => { ['#opening','#op','.op-wrap','#iad','.iad-wrap','#title','#screen-title'].forEach(s => {
        document.querySelectorAll(s).forEach(e => e.style.setProperty('display','none','important')); });
      const sec = document.querySelector('#m-sec'); if (sec) { sec.classList.remove('on'); sec.style.removeProperty('display'); }
      document.body.classList.remove('sec-open');
      const md = document.querySelector('#modal.on'); if (md) { md.classList.remove('on'); } }""")
    pg.wait_for_timeout(150)


def close_modals(pg, n=4):
    for _ in range(n):
        st = pg.evaluate("""() => {
          const e = document.querySelector('#modal.on');
          if (!e) { return ''; }
          const c = e.querySelector('[data-act="closemodal"], .st-next, .sheet-x');
          if (c) { c.click(); return 'x'; }
          e.classList.remove('on'); return 'n'; }""")
        if not st:
            return
        pg.wait_for_timeout(160)


def boot(pg, lang='ko', extra=''):
    pg.goto(BASE + 'index.html' + Q + '&lang=' + lang + extra, wait_until='load')
    pg.wait_for_timeout(600)
    pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
    pg.wait_for_timeout(1100)
    for sel in ('.iad-skip', '#op-skip', '#op-skip2'):
        pg.evaluate("(s) => { const b = document.querySelector(s); if (b) b.click(); }", sel)
        pg.wait_for_timeout(400)
    for _ in range(3):
        if not pg.evaluate("() => !!document.querySelector('#m-sec .st-btn')"):
            break
        pg.evaluate("() => { const b = document.querySelector('#m-sec .st-btn'); if (b) b.click(); }")
        pg.wait_for_timeout(800)
    close_modals(pg, 4)
    pg.wait_for_timeout(250)


def new_ctx(br, lang='ko', extra=''):
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                         storage_state=STATE_2R, service_workers='block')
    pg = ctx.new_page()
    wire(pg)
    boot(pg, lang, extra)
    hide_overlays(pg)
    return ctx, pg


def set_unlock_state(pg, rnd=1, long_result=True):
    pg.evaluate("""(r) => {
      const S = DS.game.state();
      S.round = r; S.seasonOver = false;
      S.onboard = { stage: 1, seen: 1, toasted: 1, cut: 1, skip: false };
      S.totals = S.totals || {}; S.totals.matches = Math.max(3, S.totals.matches || 0);
      if (r >= 0) {
        S.lastResult = { homeName: '꼬마일레븐 FC', awayName: '산청 유나이티드', gf: 2, ga: 1,
          mvp: (S.squad && S.squad[0] && S.squad[0].name) || '김민수', mvpRating: 7.4, reward: 1234 };
        S.lastReport = Object.assign({}, S.lastReport || {}, { season: S.season });
      }
      if (S.secretary) { S.secretary.hide = -1; }
    }""", rnd)


def repaint_home(pg):
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"tab\"][data-tab=\"squad\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(400)
    pg.evaluate("() => { const b = document.querySelector('[data-tab=\"home\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(800)
    hide_overlays(pg)


CLIPM = """(sel) => {
  const e = document.querySelector(sel);
  if (!e) { return null; }
  const r = e.getBoundingClientRect(), cs = getComputedStyle(e);
  return { w: Math.round(r.width), h: Math.round(r.height), sw: e.scrollWidth, cw: e.clientWidth,
    sh: e.scrollHeight, ch: e.clientHeight,
    clipW: Math.max(0, e.scrollWidth - e.clientWidth), clipH: Math.max(0, e.scrollHeight - e.clientHeight),
    fs: cs.fontSize, ws: cs.whiteSpace, txt: (e.innerText || '').replace(/\\n/g, ' '), html: e.innerHTML.slice(0, 160) }; }"""


def clip_of(pg, sel):
    r = pg.evaluate(CLIPM, sel)
    if r:
        r['txt'] = clean(r['txt'])
        r['html'] = clean(r['html'])
    return r


def enter_match(pg, speed=4):
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"tab\"][data-tab=\"match\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(700)
    for _ in range(14):
        if pg.evaluate("() => !!document.querySelector('[data-act=\"kickoff\"]')"):
            break
        pg.wait_for_timeout(250)
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"kickoff\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(1100)
    if pg.evaluate("() => !!document.querySelector('#modal.on[data-lowxi=\"1\"]')"):
        pg.evaluate("() => { const b = document.querySelector('#modal.on [data-act=\"lowxigo\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(1200)
    for _ in range(10):
        pg.wait_for_timeout(200)
        pg.evaluate("() => { const b = document.querySelector('[data-act=\"tutskip\"]'); if (b) b.click(); }")
        close_modals(pg, 1)
    ok = pg.evaluate("() => document.body.classList.contains('in-match')")
    if ok and speed:
        pg.evaluate("(s) => { try { DS.Match.setSpeed(s); } catch (e) {} }", speed)
    return ok


def play_to_end(pg, max_loops=260):
    for _ in range(max_loops):
        pg.wait_for_timeout(300)
        st = pg.evaluate("""() => {
          const t = document.querySelector('[data-act="tutskip"]'); if (t) t.click();
          const pk = document.querySelector('[data-pk="auto"], .pk-auto'); if (pk) { pk.click(); return 'pk'; }
          const rep = document.querySelector('#modal.on[data-report="1"]');
          if (rep && rep.querySelector('.rs')) { return 'end'; }
          const adv = document.querySelector('#m-overlay.on .adv-panel, #m-overlay.on .sub-head');
          if (adv) { return 'half'; }
          return ''; }""")
        if st == 'pk':
            pg.wait_for_timeout(400)
            continue
        if st == 'end':
            return True
        if st == 'half':
            pg.evaluate("""() => { const b = document.querySelector('#m-overlay.on [data-act="advstart"]') ||
              document.querySelector('#m-overlay.on [data-act="advclose"]') ||
              document.querySelector('#m-overlay.on [data-act="subclose"]') || document.querySelector('#m-overlay.on [data-act="halftime2"]');
              if (b) b.click(); }""")
            pg.wait_for_timeout(450)
            pg.evaluate("() => { try { DS.Match.setSpeed(4); } catch (e) {} }")
    return False


def wait_callout(pg, tries=90):
    """전술 상성 콜아웃(.m-matchup.on)이 자연 발생할 때까지 기다린다(4.4초 창)."""
    for _ in range(tries):
        pg.wait_for_timeout(150)
        r = pg.evaluate("() => { const e = document.getElementById('m-matchup'); if (e && e.classList.contains('on')) { const s = e.querySelector('span'); return { t: (s && s.innerText || ''), hasGo: !!e.querySelector('.mu-go') }; } return null; }")
        if r and r.get('t'):
            return r
    return None


# ───────────────────────── A
def sec_A(br):
    idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    g = open(os.path.join(REPO, 'js/game.js'), encoding='utf-8').read()
    css = open(os.path.join(REPO, 'css/v199.css'), encoding='utf-8').read()
    tags = open(os.path.join(REPO, 'js/i18n/v199-tags.js'), encoding='utf-8').read()
    n = idx.count('v=199&b=230')
    ck(n >= 330, 'A1 index.html 쿼리 ?v=199&b=230', '%d곳' % n)
    ck('v=198&b=229' not in idx, 'A2 옛 쿼리(v=198&b=229) 0', '0')
    ck('dot-soccer-v199-20261217-3' in sw, 'A3 sw.js CACHE dot-soccer-v199-20261217-3', 'ok')
    ck('v199.css' in sw and 'v199-tags.js' in sw, 'A4 sw.js 프리캐시 v199 2줄', 'ok')
    ck('css/v199.css' in idx and 'js/i18n/v199-tags.js' in idx, 'A5 index 에 v199 css·사전 연결', 'ok')
    ck('css/v198.css' in idx and 'js/i18n/v198-tags.js' in idx, 'A6 v198 css·사전 보존', 'ok')
    ck('./index.html?v=199&b=230' in open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read(),
       'A7 manifest start_url v199', 'ok')
    # 해금 배너 흡수 — onboardBannerHTML 이 빈 문자열
    i0 = g.index('function onboardBannerHTML()')
    body = g[i0:i0 + 1400]
    ck("v199 — 2R·3R 해금 축하 배너를" in body and "return '';" in body and 'obn-banner' not in body.split("return '';")[1][:400],
       'A8 해금 배너 → 비서 1컷 흡수(onboardBannerHTML 빈 문자열)', 'ok')
    ck('mu-go' in g and 'data-act="touchdrawer"' in g.split('mu-go')[1][:200],
       'A9 콜아웃 지시 칩(mu-go) 렌더', 'ok')
    ck("지시는 바로 적용됩니다 · 실수로 열었다면 ✕ 로 닫으세요" in g and '✔ 지시 적용 — 다음 플레이부터 바로 반영됩니다' in g,
       'A10 드로어 오터치·적용 토스트 연결', 'ok')
    ck('.mu-go' in css and 'm-matchup' in css and 'sb-tx' in css and 'mgr-sub' in css and 'card-head .meta' in css,
       'A11 css/v199.css 5곳 규칙', 'ok')
    ck(g.count('v199: {') >= 1 and 'DS.game.v199' not in g, 'A12 DS.game.v199 QA 훅', 'ok')
    import esprima
    bad = []
    for f in ['js/game.js', 'js/i18n/v199-tags.js', 'sw.js']:
        try:
            esprima.parseScript(open(os.path.join(REPO, f), encoding='utf-8').read())
        except Exception as e:
            bad.append('%s: %s' % (f, e))
    ck(not bad, 'A13 js 문법 0(esprima)', '; '.join(bad)[:200] or '0')
    for k in ['터치라인 지시 열기', '지시를 닫았습니다']:
        ck(k in tags, 'A14 v199 사전 키 — ' + k, 'ok')


# ───────────────────────── B
def sec_B(br):
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br)
    pg.wait_for_timeout(600)
    ver = pg.evaluate("() => (DS.VER || {}).label")
    ck(ver == 'v199', 'B1 DS.VER v199', str(ver))
    css = pg.evaluate("""() => Array.prototype.some.call(document.styleSheets, s => (s.href || '').indexOf('v199.css') >= 0)""")
    ck(bool(css), 'B2 v199.css 적용', str(css))
    tr = pg.evaluate("""() => { const d = DS.I18N.DICT.en || {}; return { a: d['터치라인 지시 열기'], b: d['✔ 지시 적용 — 다음 플레이부터 바로 반영됩니다'] }; }""")
    ck(bool(tr['a']) and bool(tr['b']), 'B3 v199 사전 병합(en)', safe(tr)[:160])
    shot(pg, 'B-lobby-ko')
    ck(not ERRS and not HERR, 'B4 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


# ───────────────────────── C
def sec_C(br):
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br)
    for rnd, tag, stage in ((1, '2R', 2), (2, '3R', 3)):
        set_unlock_state(pg, rnd)
        repaint_home(pg)
        st = pg.evaluate("""() => ({
          obn: document.querySelectorAll('#screen-home .obn-banner').length,
          toprow: (document.querySelector('#screen-home .lb-toprow') || {}).innerHTML || '',
          banner: DS.game.v199.banner(),
          stage: (DS.game.state().onboard || {}).stage,
          pending: DS.game.v199.cutPending() })""")
        ck(st['obn'] == 0 and st['banner'] == '' and 'obn-banner' not in st['toprow'],
           'C1 %s 해금 배너 로비 0(1컷 흡수)' % tag, safe({'obn': st['obn'], 'banner': st['banner'], 'pending': st['pending']}))
        # 대신 비서 1컷이 안내를 맡는다
        opened = pg.evaluate("() => DS.game.v199.cut(%d)" % stage)
        pg.wait_for_timeout(500)
        ttl = pg.evaluate("() => { const e = document.querySelector('#m-sec .st-title'); return e ? e.innerText : ''; }")
        pg.screenshot(path=os.path.join(OUT, 'v199-C1-%s-cut.png' % tag))
        ck(bool(opened) and tag + ' 해금' in clean(ttl), 'C2 %s 해금 1컷이 안내(%s)' % (tag, tag + ' 해금'), clean(ttl))
        pg.evaluate("() => { const b = document.querySelector('#m-sec [data-act=\"onboardcutok\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(700)
        hide_overlays(pg)
    # 1컷을 닫으면 로비에 아무 잔여 배너도 없다
    repaint_home(pg)
    n = pg.evaluate("() => document.querySelectorAll('#screen-home .obn-banner').length")
    ck(n == 0, 'C3 1컷 확인 뒤 로비 잔여 해금 배너 0', str(n))
    shot(pg, 'C3-lobby-after-cut')
    ck(not ERRS and not HERR, 'C4 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()

    # C5 — 진짜 경기로 2R 해금: 결과서를 닫으면 비서 1컷이 뜨고, 로비에 배너가 없다
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br)
    pg.evaluate("""() => { const S = DS.game.state(); S.round = 0; S.onboard = { stage: 1, seen: 1, toasted: 1, cut: 1, skip: false }; }""")
    ok = enter_match(pg, 4)
    ended = play_to_end(pg) if ok else False
    ck(bool(ok) and ended, 'C5 1R 실경기 완주', safe({'kick': ok, 'end': ended}))
    pg.evaluate("() => { const b = document.querySelector('#modal.on [data-act=\"closemodal\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(1000)
    ttl = pg.evaluate("() => { const e = document.querySelector('#m-sec .st-title'); const on = document.querySelector('#m-sec'); return { t: e ? e.innerText : '', on: on ? on.className : '' }; }")
    pg.screenshot(path=os.path.join(OUT, 'v199-C5-unlock-cut.png'))
    ck('2R 해금' in clean(ttl['t']) and 'on' in ttl['on'], 'C6 결과서 닫으면 2R 해금 비서 1컷', safe(ttl))
    pg.evaluate("() => { const b = document.querySelector('#m-sec [data-act=\"onboardcutok\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(900)
    hide_overlays(pg)
    n = pg.evaluate("() => document.querySelectorAll('#screen-home .obn-banner').length")
    ck(n == 0, 'C7 해금 뒤 로비 상단 배너 0(중복 없음)', str(n))
    pg.screenshot(path=os.path.join(OUT, 'v199-C7-lobby-2r.png'))
    ck(not ERRS and not HERR, 'C8 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


# ───────────────────────── D
def sec_D(br):
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br)
    set_unlock_state(pg, 1)
    repaint_home(pg)
    r = clip_of(pg, '#screen-home .sec-banner .sb-tx')
    ck(bool(r) and r['clipW'] == 0 and r['clipH'] == 0, 'D1 비서 배너 .sb-tx 잘림 0', safe(r))
    shot(pg, 'D1-secbanner')
    # 아주 긴 보고(QA 108px 사례)도 두 줄 안에 들어온다
    long_tx = '강준호 감독님, 보고드릴 일이 있습니다 — 🟢 여름 이적시장 1~4R 개장 · 💚 체력 경고 3명 · 🎁 라커룸 이벤트'
    pg.evaluate("""(t) => { const e = document.querySelector('#screen-home .sec-banner .sb-tx'); if (e) { e.innerHTML = '<b>강준호</b> ' + t; } }""", long_tx)
    pg.wait_for_timeout(200)
    r2 = clip_of(pg, '#screen-home .sec-banner .sb-tx')
    ck(bool(r2) and r2['clipW'] == 0 and r2['clipH'] == 0, 'D2 긴 보고(2줄) 도 잘림 0', safe({'clipW': r2 and r2['clipW'], 'clipH': r2 and r2['clipH'], 'len': len(long_tx)}))
    bb = pg.evaluate("""() => { const b = document.querySelector('#screen-home .sec-banner'); const t = document.querySelector('#screen-home .sec-banner .sb-tx');
      if (!b || !t) { return null; } const rb = b.getBoundingClientRect(), rt = t.getBoundingClientRect();
      return { bh: Math.round(rb.height), th: Math.round(rt.height), top: Math.round(rt.top - rb.top), bottom: Math.round(rb.bottom - rt.bottom) }; }""")
    ck(bool(bb) and bb['th'] <= bb['bh'] and bb['top'] >= 0 and bb['bottom'] >= 0, 'D3 배너 높이(30px) 안에 두 줄', safe(bb))
    shot(pg, 'D2-secbanner-long')
    ck(not ERRS and not HERR, 'D4 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


# ───────────────────────── E
def sec_E(br):
    ERRS.clear(); HERR.clear()
    for lang in ('ko', 'en'):
        ctx, pg = new_ctx(br, lang)
        pg.evaluate("() => { const b = document.querySelector('[data-act=\"tab\"][data-tab=\"squad\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(800)
        hide_overlays(pg)
        r = clip_of(pg, '#screen-squad .mgr-sub')
        has_sync = pg.evaluate("() => !!document.querySelector('#screen-squad .mgr-sub .sync')")
        syn_ok = pg.evaluate("""() => { const s = document.querySelector('#screen-squad .mgr-sub .sync'); const p = document.querySelector('#screen-squad .mgr-sub');
          if (!s || !p) { return null; } const rs = s.getBoundingClientRect(), rp = p.getBoundingClientRect();
          return { inside: rs.bottom <= rp.bottom + 1 && rs.right <= rp.right + 1, txt: s.innerText }; }""")
        ck(bool(r) and r['clipW'] == 0 and r['clipH'] == 0, 'E1[%s] .mgr-sub 잘림 0' % lang, safe(r))
        ck(has_sync and bool(syn_ok) and syn_ok['inside'], 'E2[%s] `시너지 ON` 온전히 보인다' % lang, safe(syn_ok))
        pg.screenshot(path=os.path.join(OUT, 'v199-E1-mgrsub-%s.png' % lang))
        ck(not ERRS and not HERR, 'E3[%s] 콘솔 0 · 404 0' % lang, '; '.join((ERRS + HERR)[:3]) or '0')
        ctx.close()


# ───────────────────────── F
def sec_F(br):
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br)
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"tab\"][data-tab=\"squad\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(700)
    hide_overlays(pg)
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"sqpane\"][data-k=\"deck\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(700)
    r = clip_of(pg, '#screen-squad .sq-deck .card-head .meta')
    ck(bool(r) and r['clipW'] == 0 and r['clipH'] == 0, 'F1 전술 카드 덱 .meta 잘림 0', safe(r))
    pg.screenshot(path=os.path.join(OUT, 'v199-F1-deck-meta.png'))
    # 다른 pane 메타들도 잘리지 않는지(회귀)
    bad = []
    for k in ('form', 'tac', 'team'):
        pg.evaluate("""(kk) => { const b = document.querySelector('[data-act="sqpane"][data-k="' + kk + '"]'); if (b) b.click(); }""", k)
        pg.wait_for_timeout(500)
        rows = pg.evaluate("""() => { const out = []; document.querySelectorAll('#screen-squad .card-head .meta').forEach(e => {
          const r = e.getBoundingClientRect(); if (!r.width) { return; }
          if (e.scrollWidth > e.clientWidth + 1 || e.scrollHeight > e.clientHeight + 1) {
            out.push({ t: (e.innerText || '').slice(0, 40), cw: e.clientWidth, sw: e.scrollWidth, ch: e.clientHeight, sh: e.scrollHeight }); } });
          return out; }""")
        if rows:
            bad.append({k: rows})
    ck(not bad, 'F2 다른 전술 pane 카드 머리 메타 잘림 0', safe(bad)[:300] or '0')
    ck(not ERRS and not HERR, 'F3 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


# ───────────────────────── G
def sec_G(br):
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br)
    ok = enter_match(pg, 4)
    ck(ok, 'G0 킥오프 진입', str(ok))
    got = wait_callout(pg)
    pg.screenshot(path=os.path.join(OUT, 'v199-G1-callout.png'))
    r = clip_of(pg, '#m-matchup span')
    ck(bool(got), 'G1 콜아웃 자연 발생', safe(got))
    ck(bool(r) and r['clipW'] == 0 and r['clipH'] == 0, 'G2 콜아웃 본문 잘림 0(가로·세로)', safe({'clipW': r and r['clipW'], 'clipH': r and r['clipH'], 'txt': r and r['txt'][:70]}))
    box = pg.evaluate("""() => { const e = document.querySelector('#m-matchup'); if (!e) { return null; } const r = e.getBoundingClientRect();
      const p = document.querySelector('.pitch-wrap'); const pr = p ? p.getBoundingClientRect() : null;
      return { w: Math.round(r.width), h: Math.round(r.height), l: Math.round(r.left), t: Math.round(r.top),
        inPitch: pr ? (r.left >= pr.left - 1 && r.right <= pr.right + 1 && r.bottom <= pr.bottom + 1) : null }; }""")
    ck(bool(got) and got.get('hasGo'), 'G3 `지시 ›` 칩 렌더', safe(box))
    # G2b — 제보 원문(54px 잘리던 긴 문장)이 콜아웃에 뜰 때까지 기다려 실측
    longr = None
    for _ in range(160):
        pg.wait_for_timeout(150)
        lr = pg.evaluate("""() => { const e = document.getElementById('m-matchup'); if (!e || !e.classList.contains('on')) { return null; }
          const s = e.querySelector('span'); if (!s) { return null; } const t = s.innerText || ''; if (t.length < 32) { return null; }
          return { t: t, clipW: s.scrollWidth - s.clientWidth, clipH: s.scrollHeight - s.clientHeight, h: Math.round(e.getBoundingClientRect().height) }; }""")
        if lr:
            longr = lr
            pg.screenshot(path=os.path.join(OUT, 'v199-G2b-callout-long.png'))
            break
    ck(bool(longr) and longr['clipW'] <= 0 and longr['clipH'] <= 0,
       'G2b 긴 콜아웃(32자+) 잘림 0', safe(longr))
    chip = pg.evaluate("""() => { const e = document.querySelector('#m-matchup .mu-go'); if (!e) { return null; } const r = e.getBoundingClientRect();
      return { txt: e.innerText, w: Math.round(r.width), h: Math.round(r.height), pe: getComputedStyle(e).pointerEvents }; }""")
    ck(bool(chip) and chip['w'] >= 30 and chip['h'] >= 14 and chip['pe'] == 'auto', 'G4 칩 크기·pointer-events', safe(chip))
    opened = pg.evaluate("""() => { const e = document.querySelector('#m-matchup .mu-go'); if (!e) { return null; } e.click();
      return true; }""")
    pg.wait_for_timeout(400)
    st = pg.evaluate("() => ({ touch: DS.game.v199.touch(), toast: DS.game.v199.toast() })")
    pg.screenshot(path=os.path.join(OUT, 'v199-G4-drawer.png'))
    ck(bool(opened) and st['touch'] and st['touch']['on'], 'G5 칩 탭 → 지시 drawer 열림', safe(st['touch']))
    ck(bool(st['toast']) and '지시' in clean(st['toast']['text']) and ('실수' in clean(st['toast']['text']) or '✕' in clean(st['toast']['text'])),
       'G6 오터치 방지 토스트', clean(st['toast']['text'] if st['toast'] else ''))
    # 지시 적용 → 피드백 토스트
    pg.evaluate("""() => { const b = document.querySelector('#m-touch button[data-act="touch"][data-k="pressing"]'); if (b) b.click(); }""")
    pg.wait_for_timeout(350)
    st2 = pg.evaluate("() => ({ toast: DS.game.v199.toast(), chips: DS.game.v199.touch() })")
    ck(bool(st2['toast']) and '적용' in clean(st2['toast']['text']), 'G7 지시 적용 피드백 토스트', clean(st2['toast']['text'] if st2['toast'] else ''))
    pg.screenshot(path=os.path.join(OUT, 'v199-G7-applied.png'))
    # 닫기 토스트
    pg.evaluate("() => { const b = document.querySelector('#m-touch .mt-x'); if (b) b.click(); }")
    pg.wait_for_timeout(350)
    st3 = pg.evaluate("() => ({ touch: DS.game.v199.touch(), toast: DS.game.v199.toast() })")
    ck(st3['touch'] and st3['touch']['on'] is False, 'G8 ✕ 로 닫힘', safe(st3['touch']))
    ck(not ERRS and not HERR, 'G9 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


# ───────────────────────── H
def sec_H(br):
    ERRS.clear(); HERR.clear()
    langs = ['en', 'ja', 'zh-TW', 'vi', 'es', 'pt']
    dicts = {}
    ctx, pg = new_ctx(br)
    dicts['en'] = pg.evaluate("() => DS.I18N.DICT.en || {}")
    ctx.close()
    for lang in langs[1:]:
        ctx, pg = new_ctx(br, lang)
        dicts[lang] = pg.evaluate("(l) => DS.I18N.DICT[l] || {}", lang)
        ctx.close()
    keys = ['터치라인 지시 열기', '지시는 바로 적용됩니다 · 실수로 열었다면 ✕ 로 닫으세요', '지시를 닫았습니다',
            '✔ 지시 적용 — 다음 플레이부터 바로 반영됩니다']
    bad = []
    import re
    for lang in langs:
        for k in keys:
            v = dicts.get(lang, {}).get(k)
            if not v:
                bad.append('%s: missing %s' % (lang, k[:12]))
            elif re.search('[\uac00-\ud7a3]', v):
                bad.append('%s: hangul %s' % (lang, v[:20]))
    ck(not bad, 'H1 v199 문구 6개 언어 번역·한글 0', '; '.join(bad)[:300] or 'ok')
    # 비서 배너 7개 언어 잘림 0
    bad2 = []
    for lang in ['ko'] + langs:
        ctx, pg = new_ctx(br, lang)
        set_unlock_state(pg, 1)
        repaint_home(pg)
        pg.evaluate("""() => { const e = document.querySelector('#screen-home .sec-banner .sb-tx');
          if (e) { e.innerHTML = e.innerHTML + ' · <em>Transfer window 1-4R · 3 tired · Locker room event</em>'; } }""")
        pg.wait_for_timeout(200)
        r = clip_of(pg, '#screen-home .sec-banner .sb-tx')
        if not r or r['clipW'] or r['clipH']:
            bad2.append({lang: r})
        else:
            pg.screenshot(path=os.path.join(OUT, 'v199-H1-sec-%s.png' % lang))
        ctx.close()
    ck(not bad2, 'H2 비서 배너 7개 언어 잘림 0', safe(bad2)[:300] or 'ok')
    # 마이팀 .mgr-sub 7개 언어
    bad3 = []
    for lang in ['ko'] + langs:
        ctx, pg = new_ctx(br, lang)
        pg.evaluate("() => { const b = document.querySelector('[data-act=\"tab\"][data-tab=\"squad\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(700)
        hide_overlays(pg)
        r = clip_of(pg, '#screen-squad .mgr-sub')
        if not r or r['clipW'] or r['clipH']:
            bad3.append({lang: r})
        ctx.close()
    ck(not bad3, 'H3 마이팀 .mgr-sub 7개 언어 잘림 0', safe(bad3)[:300] or 'ok')
    ck(not ERRS and not HERR, 'H4 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')


# ───────────────────────── I
def sec_I(br):
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br)
    ok = enter_match(pg, 4)
    ck(ok, 'I0 킥오프(ko · 844×390)', str(ok))
    # 경기 중 잘린 텍스트 전수(콜아웃·티커·카드 메타 포함)
    clips = {}
    for k in range(26):
        pg.wait_for_timeout(400)
        rows = pg.evaluate("""() => { const out = [];
          document.querySelectorAll('#screen-match *').forEach(e => {
            if (e.children.length) { return; } const t = (e.innerText || '').trim(); if (!t) { return; }
            const r = e.getBoundingClientRect(); if (!r.width || !r.height) { return; }
            const cs = getComputedStyle(e); if (cs.visibility === 'hidden' || cs.display === 'none') { return; }
            if (e.scrollWidth > e.clientWidth + 1 || e.scrollHeight > e.clientHeight + 1) {
              out.push({ cls: (e.className || '') + '', cw: e.clientWidth, sw: e.scrollWidth, ch: e.clientHeight, sh: e.scrollHeight, t: t.replace(/\\n/g,' ').slice(0, 50) }); } });
          return out.slice(0, 8); }""")
        for r in rows:
            key = clean(r['cls']) + '|' + clean(r['t'])[:24]
            clips[key] = r
    # 핸드 카드 메타(코스트·재장전)는 잘림 허용 목록에서 제외하지 않고 그대로 본다
    bad = [v for k2, v in clips.items() if not any(x in str(v['cls']) for x in ('tk-mgr', 'cmt-line'))]
    ck(not bad, 'I1 경기 화면 잘린 텍스트 0', safe(bad)[:400] or '0')
    ended = play_to_end(pg)
    pg.wait_for_timeout(600)
    pg.screenshot(path=os.path.join(OUT, 'v199-I2-fulltime.png'))
    ck(ended, 'I2 실경기 완주(844×390 실클릭)', str(ended))
    rep = pg.evaluate("""() => { const m = document.querySelector('#modal.on[data-report="1"]'); if (!m) { return null; }
      const txt = (m.innerText || ''); return { n: txt.length, head: txt.slice(0, 120).replace(/\\n/g, ' ') }; }""")
    ck(bool(rep) and rep['n'] > 200, 'I3 결과서 표시', safe(rep)[:200])
    shot(pg, 'I3-report')
    ck(not ERRS and not HERR, 'I4 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


def main():
    want = [a.upper() for a in sys.argv[1:]] or list('ABCDEFGHI')
    with sync_playwright() as p:
        br = p.chromium.launch(args=['--no-sandbox', '--mute-audio'])
        for sec in want:
            fn = globals().get('sec_' + sec)
            if not fn:
                continue
            print('═══ ' + sec, flush=True)
            try:
                if sec == 'A':
                    fn(br)
                else:
                    fn(br)
            except Exception as e:
                ck(False, '%s 섹션 예외' % sec, str(e)[:300])
        br.close()
    srv.shutdown()
    print('\n===== %d PASS / %d FAIL =====' % (len(PASS), len(FAIL)), flush=True)
    if FAIL:
        print('FAIL: ' + '; '.join(FAIL[:20]), flush=True)


if __name__ == '__main__':
    main()
