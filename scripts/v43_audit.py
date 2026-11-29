#!/usr/bin/env python3
"""v43 감사 — 수입/지출 표 · 성장 속도 실측 (실제 코드 경로만 사용)."""
import json, os, subprocess, sys, time
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = ('/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                                 '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:'
                                 + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright
ROOT = '/workspace/dot-soccer-v42'
CHROME = '/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome'
PORT = 8301
B = os.environ.get('B', '44')
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.0)

CONST_JS = r"""() => {
  const out = {};
  out.fac = DS.FACILITIES.map(f => ({ key: f.key, base: f.base, grow: f.grow,
     cost: [0,1,2,3,4,5,6,7,8,9].map(lv => DS.facilityCost(f, lv)) }));
  out.repTiers = DS.REP_TIERS.map(t => ({ lv: t.lv, name: t.name, need: t.need }));
  out.tower = DS.TOWER.map(t => ({ n: t.n, strength: t.strength, rule: t.rule, reward: t.reward }));
  out.research = DS.RESEARCH.map(r => ({ k: r.k, cost: r.cost }));
  out.skills = DS.MGR_SKILLS.map(b => ({ key: b.key, nodes: b.nodes.map(n => ({ k: n.k, cost: n.cost })) }));
  out.passives = DS.PASSIVES.map(p => ({ k: p.k, fx: p.fx }));
  out.passCost = [1,2].map(lv => DS.PASSIVE_COST(lv));
  out.expToNext = [0,1,5,10,15,20,22,25,28,30,32,35,40].map(l => DS.expToNext(l));
  out.contPrize = DS.CONT_PRIZE; out.contChamp = DS.CONT_CHAMP; out.contRep = DS.CONT_REP;
  out.contClubs = DS.CONT_CLUBS.map(c => ({ name: c.short, strength: c.strength }));
  out.formXp = DS.FORM_LV_XP;
  out.passCap = [0,1,2,3,4,5].map(a => DS.PASS_LV_CAP(a));
  out.PASS_LV_CAP_src = String(DS.PASS_LV_CAP);
  return out;
}"""

INCOME_JS = r"""() => {
  const G = DS.game, S = G.state(), M = DS.Match;
  const snap = JSON.stringify(S);
  function restore() {
    const d = JSON.parse(snap);
    Object.keys(S).forEach(k => { delete S[k]; });
    Object.assign(S, d);
  }
  // 최소 res — finishMatch 가 읽는 필드만
  function mkRes(gf, ga, home) {
    const name = S.squad[0].name;
    return { homeScore: gf, awayScore: ga, half: [gf, ga], goals: [],
      ratings: [], mvp: { name: name }, mvpRating: 7,
      shots: { home: 10, away: 8 }, passes: { home: 300, away: 280 }, tackles: { home: 20, away: 18 },
      saves: { home: 3, away: 4 }, possession: [55, 45], cards: 0, xg: [1.5, 1.0],
      touch: null, v29: null, v40: null, matchup: null, opponent: {}, ours: {}, stamina: [], tele: null, v19: null };
  }
  const cases = [];
  function run(kind, gf, ga, opt) {
    restore();
    const prep = { team: { id: 'x', name: '테스트 구단', short: '테스트', emblem: 'bolt', kit: { shirt: '#111', shorts: '#111', trim: '#111' } },
      id: 'x', venueHome: (opt && opt.away) ? false : true, formation: '4-4-2', power: 60, mgr: { name: '감독', tacticStyle: 'balanced' } };
    if (opt && opt.floor) prep.towerFloor = opt.floor;
    if (opt && opt.weekly) prep.weekly = true;
    const before = S.money, fansBefore = S.fans;
    G.finishMatch(mkRes(gf, ga), prep.team, 'x', kind, prep.venueHome, prep);
    const rep = S.lastReport;
    cases.push({ kind: kind + (opt && opt.floor ? ('#' + opt.floor) : '') + ((opt && opt.away) ? '@away' : '@home') + ' ' + gf + ':' + ga,
      reward: S.money - before, income: rep.v42 ? rep.v42.income : null, fans: S.fans - fansBefore,
      money: S.money });
    // 결과서 모달을 닫아 다음 호출에 영향이 없게
    try { G.closeModal(); } catch (e) {}
  }
  // 2부 기본 (시설 0 · 명성 0 · 김밥)
  S.division = 2; S.fans = 1280; S.sponsor = 'kimbap';
  run('league', 3, 0); run('league', 2, 1); run('league', 1, 1); run('league', 0, 1); run('league', 0, 3);
  run('league', 2, 1, { away: true });
  run('cup', 2, 0); run('cup', 2, 1, { away: true });
  run('smatch', 2, 0); run('challenge', 2, 0); run('pvp', 2, 0);
  // 시설 5 + 명성 지역강호
  restore(); S.facilities = { training: 5, medical: 5, shop: 5, fanclub: 5, cafe: 5, academy: 5 };
  G.repAdd(80, 'test');
  run('league', 3, 0); run('league', 0, 1);
  // 스폰서 계약(관중 수익형) + 1부
  restore(); S.division = 1; S.facilities.shop = 5; G.repAdd(80, 'test');
  const v = G.v42(); v.deal = { season: S.season, key: 'gate' };
  run('league', 3, 0);
  v.deal = { season: S.season, key: 'win' };
  run('league', 3, 0);
  return { cases };
}"""

