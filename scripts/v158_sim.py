#!/usr/bin/env python3
"""v158 참고용 시뮬 — ⑥ 겹침·반칙 ⑧ 체력 ⑨ 문전 혼전 A/B 측정.

  python3 scripts/v158_sim.py --matches 3

  · 같은 시드로 'v158 켬(겹침 0.90·체력 강화)' 과 'v157 끔(겹침 1.30·체력 기존)' 을 번갈아 돌린다.
  · 화면·세이브에는 영향 없음(화면 검수는 scripts/v158_check.py).
"""
import os, json, argparse, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9597'))
VER = os.environ.get('VER', '158&b=185')
BASE = 'http://127.0.0.1:%d/' % PORT
Q = '?v=%s&notitle=1&noopening=1' % VER


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()

SEED = """(n) => { let x = n >>> 0; Math.random = function () { x ^= x << 13; x >>>= 0; x ^= x >> 17; x ^= x << 5; x >>>= 0; return x / 4294967296; }; }"""

BOOT = """() => {
  localStorage.clear(); DS.game.defaultState();
  const S = DS.game.state();
  S.tut = { done: true, step: 0, runs: 1 };
  try { S.secretary.state().found = true; } catch (e) {}
  S.money = 200000;
  if (DS.I18N && DS.I18N.setLang) { DS.I18N.setLang('ko'); }
  DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
  if (DS.Match && DS.Match.qaTurbo) { DS.Match.qaTurbo(true); }
  const ms = document.getElementById('m-sec'); if (ms) { ms.remove(); }
  const ts = document.getElementById('title-splash'); if (ts) { ts.style.display = 'none'; }
  const op = document.getElementById('opening'); if (op) { op.className = ''; op.style.display = 'none'; }
}"""

READ = """() => {
  const M = DS.Match, a = M.v159(), f = M.v98();
  return { score: [M.homeScore, M.awayScore], t: a.t, cfg: a.cfg, sepCfg: a.sep,
    fouls: f.t.fouls, pk: f.t.pk, cards: f.t.cards, duelRoll: f.t.duelRoll };
}"""


def run(pg, seed, on, fm):
    pg.evaluate(BOOT)
    pg.wait_for_timeout(80)
    pg.evaluate(SEED, seed)
    pg.evaluate("(f) => DS.game.qa.startForm(f, 'league')", fm)
    # v158 스위치(A/B): 켬 = V159 on + carrierSepK 0.90 / 끔 = v157 동작
    pg.evaluate("(on) => { DS.Match.qaV159({ on: !!on }); DS.Match.qaTune({ carrierSepK: on ? 0.90 : 1.30 }); }", bool(on))
    pg.wait_for_timeout(200)
    if not pg.evaluate("() => !!(DS.Match && DS.Match.running)"):
        return None
    res = pg.evaluate("() => DS.Match.qaSim({ maxMin: 110 })")
    r = pg.evaluate(READ)
    r['sim'] = res
    pg.evaluate("() => { try { DS.Match.stop(); } catch(e) {} }")
    pg.evaluate("() => { DS.game.state().tut.done = true; DS.game.closeModal(); }")
    pg.wait_for_timeout(100)
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--matches', type=int, default=3)
    ap.add_argument('--seed', type=int, default=11)
    ap.add_argument('--fm', default='4-4-2')
    ap.add_argument('--json', default='')
    a = ap.parse_args()
    rows, errs = [], []
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and '404' not in m.text else None)
        pg.on('pageerror', lambda e: errs.append('PAGEERROR ' + str(e)))
        pg.goto(BASE + Q, wait_until='load')
        pg.wait_for_timeout(1800)
        pg.evaluate(BOOT)
        pg.wait_for_timeout(200)
        for i in range(a.matches):
            for on in (True, False):
                r = run(pg, a.seed + i * 17, on, a.fm)
                if not r:
                    print('match %d did not start' % i)
                    continue
                r['on'] = on
                rows.append(r)
                print('M%-2d %s  %d:%d  슛 %d/%d  xG %.2f/%.2f  반칙 %d/%d  PK %d/%d  경고 %d  겹침평균 %.2f지름(1.0미만 %.1f%%) 최소 %.2f  쇄도 %d  혼전슛 %d' % (
                    i, 'v158' if on else 'v157', r['score'][0], r['score'][1],
                    r['sim']['shots']['home'], r['sim']['shots']['away'],
                    r['sim']['xg']['home'], r['sim']['xg']['away'],
                    r['fouls']['home'], r['fouls']['away'], r['pk']['home'], r['pk']['away'],
                    r['cards']['home'] + r['cards']['away'],
                    r['t']['sepAvgK'] or 0, r['t']['sepTightPct'] or 0, r['t']['sepMinK'],
                    r['t']['rebSurge'], r['t']['rebShot']), flush=True)
        br.close()
    print('\n== 합계 ==')
    for on in (True, False):
        sel = [r for r in rows if r['on'] == on]
        if not sel:
            continue
        n = len(sel)
        g = sum(r['score'][0] + r['score'][1] for r in sel)
        sh = sum(r['sim']['shots']['home'] + r['sim']['shots']['away'] for r in sel)
        xg = sum(r['sim']['xg']['home'] + r['sim']['xg']['away'] for r in sel)
        f = sum(r['fouls']['home'] + r['fouls']['away'] for r in sel)
        pk = sum(r['pk']['home'] + r['pk']['away'] for r in sel)
        sa = sum((r['t']['sepAvgK'] or 0) for r in sel) / n
        st = sum((r['t']['sepTightPct'] or 0) for r in sel) / n
        rs = sum(r['t']['rebSurge'] for r in sel)
        rb = sum(r['t']['rebShot'] for r in sel)
        print('%s · %d경기 · 골 %.2f · 슛 %.1f · xG %.2f · 반칙 %.2f · PK %.2f · 겹침평균 %.2f지름 · 1지름미만 %.1f%% · 쇄도 %.1f · 혼전슛 %.1f' % (
            'v158 켬' if on else 'v157 끔', n, g / n, sh / n, xg / n, f / n, pk / n, sa, st, rs / n, rb / n))
    print('콘솔 오류(404 제외) %d %s' % (len(errs), errs[:3]))
    if a.json:
        with open(a.json, 'w') as fh:
            json.dump(dict(rows=rows, errs=errs), fh, ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
