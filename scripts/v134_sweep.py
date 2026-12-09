#!/usr/bin/env python3
"""v134 밸런스 스윕 — 같은 스쿼드·같은 일정·같은 난수로 포메·성향 조합별 38라운드를 실엔진으로 돌린다.

  python3 scripts/v134_sweep.py                    # 기본 8조합 × 38R (병렬 3페이지)
  DS_ROUNDS=12 python3 scripts/v134_sweep.py       # 짧은 스윕(빠른 확인)
  DS_COMBOS="4-2-3-1W|tikitaka,4-4-2D|counter" python3 scripts/v134_sweep.py

설계 — 조합 간 차이를 '대형·성향'만 남긴다:
  · 라운드마다 상태를 __base(0R · 동급 감독 m01)로 되돌리고 S.round 만 r 로 둔다
    → 같은 스쿼드·같은 컨디션(95)·같은 상대·같은 순서
  · Math.random 을 라운드별 고정 시드로 바꿔 상대 스쿼드 생성·경기 난수를 조합 간 동일하게
출력: 조합별 승·무·패 · 승점 · 득실 · 슛(내/상대) · xG(내/상대)
결과 JSON: preview/v134_sweep.json
"""
import os, sys, json, functools, http.server, socketserver, threading, time
from concurrent.futures import ThreadPoolExecutor

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs-chromium')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9272'))
Q = '?v=133&b=148&notitle=1&noopening=1'
BASE = 'http://127.0.0.1:%d/' % PORT
ROUNDS = int(os.environ.get('DS_ROUNDS', '38'))
WORKERS = int(os.environ.get('DS_WORKERS', '3'))
COMBOS = [c.split('|') for c in os.environ.get(
    'DS_COMBOS',
    '4-2-3-1W|tikitaka,4-2-3-1W|gegenpress,4-2-3-1|balanced,'
    '4-3-3W|wingplay,3-5-2|gegenpress,4-1-4-1D|counter,4-4-2D|counter,5-3-2|counter').split(',')]


class _H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
_srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(_H, directory=REPO))
threading.Thread(target=_srv.serve_forever, daemon=True).start()

BOOT = """() => { localStorage.clear();
  DS.game.defaultState();
  const S = DS.game.state();
  S.tut = { done: true, step: 0, runs: 1 };
  S.secretary.tut.done = true; S.secretary.found = true; S.secretary.mgrPick = true; S.secretary.draft = true;
  S.guide = { done: {}, open: false, hidden: true, tips: true };
  S.totals.matches = 9; S.money = 250000; S.condition = 95; S.fans = 6400;
  S.events = { pending: null, log: [] }; S.retireAsk = [];
  DS.game.admin.set(true);
  DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
  const m = document.getElementById('m-sec'); if (m) { m.classList.remove('on'); m.innerHTML = ''; }
  document.body.classList.remove('sec-open');
  Math.random = function () { window.__sd = (window.__sd * 1103515245 + 12345) % 2147483648; return window.__sd / 2147483648; };
  window.__sd = 20261209;
  /* 감독 고정 — 동급 m01, 성향만 끼운다 */
  S.manager = 'm01';
  DS.managerOf('m01').tacticStyle = 'balanced';
  DS.game.save();
  window.__base = JSON.stringify(S);
  window.__squad = S.squad.map(function (p) { return { name: p.name, pos: p.pos, ovr: DS.ratingOf(p) }; });
  return { squad: S.squad.length, round: S.round, fixtures: S.fixtures.length, mgr: S.manager,
           power: S.squad.reduce(function (a, p) { return a + DS.ratingOf(p); }, 0) / S.squad.length }; }"""

START = """(o) => { const S = DS.game.state();
  const base = JSON.parse(window.__base);
  for (const k in S) { if (Object.prototype.hasOwnProperty.call(S, k)) { delete S[k]; } }
  for (const k in base) { if (Object.prototype.hasOwnProperty.call(base, k)) { S[k] = base[k]; } }
  DS.managerOf('m01').tacticStyle = o.style;
  DS.game.qa.doFormation(o.form);
  S.round = o.round;
  S.condition = 95;
  if (S.events) { S.events.pending = null; }
  window.__sd = 900000 + o.round * 7919;
  DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
  const m = document.getElementById('m-sec'); if (m) { m.classList.remove('on'); m.innerHTML = ''; }
  document.body.classList.remove('sec-open');
  const opp = DS.game.qa ? null : null;
  DS.game.qa.startForm(o.form, 'league');
  return { round: S.round, form: S.formation, style: DS.tacticStyle(DS.managerOf('m01').tacticStyle).key,
           lineup: S.lineup.slice() }; }"""

MATCH = """() => { try {
  return DS.Match.running ? DS.Match.skipToEnd() : { err: 'not-running' };
} catch (e) { return { err: String(e) }; } }"""

READ = """() => { const S = DS.game.state(); const r = S.lastReport || {};
  let v60 = null, mu = null;
  try { v60 = DS.Match.v60(); } catch (e) {}
  try { mu = DS.Match.matchupInfo(); } catch (e2) {}
  return { round: S.round, gf: r.homeScore, ga: r.awayScore, shots: r.shots, xg: r.xg,
           comp: r.competition, opp: r.awayName || '', venue: r.venue || '',
           line: v60 ? { h: Math.round(v60.line.home), a: Math.round(v60.line.away) } : null,
           block: v60 ? v60.block : null,
           press: v60 ? { h: v60.press.home, a: v60.press.away } : null,
           sty: v60 ? v60.style : null,
           mu: mu ? { gap: mu.gap, hEdge: mu.home && mu.home.edge, aEdge: mu.away && mu.away.edge,
                      hScore: mu.home && mu.home.score, aScore: mu.away && mu.away.score,
                      hFit: mu.home && mu.home.fit, aFit: mu.away && mu.away.fit,
                      axes: mu.axes, aForm: mu.away && mu.away.my, aStyle: mu.away && mu.away.dummy } : null }; }"""


