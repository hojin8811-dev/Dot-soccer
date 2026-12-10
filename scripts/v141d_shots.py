#!/usr/bin/env python3
"""v141d 캡처 — 평면 골대(상시/골 순간) · 가로 전술판 · 사선 회귀."""
import os, sys, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9317'))
VER = os.environ.get('VER', '141&b=160')
OUT = os.environ.get('OUT', '/workspace/downloads/v141d')
LIVE = os.environ.get('DS_LIVE', '') == '1'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else None
os.makedirs(OUT, exist_ok=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


if not LIVE:
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    BASE = 'http://127.0.0.1:%d/' % PORT

BOOT = """() => { localStorage.clear();
  DS.game.defaultState();
  const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 };
  S.secretary.tut.done = true; S.secretary.found = true; S.secretary.mgrPick = true; S.secretary.draft = true;
  S.guide = { done: {}, open: false, hidden: true, tips: true };
  S.totals.matches = 9; S.money = 250000; S.condition = 95; S.fans = 6400;
  S.events = { pending: null, log: [] }; S.retireAsk = []; S.openLegend = { got: 1, seen: 1 };
  DS.game.admin.set(true); DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
  const sec = document.getElementById('m-sec'); if (sec) { sec.classList.remove('on'); sec.innerHTML = ''; }
  const ts = document.getElementById('title-splash'); if (ts) { ts.style.display = 'none'; }
  document.body.classList.remove('sec-open');
  if (DS.I18N && DS.I18N.setLang) { DS.I18N.setLang('ko'); }
  DS.mgrFormationOf = function (m, f) { return f; }; DS.mgrOwnsFormation = function () { return true; };
  return true; }"""

errs = []
with sync_playwright() as pw:
    br = pw.chromium.launch()
    pg = br.new_page(viewport={'width': 844, 'height': 390})
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:240]))
    pg.on('console', lambda m: errs.append('console: ' + m.text[:200]) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
    pg.goto(BASE + 'index.html?v=%s&notitle=1&noopening=1' % VER)
    pg.wait_for_timeout(2500)
    pg.evaluate(BOOT)
    pg.wait_for_timeout(400)

    # ── 가로 전술판 (4-4-2W / 4-4-2D)
    for f in ('4-4-2W', '4-4-2D', '4-3-3W', '3-5-2W'):
        pg.evaluate("""(f) => { const S = DS.game.state(); S.formation = f; DS.game.save();
          DS.game.setTab('home'); DS.game.setTab('squad'); }""", f)
        pg.wait_for_timeout(700)
        pg.screenshot(path=os.path.join(OUT, 'squad-%s.png' % f))
        print('squad', f, pg.evaluate("""() => { const p = document.getElementById('pitch-squad');
          const r = p.getBoundingClientRect();
          return { w: Math.round(r.width), h: Math.round(r.height),
            toks: [...p.querySelectorAll('.tok')].map(t => [t.getAttribute('data-u'), t.getAttribute('data-v'),
              Math.round(t.getBoundingClientRect().left - r.left), Math.round(t.getBoundingClientRect().top - r.top)]) }; }"""))

    # ── 평면 경기
    pg.evaluate("""() => { const S = DS.game.state(); S.formation = '4-4-2W'; DS.game.save();
      DS.game.setTab('home'); const b = document.querySelector('[data-act="kickoff"]'); if (b) b.click(); }""")
    pg.wait_for_timeout(2200)
    pg.evaluate("() => { DS.Match.setIso(false); DS.Match.setView('full'); }")
    pg.wait_for_timeout(800)
    print('v141d', pg.evaluate("() => DS.Match.v141d && DS.Match.v141d()"))
    pg.evaluate("() => { DS.Match.pause(); }")
    pg.wait_for_timeout(200)
    pg.screenshot(path=os.path.join(OUT, 'flat-idle-full.png'))
    pg.screenshot(path=os.path.join(OUT, 'flat-goalL.png'), clip={'x': 0, 'y': 132, 'width': 90, 'height': 110})
    pg.screenshot(path=os.path.join(OUT, 'flat-goalR.png'), clip={'x': 550, 'y': 132, 'width': 91, 'height': 110})
    pg.screenshot(path=os.path.join(OUT, 'flat-bottom.png'), clip={'x': 0, 'y': 240, 'width': 641, 'height': 126})
    errs_now = list(errs)
    # 골 순간 철렁임 (home = 화면 오른쪽 골대 / away = 왼쪽)
    pg.evaluate("() => DS.Match.resume()")
    pg.wait_for_timeout(300)
    for sd, tag in (('home', 'R'), ('away', 'L')):
        pg.evaluate("(sd) => { DS.Match.qaNetFx(sd); DS.Match.pause(); }", sd)
        pg.wait_for_timeout(120)
        pg.screenshot(path=os.path.join(OUT, 'net-%s-full.png' % tag))
        if tag == 'R':
            pg.screenshot(path=os.path.join(OUT, 'net-%s-zoom.png' % tag), clip={'x': 550, 'y': 132, 'width': 91, 'height': 110})
        else:
            pg.screenshot(path=os.path.join(OUT, 'net-%s-zoom.png' % tag), clip={'x': 0, 'y': 132, 'width': 90, 'height': 110})
        pg.evaluate("() => DS.Match.resume()")
        pg.wait_for_timeout(200)
    # 실제 골 순간(카메라 줌·공 포함)
    pg.evaluate("() => { DS.Match.setIso(false); DS.Match.setView('broadcast'); }")
    pg.wait_for_timeout(500)
    print('goal', pg.evaluate("() => DS.Match.qaGoal('home')"))
    pg.wait_for_timeout(260)
    pg.screenshot(path=os.path.join(OUT, 'goal-live-flat.png'))
    pg.wait_for_timeout(1200)
    print('ballAt', pg.evaluate("() => ({ ball: DS.Match.qaDrawBall(), goal: DS.Match.v141d().goal.home, cam: DS.Match.viewState() })"))
    pg.screenshot(path=os.path.join(OUT, 'goal-live-flat2.png'))
    # 사선 회귀
    pg.evaluate("() => { DS.Match.setIso(true); }")
    pg.wait_for_timeout(700)
    pg.screenshot(path=os.path.join(OUT, 'iso-full.png'))
    pg.evaluate("() => { DS.Match.qaNetFx('home'); DS.Match.pause(); }")
    pg.wait_for_timeout(150)
    pg.screenshot(path=os.path.join(OUT, 'iso-net.png'))
    pg.evaluate("() => DS.Match.resume()")
    pg.wait_for_timeout(200)
    print('errs', errs_now[:3])
    br.close()
