#!/usr/bin/env python3
"""v199 라이브 검증 — 실제 Pages(https://hojin8811-dev.github.io/Dot-soccer/?v=199&b=230&noopening=1).

  python3 scripts/v199_live.py

L1 버전·캐시(DS.VER v199 · v199.css · v199 사전)
L2 로비 844×390 — 콘솔 0 · 404 0 · 해금 배너 0(1컷 흡수) · 비서 배너 잘림 0
L3 마이팀 .mgr-sub 잘림 0 · 시너지 ON 온전
L4 전술 카드 덱 .meta 잘림 0
L5 경기 콜아웃 잘림 0 · `지시 ›` 칩 탭 → drawer + 오터치 토스트 · 지시 적용 토스트
L6 md5 라이브 = 로컬 (index · sw · game.js · v199 css · v199 사전)
"""
import os, sys, hashlib, json, functools, http.server, socketserver, threading, urllib.request
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9851'))
OUT = '/workspace/downloads/v199-live'
LIVE = 'https://hojin8811-dev.github.io/Dot-soccer/'
Q = '?v=199&b=230&noopening=1'
STATE_2R = '/workspace/downloads/v189/state-2r.json'
os.makedirs(OUT, exist_ok=True)
PASS, FAIL = [], []
ERRS, HERR = [], []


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


def md5(b):
    return hashlib.md5(b).hexdigest()[:8]


def wire(pg):
    pg.on('console', lambda m: (ERRS.append('console.' + m.type + ': ' + m.text[:160]) if m.type == 'error' else None))
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:160]))
    pg.on('response', lambda r: (HERR.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None))


def shot(pg, name):
    try:
        pg.screenshot(path=os.path.join(OUT, 'v199-live-%s.png' % name))
    except Exception:
        pass


def close_modals(pg, n=4):
    for _ in range(n):
        st = pg.evaluate("""() => { const e = document.querySelector('#modal.on'); if (!e) return '';
          const c = e.querySelector('[data-act="closemodal"], .st-next, .sheet-x'); if (c) { c.click(); return 'x'; }
          e.classList.remove('on'); return 'n'; }""")
        if not st:
            return
        pg.wait_for_timeout(160)


def hide_overlays(pg):
    pg.evaluate("""() => { ['#opening','#op','.op-wrap','#iad','.iad-wrap','#title','#screen-title'].forEach(s => {
        document.querySelectorAll(s).forEach(e => e.style.setProperty('display','none','important')); });
      const sec = document.querySelector('#m-sec'); if (sec) { sec.classList.remove('on'); sec.style.removeProperty('display'); }
      document.body.classList.remove('sec-open');
      const md = document.querySelector('#modal.on'); if (md) { md.classList.remove('on'); } }""")
    pg.wait_for_timeout(150)


def boot_live(pg, lang='ko'):
    pg.goto(LIVE + Q + '&lang=' + lang + '&unlock=1', wait_until='load')
    pg.wait_for_timeout(1600)
    pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
    pg.wait_for_timeout(1600)
    for sel in ('.iad-skip', '#op-skip', '#op-skip2'):
        pg.evaluate("(s) => { const b = document.querySelector(s); if (b) b.click(); }", sel)
        pg.wait_for_timeout(500)
    for _ in range(3):
        if not pg.evaluate("() => !!document.querySelector('#m-sec .st-btn')"):
            break
        pg.evaluate("() => { const b = document.querySelector('#m-sec .st-btn'); if (b) b.click(); }")
        pg.wait_for_timeout(900)
    close_modals(pg, 4)
    hide_overlays(pg)


CLIPM = """(sel) => { const e = document.querySelector(sel); if (!e) { return null; }
  const r = e.getBoundingClientRect(), cs = getComputedStyle(e);
  return { w: Math.round(r.width), h: Math.round(r.height),
    clipW: Math.max(0, e.scrollWidth - e.clientWidth), clipH: Math.max(0, e.scrollHeight - e.clientHeight),
    fs: cs.fontSize, txt: (e.innerText || '').replace(/\\n/g, ' ') }; }"""


