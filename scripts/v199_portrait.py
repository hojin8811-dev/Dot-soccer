#!/usr/bin/env python3
"""v199 보강 — 세로 390×844(12-11 QA 규칙) 에서도 잘림 0 · 콘솔 0."""
import os, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 9862
OUT = '/workspace/downloads/v199-live'
STATE_2R = '/workspace/downloads/v189/state-2r.json'
Q = '?v=199&b=230&noopening=1'
os.makedirs(OUT, exist_ok=True)
P, F = [], []


def ck(ok, name, d=''):
    (P if ok else F).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(d) if d else ''), flush=True)


def clean(s):
    return str(s).encode('utf-8', 'replace').decode('utf-8') if isinstance(s, str) else s


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT
ERRS, HERR = [], []
CLIP = """(sel) => { const e = document.querySelector(sel); if (!e) { return null; }
  const r = e.getBoundingClientRect(); if (!r.width) { return null; }
  return { clipW: Math.max(0, e.scrollWidth - e.clientWidth), clipH: Math.max(0, e.scrollHeight - e.clientHeight),
    w: Math.round(r.width), h: Math.round(r.height), txt: (e.innerText || '').replace(/\\n/g, ' ') }; }"""

with sync_playwright() as p:
    br = p.chromium.launch(args=['--no-sandbox', '--mute-audio'])
    ctx = br.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                         storage_state=STATE_2R, service_workers='block')
    pg = ctx.new_page()
    pg.on('console', lambda m: (ERRS.append(m.text[:140]) if m.type == 'error' else None))
    pg.on('pageerror', lambda e: ERRS.append('pageerror ' + str(e)[:120]))
    pg.on('response', lambda r: (HERR.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None))
    pg.goto(BASE + 'index.html' + Q + '&lang=ko', wait_until='load')
    pg.wait_for_timeout(1200)
    pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
    pg.wait_for_timeout(1400)

    def hide():
        pg.evaluate("""() => { ['#opening','#op','.op-wrap','#iad','.iad-wrap','#title','#screen-title'].forEach(s => {
            document.querySelectorAll(s).forEach(e => e.style.setProperty('display','none','important')); });
          const sec = document.querySelector('#m-sec'); if (sec) { sec.classList.remove('on'); }
          document.body.classList.remove('sec-open');
          const md = document.querySelector('#modal.on'); if (md) { md.classList.remove('on'); } }""")
        pg.wait_for_timeout(150)

    hide()
    pg.evaluate("""() => { const S = DS.game.state(); S.round = 1; S.seasonOver = false;
      S.onboard = { stage: 1, seen: 1, toasted: 1, cut: 1, skip: false };
      S.totals = S.totals || {}; S.totals.matches = 3;
      S.lastResult = { homeName: '꼬마일레븐 FC', awayName: '산청 유나이티드', gf: 2, ga: 1, mvp: '김민수', mvpRating: 7.4, reward: 1234 };
      S.lastReport = Object.assign({}, S.lastReport || {}, { season: S.season }); if (S.secretary) { S.secretary.hide = -1; } }""")
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"tab\"][data-tab=\"squad\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(500)
    pg.evaluate("() => { const b = document.querySelector('[data-tab=\"home\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(900)
    hide()
    obn = pg.evaluate("() => document.querySelectorAll('#screen-home .obn-banner').length")
    ck(obn == 0, 'P 세로 해금 배너 0', str(obn))
    r = pg.evaluate(CLIP, '#screen-home .sec-banner .sb-tx')
    rot = pg.evaluate("() => { const e = document.querySelector('.rotate, #rotate, .landscape-only'); return e ? getComputedStyle(e).display : 'none'; }")
    # 이 게임은 가로 전용 — 세로에서는 '가로 화면으로 보기' 안내가 덮는다. 그 뒤 레이아웃은 보이지 않으므로
    # 비서 배너는 '세로 오버플로 없이 1줄 말줄임으로 되돌아갔는지'만 본다.
    ck(bool(r) and r['clipH'] == 0, 'P 세로 비서 배너 세로 넘침 0(가로 전용 · 말줄임)', clean(json.dumps({'clipH': r and r['clipH'], 'clipW': r and r['clipW'], 'w': r and r['w'], 'rotate': rot}, ensure_ascii=False)))
    pg.screenshot(path=os.path.join(OUT, 'v199-portrait-lobby.png'))

    pg.evaluate("() => { const b = document.querySelector('[data-act=\"tab\"][data-tab=\"squad\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(900)
    hide()
    r = pg.evaluate(CLIP, '#screen-squad .mgr-sub')
    ck(bool(r) and r['clipW'] == 0 and r['clipH'] == 0, 'P 세로 .mgr-sub 잘림 0', clean(json.dumps(r, ensure_ascii=False)))
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"sqpane\"][data-k=\"deck\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(700)
    r = pg.evaluate(CLIP, '#screen-squad .sq-deck .card-head .meta')
    ck(bool(r) and r['clipW'] == 0 and r['clipH'] == 0, 'P 세로 카드 메타 잘림 0', clean(json.dumps(r, ensure_ascii=False)))
    pg.screenshot(path=os.path.join(OUT, 'v199-portrait-squad.png'))

    pg.evaluate("() => { const b = document.querySelector('[data-act=\"tab\"][data-tab=\"match\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(800)
    for _ in range(14):
        if pg.evaluate("() => !!document.querySelector('[data-act=\"kickoff\"]')"):
            break
        pg.wait_for_timeout(250)
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"kickoff\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(1200)
    for _ in range(10):
        pg.wait_for_timeout(200)
        pg.evaluate("() => { const b = document.querySelector('[data-act=\"tutskip\"]'); if (b) b.click(); }")
        pg.evaluate("() => { const e = document.querySelector('#modal.on'); if (e) { const c = e.querySelector('[data-act=\"closemodal\"]'); if (c) c.click(); else e.classList.remove('on'); } }")
    ck(pg.evaluate("() => document.body.classList.contains('in-match')"), 'P 세로 킥오프', '')
    pg.evaluate("() => { try { DS.Match.setSpeed(4); } catch (e) {} }")
    got = None
    for _ in range(200):
        pg.wait_for_timeout(150)
        r = pg.evaluate("""() => { const e = document.getElementById('m-matchup'); if (!e || !e.classList.contains('on')) { return null; }
          const s = e.querySelector('span'), g = e.querySelector('.mu-go'); if (!s || !g) { return null; }
          const t = s.innerText || ''; if (t.length < 18) { return null; }
          const pr = document.querySelector('.pitch-wrap').getBoundingClientRect(), er = e.getBoundingClientRect();
          return { t: t, clipW: s.scrollWidth - s.clientWidth, clipH: s.scrollHeight - s.clientHeight,
            inPitch: er.left >= pr.left - 1 && er.right <= pr.right + 1, w: Math.round(er.width) }; }""")
        if r:
            got = r
            pg.screenshot(path=os.path.join(OUT, 'v199-portrait-callout.png'))
            break
    ck(bool(got) and got['clipW'] <= 0 and got['clipH'] <= 0 and got['inPitch'],
       'P 세로 콜아웃 잘림 0 · 피치 안', clean(json.dumps(got, ensure_ascii=False)))
    ck(not ERRS and not HERR, 'P 세로 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()
    br.close()
srv.shutdown()
print('\n===== 세로 %d PASS / %d FAIL =====' % (len(P), len(F)), flush=True)
