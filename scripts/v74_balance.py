"""v74 밸런스 측정 — OVR 차이 · 포메이션 상성 · 전술 운용 대조 시뮬.

사용:
  python3 scripts/v74_balance.py 20                 # 기본 시나리오 20경기씩
  SCEN='[["A",62,"4-4-2","balanced","4-4-2",67,{}]]' python3 scripts/v74_balance.py 12

시나리오 한 줄 = [이름, 홈OVR, 홈포메이션, 홈전술(legacy tactics), 원정포메이션, 원정OVR, 홈터치지시, (원정터치지시)]
  홈터치지시 = {"mentality":"defensive","pressing":"low","line":"deep","focus":"balance"}
"""
import os, sys, json, time, subprocess, statistics

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:/workspace/.cache/syslibs/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH',''))
CHROME = '/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome'
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('PORT', '8791'))
Q = '?v=74&b=77'
N = int(sys.argv[1]) if len(sys.argv) > 1 else 16
BASE_SEED = int(os.environ.get('SEED', '9100'))
SCEN = json.loads(os.environ.get('SCEN') or 'null')

BUILD_JS = r"""
(a) => {
  const hf = DS.FORMATIONS[a.hform] || DS.FORMATIONS['4-4-2'];
  const af = DS.FORMATIONS[a.aform] || DS.FORMATIONS['4-4-2'];
  function mkExact(pos, idx, tag, ovr) {
    let best = null, bestD = 99;
    for (let v = 1; v <= 10; v += 0.02) {
      const p = DS.makePlayer({ pos: pos, s: v, t: v, p: v, pot: 99, rarity: 'dong',
        trait: 'diligent', lock: 'fight', age: 25, tenure: 2, number: idx + 1, name: tag + '-' + (idx + 1) });
      const r = DS.ratingOf(p), d = Math.abs(r - ovr);
      if (d < bestD) { bestD = d; best = p; }
      if (r === ovr) { break; }
    }
    best.role = DS.pickRoleFor(best); best.pic = (idx * 7 + (tag === 'H' ? 1 : 3)) % 500 + 1;
    return best;
  }
  const home = [], awayP = [];
  for (let i = 0; i < 11; i++) {
    const s = hf.slots[i], t = af.slots[i];
    home.push({ player: mkExact(s.pos, i, 'H', a.hovr), role: s.role, pos: s.pos, x: s.x, y: s.y });
    awayP.push(mkExact(t.pos, i, 'A', a.aovr));
  }
  window.__B = {
    homeName: 'H', awayName: 'A', homeShort: 'H', awayShort: 'A',
    homeKit: '#2f8dff', awayKit: '#ff4b4b', homeEmblem: 1, awayEmblem: 2,
    lineup: home, bench: [], homeFormation: a.hform, awayPlayers: awayP, awayFormation: a.aform,
    homeTacticStyle: a.htac, awayTacticStyle: a.atac, homePower: a.hovr, awayPower: a.aovr,
    tactics: 'balanced', condition: 80, morale: 66,
    ctac: { line: 50, press: 50, wide: 50 }, deck: [], managerFx: {}, roles: {}, kind: 'league'
  };
  return true;
}
"""

SEED_JS = r"""
(seed) => { let a = seed | 0;
  Math.random = function () { a |= 0; a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  return true; }
"""

RUN_JS = r"""
(a) => {
  const M = DS.Match;
  if (M.running) { M.stop(); }
  M.start(Object.assign({}, window.__B));
  M.speed = 3;
  if (a.touch) { for (const k in a.touch) { M.setTouch(k, a.touch[k]); } }
  if (a.muov != null && M.qaMuOverride) { M.qaMuOverride(a.muov); }
  const r = M.qaSim();
  if (!r) { return null; }
  r.matchup = M.matchupInfo ? M.matchupInfo() : null;
  r.v69 = M.v69 ? M.v69() : null;
  r.v71 = M.v71 ? M.v71() : null;
  return r;
}
"""

DEFAULT = [
    # 이름, 홈OVR, 홈포메, 홈전술스타일, 원정포메, 원정OVR, 홈 터치지시, 원정 터치지시
    ['62v62 기준(4-4-2)', 62, '4-4-2', 'balanced', '4-4-2', 62, {}, {}],
    ['62v67 무난(4-4-2 vs 4-4-2)', 62, '4-4-2', 'balanced', '4-4-2', 67, {}, {}],
]