def boot_page(br):
    pg = br.new_page()
    pg.set_viewport_size({'width': 844, 'height': 390})
    pg.goto(BASE + 'index.html' + Q)
    pg.wait_for_timeout(500)
    pg.evaluate("""async () => { try {
      const rs = await navigator.serviceWorker.getRegistrations(); for (const r of rs) { await r.unregister(); }
      const ks = await caches.keys(); for (const k of ks) { await caches.delete(k); }
    } catch (e) {} return true; }""")
    pg.goto(BASE + 'index.html' + Q)
    pg.wait_for_timeout(1100)
    info = pg.evaluate(BOOT)
    return pg, info


def run_combo(br, form, style, info=None):
    pg, info = boot_page(br)
    out = []
    for r in range(ROUNDS):
        pg.evaluate(START, {'form': form, 'style': style, 'round': r})
        pg.wait_for_timeout(130)
        if not pg.evaluate("() => !!(DS.Match && DS.Match.running)"):
            pg.wait_for_timeout(320)
            if not pg.evaluate("() => !!(DS.Match && DS.Match.running)"):
                pg.evaluate("() => { const b = document.querySelector('[data-act=\"condgo\"]'); if (b && !b.disabled) { b.click(); } }")
                pg.wait_for_timeout(380)
        sk = pg.evaluate(MATCH)
        pg.wait_for_timeout(190)
        rd = pg.evaluate(READ)
        rd['sk'] = sk
        out.append(rd)
    pg.close()
    return {'form': form, 'style': style, 'info': info, 'matches': out}


def summarize(res):
    ms = [m for m in res['matches'] if 'gf' in m]
    w = sum(1 for m in ms if m['gf'] > m['ga'])
    d = sum(1 for m in ms if m['gf'] == m['ga'])
    l = sum(1 for m in ms if m['gf'] < m['ga'])
    gf = sum(m['gf'] for m in ms)
    ga = sum(m['ga'] for m in ms)
    sh = [sum((m['shots'] or {}).get('home', 0) for m in ms), sum((m['shots'] or {}).get('away', 0) for m in ms)]
    xg = [sum((m['xg'] or [0, 0])[0] for m in ms), sum((m['xg'] or [0, 0])[1] for m in ms)]
    bad = [m for m in res['matches'] if 'gf' not in m or (m.get('sk') or {}).get('err')]
    mug = [m['mu']['gap'] for m in ms if m.get('mu') and m['mu'].get('gap') is not None]
    lines = [m['line']['h'] for m in ms if m.get('line')]
    return {'form': res['form'], 'style': res['style'], 'n': len(ms), 'w': w, 'd': d, 'l': l,
            'pts': w * 3 + d, 'gf': gf, 'ga': ga, 'gd': gf - ga,
            'shots': sh, 'xg': [round(xg[0], 1), round(xg[1], 1)], 'bad': len(bad),
            'muGap': round(sum(mug) / len(mug), 2) if mug else None,
            'lineH': round(sum(lines) / len(lines), 1) if lines else None,
            'muAxes': sorted(set(a['ax'] for m in ms if m.get('mu') and m['mu'].get('axes') for a in m['mu']['axes'] if a['v'] > 0))}


def worker(combo):
    with sync_playwright() as p:
        br = p.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu'])
        try:
            return run_combo(br, combo[0], combo[1])
        finally:
            br.close()


def main():
    t0 = time.time()
    results = []
    with ThreadPoolExecutor(max_workers=WORKERS) as ex:
        futs = [ex.submit(worker, c) for c in COMBOS]
        for f in futs:
            r = f.result()
            results.append(r)
            s = summarize(r)
            print('[%s %s] %d경기 %d승 %d무 %d패 · 승점 %d · %d:%d · 슛 %d:%d · xG %s · 상성 %s · 라인 %s%s' % (
                s['form'], s['style'], s['n'], s['w'], s['d'], s['l'], s['pts'], s['gf'], s['ga'],
                s['shots'][0], s['shots'][1], s['xg'], s['muGap'], s['lineH'],
                ('  BAD %d' % s['bad']) if s['bad'] else ''), flush=True)
    print('elapsed', round(time.time() - t0, 1), 's (workers %d, rounds %d)' % (WORKERS, ROUNDS))
    os.makedirs(os.path.join(REPO, 'preview'), exist_ok=True)
    out = [summarize(r) for r in results]
    out.sort(key=lambda s: -s['pts'])
    with open(os.path.join(REPO, 'preview', 'v134_sweep.json'), 'w') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print('--- 순위(승점) ---')
    for s in out:
        print('  %-10s %-11s %2d점  %d승%d무%d패  %d:%d  슛 %d:%d  xG %s  상성 %s  축 %s' % (
            s['form'], s['style'], s['pts'], s['w'], s['d'], s['l'], s['gf'], s['ga'],
            s['shots'][0], s['shots'][1], s['xg'], s['muGap'], ','.join(s['muAxes'])))


main()
