#!/usr/bin/env python3
"""v43 경기력 중첩 실험 — 각성·패시브·감독 스킬·숙련도·시설이 겹칠 때의 전력/결과.

사용: python3 scripts/v43_stack.py [출력json] [모드]
  모드 stack(전부) · bare(기본) · all(둘 다)
"""
import json, os, subprocess, sys, time
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = ('/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                                 '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:'
                                 + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright
ROOT = os.environ.get('ROOT', '/workspace/dot-soccer-v42')
CHROME = '/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome'
PORT = int(os.environ.get('PORT', '8306'))
B = os.environ.get('B', '44'); V = os.environ.get('V', '42')
OUT = sys.argv[1] if len(sys.argv) > 1 else '/workspace/tmp/v43_stack.json'
MODE = sys.argv[2] if len(sys.argv) > 2 else 'all'
N = int(os.environ.get('N', '8'))

SETUP_JS = r"""(args) => {
  const G = DS.game, S = G.state();
  S.tut = { done: true, step: 0, runs: 1 };
  S.condition = 92; S.morale = 80;
  S.formation = '4-2-3-1';
  const st = S.lineup.map(id => S.squad.find(p => p.id === id)).filter(Boolean);
  const f = DS.FORMATIONS[S.formation];
  st.forEach((p, i) => {
    const sl = f.slots[i]; if (!sl) { return; }
    p.apt = p.apt || {}; p.apt[sl.pos] = 10; p.pos = sl.pos;
    p.age = 24; p.pot = 99;
  });
  function setV(v) { st.forEach(p => { p.s = v; p.t = v; p.p = v; p.stats = DS.statSheet(p); }); }
  let lo = 3, hi = 9.9, v = 0;
  for (let k = 0; k < 40; k++) {
    v = (lo + hi) / 2; setV(v);
    if (G.teamPower() < args.target) { lo = v; } else { hi = v; }
  }
  setV((lo + hi) / 2);
  const power = G.teamPower();
  if (args.stack) {
    // 시설 10
    Object.keys(S.facilities).forEach(k => { S.facilities[k] = 10; });
    // 감독 스킬 16
    DS.MGR_SKILLS.forEach(b => b.nodes.forEach(n => { S.v42.skills[n.k] = 1; }));
    // 숙련도 5
    S.v42.formExp[S.formation] = 68;
    // 연구 전부 (패시브 8종 해금)
    DS.RESEARCH.forEach(r => { S.v42.research[r.k] = 1; });
    // 각성 5 + 패시브 Lv3 × 2
    const keys = DS.PASSIVES.map(p => p.k);
    st.forEach((p, i) => {
      p.awaken = 5; p.pot = Math.min(99, p.pot);
      ensurePlayerV42(p);
      p.pass[0] = { k: keys[i % keys.length], lv: 3 };
      p.pass[1] = { k: keys[(i + 1) % keys.length], lv: 3 };
    });
    function ensurePlayerV42(p) {
      if (typeof p.awaken !== 'number') { p.awaken = 0; }
      if (!Array.isArray(p.pass)) { p.pass = [null, null]; }
    }
  }
  G.save();
  const v42 = G.v42Payload ? null : null;
  return { power: G.teamPower(), v: Math.round(v * 100) / 100,
           skills: G.skillsOwned().length, formLv: G.formLv().lv, items: G.v42().items };
}"""

RUN_JS = r"""(args) => {
  const G = DS.game, M = DS.Match, S = G.state();
  const out = [];
  for (let ti = 0; ti < args.opps.length; ti++) {
    const o = args.opps[ti];
    const games = [];
    for (let g = 0; g < args.n; g++) {
      let cfg;
      if (o.tower) {
        const q = G.qaCfg('tower', { floor: o.tower });
        cfg = q.cfg;
      } else if (o.cont) {
        const q = G.qaCfg('cont', { teamId: o.id });
        cfg = q && q.cfg;
      } else {
        const q = G.qaCfg('smatch', { teamId: o.id });
        cfg = q && q.cfg;
      }
      if (!cfg) { games.push({ err: 'nocfg' }); continue; }
      if (M.running) { M.stop(); }
      M.start(cfg);
      const r = M.qaSim();
      if (!r) { games.push({ err: 'nosim' }); continue; }
      games.push({ h: r.home, a: r.away, shots: r.shots.home, sa: r.shots.away,
                   xg: r.xg.home, xa: r.xg.away, poss: r.poss, gap: r.gap });
    }
    out.push({ name: o.name, strength: o.strength, tower: o.tower || 0, games: games });
  }
  return { power: G.teamPower(), out: out };
}"""

OPPS = [
    {'name': '2부 중위', 'id': 'D2_10', 'strength': 60},
    {'name': '1부 중위', 'id': 'D1_10', 'strength': 74},
    {'name': '1부 최강', 'id': 'D1_1', 'strength': 88},
    {'name': '타워 10층', 'tower': 10, 'strength': 90},
    {'name': '1부 2위', 'id': 'D1_2', 'strength': 86},
]

srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.0)
res = {}
try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=CHROME, args=['--no-sandbox', '--autoplay-policy=no-user-gesture-required'])
        errs = []
        URL = f'http://127.0.0.1:{PORT}/index.html?v={V}&b={B}'
        for mode in (['stack', 'bare'] if MODE == 'all' else [MODE]):
            ctx = b.new_context(viewport={'width': 844, 'height': 390})
            pg = ctx.new_page()
            pg.on('pageerror', lambda e: errs.append(str(e)[:250]))
            pg.goto(URL, wait_until='load')
            pg.wait_for_timeout(1000)
            pg.click('#screen-home [data-act="kickoff"]')
            pg.wait_for_timeout(1300)
            pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); }")
            # opponent ids
            opps = pg.evaluate("""() => {
              const t = DS.TEAMS.filter(x => x);
              const d1 = t.filter(x => x.division === 1).sort((a,b)=>b.strength-a.strength);
              const d2 = t.filter(x => x.division === 2).sort((a,b)=>b.strength-a.strength);
              return { d1top: d1[0].id, d1second: d1[1].id, d1mid: d1[Math.floor(d1.length/2)].id,
                       d2mid: d2[Math.floor(d2.length/2)].id, d1n: d1.length, d2n: d2.length,
                       max1: d1[0].strength, max2: d2[0].strength };
            }""")
            pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); }")
            pg.click('#screen-home') if False else None
            setup = pg.evaluate(SETUP_JS, {'target': 80, 'stack': mode == 'stack'})
            opps2 = [dict(o) for o in OPPS]
            opps2[0]['id'] = opps['d2mid']; opps2[1]['id'] = opps['d1mid']; opps2[2]['id'] = opps['d1top']
            opps2[4]['id'] = opps['d1second']
            t0 = time.time()
            r = pg.evaluate(RUN_JS, {'n': N, 'opps': opps2})
            res[mode] = {'setup': setup, 'result': r, 'opps': opps, 'sec': round(time.time() - t0, 1)}
            print(mode, 'power', setup['power'], 'elapsed', round(time.time() - t0, 1))
        res['errs'] = errs[:10]
        res['dsErrs'] = pg.evaluate("window.__DS_ERRS")
        b.close()
finally:
    srv.terminate()
with open(OUT, 'w') as f:
    json.dump(res, f, ensure_ascii=False, indent=1)
print('saved', OUT)
