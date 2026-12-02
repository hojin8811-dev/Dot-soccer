#!/usr/bin/env python3
"""v67 계측 — 수비라인 하프라인 제한 · 스페이싱 · 상대 뭉침 (v66 대조)

  ROOT=/workspace/ds-v66 python3 scripts/v67_probe.py 62 62 10 base
  ROOT=/workspace/ds-v67 python3 scripts/v67_probe.py 62 62 10 base
  ROOT=/workspace/ds-v67 python3 scripts/v67_probe.py 62 62 4 allout     # 상대 총공세 강제
  ROOT=/workspace/ds-v67 python3 scripts/v67_probe.py 62 62 4 trail     # 상대가 지고 있는 상황

측정(v52 계측기 그대로 + v67 계측기):
  · lineMax/lineAvg(수비라인 깊이) · overCap(상한 초과 표본) · alloutFrames
  · ballNearAvg/Max(팀별 공 주변 인원) · crowdPct(5명+ 프레임)
  · nnPx(같은 편 최근접 거리) · nearPairPct(붙은 쌍) · dfMfGap
"""
import json, os, subprocess, sys, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                      '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = os.environ.get('ROOT', '/workspace/ds-v67')
CHROME = '/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome'
PORT = int(os.environ.get('PORT', str(8400 + (os.getpid() % 200))))
B = os.environ.get('BUILD', '67')
BB = os.environ.get('BUST', '70')
URL = os.environ.get('URL') or f'http://127.0.0.1:{PORT}/index.html?v={B}&b={BB}'