GROWTH_JS = r"""() => {
  const G = DS.game, M = DS.Match, S = G.state();
  S.tut = { done: true, step: 0, runs: 1 };
  const pick = S.lineup.map(id => S.squad.find(p => p.id === id)).filter(Boolean);
  const snap = () => pick.map(p => ({ id: p.id, name: p.name, lv: p.level || 0, exp: Math.round(p.exp || 0),
      ovr: DS.ratingOf(p), pot: DS.potOf(p), age: p.age }));
  const t0 = snap();
  const rows = [];
  for (let i = 0; i < 10; i++) {
    const q = G.qaCfg('league');
    if (!q) break;
    if (M.running) M.stop();
    M.start(q.cfg);
    const r = M.qaSim();
    rows.push({ h: r.home, a: r.away, shots: r.shots, poss: r.poss });
  }
  const t1 = snap();
  return { rows, t0, t1, round: S.round, money: S.money, expLog: (S.expLog || []).slice(0, 3) };
}"""

try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=CHROME, args=['--no-sandbox', '--autoplay-policy=no-user-gesture-required'])
        ctx = b.new_context(viewport={'width': 844, 'height': 390})
        pg = ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        pg.goto(f'http://127.0.0.1:{PORT}/index.html?v=42&b={B}', wait_until='load')
        pg.evaluate("localStorage.clear()")
        pg.goto(f'http://127.0.0.1:{PORT}/index.html?v=42&b={B}', wait_until='load')
        pg.wait_for_timeout(1200)
        consts = pg.evaluate(CONST_JS)
        inc = pg.evaluate(INCOME_JS)
        pg.evaluate("localStorage.clear()")
        pg.goto(f'http://127.0.0.1:{PORT}/index.html?v=42&b={B}', wait_until='load')
        pg.wait_for_timeout(1000)
        pg.evaluate("() => { DS.game.state().tut = {done:true, step:0, runs:1}; }")
        pg.click('#screen-home [data-act="kickoff"]')
        pg.wait_for_timeout(1400)
        t0 = time.time()
        gr = pg.evaluate(GROWTH_JS)
        print('growth elapsed', round(time.time() - t0, 1))
        print(json.dumps({'consts': consts, 'income': inc, 'growth': gr, 'errs': errs[:4],
                          'dsErrs': pg.evaluate("window.__DS_ERRS")}, ensure_ascii=False, indent=1))
        b.close()
finally:
    srv.terminate()
