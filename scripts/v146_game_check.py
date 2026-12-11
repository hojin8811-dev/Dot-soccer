#!/usr/bin/env python3
"""v146 ④ 검증 — 시즌 AI-vs-AI 공식(simGoals)에 포메이션·성향이 실제로 걸리는가.

  python3 scripts/v146_game_check.py
  VER=146&b=170 python3 scripts/v146_game_check.py
"""
import os, json, functools, http.server, socketserver, threading
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9499'))
VER = os.environ.get('VER', '146&b=170')
BASE = 'http://127.0.0.1:%d/' % PORT
Q = '?v=%s&notitle=1&noopening=1' % VER


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()

BOOT = """() => {
  localStorage.clear();
  DS.game.defaultState();
  const S = DS.game.state();
  S.tut = { done: true, step: 0, runs: 1 };
  try { S.secretary.tut.done = true; S.secretary.found = true; S.secretary.mgrPick = true; S.secretary.draft = true; } catch (e) {}
  if (DS.I18N && DS.I18N.setLang) { DS.I18N.setLang('ko'); }
  S.condition = 95;
  DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
  const ts = document.getElementById('title-splash'); if (ts) { ts.style.display = 'none'; }
  const op = document.getElementById('opening'); if (op) { op.className = ''; op.style.display = 'none'; }
  return { ok: true };
}"""

PACES = """() => {
  const out = DS.game.qa.simPaces();
  const forms = {};
  out.forEach(function (p) { (forms[p.form] = forms[p.form] || []).push(p); });
  return { n: out.length, sample: out.slice(0, 6), forms: Object.keys(forms).map(function (k) {
    const a = forms[k];
    return { form: k, n: a.length, atk: Math.round(a.reduce(function (s, x) { return s + x.atk; }, 0) / a.length * 1000) / 1000,
      con: Math.round(a.reduce(function (s, x) { return s + x.con; }, 0) / a.length * 1000) / 1000,
      styles: a.map(function (x) { return x.style; }).filter(function (v, i, arr) { return arr.indexOf(v) === i; }) };
  }) };
}"""

GOALS_SIM = """() => {
  /* 전력 73:73 고정 · 상대는 4-4-2·균형 — 성향만 바꿨을 때 경기당 기대 득점 */
  const q = DS.game.qa;
  const out = {};
  [['4-3-3', 'gegenpress'], ['5-3-2', 'counter'], ['4-4-2', 'balanced'],
   ['4-2-3-1', 'wingplay'], ['4-4-2', 'tikitaka'], ['3-3-1-3', 'balanced']].forEach(function (c) {
    out[c[0] + '·' + c[1]] = q.simGoalMean(c[0], c[1], '4-4-2', 'balanced', 3000);
  });
  return out;
}"""

SEASON = """() => {
  const S = DS.game.state();
  let guard = 0;
  while (!S.seasonOver && guard++ < 60) { DS.game.simRound(); }
  const rows = S.table.map(function (r) { return { id: r.id, name: r.name, gf: r.gf, ga: r.ga, pts: r.pts, p: r.p || 0 }; });
  return { seasonOver: !!S.seasonOver, round: S.round, rows: rows.slice(0, 20) };
}"""


def main():
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        errs = []
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(BASE + 'index.html' + Q, wait_until='load')
        pg.wait_for_timeout(1500)
        print('boot', pg.evaluate(BOOT))
        print('paces', json.dumps(pg.evaluate(PACES), ensure_ascii=False)[:1200])
        # simGoals 를 페이지에서 직접 부르기 위한 노출(검증 전용)
        print('expose', pg.evaluate("() => { DS.__simGoals = DS.game.qa.__simGoals; DS.__simTeamOverride = null; return typeof DS.__simGoals; }"))
        print('goals', json.dumps(pg.evaluate(GOALS_SIM), ensure_ascii=False))
        print('season', json.dumps(pg.evaluate(SEASON), ensure_ascii=False)[:900])
        print('errs', len(errs), errs[:4])
        br.close()


main()
