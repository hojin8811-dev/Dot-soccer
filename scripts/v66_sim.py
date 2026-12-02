#!/usr/bin/env python3
"""v54 밸런스 시뮬 — 박스 안 침투·컷백 · 전 롤 특이점 · 레전드 필살기.

사용:
  python3 scripts/v66_sim.py                    # 62v62 30경기 · 70v60 18경기
  python3 scripts/v66_sim.py 62 62 40           # 홈 OVR · 원정 OVR · 경기 수

측정:
  · 경기당 득점·슈팅·xG·점유·0:0 비율 (기존 밸런스 유지: 62v62 1.8~2.3골 · 0:0 3~13%)
  · 박스 안 슈팅 비중·거리 밴드 (v48 회귀) · v49 연출 4종 발생 수 (회귀)
  · v50 공 물리: 프레임당 이동 > 3.5 인플레이 점프(텔레포트) 건수 · 최대 이동 · 스크립트 재배치
  · v50 쿠션 트래핑 횟수·최대 합류 거리 · 리시버 마중 · 루즈볼 굴림/회수 · 공 회전(스핀) 시간
  · v54 박스 안 슈팅 비중·컷백·원터치 슛 · 포처/타겟맨/폴스나인 움직임 · 레전드 필살기 발동
"""
import json, os, subprocess, sys, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = ('/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                                 '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:'
                                 + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = os.environ.get('ROOT', '/workspace/ds-v66')
CHROME = '/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome'
PORT = int(os.environ.get('PORT', '8366'))
B = os.environ.get('BUILD', '66')
BB = os.environ.get('BUST', '69')
URL = os.environ.get('URL') or f'http://127.0.0.1:{PORT}/index.html?v={B}&b={BB}'
TAG = 'v54'
COND = 80
MOR = 66

args = [a for a in sys.argv[1:] if not a.startswith('--')]
for a in sys.argv[1:]:
    if a.startswith('--tag='): TAG = a.split('=')[1]
    if a.startswith('--cond='): COND = int(a.split('=')[1])
    if a.startswith('--mor='): MOR = int(a.split('=')[1])
MATCHUPS = [(int(args[0]), int(args[1]), int(args[2]))] if len(args) >= 3 else [(62, 62, 30), (70, 60, 18)]
ZONEX = os.environ.get('ZONEX')
CUTSHOT = os.environ.get('CUTSHOT')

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
    /* v54 — 실제 경기와 같게 롤을 달고 뛴다(포처·타겟맨·폴스나인 등 11종 엔진 특이점 계측) */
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
    tactics: 'balanced', condition: COND, morale: MOR,
    ctac: { line: 50, press: 50, wide: 50 }, deck: [], managerFx: {}, roles: {},
    kind: 'league'
  };
  return { homeOvr: Math.round(home.reduce((a, h) => a + DS.ratingOf(h.player), 0) / 11 * 10) / 10,
           awayOvr: Math.round(awayP.reduce((a, h) => a + DS.ratingOf(h), 0) / 11 * 10) / 10 };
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
  if (M.setMissionForQA) { M.setMissionForQA('corner3'); }
  const r = M.qaSim();
  if (!r) { return null; }
  r.v21 = M.v21 ? M.v21() : null;
  r.v39 = M.v39 ? M.v39() : null;
  r.v48 = M.v48 ? M.v48() : null;
  r.v49 = M.v49 ? M.v49() : null;
  r.v50 = M.v50 ? M.v50() : null;
  r.v52 = M.v52 ? M.v52() : null;
  r.v54 = M.v54 ? M.v54() : null;
  r.v66 = M.v66 ? M.v66() : null;
  r.v65 = M.v65 ? M.v65() : null;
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
                ov = pg.evaluate(BUILD_JS, {'hovr': h, 'aovr': a, 'cond': COND, 'mor': MOR})  # 매 경기 새 스쿼드(성장 누적 제거)
                pg.evaluate(SEED_JS, 1000 + i)
                if ZONEX:
                    pg.evaluate("(z) => DS.Match.qaCrossX(+z)", ZONEX)
                if CUTSHOT:
                    pg.evaluate("(k) => DS.Match.qaCutShot(+k)", CUTSHOT)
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

    def avg_of(key, path):
        tot = 0
        for g in gs:
            cur = (g.get(key) or {})
            for k in path:
                cur = (cur or {}).get(k) if isinstance(cur, dict) else None
            if isinstance(cur, dict):
                cur = sum(x for x in cur.values() if isinstance(x, (int, float)))
            if isinstance(cur, (int, float)): tot += cur
        return tot / n

    p50 = [g.get('v50') or {} for g in gs]
    jumps = [x.get('jump', 0) for x in p50]
    jumpsx = [x.get('jumpScripted', 0) for x in p50]
    maxds = [x.get('maxD', 0) for x in p50]
    jlog = []
    for x in p50:
        jlog += (x.get('jumps') or [])[:3]

    report.append({
        'pair': blk['pair'], 'ovr': blk['ovr'], 'n': n,
        'win%': round(hw / n * 100), 'draw%': round(dr / n * 100), 'loss%': round(aw / n * 100),
        'goals_pm': f"{hg / n:.2f} : {ag / n:.2f}", 'total_goals_pm': round((hg + ag) / n, 2),
        '0:0%': round(zz / n * 100),
        'shots_pm': f"{hs / n:.1f} : {as_ / n:.1f}",
        'box_share%': round(hbox / max(1, hs + as_) * 100, 1),
        'mid_far_share%': round((bands[2] + bands[3] + bands[4]) / max(1, sum(bands)) * 100, 1),
        'xg_pm': f"{hx / n:.2f} : {ax / n:.2f}", 'poss_home%': round(hposs, 1),
        'act_pm': {k: round(sum(((g.get('v39') or {}).get('act') or {}).get(sd, {}).get(k, 0) for g in gs for sd in ('home', 'away')) / n, 1)
                   for k in ('pass', 'drib', 'shot', 'wide', 'cross', 'back')},
        'zone_pm': [round(sum(sum((((g.get('v39') or {}).get('zone') or {}).get(sd) or [0] * 5)[i] for sd in ('home', 'away')) for g in gs) / n, 1) for i in range(5)],
        'v21shots_pm': {k: round(sum((((g.get('v21') or {}).get('shots') or {}).get(k, 0)) for g in gs) / n, 1) for k in ('box', 'clear')},
        'v48_airCross_pm': round(avg_of('v48', ['airCross']), 2),
        'v48_finishShot_pm': round(avg_of('v48', ['finishShot']), 2),
        'v49': {
            'parry_pm': round(avg_of('v49', ['parry']), 2),
            'rebShot_pm': round(avg_of('v49', ['rebShot']), 2),
            'sweepTry_pm': round(avg_of('v49', ['sweepTry']), 2),
            'oneTwo_pm': round(avg_of('v49', ['oneTwo']), 2),
            'gkUp_pm': round(avg_of('v49', ['gkUpN']), 2),
            'waste_pm': round(avg_of('v49', ['waste']), 2),
        },
        'v66': {
            'zone_pm': round(sum(sum(((g.get('v66') or {}).get('zoneDec') or {}).values()) for g in gs) / n, 2),
            'cut_pm': round(sum(sum(((g.get('v66') or {}).get('cut') or {}).values()) for g in gs) / n, 2),
            'cross_pm': round(sum(sum(((g.get('v66') or {}).get('cross') or {}).values()) for g in gs) / n, 2),
            'cutin_pm': round(sum(sum(((g.get('v66') or {}).get('cutin') or {}).values()) for g in gs) / n, 2),
            'zone_foot_shots': sum((g.get('v66') or {}).get('crossShot', 0) for g in gs),
            'max_wide_deep_shot': max([(g.get('v66') or {}).get('wideDeepMax', 0) for g in gs] or [0]),
            'zone_shot_pm': round(sum((g.get('v66') or {}).get('crossShot', 0) for g in gs) / n, 2),
            'box_share%': round(sum((g.get('v66') or {}).get('boxShots', 0) for g in gs) /
                                max(1, sum((g.get('v66') or {}).get('logN', 0) for g in gs)) * 100, 1),
        },
        'v50': {
            'jump_total': sum(jumps), 'jump_per_match': round(sum(jumps) / n, 2),
            'jumpScripted_pm': round(sum(jumpsx) / n, 2),
            'maxD_pm': round(sum(maxds) / n, 2), 'maxD_worst': round(max(maxds), 2),
            'trap_pm': round(avg_of('v50', ['trap']), 1),
            'trapMaxD': round(max([x.get('trapMaxD', 0) for x in p50] or [0]), 2),
            'meetPass_pm': round(avg_of('v50', ['meetPass']), 1),
            'looseRoll_pm': round(avg_of('v50', ['looseRoll']), 1),
            'loosePick_pm': round(avg_of('v50', ['loosePick']), 1),
            'spinT_pm': round(avg_of('v50', ['spinT']), 1),
            'spinMax': round(max([x.get('spinMax', 0) for x in p50] or [0]), 1),
        },
        'v52': {
            'nnPx': round(sum((g.get('v52') or {}).get('nnPx') or 0 for g in gs) / n, 1),
            'nnMin': min([(g.get('v52') or {}).get('nnMin') or 999 for g in gs] or [0]),
            'nearPair%': round(sum((g.get('v52') or {}).get('nearPairPct') or 0 for g in gs) / n, 1),
            'opPair%': round(sum((g.get('v52') or {}).get('opPairPct') or 0 for g in gs) / n, 1),
            'ballNear': round(sum((g.get('v52') or {}).get('ballNear') or 0 for g in gs) / n, 2),
            'ballMax': max([(g.get('v52') or {}).get('ballMax') or 0 for g in gs] or [0]),
            'crowd%': round(sum((g.get('v52') or {}).get('crowdPct') or 0 for g in gs) / n, 1),
            'widthAvg': round(sum((g.get('v52') or {}).get('widthAvg') or 0 for g in gs) / n, 1),
            'widthMax': max([(g.get('v52') or {}).get('widthMax') or 0 for g in gs] or [0]),
            'lineDF': round(sum((g.get('v52') or {}).get('lineDF') or 0 for g in gs) / n, 1),
            'lineMF': round(sum((g.get('v52') or {}).get('lineMF') or 0 for g in gs) / n, 1),
            'lineFW': round(sum((g.get('v52') or {}).get('lineFW') or 0 for g in gs) / n, 1),
            'samples': round(sum((g.get('v52') or {}).get('samples') or 0 for g in gs) / n, 1),
        },
        'v54': {
            'boxPct_home': round(sum(((g.get('v54') or {}).get('boxPct') or {}).get('home', 0) for g in gs) / n, 1),
            'boxTight_share%': round(sum((((g.get('v54') or {}).get('boxTight') or {}).get('home', 0) + ((g.get('v54') or {}).get('boxTight') or {}).get('away', 0)) for g in gs) /
                                  max(1, sum((((g.get('v54') or {}).get('shot') or {}).get('home', 0) + ((g.get('v54') or {}).get('shot') or {}).get('away', 0)) for g in gs)) * 100, 1),
            'box_share%': round(sum((((g.get('v54') or {}).get('boxShot') or {}).get('home', 0) + ((g.get('v54') or {}).get('boxShot') or {}).get('away', 0)) for g in gs) /
                                  max(1, sum((((g.get('v54') or {}).get('shot') or {}).get('home', 0) + ((g.get('v54') or {}).get('shot') or {}).get('away', 0)) for g in gs)) * 100, 1),
            'cutback_pm': round(sum((((g.get('v54') or {}).get('cutback') or {}).get('home', 0) + ((g.get('v54') or {}).get('cutback') or {}).get('away', 0)) for g in gs) / n, 2),
            'cutShot_pm': round(sum((((g.get('v54') or {}).get('cutShot') or {}).get('home', 0) + ((g.get('v54') or {}).get('cutShot') or {}).get('away', 0)) for g in gs) / n, 2),
            'cutRecv_pm': round(sum((((g.get('v54') or {}).get('cutRecv') or {}).get('home', 0) + ((g.get('v54') or {}).get('cutRecv') or {}).get('away', 0)) for g in gs) / n, 2),
            'poachRun_pm': round(sum((((g.get('v54') or {}).get('poachRun') or {}).get('home', 0) + ((g.get('v54') or {}).get('poachRun') or {}).get('away', 0)) for g in gs) / n, 2),
            'targetLay_pm': round(sum((((g.get('v54') or {}).get('targetLay') or {}).get('home', 0) + ((g.get('v54') or {}).get('targetLay') or {}).get('away', 0)) for g in gs) / n, 2),
            'f9Burst_pm': round(sum((((g.get('v54') or {}).get('f9Burst') or {}).get('home', 0) + ((g.get('v54') or {}).get('f9Burst') or {}).get('away', 0)) for g in gs) / n, 2),
            'legend_pm': round(sum((((g.get('v54') or {}).get('legend') or {}).get('home', 0) + ((g.get('v54') or {}).get('legend') or {}).get('away', 0)) for g in gs) / n, 2),
            'legendKeys': sorted({e.get('key') for g in gs for e in ((g.get('v54') or {}).get('legendLog') or []) if isinstance(e, dict)}),
            'roleKinds': sorted({k for g in gs for side in ('home', 'away') for k in (((g.get('v54') or {}).get('roles') or {}).get(side) or [])}),
            'subSample': ((gs[0].get('v54') or {}).get('subs') or [])[:3],
        },
        'jump_samples': jlog[:4],
        'scores': [f"{g['home']}:{g['away']}" for g in gs],
    })
print(json.dumps(report, ensure_ascii=False, indent=1))
