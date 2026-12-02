#!/usr/bin/env python3
"""v69 계측 — 퇴장(10v11) 현실화 · 포메이션/전술 움직임 실측

  ROOT=/workspace/ds-v68 python3 scripts/v69_probe.py 62 62 8 base
  ROOT=/workspace/ds-v68 python3 scripts/v69_probe.py 62 62 8 red home 25     # 홈 1명 25분 퇴장
  ROOT=/workspace/ds-v68 python3 scripts/v69_probe.py 62 62 8 red home 25 0   # v69 OFF (v68 A/B)
  ROOT=/workspace/ds-v68 python3 scripts/v69_probe.py 62 62 6 shape 4-3-3 tikitaka
  ROOT=/workspace/ds-v68 python3 scripts/v69_probe.py 62 62 6 shape 3-5-2 wingplay

측정:
  · goals/0:0/슈팅/xG/점유
  · v69: 그룹별 평균 좌표(공 소유/수비), 패스 거리·종류 비중, 삼각 지원 비율
  · red: 퇴장 시점 스냅샷 대비 이후 구간 점유·슈팅·xG
"""
import json, os, subprocess, sys, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                      '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = os.environ.get('ROOT', '/workspace/ds-v68')
CHROME = '/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome'
PORT = int(os.environ.get('PORT', str(8600 + (os.getpid() % 200))))
B = os.environ.get('BUILD', '69')
BB = os.environ.get('BUST', '72')
URL = os.environ.get('URL') or f'http://127.0.0.1:{PORT}/index.html?v={B}&b={BB}'

args = [a for a in sys.argv[1:] if not a.startswith('--')]
HOVR = int(args[0]) if len(args) > 0 else 62
AOVR = int(args[1]) if len(args) > 1 else 62
N = int(args[2]) if len(args) > 2 else 6
MODE = args[3] if len(args) > 3 else 'base'
RED_SIDE = args[4] if len(args) > 4 else 'home'
RED_MIN = float(args[5]) if len(args) > 5 else 25
V69ON = int(args[6]) if len(args) > 6 else 1
HFORM = args[7] if len(args) > 7 else '4-4-2'
HTAC = args[8] if len(args) > 8 else 'balanced'
AFORM = os.environ.get('AFORM', '4-4-2')
ATAC = os.environ.get('ATAC', 'balanced')

