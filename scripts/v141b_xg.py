#!/usr/bin/env python3
"""v141b 검수 — 표시용 xG(dispXg) 실제 축구 기준 검증 하네스.

  python3 scripts/v141b_xg.py [경기수] [시드]
  DS_REPO=/workspace/ds-141-base python3 scripts/v141b_xg.py 24 20261210   # 기준(v141)

  같은 시드로 돌리면 v141 과 v141b 의 스코어·슈팅 수가 완전히 같아야 한다
  (표시 xG 만 바꾸고 골 추첨·RNG 흐름은 건드리지 않았다는 증거).
  출력: out/xg-<tag>.json (경기별·슛별 원자료 + 집계)
"""
import os, sys, json, functools, http.server, socketserver, threading, statistics

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.environ.get('DS_REPO') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9281'))
VER = os.environ.get('VER', '141&b=158')
TAG = os.environ.get('TAG', 'v141b')
N = int(sys.argv[1]) if len(sys.argv) > 1 else 24
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 20261210
OUT = os.path.join(REPO, 'out')
os.makedirs(OUT, exist_ok=True)


class _H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(_H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT
Q = '?v=%s&notitle=1&noopening=1' % VER

SEEDJS = """(n) => { let x = n >>> 0; Math.random = function () {
  x ^= x << 13; x >>>= 0; x ^= x >> 17; x ^= x << 5; x >>>= 0; return x / 4294967296; }; }"""

BOOT = """() => { localStorage.clear();
  if (DS.I18N && DS.I18N.lang !== 'ko') { DS.I18N.setLang('ko'); }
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
  return true; }"""

MATCH = """() => { if (!DS.Match.running) { return { err: 'notrunning' }; }
  const r = DS.Match.qaSim(); if (!r) { return { err: 'nosim' }; }
  const rep = (DS.Match.report && DS.Match.report()) || { shots: [] };
  const out = { home: r.home, away: r.away, xg: r.xg, shots: r.shots, poss: r.poss, clock: r.clock,
    log: (rep.shots || []).map(function (s) {
      return { side: s.side, xg: Math.round(s.xg * 1000) / 1000, on: s.onTarget ? 1 : 0,
        goal: s.isGoal ? 1 : 0, set: s.set ? 1 : 0 }; }) };
  out.modal = (function () { const m = document.getElementById('modal');
    return m && m.className.indexOf('on') >= 0 ? m.innerText.slice(0, 120).replace(/\\n/g, '|') : ''; })();
  return out; }"""

KICK = """() => { const S = DS.game.state(); S.condition = 95; DS.game.save();
  const k = document.querySelector('[data-act=\"kickoff\"]');
  if (!k) { return { err: 'nokick' }; }
  k.click(); return { ok: 1, round: S.round }; }"""

CLOSE = """() => { const m = document.getElementById('modal');
  if (m && m.className.indexOf('on') >= 0) {
    const b = [].slice.call(m.querySelectorAll('button')).filter(function (x) {
      const a = x.getAttribute('data-act'); return a === 'closemodal' || a === 'ok'; })[0];
    if (b) { b.click(); } else { DS.game.closeModal(); }
  }
  return true; }"""""

ERRS = []


def main():
    rows = []
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        pg = br.new_page()
        pg.add_init_script('(' + SEEDJS + ')(' + str(SEED) + ')')

        pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:200]))
        pg.on('console', lambda m: ERRS.append('console: ' + m.text[:200]) if m.type == 'error' else None)
        pg.set_viewport_size({'width': 844, 'height': 390})
        pg.goto(BASE + 'index.html' + Q)
        pg.wait_for_timeout(900)
        pg.evaluate("""async () => { try {
          const rs = await navigator.serviceWorker.getRegistrations();
          for (const r of rs) { await r.unregister(); }
          const ks = await caches.keys(); for (const k of ks) { await caches.delete(k); }
        } catch (e) {} return true; }""")
        pg.goto(BASE + 'index.html' + Q)
        pg.wait_for_timeout(1200)
        pg.evaluate(BOOT)
        pg.wait_for_timeout(300)
        # 경기 화면 재진입은 '킥오프' 클릭(=실제 경로)으로 한다. 화면은 경기를 나가면 지워진다.
        nokick = 0
        for i in range(N):
            r = None
            for attempt in range(3):
                k = pg.evaluate(KICK)
                if k.get('err'):
                    pg.evaluate(CLOSE)
                    pg.wait_for_timeout(500)
                    continue
                pg.wait_for_timeout(1100)
                r = pg.evaluate(MATCH)
                if r and not r.get('err'):
                    break
                pg.evaluate(CLOSE)
                pg.wait_for_timeout(600)
            if r and not r.get('err'):
                rows.append(r)
            else:
                nokick += 1
            pg.evaluate(CLOSE)
            pg.wait_for_timeout(700)
        print('kick misses:', nokick)
        br.close()

    # ── 집계
    shots = []
    zero = 0          # 슈팅 ≥1 인데 표시 xG 0.0
    tiny = 0          # 슈팅 ≥1 인데 표시 xG < 0.05
    gh = ga = xh = xa = sh = sa = 0
    win = draw = loss = 0
    for r in rows:
        gh += r['home']; ga += r['away']
        xh += r['xg']['home']; xa += r['xg']['away']
        sh += r['shots']['home']; sa += r['shots']['away']
        if r['shots']['home'] >= 1 and r['xg']['home'] < 0.004:
            zero += 1
        if r['shots']['away'] >= 1 and r['xg']['away'] < 0.004:
            zero += 1
        if r['shots']['home'] >= 1 and r['xg']['home'] < 0.05:
            tiny += 1
        if r['shots']['away'] >= 1 and r['xg']['away'] < 0.05:
            tiny += 1
        if r['home'] > r['away']:
            win += 1
        elif r['home'] == r['away']:
            draw += 1
        else:
            loss += 1
        for s in r['log']:
            shots.append(s)

    xs = [s['xg'] for s in shots]
    xs_on = [s['xg'] for s in shots if s['on']]
    xs_off = [s['xg'] for s in shots if not s['on']]
    gcount = sum(1 for s in shots if s['goal'])
    m = len(rows) or 1
    summ = {
        'tag': TAG, 'matches': len(rows), 'seed': SEED,
        'goals': gh + ga, 'goalsPerMatch': round((gh + ga) / m, 3),
        'xgTotal': round(xh + xa, 2), 'xgPerMatch': round((xh + xa) / m, 3),
        'ratioGoalsPerXg': round((gh + ga) / max(1e-9, xh + xa), 3),
        'ratioHome': round(gh / max(1e-9, xh), 3), 'ratioAway': round(ga / max(1e-9, xa), 3),
        'shots': sh + sa, 'shotsPerMatch': round((sh + sa) / m, 2),
        'shotsOnPerMatch': round(sum(1 for s in shots if s['on']) / m, 2),
        'shotXgMean': round(statistics.mean(xs), 4) if xs else 0,
        'shotXgMedian': round(statistics.median(xs), 4) if xs else 0,
        'shotXgMax': round(max(xs), 4) if xs else 0,
        'onTargetXgMean': round(statistics.mean(xs_on), 4) if xs_on else 0,
        'offTargetXgMean': round(statistics.mean(xs_off), 4) if xs_off else 0,
        'shotsUnder0.02': sum(1 for v in xs if v < 0.02),
        'bigChances': sum(1 for v in xs if v >= 0.30),
        'teamMatchZeroXg': zero, 'teamMatchUnder0.05Xg': tiny,
        'results': {'w': win, 'd': draw, 'l': loss},
        'winRate': round(win / m, 3),
        'errors': ERRS[:5]
    }
    path = os.path.join(OUT, 'xg-%s.json' % TAG)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump({'summary': summ, 'rows': rows}, f, ensure_ascii=False, indent=1)
    print(json.dumps(summ, ensure_ascii=False, indent=1))
    print('saved', path)


if __name__ == '__main__':
    main()
