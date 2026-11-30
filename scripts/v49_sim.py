#!/usr/bin/env python3
"""v49 밸런스 시뮬 — 진짜 축구 경기 연출 4종(세컨드볼·스위퍼 키퍼·원투·88분 극장골/시간 끌기).

사용:
  python3 scripts/v49_sim.py                    # 62v62 30경기 · 70v60 18경기
  python3 scripts/v49_sim.py 62 62 40           # 홈 OVR · 원정 OVR · 경기 수
  BUILD=49 URL=... python3 scripts/v49_sim.py   # 특정 빌드/라이브

측정:
  · 경기당 득점·슈팅·xG·점유·0:0 비율 (기존 밸런스 유지)
  · 박스 안 슈팅 비중·거리 밴드 (v48 회귀)
  · v49 ① 세컨드볼(골키퍼 쳐내기·골대) 발생·쇄도·슛·걷어내기
  · v49 ② 스위퍼 키퍼 시도·클리어·돌파 (1:1 칩슛)
  · v49 ③ 원투 시도·성공·오버래핑
  · v49 ④ 88분+ 골키퍼 공격 가담·헤더·득점 · 리드 팀 시간 끌기
"""
import json, os, subprocess, sys, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = ('/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                                 '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:'
                                 + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = '/workspace/dot-soccer-v42'
CHROME = '/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome'
PORT = int(os.environ.get('PORT', '8341'))
B = os.environ.get('BUILD', '49')
URL = os.environ.get('URL') or f'http://127.0.0.1:{PORT}/index.html?v={B}&b=51'
TAG = 'v49'
COND = 80
MOR = 66

args = [a for a in sys.argv[1:] if not a.startswith('--')]
for a in sys.argv[1:]:
    if a.startswith('--tag='): TAG = a.split('=')[1]
    if a.startswith('--cond='): COND = int(a.split('=')[1])
    if a.startswith('--mor='): MOR = int(a.split('=')[1])
MATCHUPS = [(int(args[0]), int(args[1]), int(args[2]))] if len(args) >= 3 else [(62, 62, 30), (70, 60, 18)]

BUILD_JS = r"""
(args) => {
  const HOVR = args.hovr, AOVR = args.aovr, COND = args.cond, MOR = args.mor;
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
    tactics: 'balanced', condition: COND, morale: MOR,
    ctac: { line: 50, press: 50, wide: 50 }, deck: [], managerFx: {}, roles: {},
    kind: 'league'
  };
  return { homeOvr: Math.round(home.reduce((a, h) => a + DS.ratingOf(h.player), 0) / 11 * 10) / 10,
           awayOvr: Math.round(awayP.reduce((a, h) => a + DS.ratingOf(h), 0) / 11 * 10) / 10 };
}
"""

RUN_JS = r"""
(args) => {
  const M = DS.Match;
  if (M.running) { M.stop(); }
  M.start(Object.assign({}, window.__B));
  if (M.setMissionForQA) { M.setMissionForQA('corner3'); }
  const r = M.qaSim();
  if (!r) { return null; }
  r.v21 = M.v21 ? M.v21() : null;
  r.v39 = M.v39 ? M.v39() : null;
  r.v48 = M.v48 ? M.v48() : null;
  r.v49 = M.v49 ? M.v49() : null;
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
        pg.click('#screen-home [data-act="kickoff"]')
        pg.wait_for_timeout(2000)
        for (h, a, n) in MATCHUPS:
            ov = pg.evaluate(BUILD_JS, {'hovr': h, 'aovr': a, 'cond': COND, 'mor': MOR})
            games = []
            for i in range(n):
                games.append(pg.evaluate(RUN_JS, {}))
            out.append({'pair': f'{h} vs {a}', 'ovr': ov, 'games': games})
        errs += pg.evaluate("() => (window.__DS_ERRS || [])")
        if errs:
            out.append({'errs': errs[:8]})
        b.close()
finally:
    srv.terminate()

report = []
for blk in out:
    if 'games' not in blk:
        report.append(blk); continue
    gs = [g for g in blk['games'] if g]
    n = len(gs)
    if not n:
        report.append({'pair': blk['pair'], 'n': 0}); continue
    hw = sum(1 for g in gs if g['home'] > g['away'])
    aw = sum(1 for g in gs if g['away'] > g['home'])
    dr = n - hw - aw
    hg = sum(g['home'] for g in gs); ag = sum(g['away'] for g in gs)
    hs = sum(g['shots']['home'] for g in gs); as_ = sum(g['shots']['away'] for g in gs)
    hx = sum(g['xg']['home'] for g in gs); ax = sum(g['xg']['away'] for g in gs)
    hposs = sum(g['poss'] for g in gs) / n
    zz = sum(1 for g in gs if g['home'] == 0 and g['away'] == 0)
    hbox = sum(((g.get('v21') or {}).get('shots') or {}).get('box', 0) for g in gs)
    bands = [0, 0, 0, 0, 0]
    for g in gs:
        sd = (g.get('v39') or {}).get('shotDist') or {}
        for side in ('home', 'away'):
            arr = sd.get(side) or []
            for i in range(min(5, len(arr))):
                bands[i] += arr[i] or 0

    def v49sum(path):
        tot = 0
        for g in gs:
            cur = (g.get('v49') or {})
            for k in path:
                cur = (cur or {}).get(k) if isinstance(cur, dict) else None
            if isinstance(cur, dict):
                cur = sum(x for x in cur.values() if isinstance(x, (int, float)))
            if isinstance(cur, (int, float)): tot += cur
        return tot / n

    v48s = [g.get('v48') for g in gs if g.get('v48')]
    def v48avg(path):
        tot = 0
        for v in v48s:
            cur = v
            for k in path:
                cur = (cur or {}).get(k) if isinstance(cur, dict) else None
            if isinstance(cur, dict):
                cur = sum(x for x in cur.values() if isinstance(x, (int, float)))
            if isinstance(cur, (int, float)): tot += cur
        return tot / max(1, len(v48s))

    report.append({
        'pair': blk['pair'], 'ovr': blk['ovr'], 'n': n,
        'win%': round(hw / n * 100), 'draw%': round(dr / n * 100), 'loss%': round(aw / n * 100),
        'goals_pm': f"{hg / n:.2f} : {ag / n:.2f}", 'total_goals_pm': round((hg + ag) / n, 2),
        '0:0%': round(zz / n * 100),
        'shots_pm': f"{hs / n:.1f} : {as_ / n:.1f}",
        'box_share%': round(hbox / max(1, hs + as_) * 100, 1),
        'mid_far_share%': round((bands[2] + bands[3] + bands[4]) / max(1, sum(bands)) * 100, 1),
        'xg_pm': f"{hx / n:.2f} : {ax / n:.2f}", 'poss_home%': round(hposs, 1),
        'v48_airCross_pm': round(v48avg(['airCross']), 2),
        'v48_finishShot_pm': round(v48avg(['finishShot']), 2),
        'v49': {
            'parry_pm': round(v49sum(['parry']), 2),
            'postReb_pm': round(v49sum(['postReb']), 2),
            'rebWin_pm': round(v49sum(['rebWin']), 2),
            'rebClear_pm': round(v49sum(['rebClear']), 2),
            'rebShot_pm': round(v49sum(['rebShot']), 2),
            'rebGoal_pm': round(v49sum(['rebGoal']), 2),
            'sweepTry_pm': round(v49sum(['sweepTry']), 2),
            'sweepClear_pm': round(v49sum(['sweepClear']), 2),
            'sweepBeaten_pm': round(v49sum(['sweepBeaten']), 2),
            'oneTwoTry_pm': round(v49sum(['oneTwoTry']), 2),
            'oneTwo_pm': round(v49sum(['oneTwo']), 2),
            'overlap_pm': round(v49sum(['overlap']), 2),
            'gkUp_pm': round(v49sum(['gkUpN']), 2),
            'gkUpHead_pm': round(v49sum(['gkUpHead']), 2),
            'gkUpGoal_pm': round(v49sum(['gkUpGoal']), 2),
            'waste_pm': round(v49sum(['waste']), 2),
        },
        'scores': [f"{g['home']}:{g['away']}" for g in gs],
    })
print(json.dumps(report, ensure_ascii=False, indent=1))