args = [a for a in sys.argv[1:] if not a.startswith('--')]
HOVR = int(args[0]) if len(args) > 0 else 62
AOVR = int(args[1]) if len(args) > 1 else 62
N = int(args[2]) if len(args) > 2 else 10
MODE = args[3] if len(args) > 3 else 'base'
DEBUG = os.environ.get('DEBUG') == '1'
TUNE = json.loads(os.environ['TUNE']) if os.environ.get('TUNE') else None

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
    best.role = DS.pickRoleFor(best);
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
  return true;
}
"""

SEED_JS = r"""
(seed) => {
  let a = seed | 0;
  Math.random = function () { a |= 0; a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  return true;
}
"""

RUN_JS = r"""
(args) => {
  const M = DS.Match;
  if (M.running) { M.stop(); }
  M.start(Object.assign({}, window.__B));
  M.speed = 3;
  if (args.mode === 'allout' && M.qaPosture) { M.qaPosture('allout'); }
  if (args.mode === 'trail' && M.qaScore) { M.qaScore(0, 2); if (M.qaPosture) { M.qaPosture('attack'); } }
  if (args.mode === 'homeallout' && M.qaTouch) { M.qaTouch('allout', 'high', 'high'); }
  if (args.cap && M.qaLineCap) { M.qaLineCap(args.cap); }
  if (args.debug && M.qaHi) { M.qaHi(true); }
  if (args.tune && M.qaTune) { M.qaTune(args.tune); }
  const r = M.qaSim();
  if (!r) { return null; }
  r.v52 = M.v52 ? M.v52() : null;
  r.v67 = M.v67 ? M.v67() : null;
  r.v66 = M.v66 ? M.v66() : null;
  r.dbg = (args.debug && M.qaHiDump) ? M.qaHiDump() : null;
  return r;
}
"""

srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.2)
games = []
errs = []
try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=CHROME)
        pg = b.new_page(viewport={'width': 844, 'height': 390})
        pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        pg.goto(URL, wait_until='load')
        pg.evaluate("localStorage.clear()")
        pg.goto(URL, wait_until='load')
        pg.wait_for_timeout(1200)
        pg.evaluate("() => { const S=DS.game.state(); S.tut={done:true,step:0,runs:1}; DS.game.save(); DS.game.renderAll(); }")
        pg.click('#screen-home [data-act="kickoff"]')
        pg.wait_for_timeout(1800)
        for i in range(N):
            pg.evaluate(BUILD_JS, {'hovr': HOVR, 'aovr': AOVR})
            pg.evaluate(SEED_JS, 5000 + i)
            g = pg.evaluate(RUN_JS, {'mode': MODE, 'cap': 0, 'debug': DEBUG, 'tune': TUNE})
            if g:
                g['seed'] = 5000 + i
                games.append(g)
        errs += pg.evaluate("() => (window.__DS_ERRS || [])")
        b.close()
finally:
    srv.terminate()

n = len(games) or 1


def avg(getter, nd=2):
    vals = [getter(g) for g in games]
    vals = [v for v in vals if isinstance(v, (int, float))]
    return round(sum(vals) / len(vals), nd) if vals else None


print(f'ROOT={ROOT} mode={MODE} games={len(games)}')
print('goals', round(sum(g['home'] + g['away'] for g in games) / n, 2),
      '| 0:0%', round(sum(1 for g in games if g['home'] == 0 and g['away'] == 0) / n * 100),
      '| shots', round(sum(g['shots']['home'] + g['shots']['away'] for g in games) / n, 1),
      '| xG', round(sum(g['xg']['home'] + g['xg']['away'] for g in games) / n, 2))
for side in ('home', 'away'):
    print(f'-- {side}')
    print('  blk   max', max(((g.get('v67') or {}).get('blkMax', {}).get(side) or 0) for g in games),
          'p90', avg(lambda g, s=side: (g.get('v67') or {}).get('blkP90', {}).get(s)),
          '| lineY max', max(((g.get('v67') or {}).get('lineYMax', {}).get(side) or 0) for g in games),
          'p90', avg(lambda g, s=side: (g.get('v67') or {}).get('lineYP90', {}).get(s)),
          'overLineCap', sum(((g.get('v67') or {}).get('overCapLine', {}).get(side) or 0) for g in games))
    print('  line  max', max(((g.get('v67') or {}).get('lineMax', {}).get(side) or 0) for g in games),
          'p90', avg(lambda g, s=side: (g.get('v67') or {}).get('lineP90', {}).get(s)),
          'n', avg(lambda g, s=side: (g.get('v67') or {}).get('lineN', {}).get(s), 0),
          'avg', avg(lambda g, s=side: (g.get('v67') or {}).get('lineAvg', {}).get(s)),
          'maxLead', max((g['v67']['lineMaxLead'][side] if g.get('v67') else 0) for g in games),
          'overCap', sum((g['v67']['overCap'][side] if g.get('v67') else 0) for g in games),
          'alloutF', sum((g['v67']['alloutFrames'][side] if g.get('v67') else 0) for g in games),
          'attackF', sum((g['v67']['attackFrames'][side] if g.get('v67') else 0) for g in games))
    print('  crowd avg', avg(lambda g, s=side: (g.get('v67') or {}).get('ballNearAvg', {}).get(s)),
          'max', max(((g.get('v67') or {}).get('ballNearMax', {}).get(side) or 0) for g in games),
          'crowdPct', avg(lambda g, s=side: (g.get('v67') or {}).get('crowdPct', {}).get(s)),
          '| nnPx', avg(lambda g, s=side: (g.get('v67') or {}).get('nnPx', {}).get(s)),
          '| nnMin', min([g['v67']['nnMin'][side] for g in games if g.get('v67') and g['v67']['nnMin'][side]] or [0]))
print()
print('-- shared')
print('  nearPairPct', avg(lambda g: (g.get('v52') or {}).get('nearPairPct')),
      '| v52 ballNear', avg(lambda g: (g.get('v52') or {}).get('ballNear')),
      '| v52 crowdPct', avg(lambda g: (g.get('v52') or {}).get('crowdPct')),
      '| v52 nnPx', avg(lambda g: (g.get('v52') or {}).get('nnPx')),
      '| widthAvg', avg(lambda g: (g.get('v52') or {}).get('widthAvg')))
print('  v52 lines home DF/MF/FW', avg(lambda g: (g.get('v52') or {}).get('lineDF')),
      avg(lambda g: (g.get('v52') or {}).get('lineMF')),
      avg(lambda g: (g.get('v52') or {}).get('lineFW')),
      '| DF-MF gap', (lambda a, b: None if a is None or b is None else round(abs(a - b), 2))(
          avg(lambda g: (g.get('v52') or {}).get('lineDF'), 1), avg(lambda g: (g.get('v52') or {}).get('lineMF'), 1)))
print('  carrierMin', avg(lambda g: (g.get('v67') or {}).get('carrierMin')),
      '| inReach%', avg(lambda g: (g.get('v67') or {}).get('carrierInReachPct')),
      '| near%', avg(lambda g: (g.get('v67') or {}).get('carrierNearPct')),
      '| reachPx', avg(lambda g: (g.get('v67') or {}).get('ballReachPx')))
print('  dfMfGap', avg(lambda g: (g.get('v67') or {}).get('dfMfGap')),
      '| tokenDia', avg(lambda g: (g.get('v67') or {}).get('tokenDia')),
      '| sepK', avg(lambda g: (g.get('v67') or {}).get('sepK')))
if DEBUG:
    for g in games:
        for r in (g.get('dbg') or [])[:8]:
            print('DBG', json.dumps(r, ensure_ascii=False))
if errs:
    print('ERRS', errs[:5])
