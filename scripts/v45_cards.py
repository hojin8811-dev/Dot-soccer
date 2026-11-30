#!/usr/bin/env python3
"""v45 전술 카드 체감 대조 — 같은 스쿼드로 '전술 미사용 / 카드만 / 카드+터치라인'을 비교한다.

사용:
  python3 scripts/v45_cards.py                       # 62 vs 62 · 60 vs 64 · 각 30경기 · 3모드
  python3 scripts/v45_cards.py 62 62 12              # 홈 OVR · 원정 OVR · 경기 수
  python3 scripts/v45_cards.py 62 64 30 --modes=plain,cards
모드:
  plain  — 덱 없음 · 자동 없음 · 균형/보통/표준 (v44 기본)
  cards  — 덱 6장 · 자동 개입 ON · 균형/보통/표준
  both   — 덱 6장 · 자동 개입 ON · 총공세/전방 압박/라인 올리기 (적극 사용 · 고위험)
  att    — 덱 6장 · 자동 개입 ON · 공격적/전방 압박 + 커스텀 압박 70/측면 60 (권장 플레이)
QA: DS.Match.qaSim() 으로 90분을 한 번에 돌리고 득점·슈팅·xG·점유율·승률 + v45 계측을 집계한다.
"""
import json, os, subprocess, sys, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = ('/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                                 '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:'
                                 + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = '/workspace/dot-soccer-v42'
CHROME = '/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome'
PORT = int(os.environ.get('PORT', '8318'))
B = os.environ.get('BUILD', '47')
URL = os.environ.get('URL') or f'http://127.0.0.1:{PORT}/index.html?v=45&b={B}'

args = [a for a in sys.argv[1:] if not a.startswith('--')]
MODES = ['plain', 'cards', 'att']
COND = 80
MOR = 66
for a in sys.argv[1:]:
    if a.startswith('--modes='): MODES = a.split('=')[1].split(',')
    if a.startswith('--cond='): COND = int(a.split('=')[1])
    if a.startswith('--mor='): MOR = int(a.split('=')[1])
MATCHUPS = [(int(args[0]), int(args[1]), int(args[2]))] if len(args) >= 3 else [(62, 62, 30), (60, 64, 30)]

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
  const M = DS.Match, mode = args.mode;
  if (M.running) { M.stop(); }
  const cfg = Object.assign({}, window.__B);
  /* 카드 덱: 18종 중 대표 6장 (압박·공격·전개·템포·수비를 고루) */
  cfg.deck = (mode === 'plain') ? [] : ['gegen', 'halfspace', 'counter', 'tikitaka', 'longshot', 'parkbus'];
  M.start(cfg);
  M.setMissionForQA && M.setMissionForQA('corner3');
  if (mode === 'att') {
    M.setTouch('mentality', 'attacking');
    M.setTouch('pressing', 'high');
    M.setTouch('line', 'standard');
    M.setCustomTactics({ line: 50, press: 70, wide: 60 });
  }
  if (mode === 'both') {
    M.setTouch('mentality', 'allout');
    M.setTouch('pressing', 'high');
    M.setTouch('line', 'high');
  }
  if (mode !== 'plain') { M.setAuto(true); }
  const r = M.qaSim();
  r.v45 = M.v45 ? M.v45() : null;
  r.uses = M.hudNow ? M.hudNow().uses : null;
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
            for mode in MODES:
                games = []
                for i in range(n):
                    games.append(pg.evaluate(RUN_JS, {'mode': mode}))
                out.append({'pair': f'{h} vs {a}', 'ovr': ov, 'mode': mode, 'games': games})
        errs += pg.evaluate("() => (window.__DS_ERRS || [])")
        if errs:
            out.append({'errs': errs[:6]})
        b.close()
finally:
    srv.terminate()

report = []
for blk in out:
    if 'games' not in blk:
        report.append(blk); continue
    gs = [g for g in blk['games'] if g]
    n = len(gs)
    hw = sum(1 for g in gs if g['home'] > g['away'])
    aw = sum(1 for g in gs if g['away'] > g['home'])
    dr = sum(1 for g in gs if g['home'] == g['away'])
    hg = sum(g['home'] for g in gs); ag = sum(g['away'] for g in gs)
    hs = sum(g['shots']['home'] for g in gs); as_ = sum(g['shots']['away'] for g in gs)
    hx = sum(g['xg']['home'] for g in gs); ax = sum(g['xg']['away'] for g in gs)
    hposs = sum(g['poss'] for g in gs) / max(1, n)
    zz = sum(1 for g in gs if g['home'] == 0 and g['away'] == 0)
    v45 = gs[0].get('v45') or {}
    calls = sum((g.get('v45') or {}).get('calls', 0) for g in gs)
    uses = [g.get('uses') for g in gs if g.get('uses') is not None]
    report.append({
        'pair': blk['pair'], 'mode': blk['mode'], 'n': n,
        'win%': round(hw / n * 100), 'draw%': round(dr / n * 100), 'loss%': round(aw / n * 100),
        'goals_pm': f"{hg / n:.2f} : {ag / n:.2f}", 'shots_pm': f"{hs / n:.1f} : {as_ / n:.1f}",
        'xg_pm': f"{hx / n:.2f} : {ax / n:.2f}", 'poss_home%': round(hposs, 1),
        '0:0%': round(zz / n * 100),
        'cards_used_pm': round(sum(u for u in uses) / max(1, len(uses)), 1) if uses else None,
        'callouts_pm': round(calls / n, 1),
        'v45_sample': {k: v45.get(k) for k in ('pressTackle', 'counterTackle', 'tikiKeep', 'throughOk', 'longShot', 'lockSave', 'apexShot')},
        'scores': [f"{g['home']}:{g['away']}" for g in gs]
    })
print(json.dumps(report, ensure_ascii=False, indent=1))