def reenter(pg):
    pg.goto('http://127.0.0.1:%d/%s' % (PORT, Q), wait_until='load')
    pg.wait_for_timeout(900)
    pg.evaluate("() => localStorage.clear()")
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1200)
    pg.evaluate("""() => { const G = DS.game, S = G.state(); S.tut = {done:true,step:0,runs:1}; G.save(); G.renderAll(); G.closeModal(); }""")
    pg.click('#screen-home [data-act="kickoff"]', force=True)
    pg.wait_for_timeout(1400)


def run_scen(pg, scen, n):
    name, hovr, hform, htac, aform, aovr, htouch = scen[:7]
    atouch = scen[7] if len(scen) > 7 else {}
    rows = []
    t0 = time.time()
    for i in range(n):
        if i and i % 10 == 0:
            reenter(pg)
        pg.evaluate(BUILD_JS, {'hform': hform, 'htac': htac, 'aform': aform, 'atac': 'balanced',
                               'hovr': hovr, 'aovr': aovr})
        pg.evaluate(SEED_JS, {'seed': BASE_SEED + i * 17 + len(name) * 131}.get('seed'))
        r = pg.evaluate(RUN_JS, {'touch': htouch or None, 'muov': (scen[8] if len(scen) > 8 else None)})
        if not r:
            print('  (시뮬 실패)')
            continue
        rows.append(r)
    if not rows:
        return None
    w = sum(1 for r in rows if r['home'] > r['away'])
    d = sum(1 for r in rows if r['home'] == r['away'])
    l = len(rows) - w - d
    gf = statistics.mean([r['home'] for r in rows])
    ga = statistics.mean([r['away'] for r in rows])
    shots = statistics.mean([r['shots']['home'] for r in rows])
    shotsA = statistics.mean([r['shots']['away'] for r in rows])
    xg = statistics.mean([r['xg']['home'] for r in rows])
    xgA = statistics.mean([r['xg']['away'] for r in rows])
    mu = rows[-1].get('matchup') or {}
    out = {
        'name': name, 'n': len(rows), 'w': w, 'd': d, 'l': l,
        'mu': {'score': (mu.get('home') or {}).get('score'), 'fit': (mu.get('home') or {}).get('fit'),
               'edge': (mu.get('home') or {}).get('edge'), 'aedge': (mu.get('away') or {}).get('edge'),
               'gap': mu.get('gap')},
        'wr': round(w / len(rows) * 100, 1), 'dr': round(d / len(rows) * 100, 1),
        'gf': round(gf, 2), 'ga': round(ga, 2), 'shots': round(shots, 1), 'shotsA': round(shotsA, 1),
        'xg': round(xg, 2), 'xga': round(xgA, 2), 'sec': round(time.time() - t0, 1)
    }
    print(json.dumps(out, ensure_ascii=False), flush=True)
    return out


def main():
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                           cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.0)
    try:
        with sync_playwright() as pw:
            br = pw.chromium.launch(executable_path=CHROME, args=['--no-sandbox', '--disable-dev-shm-usage'])
            ctx = br.new_context(viewport={'width': 844, 'height': 390}, is_mobile=True, has_touch=True)
            pg = ctx.new_page()
            errs = []
            pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:200]))
            pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
            pg.goto('http://127.0.0.1:%d/%s' % (PORT, Q), wait_until='load')
            pg.wait_for_timeout(1200)
            pg.evaluate("() => localStorage.clear()")
            pg.reload(wait_until='load')
            pg.wait_for_timeout(1500)
            pg.evaluate("""() => { const G = DS.game, S = G.state(); S.tut = {done:true,step:0,runs:1}; G.save(); G.renderAll(); G.closeModal(); }""")
            pg.click('#screen-home [data-act="kickoff"]', force=True)
            pg.wait_for_timeout(1600)
            res = []
            for scen in (SCEN or DEFAULT):
                r = run_scen(pg, scen, N)
                if r:
                    res.append(r)
            print('---- SUMMARY ----')
            for r in res:
                print('%-34s W%3d D%3d L%3d | 승률 %5.1f%% | %.2f-%.2f | 슛 %.1f-%.1f | xG %.2f-%.2f | mu %s'
                      % (r['name'], r['w'], r['d'], r['l'], r['wr'], r['gf'], r['ga'],
                         r['shots'], r['shotsA'], r['xg'], r['xga'], r.get('mu')))
            if errs:
                print('ERRS', errs[:5])
            br.close()
    finally:
        srv.terminate()


main()