BUILD_JS = r"""
(a) => {
  const HOVR = a.hovr, AOVR = a.aovr;
  const hf = DS.FORMATIONS[a.hform] || DS.FORMATIONS['4-4-2'];
  const af = DS.FORMATIONS[a.aform] || DS.FORMATIONS['4-4-2'];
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
    const s = hf.slots[i];
    home.push({ player: mkExact(s.pos, i, 'H', HOVR), role: s.role, pos: s.pos, x: s.x, y: s.y });
    const t = af.slots[i];
    awayP.push(mkExact(t.pos, i, 'A', AOVR));
  }
  window.__B = {
    homeName: 'H', awayName: 'A', homeShort: 'H', awayShort: 'A',
    homeKit: '#2f8dff', awayKit: '#ff4b4b', homeEmblem: 1, awayEmblem: 2,
    lineup: home, bench: [], homeFormation: a.hform,
    awayPlayers: awayP, awayFormation: a.aform,
    homeTacticStyle: a.htac, awayTacticStyle: a.atac,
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
(a) => {
  const M = DS.Match;
  if (M.running) { M.stop(); }
  M.start(Object.assign({}, window.__B));
  M.speed = 3;
  if (M.qaV69) { M.qaV69(a.on); }
  if (a.tune && M.qaV69Tune) { M.qaV69Tune(a.tune); }
  if (a.mode === 'red' && M.qaRed) { M.qaRed(a.side, a.min); }
  const r = M.qaSim();
  if (!r) { return null; }
  r.v69 = M.v69 ? M.v69() : null;
  r.v67 = M.v67 ? M.v67() : null;
  r.v66 = M.v66 ? M.v66() : null;
  UI = null;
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
            pg.evaluate(BUILD_JS, {'hovr': HOVR, 'aovr': AOVR, 'hform': HFORM, 'aform': AFORM,
                                   'htac': HTAC, 'atac': ATAC})
            pg.evaluate(SEED_JS, 7000 + i)
            g = pg.evaluate(RUN_JS, {'mode': MODE, 'side': RED_SIDE, 'min': RED_MIN, 'on': V69ON,
                                     'tune': (json.loads(os.environ['TUNE']) if os.environ.get('TUNE') else None)})
            if g:
                g['seed'] = 7000 + i
                games.append(g)
        errs += pg.evaluate("() => (window.__DS_ERRS || [])")
        b.close()
finally:
    srv.terminate()

n = len(games) or 1


def avg(fn, nd=2):
    vals = [fn(g) for g in games]
    vals = [v for v in vals if isinstance(v, (int, float))]
    return round(sum(vals) / len(vals), nd) if vals else None


def med(fn, nd=2):
    vals = sorted(fn(g) for g in games if isinstance(fn(g), (int, float)))
    if not vals:
        return None
    return round(vals[len(vals) // 2], nd)


print(f'ROOT={ROOT} mode={MODE} games={len(games)} V69on={V69ON} H={HFORM}/{HTAC} A={AFORM}/{ATAC} OVR={HOVR}/{AOVR}')
print('goals', avg(lambda g: g['home'] + g['away']),
      '| home', avg(lambda g: g['home']), 'away', avg(lambda g: g['away']),
      '| 0:0%', round(sum(1 for g in games if g['home'] == 0 and g['away'] == 0) / n * 100),
      '| shots', avg(lambda g: g['shots']['home'] + g['shots']['away']),
      '| xG', avg(lambda g: g['xg']['home'] + g['xg']['away']),
      '| poss', avg(lambda g: g['poss']))
print('win home/draw/away', sum(1 for g in games if g['home'] > g['away']),
      sum(1 for g in games if g['home'] == g['away']), sum(1 for g in games if g['home'] < g['away']))

# 퇴장 이후 구간
if MODE == 'red':
    def seg(g):
        v = g.get('v69') or {}
        red = (v.get('red') or {}).get(RED_SIDE) or []
        if not red:
            return None
        s = red[0]
        tot_p = v['poss']['home'] + v['poss']['away']
        snap_p = s['poss']['home'] + s['poss']['away']
        home_p_after = v['poss']['home'] - s['poss']['home']
        tot_after = tot_p - snap_p
        if tot_after <= 0.1:
            return None
        return {
            'min': s['min'],
            'possH': round(home_p_after / tot_after * 100, 1),
            'shotsH': g['shots']['home'] - s['shots']['home'],
            'shotsA': g['shots']['away'] - s['shots']['away'],
            'xgH': round(g['xg']['home'] - s['xg']['home'], 2),
            'xgA': round(g['xg']['away'] - s['xg']['away'], 2),
            'shortPossPct': round(v['short'][RED_SIDE]['poss'] / max(0.01, v['short'][RED_SIDE]['poss'] + v['short'][('away' if RED_SIDE == 'home' else 'home')]['poss']) * 100, 1),
            'shortSecs': round(v['short'][RED_SIDE]['secs'], 1)
        }
    segs = [seg(g) for g in games]
    segs = [s for s in segs if s]
    if segs:
        print('-- red segment (%s %s분 퇴장, %d경기)' % (RED_SIDE, RED_MIN, len(segs)))
        for k in ('min', 'possH', 'shotsH', 'shotsA', 'xgH', 'xgA', 'shortPossPct', 'shortSecs'):
            print('  %-13s' % k, round(sum(s[k] for s in segs) / len(segs), 2))

# 포메이션/전술 지문
def grpv(g, side, grp, field, bucket='grp'):
    v = g.get('v69') or {}
    d = (v.get(bucket) or {}).get(side) or {}
    r = d.get(grp)
    return r.get(field) if r else None


for side in ('home', 'away'):
    print(f'-- {side} 인 포제션 그룹 평균좌표')
    for grp in ('DF', 'MF', 'FW'):
        print('  %-4s' % grp,
              'x', avg(lambda g, s=side, q=grp: grpv(g, s, q, 'x')),
              '(폭 sd', avg(lambda g, s=side, q=grp: grpv(g, s, q, 'sdX')), ')',
              'y', avg(lambda g, s=side, q=grp: grpv(g, s, q, 'y')), 'n', avg(lambda g, s=side, q=grp: grpv(g, s, q, 'n'), 0))
    print('  수비 시 y  DF', avg(lambda g, s=side: grpv(g, s, 'DF', 'y', 'grpDef')),
          'MF', avg(lambda g, s=side: grpv(g, s, 'MF', 'y', 'grpDef')),
          'FW', avg(lambda g, s=side: grpv(g, s, 'FW', 'y', 'grpDef')))
    print('  pass avgD', avg(lambda g, s=side: ((g.get('v69') or {}).get('pass') or {}).get(s, {}).get('avgD')),
          'short%', avg(lambda g, s=side: ((g.get('v69') or {}).get('pass') or {}).get(s, {}).get('shortPct')),
          'long%', avg(lambda g, s=side: ((g.get('v69') or {}).get('pass') or {}).get(s, {}).get('longPct')),
          'through%', avg(lambda g, s=side: ((g.get('v69') or {}).get('pass') or {}).get(s, {}).get('throughPct')),
          'cross%', avg(lambda g, s=side: ((g.get('v69') or {}).get('pass') or {}).get(s, {}).get('crossPct')),
          'crossN', avg(lambda g, s=side: ((g.get('v69') or {}).get('pass') or {}).get(s, {}).get('crossN')),
          'switch%', avg(lambda g, s=side: ((g.get('v69') or {}).get('pass') or {}).get(s, {}).get('switchPct')))
    print('  tri two%', avg(lambda g, s=side: ((g.get('v69') or {}).get('tri') or {}).get(s, {}).get('twoPct')),
          'ok%', avg(lambda g, s=side: ((g.get('v69') or {}).get('tri') or {}).get(s, {}).get('okPct')),
          '| shapeFrames', avg(lambda g, s=side: ((g.get('v69') or {}).get('shapeFrames') or {}).get(s), 0),
          '| freeMan', avg(lambda g, s=side: ((g.get('v69') or {}).get('freeMan') or {}).get(s), 0))

print('-- keys')
for g in games[:3]:
    v = g.get('v69') or {}
    print('  ', {k: (g[k] if k in ('home', 'away') else None) for k in ('home', 'away')},
          'red', len(((v.get('red') or {}).get('home') or [])), len(((v.get('red') or {}).get('away') or [])),
          'poss', v.get('poss'), 'active', v.get('active'))
# 선수별 평균 좌표(포진이 실제로 그려지는지)
if os.environ.get('PLAYERS') != '0':
    def ppos(g, side, name, f, bucket='pos'):
        v = g.get('v69') or {}
        r = ((v.get(bucket) or {}).get(side) or {}).get(name)
        return r.get(f) if r else None
    print('-- home 선수별 평균 좌표 (공 소유 시 / 수비 시)')
    names = {}
    for g in games:
        v = g.get('v69') or {}
        for nm, r in ((v.get('posIn') or {}).get('home') or {}).items():
            names[nm] = r
    rows = sorted(names.items(), key=lambda kv: kv[1]['base'])
    for nm, r in rows:
        ax = sum((ppos(g, 'home', nm, 'x', 'posIn') or 0) for g in games) / len(games)
        ay = sum((ppos(g, 'home', nm, 'y', 'posIn') or 0) for g in games) / len(games)
        dx = sum((ppos(g, 'home', nm, 'x', 'posDef') or 0) for g in games) / len(games)
        dy = sum((ppos(g, 'home', nm, 'y', 'posDef') or 0) for g in games) / len(games)
        print('   %-6s %-4s base=%5.1f  공격 x=%5.1f y=%5.1f (prog=%.2f)   수비 x=%5.1f y=%5.1f (prog=%.2f)' % (
            nm, r['pos'], r['base'], ax, ay, (120 - ay) / 120, dx, dy, (120 - dy) / 120))
    v67 = games[0].get('v67') or {}
    print('-- v67 스페이싱/블록',
          'nearPair%', v67.get('nearPairPct'), '| nnPx', v67.get('nnPx'),
          '| crowd%', v67.get('crowdPct'), '| dfMfGap', v67.get('dfMfGap'),
          '| blkMax', v67.get('blkMax'), '| carrierInReach%', v67.get('carrierInReachPct'))
    print('   v52', {k: (games[0].get('v52') or {}).get(k) for k in ('nearPairPct', 'nnPx', 'crowdPct', 'ballNear', 'widthAvg')})
if errs:
    print('ERRS', errs[:5])