def clip_of(pg, sel):
    r = pg.evaluate(CLIPM, sel)
    if r:
        r['txt'] = clean(r['txt'])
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


def main():
    with sync_playwright() as p:
        br = p.chromium.launch(args=['--no-sandbox', '--mute-audio'])
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                             storage_state=STATE_2R, service_workers='block')
        pg = ctx.new_page()
        wire(pg)
        boot_live(pg)

        # L1
        ver = pg.evaluate("() => (DS.VER || {}).label")
        ck(ver == 'v199', 'L1 DS.VER v199(라이브)', str(ver))
        css = pg.evaluate("""() => Array.prototype.some.call(document.styleSheets, s => (s.href || '').indexOf('v199.css') >= 0)""")
        ck(bool(css), 'L1 v199.css 적용(라이브)', str(css))
        tr = pg.evaluate("""() => { const d = DS.I18N.DICT.en || {}; return d['터치라인 지시 열어'] || d['터치라인 지시 열기'] || ''; }""")
        ck(bool(tr), 'L1 v199 사전 로드(en)', clean(tr))

        # L2 로비 — 해금 배너 0 · 비서 배너 잘림 0
        pg.evaluate("""() => { const S = DS.game.state(); S.round = 1; S.seasonOver = false;
          S.onboard = { stage: 1, seen: 1, toasted: 1, cut: 1, skip: false };
          S.totals = S.totals || {}; S.totals.matches = 3;
          S.lastResult = { homeName: '꼬마일레븐 FC', awayName: '산청 유나이티드', gf: 2, ga: 1, mvp: '김민수', mvpRating: 7.4, reward: 1234 };
          S.lastReport = Object.assign({}, S.lastReport || {}, { season: S.season }); if (S.secretary) { S.secretary.hide = -1; } }""")
        pg.evaluate("() => { const b = document.querySelector('[data-act=\"tab\"][data-tab=\"squad\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(400)
        pg.evaluate("() => { const b = document.querySelector('[data-tab=\"home\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(900)
        hide_overlays(pg)
        obn = pg.evaluate("() => ({ n: document.querySelectorAll('#screen-home .obn-banner').length, b: DS.game.v199.banner() })")
        ck(obn['n'] == 0 and obn['b'] == '', 'L2 해금 배너 로비 0(비서 1컷 흡수)', safe(obn))
        r = clip_of(pg, '#screen-home .sec-banner .sb-tx')
        ck(bool(r) and r['clipW'] == 0 and r['clipH'] == 0, 'L2 비서 배너 .sb-tx 잘림 0', safe(r))
        shot(pg, 'L2-lobby')

        # L3 마이팀 .mgr-sub
        pg.evaluate("() => { const b = document.querySelector('[data-act=\"tab\"][data-tab=\"squad\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(900)
        hide_overlays(pg)
        r = clip_of(pg, '#screen-squad .mgr-sub')
        syn = pg.evaluate("""() => { const s = document.querySelector('#screen-squad .mgr-sub .sync'); const p = document.querySelector('#screen-squad .mgr-sub');
          if (!s || !p) { return null; } const rs = s.getBoundingClientRect(), rp = p.getBoundingClientRect();
          return { inside: rs.bottom <= rp.bottom + 1 && rs.right <= rp.right + 1, txt: s.innerText }; }""")
        ck(bool(r) and r['clipW'] == 0 and r['clipH'] == 0 and bool(syn) and syn['inside'],
           'L3 .mgr-sub 잘림 0 · 시너지 ON 온전(라이브)', safe({'clip': r and [r['clipW'], r['clipH']], 'syn': syn}))
        shot(pg, 'L3-squad')

        # L4 카드 메타
        pg.evaluate("() => { const b = document.querySelector('[data-act=\"sqpane\"][data-k=\"deck\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(700)
        r = clip_of(pg, '#screen-squad .sq-deck .card-head .meta')
        ck(bool(r) and r['clipW'] == 0 and r['clipH'] == 0, 'L4 전술 카드 덱 .meta 잘림 0(라이브)', safe(r))
        shot(pg, 'L4-deck')

        # L5 콜아웃 + 지시 칩 + 토스트
        ok = enter_match(pg, 4)
        ck(ok, 'L5 킥오프(라이브 · 844×390)', str(ok))
        longr = None
        for _ in range(200):
            pg.wait_for_timeout(150)
            lr = pg.evaluate("""() => { const e = document.getElementById('m-matchup'); if (!e || !e.classList.contains('on')) { return null; }
              const s = e.querySelector('span'), g = e.querySelector('.mu-go'); if (!s || !g) { return null; }
              const t = s.innerText || ''; if (t.length < 20) { return null; }
              return { t: t, clipW: s.scrollWidth - s.clientWidth, clipH: s.scrollHeight - s.clientHeight,
                go: g.innerText, pe: getComputedStyle(g).pointerEvents, gw: Math.round(g.getBoundingClientRect().width) }; }""")
            if lr:
                longr = lr
                shot(pg, 'L5-callout')
                break
        ck(bool(longr) and longr['clipW'] <= 0 and longr['clipH'] <= 0 and '지시' in clean(longr['go']) and longr['pe'] == 'auto' and longr['gw'] >= 30,
           'L5 콜아웃 잘림 0 · `지시 ›` 칩(라이브)', safe(longr))
        if longr:
            pg.evaluate("() => { const e = document.querySelector('#m-matchup .mu-go'); if (e) e.click(); }")
            pg.wait_for_timeout(400)
            st = pg.evaluate("() => ({ touch: DS.game.v199.touch(), toast: DS.game.v199.toast() })")
            shot(pg, 'L5-drawer')
            ck(bool(st['touch']) and st['touch']['on'] and bool(st['toast']) and '지시' in clean(st['toast']['text']),
               'L5 칩 탭 → drawer + 오터치 토스트(라이브)', safe(st))
            pg.evaluate("""() => { const b = document.querySelector('#m-touch button[data-act="touch"][data-k="pressing"]'); if (b) b.click(); }""")
            pg.wait_for_timeout(350)
            t2 = pg.evaluate("() => DS.game.v199.toast()")
            ck(bool(t2) and '적용' in clean(t2['text']), 'L5 지시 적용 토스트(라이브)', clean(t2['text'] if t2 else ''))
        ck(not ERRS and not HERR, 'L5 콘솔 0 · 404 0(라이브)', '; '.join((ERRS + HERR)[:3]) or '0')
        ctx.close()

        # L6 md5
        files = ['index.html', 'sw.js', 'js/game.js', 'css/v199.css', 'js/i18n/v199-tags.js']
        bad = []
        for f in files:
            try:
                remote = urllib.request.urlopen(LIVE + f + '?x=' + str(os.getpid()), timeout=30).read()
            except Exception as e:
                bad.append('%s: %s' % (f, e))
                continue
            local = open(os.path.join(REPO, f), 'rb').read()
            r_, l_ = md5(remote), md5(local)
            print('  md5 %-22s live=%s local=%s' % (f, r_, l_), flush=True)
            if r_ != l_:
                bad.append('%s %s≠%s' % (f, r_, l_))
        ck(not bad, 'L6 md5 라이브 = 로컬(5파일)', '; '.join(bad) or 'ok')
        br.close()
    srv.shutdown()
    print('\n===== 라이브 %d PASS / %d FAIL =====' % (len(PASS), len(FAIL)), flush=True)
    if FAIL:
        print('FAIL: ' + '; '.join(FAIL[:12]), flush=True)


if __name__ == '__main__':
    main()
