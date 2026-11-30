#!/usr/bin/env python3
"""v45 카드별 영향력 — 카드 한 장을 '항상 켜 둔 채' 90분을 돌려 18종 각각의 엔진 효과를 잰다.

사용:
  python3 scripts/v45_cardsel.py                    # 62 vs 62 · 카드당 10경기 · 18종 + 기준선
  python3 scripts/v45_cardsel.py 62 62 8            # 홈 · 원정 · 경기 수
  python3 scripts/v45_cardsel.py 62 62 8 --only=gegen,counter,longshot
QA: DS.Match.qaSim({holdCard:key}) — 하네스 전용으로 버프를 계속 되살린다(지속시간은 data.js 그대로).
"""
import json, os, subprocess, sys, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = ('/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                                 '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:'
                                 + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = '/workspace/dot-soccer-v42'
CHROME = '/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome'
PORT = int(os.environ.get('PORT', '8319'))
B = os.environ.get('BUILD', '47')
URL = os.environ.get('URL') or f'http://127.0.0.1:{PORT}/index.html?v=45&b={B}'

args = [a for a in sys.argv[1:] if not a.startswith('--')]
ONLY = None
for a in sys.argv[1:]:
    if a.startswith('--only='): ONLY = a.split('=')[1].split(',')
MATCH = (int(args[0]), int(args[1]), int(args[2])) if len(args) >= 3 else (62, 62, 10)

BUILD_JS = r"""
(args) => {
  const HOVR = args.hovr, AOVR = args.aovr;
  const f = DS.FORMATIONS['4-4-2'];
  function mkExact(pos, idx, tag, ovr) {
    let best = null, bestD = 99;
    for (let v = 1; v <= 10; v += 0.01) {
      const p = DS.makePlayer({ pos: pos, s: v, t: v, p: v, pot: 99, rarity: 'dong',
        trait: 'diligent', lock: 'fight', age: 25, tenure: 2, number: idx + 1,
        name: tag + '-' + (idx + 1) });
      const r = DS.ratingOf(p), d = Math.abs(r - ovr);
      if (d < bestD) { bestD = d; best = p; }
      if (r === ovr) { break; }
    }
    best.lock = 'fight'; best.trait = 'diligent';
    best.pic = (idx * 7 + (tag === 'H' ? 1 : 3)) % 500 + 1;
    return best;
  }
  const home = [], awayP = [];
  for (let i = 0; i < 11; i++) {
    const s = f.slots[i];
    home.push({ player: mkExact(s.pos, i, 'H', HOVR), role: s.role, pos: s.pos, x: s.x, y: s.y });
    awayP.push(mkExact(s.pos, i, 'A', AOVR));
  }
  window.__B = {
    homeName: 'H', awayName: 'A', homeShort: 'H', awayShort: 'A',
    homeKit: '#2f8dff', awayKit: '#ff4b4b', homeEmblem: 1, awayEmblem: 2,
    lineup: home, bench: [], homeFormation: '4-4-2',
    awayPlayers: awayP, awayFormation: '4-4-2',
    homeTacticStyle: 'balanced', awayTacticStyle: 'balanced',
    homePower: HOVR, awayPower: AOVR,
    tactics: 'balanced', condition: 80, morale: 66,
    ctac: { line: 50, press: 50, wide: 50 }, deck: [], managerFx: {}, roles: {},
    kind: 'league'
  };
  return DS.CARDS.map(function (c) { return c.key; });
}
"""

RUN_JS = r"""
(args) => {
  const M = DS.Match;
  if (M.running) { M.stop(); }
  M.start(Object.assign({}, window.__B));
  const r = M.qaSim(args.card ? { holdCard: args.card } : {});
  r.v45 = M.v45 ? M.v45() : null;
  r.v39 = M.v39 ? M.v39() : null;
  return r;
}
"""

srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
out = []
try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=CHROME)
        pg = b.new_page(viewport={'width': 844, 'height': 390})
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        pg.goto(URL, wait_until='load')
        pg.evaluate("localStorage.clear()")
        pg.goto(URL, wait_until='load')
        pg.wait_for_timeout(1200)
        pg.evaluate("() => { const S=DS.game.state(); S.tut={done:true,step:0,runs:1}; DS.game.save(); DS.game.renderAll(); }")
        pg.click('#screen-home [data-act=\"kickoff\"]')
        pg.wait_for_timeout(2000)
        cards = pg.evaluate(BUILD_JS, {'hovr': MATCH[0], 'aovr': MATCH[1]})
        keys = [''] + [k for k in cards if (not ONLY or k in ONLY)]
        for key in keys:
            games = []
            for i in range(MATCH[2]):
                games.append(pg.evaluate(RUN_JS, {'card': key}))
            out.append({'card': key or 'none', 'games': games})
        errs += pg.evaluate("() => (window.__DS_ERRS || [])")
        if errs:
            out.append({'errs': errs[:6]})
        b.close()
finally:
    srv.terminate()

def avg(gs, f):
    return sum(f(g) for g in gs) / max(1, len(gs))

rep = []
for blk in out:
    if 'games' not in blk:
        rep.append(blk); continue
    gs = [g for g in blk['games'] if g]
    n = len(gs)
    rep.append({
        'card': blk['card'], 'n': n,
        'goals': round(avg(gs, lambda g: g['home']), 2),
        'conceded': round(avg(gs, lambda g: g['away']), 2),
        'shots': round(avg(gs, lambda g: g['shots']['home']), 1),
        'shots_ag': round(avg(gs, lambda g: g['shots']['away']), 1),
        'xg': round(avg(gs, lambda g: g['xg']['home']), 2),
        'xg_ag': round(avg(gs, lambda g: g['xg']['away']), 2),
        'poss': round(avg(gs, lambda g: g['poss']), 1),
        'v45': {k: round(avg(gs, lambda g: (g.get('v45') or {}).get(k, 0)), 1)
                for k in ('pressTackle', 'counterTackle', 'tikiKeep', 'throughOk', 'longShot', 'lockSave', 'apexShot')}
    })
print(json.dumps(rep, ensure_ascii=False, indent=1))
