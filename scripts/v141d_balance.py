#!/usr/bin/env python3
"""v141d 밸런스 확인 — 터치라인 클램프가 경기 결과를 흔들지 않는지 10경기 표본."""
import os, functools, http.server, socketserver, threading, statistics

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9347'))
VER = os.environ.get('VER', '141&b=160')


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT

BOOT = """() => { localStorage.clear();
  DS.game.defaultState();
  const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 };
  S.secretary.tut.done = true; S.secretary.found = true; S.secretary.mgrPick = true; S.secretary.draft = true;
  S.guide = { done: {}, open: false, hidden: true, tips: true };
  S.totals.matches = 9; S.money = 250000; S.condition = 95;
  S.events = { pending: null, log: [] }; S.retireAsk = []; S.openLegend = { got: 1, seen: 1 };
  DS.game.admin.set(true); DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
  const sec = document.getElementById('m-sec'); if (sec) { sec.classList.remove('on'); sec.innerHTML = ''; }
  const ts = document.getElementById('title-splash'); if (ts) { ts.style.display = 'none'; }
  document.body.classList.remove('sec-open');
  DS.mgrFormationOf = function (m, f) { return f; }; DS.mgrOwnsFormation = function () { return true; };
  return true; }"""

with sync_playwright() as pw:
    br = pw.chromium.launch()
    pg = br.new_page(viewport={'width': 844, 'height': 390})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
    pg.goto(BASE + 'index.html?v=%s&notitle=1&noopening=1' % VER)
    pg.wait_for_timeout(2200)
    pg.evaluate(BOOT)
    rows = []
    for i in range(10):
        pg.evaluate("""() => { const S = DS.game.state(); S.condition = 95; DS.game.save();
          DS.game.setTab('home'); const b = document.querySelector('[data-act="kickoff"]'); if (b) b.click(); }""")
        pg.wait_for_timeout(1300)
        r = pg.evaluate("() => { const r = DS.Match.qaSim(); if (!r) { return null; } return { h: r.home, a: r.away, xg: r.xg, sh: r.shots }; }")
        if r:
            rows.append(r)
        pg.evaluate("""() => { const b = document.querySelector('[data-act="close"]'); if (b) b.click();
          DS.game.closeModal && DS.game.closeModal(); }""")
        pg.wait_for_timeout(350)
    goals = [r['h'] + r['a'] for r in rows]
    print('matches', len(rows), 'goals', goals)
    sh=[r['sh'] for r in rows if isinstance(r.get('sh'),(int,float))]
    print('평균 득점 %.2f · 슈팅 %s' % (statistics.mean(goals), ('%.1f'%statistics.mean(sh)) if sh else 'n/a'))
    print('0:0', sum(1 for r in rows if r['h'] + r['a'] == 0), '승/무/패',
          sum(1 for r in rows if r['h'] > r['a']), sum(1 for r in rows if r['h'] == r['a']), sum(1 for r in rows if r['h'] < r['a']))
    print('errs', errs[:2])
    br.close()
