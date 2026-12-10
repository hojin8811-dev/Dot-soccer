#!/usr/bin/env python3
"""v141e 캡처 — 기본(평면) 뷰 방송/전체 · 골대 정합 클로즈업 · 킥오프 센터서클 · 사선 회귀.
   OUT=downloads/v141e  DS_LIVE=1 이면 라이브.  VIEW=broadcast|full
"""
import os, sys, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9353'))
VER = os.environ.get('VER', '141&b=161')
OUT = os.environ.get('OUT', '/workspace/downloads/v141e')
LIVE = os.environ.get('DS_LIVE', '') == '1'
os.makedirs(OUT, exist_ok=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


BASE = 'https://hojin8811-dev.github.io/Dot-soccer/'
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
    pg.wait_for_timeout(2600)
    pg.evaluate(BOOT)
    pg.wait_for_timeout(400)
    pg.evaluate("""() => { const S = DS.game.state(); S.formation = '4-4-2W'; DS.game.save();
      DS.game.setTab('home'); const b = document.querySelector('[data-act="kickoff"]'); if (b) b.click(); }""")
    pg.wait_for_timeout(2400)
    # 킥오프 직후 = 센터서클 정합 확인용
    pg.evaluate("() => { DS.Match.setIso(false); DS.Match.setView('broadcast'); }")
    pg.wait_for_timeout(500)
    pg.evaluate("() => { DS.Match.pause(); }")
    pg.wait_for_timeout(150)
    pg.screenshot(path=os.path.join(OUT, 'flat-kickoff-broadcast.png'))
    print('kickoff', pg.evaluate("() => DS.Match.v141d()")['goal'])
    pg.evaluate("() => { DS.Match.setView('full'); }")
    pg.wait_for_timeout(700)
    pg.screenshot(path=os.path.join(OUT, 'flat-kickoff-full.png'))
    # 골대 좌우 클로즈업(캔버스 좌표 기준 잘라내기)
    box = pg.evaluate("""() => { const c = document.getElementById('m-pitch');
      const r = c.getBoundingClientRect(); return { x: r.left, y: r.top, w: r.width, h: r.height }; }""")
    print('canvas box', box)
    fs = pg.evaluate("() => DS.Match.v141d()")
    L = fs['goal']['away']['mouthWorld']; R = fs['goal']['home']['mouthWorld']
    pg.screenshot(path=os.path.join(OUT, 'flat-goalL-full.png'),
                  clip={'x': max(0, box['x'] + L[0] - 45), 'y': max(0, box['y'] + L[1] - 40), 'width': 90, 'height': 80})
    pg.screenshot(path=os.path.join(OUT, 'flat-goalR-full.png'),
                  clip={'x': box['x'] + R[0] - 45, 'y': max(0, box['y'] + R[1] - 40), 'width': 90, 'height': 80})
    pg.screenshot(path=os.path.join(OUT, 'flat-center-full.png'),
                  clip={'x': box['x'] + 320 - 90, 'y': max(0, box['y'] + 163 - 55), 'width': 180, 'height': 110})
    # 경기 진행 중(인플레이) 방송 뷰
    pg.evaluate("() => { DS.Match.resume(); }")
    pg.wait_for_timeout(9000)
    pg.screenshot(path=os.path.join(OUT, 'flat-play-broadcast.png'))
    pg.wait_for_timeout(2500)
    pg.screenshot(path=os.path.join(OUT, 'flat-play-broadcast2.png'))
    pg.evaluate("() => { DS.Match.setView('full'); }")
    pg.wait_for_timeout(900)
    pg.screenshot(path=os.path.join(OUT, 'flat-play-full.png'))
    print('flat view', pg.evaluate("() => DS.Match.v141d()"))
    # 사선 회귀
    pg.evaluate("() => { DS.Match.setIso(true); }")
    pg.wait_for_timeout(1200)
    pg.screenshot(path=os.path.join(OUT, 'iso-regression.png'))
    print('ERRS', len(errs), errs[:4])
    br.close()
