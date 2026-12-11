#!/usr/bin/env python3
"""v149 결정성 검증 — 같은 시드로 90분 풀엔진을 여러 번 돌려 결과·슛·xG 가 100% 같은지.

  python3 scripts/v149_det.py            # 같은 페이지 3회 + 새 페이지 2회
  DS_SEED=20261211 DS_GAP=1500 python3 scripts/v149_det.py
"""
import os, json
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
import importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('bal2', os.path.join(HERE, 'v146_bal2.py'))
bal2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(bal2)

SEEDJS = """(o) => {
  window.__squad(o.form, 'H'); window.__squad(o.awayForm || '4-4-2', 'A');
  window.__xs = (o.seed >>> 0) || 1;
  Math.random = function () {
    let x = window.__xs;
    x ^= x << 13; x >>>= 0; x ^= x >>> 17; x ^= x << 5; x >>>= 0;
    window.__xs = x; return x / 4294967296;
  };
}"""

RUN = """(o) => {
  const cfg = JSON.parse(JSON.stringify(window.__tpl));
  const home = window.__squad(o.form, 'H');
  const away = window.__squad(o.awayForm || '4-4-2', 'A');
  cfg.lineup = home; cfg.bench = [];
  cfg.awayPlayers = away.map(function (x) { return x.player; });
  cfg.homeFormation = o.form; cfg.awayFormation = o.awayForm || '4-4-2';
  cfg.homeTacticStyle = o.style; cfg.awayTacticStyle = o.awayStyle || 'balanced';
  window.__origStart.call(DS.Match, cfg);
  if (DS.Match.qaV146) { DS.Match.qaV146(1); }
  const r = DS.Match.qaRunTo(92, 900000);
  const h = DS.Match.v21().hud;
  const out = { score: [DS.Match.homeScore, DS.Match.awayScore], shots: h.shots, onT: h.onTarget,
    xg: h.xg, pos: h.poss, min: r.min };
  DS.Match.stop();
  return out;
}"""

def newpage(br):
    pg = br.new_page(viewport={'width': 844, 'height': 390})
    pg.goto(bal2.BASE + 'index.html' + bal2.Q, wait_until='load'); pg.wait_for_timeout(1500)
    pg.evaluate(bal2.BOOT); pg.evaluate(bal2.CAPTURE); pg.wait_for_timeout(500)
    pg.evaluate(bal2.CAPTURE2)
    return pg

def main():
    seed = int(os.environ.get('DS_SEED', '20261211'))
    gap = int(os.environ.get('DS_GAP', '0'))
    o = {'form': '4-4-2', 'style': 'balanced', 'awayForm': '4-4-2', 'awayStyle': 'balanced'}
    rows = []
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu'])
        pg = newpage(br)
        pg.evaluate(SEEDJS, dict(o, seed=4242)); print('  예열', pg.evaluate(RUN, o)['score'])
        for k in range(3):
            if gap: pg.wait_for_timeout(gap)
            pg.evaluate(SEEDJS, dict(o, seed=seed))
            r = pg.evaluate(RUN, o); rows.append(('같은%d' % k, r))
            print('  같은 페이지 %d  %s  슛 %s  xG %s' % (k, r['score'], r['shots'], r['xg']))
        pg.close()
        for k in range(2):
            p2 = newpage(br)
            p2.evaluate(SEEDJS, dict(o, seed=4242)); p2.evaluate(RUN, o)
            p2.evaluate(SEEDJS, dict(o, seed=seed))
            r = p2.evaluate(RUN, o); rows.append(('새%d' % k, r))
            print('  새 페이지 %d  %s  슛 %s  xG %s' % (k, r['score'], r['shots'], r['xg']))
            p2.close()
        br.close()
    keys = ['score', 'shots', 'onT', 'xg']
    same = all(rows[0][1][k] == r[1][k] for r in rows[1:] for k in keys)
    print('== 같은 시드 %d회 완전 일치: %s' % (len(rows), same))
    if not same:
        for k in keys:
            print('   ', k, [r[1][k] for r in rows])

main()
