#!/usr/bin/env python3
"""v139 — 2부 전력 분포: 우리 팀 전력(금카드 69) vs AI 20팀 · div2Boost 별 표시 전력."""
import os, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs-chromium')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 9277


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()

BOOT = """() => { localStorage.clear(); localStorage.setItem('dot-soccer-lang','ko'); DS.I18N.setLang('ko'); DS.game.defaultState();
    const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 };
    try { S.secretary.state().found = true; } catch (e) {}
    S.money = 120000; DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
    ['title-splash', 'opening', 'm-sec'].forEach(id => { const e = document.getElementById(id); if (e) { e.className = ''; e.style.display = 'none'; } }); }"""

GIFT = """() => { DS.V135.open(true); DS.V135.pick(11); const i = document.getElementById('v135-name'); if (i) { i.value = '금미들'; }
    DS.V135.claim(); const S = DS.game.state(); const p = S.squad.filter(x => x.openLegend)[0];
    return { ovr: p ? DS.ratingOf(p) : null, pos: p ? p.pos : null, power: DS.game.teamPower(), chem: null }; }"""

with sync_playwright() as p:
    br = p.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu'])
    pg = br.new_page(viewport={'width': 844, 'height': 390})
    pg.goto('http://127.0.0.1:%d/?v=139&b=154&notitle=1&noopening=1' % PORT, wait_until='load')
    pg.wait_for_timeout(1900)
    pg.evaluate(BOOT)
    pg.wait_for_timeout(250)
    base = pg.evaluate("() => DS.game.teamPower()")
    g = pg.evaluate(GIFT)
    pg.wait_for_timeout(200)
    print('teamPower — no gift', base, '· with gold 69', g)
    for boost in (2, 4, 4.5, 5, 6):
        r = pg.evaluate("""(b) => { DS.V106.div2Boost = b; const S = DS.game.state();
            const rows = S.table.map(x => ({ id: x.id, name: x.name,
              pow: x.id === 'me' ? DS.game.teamPower() : DS.game.effPowOf(DS.TEAMS.filter(t => t.id === x.id)[0]) }));
            const ai = rows.filter(x => x.id !== 'me').map(x => x.pow).sort((a, b2) => b2 - a);
            const me = rows.filter(x => x.id === 'me')[0];
            return { me: me ? me.pow : null, top5: ai.slice(0, 5), mid: ai.slice(7, 10), low3: ai.slice(-3),
              above: ai.filter(v => v > (me ? me.pow : 0)).length }; }""", boost)
        print('boost', boost, r)
    br.close()
