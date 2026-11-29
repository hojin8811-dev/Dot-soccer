#!/usr/bin/env python3
"""v44 밸런스 시뮬레이션 — v43 4시즌 시뮬에 신규 4대 콘텐츠(숙적·미션·U-18·개인상 레이스)를 얹어 측정한다.

사용:
  python3 scripts/v44_sim.py [출력json] [시즌수] [모드]

  모드: econ(기본) · nostack(각성/패시브/스킬 없이) · max(가능한 즉시 최대 강화)

플레이 정책(고정):
  · 매 라운드 컨디션 55 미만이면 무료 휴식
  · 리그 1경기 → FA컵/대륙 게이트가 열려 있으면 그 경기 → 타워(이용권) → S매치(남으면)
  · 매 라운드 특훈 1회(금화 8,000 초과일 때), 잔여 금화가 비용의 1.8배를 넘으면 시설 업그레이드
  · MP가 모자라지 않으면 스킬 순서대로 습득, 연구 재료가 되면 연구, 각성 조건이 되면 각성
  · 시즌마다 스폰서 계약은 '관중 수익형' 선택
"""
import json, os, subprocess, sys, time
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = ('/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                                 '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:'
                                 + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = os.environ.get('ROOT', '/workspace/dot-soccer-v42')
CHROME = '/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome'
PORT = int(os.environ.get('PORT', '8304'))
B = os.environ.get('B', '46')
V = os.environ.get('V', '44')
OUT = sys.argv[1] if len(sys.argv) > 1 else '/workspace/tmp/v44_sim.json'
SEASONS = int(sys.argv[2]) if len(sys.argv) > 2 else 4
MODE = sys.argv[3] if len(sys.argv) > 3 else 'econ'
BATCH = int(os.environ.get('BATCH', '8'))

INIT_JS = r"""(args) => {
  const G = DS.game, S = G.state();
  S.tut = { done: true, step: 0, runs: 1 };
  window.__SIM = { mode: args.mode, seasons: args.seasons || [], log: [], exp: {}, inc: {}, cur: {}, reserve: args.reserve || 0 };
  window.__SIM.el = function (attrs) {
    const b = document.createElement('button');
    for (const k in attrs) { b.setAttribute('data-' + k, attrs[k]); }
    return b;
  };
  window.__SIM.money = function () { return G.state().money; };
  window.__SIM.add = function (bag, k, v) { bag[k] = Math.round((bag[k] || 0) + v); };
  window.__SIM.snapshot = function (tag) {
    const st = S.lineup.map(id => S.squad.find(p => p.id === id)).filter(Boolean);
    const avg = (list) => list.length ? Math.round(list.reduce((a, p) => a + DS.ratingOf(p), 0) / list.length * 10) / 10 : 0;
    const youth = (S.youth && S.youth.intake) ? S.youth.intake : [];
    const v = G.v42();
    return {
      tag: tag, season: S.season, round: S.round, div: S.division,
      money: S.money, rep: G.rep().pts, tier: G.rep().tier.name, mp: G.mp(),
      items: Object.assign({}, v.items), skills: G.skillsOwned().length, research: Object.keys(v.research).length,
      fac: Object.assign({}, S.facilities),
      power: G.teamPower(), starterOvr: avg(st), squadOvr: avg(S.squad),
      youthOvr: avg(youth), youthN: youth.length,
      formLv: G.formLv().lv, awaken: S.squad.reduce((a, p) => a + (p.awaken || 0), 0),
      passLv: S.squad.reduce((a, p) => a + ((p.pass && p.pass[0] ? p.pass[0].lv : 0) + (p.pass && p.pass[1] ? p.pass[1].lv : 0)), 0),
      tickets: S.smatchTickets, fans: S.fans,
      towerBest: v.tower.best || 0, contQ: !!v.contQ,
      v44: (function(){ var w = G.v44(); return {
        rival: w.rival ? w.rival.name : null, hist: w.rivalHist,
        missionDone: w.mission.done || 0,
        u18: (function(){ var L = G.reserveLeague(); for (var i=0;i<L.teams.length;i++){ if (L.teams[i].me) return {rank:i+1,p:L.teams[i].p,pts:L.teams[i].pts,gf:L.teams[i].gf,ga:L.teams[i].ga}; } return null; })(),
        u18Mvp: G.reserveMVP()
      }; })()
    };
  };
  return { money: S.money, power: G.teamPower(), rep: G.rep(), div: S.division, season: S.season };
}"""

ROUND_JS = r"""(n) => {
  const G = DS.game, M = DS.Match, S = G.state(), SIM = window.__SIM;
  const el = SIM.el;
  function money() { return S.money; }
  function play(kind, opt) {
    const q = G.qaCfg(kind, opt || {});
    if (!q) { return null; }
    if (M.running) { M.stop(); }
    // startMatch 와 같은 이용권 차감(우리는 qaCfg 경로라 직접 처리)
    if (kind === 'smatch' || kind === 'tower') { S.smatchTickets -= 1; }
    M.start(q.cfg);
    const r = M.qaSim();
    return r ? { h: r.home, a: r.away, shots: r.shots, xg: r.xg, poss: r.poss, gap: r.gap } : null;
  }
  function postMatch() {
    // 특훈 1회
    if (S.money > 8000) {
      try {
        G.setTab('club'); G.viewClub('team');
        const st = S.lineup.map(id => S.squad.find(p => p.id === id)).filter(Boolean);
        st.sort((a, b) => (DS.potOf(b) - DS.ratingOf(b)) - (DS.potOf(a) - DS.ratingOf(a)));
        const sel = document.getElementById('train-player');
        if (sel && st[0]) { sel.value = st[0].id; sel.dispatchEvent(new Event('change', { bubbles: true })); }
        G.act('trainmenu', el({ k: 'shoot' }));
        G.act('trainmenu', el({ k: 'pass' }));
        const before = S.money;
        G.act('trainrun', el({}));
        SIM.add(SIM.cur, 'train', before - S.money);
      } catch (e) { SIM.log.push('train:' + e.message); }
    }
    // 시설 업그레이드
    const order = ['shop', 'medical', 'academy', 'fanclub', 'training', 'cafe'];
    for (let i = 0; i < order.length; i++) {
      const f = DS.facilityOf(order[i]), lv = S.facilities[order[i]] || 0;
      if (lv >= DS.FAC_LV_MAX) { continue; }
      const cost = DS.facilityCost(f, lv);
      if (S.money > cost * 1.8 + (SIM.reserve || 0)) {
        const before = S.money;
        G.act('facility', el({ k: order[i] }));
        SIM.add(SIM.cur, 'facility', before - S.money);
        break;
      }
    }
    // 감독 스킬
    const sk = ['a1', 'd1', 'y1', 'p1', 'a2', 'd2', 'y2', 'p2', 'a3', 'd3', 'y3', 'p3', 'a4', 'd4', 'y4', 'p4'];
    for (let i = 0; i < sk.length; i++) {
      const n = DS.mgrNodeOf(sk[i]).node;
      if (S.v42.skills[sk[i]]) { continue; }
      if (n.req && !S.v42.skills[n.req]) { continue; }
      if (G.mp() >= n.cost) { G.act('skillbuy', el({ k: sk[i] })); break; }
    }
    // 연구
    for (let i = 0; i < DS.RESEARCH.length; i++) {
      const r = DS.RESEARCH[i];
      if (S.v42.research[r.k]) { continue; }
      if (S.v42.items.shard >= r.cost.shard && S.v42.items.book >= r.cost.book) {
        G.act('research', el({ k: r.k })); break;
      }
    }
    // 각성 (가능하면 1명)
    if (S.money > 12000) {
      for (let i = 0; i < S.squad.length; i++) {
        const p = S.squad[i], info = G.awakenInfo(p);
        if (info && info.ok) { G.act('awaken', el({ id: p.id })); break; }
      }
    }
    // 패시브 장착 · 강화
    const learned = DS.PASSIVES.filter(pp => S.v42.research['pass_' + pp.k] || DS.PASS_STARTER.indexOf(pp.k) >= 0);
    for (let i = 0; i < S.squad.length; i++) {
      const p = S.squad[i];
      if (!p.pass) { continue; }
      if (!p.pass[0] && learned.length) { G.act('passset', el({ id: p.id, slot: 0, k: learned[i % learned.length].k })); }
      else if (!p.pass[1] && learned.length > 1) { G.act('passset', el({ id: p.id, slot: 1, k: learned[(i + 1) % learned.length].k })); }
    }
    for (let i = 0; i < S.squad.length; i++) {
      const p = S.squad[i];
      if (!p.pass) { continue; }
      for (let sl = 0; sl < 2; sl++) {
        const cur = p.pass[sl];
        if (!cur) { continue; }
        const cap = DS.PASS_LV_CAP(p.awaken || 0);
        if (cur.lv >= cap) { continue; }
        const cost = DS.PASSIVE_COST(cur.lv);
        if (S.v42.items.book >= cost.book && S.money > cost.money * 2) {
          const before = S.money;
          G.act('passup', el({ id: p.id, slot: sl }));
          SIM.add(SIM.cur, 'passive', before - S.money);
        }
      }
    }
    ticketTick();
    marketTick();
    try { const mo = document.getElementById('modal'); if (mo) { mo.innerHTML = ''; mo.classList.remove('on'); } } catch (e) {}
    try { const ov = document.getElementById('m-overlay'); if (ov) { ov.innerHTML = ''; ov.classList.remove('on'); } } catch (e) {}
  }
  function relineup() {
    const f = DS.FORMATIONS[S.formation], slots = f.slots;
    const used = {}, lineup = [];
    for (let i = 0; i < slots.length; i++) {
      let best = null, bs = -9999;
      for (let k = 0; k < S.squad.length; k++) {
        const p = S.squad[k];
        if (used[p.id]) { continue; }
        let sc = DS.ratingOf(p);
        if (p.pos === slots[i].pos) { sc += 30; }
        else if (DS.posGroup(p.pos) === DS.posGroup(slots[i].pos)) { sc += 4; }
        else { sc -= 12; }
        sc += (p.apt[slots[i].pos] || 1) * 2.2;
        if (slots[i].k) { sc += 1; }
        if (sc > bs) { bs = sc; best = p; }
      }
      if (best) { lineup.push(best.id); used[best.id] = true; } else { lineup.push(null); }
    }
    S.lineup = lineup;
    const rest = S.squad.filter(p => !used[p.id]).sort((a, b) => DS.ratingOf(b) - DS.ratingOf(a));
    S.bench = rest.slice(0, 7).map(p => p.id);
  }
  function marketTick() {
    try {
      const t = G.ensureMarket();
      let best = null;
      for (let i = 0; i < t.listings.length; i++) {
        const L = t.listings[i], p = L.player || null;
        if (!p) { continue; }
        const ov = DS.ratingOf(p);
        if (!best || ov > best.ov) { best = { L: L, ov: ov }; }
      }
      if (!best) { return; }
      const st = S.lineup.map(id => S.squad.find(p => p.id === id)).filter(Boolean);
      if (!st.length) { return; }
      const worst = Math.min.apply(null, st.map(p => DS.ratingOf(p)));
      if (best.ov < worst + 2) { return; }
      const budget = Math.max(4000, S.money - (SIM.reserve || 0));
      if (best.L.fee > budget) { return; }
      if ((SIM.cur.buys || 0) >= 5) { return; }
      if (S.squad.length >= 18) {
        // 정원 18 — 벤치 최약체를 방출해 자리를 만든다(골키퍼는 2명 미만이면 제외)
        const gk = S.squad.filter(p => p.pos === 'GK').length;
        const pool = S.bench.map(id => S.squad.find(p => p.id === id)).filter(Boolean)
          .filter(p => !(p.pos === 'GK' && gk <= 2))
          .sort((a, b) => DS.ratingOf(a) - DS.ratingOf(b));
        if (!pool.length) { return; }
        const b4 = S.money;
        G.act('sellnow', el({ id: pool[0].id }));
        SIM.add(SIM.cur, 'sale', S.money - b4);
        relineup();
      }
      const b5 = S.money;
      G.act('sign', el({ id: best.L.id }));
      const spent = b5 - S.money;
      if (spent > 0) { SIM.add(SIM.cur, 'transfer', -spent); SIM.cur.buys = (SIM.cur.buys || 0) + 1; relineup(); }
    } catch (e) { SIM.log.push('mkt:' + e.message); }
  }
  function ticketTick() {
    if (S.smatchTickets <= 0 && S.money > 12000 && (S.v42.tower.floor || 1) <= 10 && (SIM.cur.bought || 0) < 3) {
      const b = S.money;
      G.act('smatchticket', el({}));
      SIM.add(SIM.cur, 'ticket', b - S.money);
      SIM.cur.bought = (SIM.cur.bought || 0) + 1;
    }
  }
  function ensureU18() {
    try {
      var y = S.youth && S.youth.intake ? S.youth.intake : [];
      if (!y.length) { return; }
      var r = G.ensureReserve();
      if (r.ids.length) { return; }
      for (var i = 0; i < y.length && i < 3; i++) { G.act('youthreserve', el({ id: y[i].id })); }
    } catch (e) { SIM.log.push('u18:' + e.message); }
  }
  function roundOnce() {
    ensureU18();
    // 컨디션
    if (S.condition < 55) { G.act('rest', el({})); }
    const before = S.money;
    const r = play('league');
    SIM.add(SIM.cur, 'league', S.money - before);
    if (r) {
      SIM.cur.gf = (SIM.cur.gf || 0) + r.h; SIM.cur.ga = (SIM.cur.ga || 0) + r.a;
      const h = (SIM.cur.hist = SIM.cur.hist || {});
      const key = r.h + ':' + r.a; h[key] = (h[key] || 0) + 1;
      if (r.h === 0 && r.a === 0) { SIM.cur.zz = (SIM.cur.zz || 0) + 1; }
      if (r.h === r.a) { SIM.cur.draws = (SIM.cur.draws || 0) + 1; }
      if (r.h > r.a) { SIM.cur.wins = (SIM.cur.wins || 0) + 1; }
      if (r.h > 3 && r.a === 0) { SIM.cur.blow = (SIM.cur.blow || 0) + 1; }
      var rep0 = S.lastReport || {};
      SIM.cur.cards = (SIM.cur.cards || 0) + (rep0.cards || 0);
      SIM.cur.matches = (SIM.cur.matches || 0) + 1;
      if (rep0.v44 && rep0.v44.mission && rep0.v44.mission.done) { SIM.cur.misDone = (SIM.cur.misDone || 0) + 1; }
      if (rep0.v44 && rep0.v44.rival) { SIM.cur.rivalN = (SIM.cur.rivalN || 0) + 1; if (rep0.v44.rival.result === 'W') { SIM.cur.rivalW = (SIM.cur.rivalW || 0) + 1; } }
      if (r.h - r.a >= 4) { SIM.cur.bigwin = (SIM.cur.bigwin || 0) + 1; }
      if (r.a - r.h >= 4) { SIM.cur.bigloss = (SIM.cur.bigloss || 0) + 1; }
      SIM.cur.shotsFor = (SIM.cur.shotsFor || 0) + (r.shots ? r.shots.home : 0);
      SIM.cur.shotsAg = (SIM.cur.shotsAg || 0) + (r.shots ? r.shots.away : 0);
    }
    // FA컵
    const cn = G.cupNext();
    if (cn && cn.open) {
      const b2 = S.money;
      const cr = play('cup');
      SIM.add(SIM.cur, 'cup', S.money - b2);
      if (cr) { SIM.cur.cupLog = SIM.cur.cupLog || []; SIM.cur.cupLog.push([cr.h, cr.a, S.cup.last ? S.cup.last.won : null, S.cup.last ? S.cup.last.prize : null, S.v42.items.shard]); }
    }
    // 대륙 챔피언스
    const kn = G.contNext();
    if (kn && kn.open) {
      const b3 = S.money;
      const kr = play('cont');
      SIM.add(SIM.cur, 'cont', S.money - b3);
      if (kr) { SIM.cur.contLog = SIM.cur.contLog || []; SIM.cur.contLog.push([kr.h, kr.a]); }
    }
    // 타워
    let guard = 0;
    while (S.smatchTickets > 0 && guard++ < 2) {
      const v = G.v42(), fl = v.tower.floor || 1;
      if (fl > DS.TOWER.length) { break; }
      const b4 = S.money;
      const tr = play('tower', { floor: fl });
      SIM.add(SIM.cur, 'tower', S.money - b4);
      if (tr) { SIM.cur.towerLog = SIM.cur.towerLog || []; SIM.cur.towerLog.push([fl, tr.h, tr.a, S.v42.tower.cleared[fl] || 0, JSON.parse(JSON.stringify(S.v42.items))]); }
      if (!tr || tr.h <= tr.a) { break; }
    }
    // 남은 이용권 → S매치
    let sg = 0;
    while (S.smatchTickets > 0 && sg++ < 4) {
      const b5 = S.money;
      const sr = play('smatch');
      SIM.add(SIM.cur, 'smatch', S.money - b5);
      if (!sr) { break; }
    }
    postMatch();
  }
  const out = [];
  for (let i = 0; i < n; i++) {
    if (S.seasonOver) { break; }
    roundOnce();
    out.push({ r: S.round, fx: S.fixtures.length, so: S.seasonOver, money: S.money });
  }
  return { done: S.seasonOver, round: S.round, fixtures: S.fixtures.length, n: out.length,
           tail: out.slice(-3), money: S.money, power: G.teamPower(), err: SIM.log.slice(0, 5) };
}"""

SEASON_END_JS = r"""() => {
  const G = DS.game, S = G.state(), SIM = window.__SIM;
  const cur = SIM.cur;
  cur.end = SIM.snapshot('seasonEnd');
  const before = S.money;
  const rank = (function () {
    const rows = S.table.slice().sort((a, b) => (b.pts - a.pts) || ((b.gf - b.ga) - (a.gf - a.ga)) || (b.gf - a.gf));
    for (let i = 0; i < rows.length; i++) { if (rows[i].id === 'me') { return i + 1; } }
    return 0;
  })();
  cur.rank = rank;
  cur.outcome = S.seasonReview ? S.seasonReview.outcome : '';
  cur.u18End = (function(){ var L=G.reserveLeague(), i; for(i=0;i<L.teams.length;i++){ if(L.teams[i].me) return {rank:i+1,p:L.teams[i].p,pts:L.teams[i].pts,gf:L.teams[i].gf,ga:L.teams[i].ga}; } return null; })();
  cur.u18Mvp = G.reserveMVP();
  cur.u18Top = G.reserveTop(3);
  cur.race = (function(){ var r=G.race(); return {top:r.scorers[0]||null, mine:r.myScorerRank, prog:r.progress}; })();
  cur.rival = G.v44().rival; cur.hist = G.v44().rivalHist; cur.missionDone = G.v44().mission.done;
  G.newSeason();
  SIM.add(cur, 'season', S.money - before);
  cur.afterPrize = S.money;
  SIM.seasons.push(cur);
  SIM.cur = {};
  // 새 시즌 스폰서 계약: 관중 수익형
  try { G.pickDeal('gate'); } catch (e) { SIM.log.push('deal:' + e.message); }
  return { season: S.season, div: S.division, money: S.money, rep: G.rep(), rank: rank, cur: cur,
           prev: { income: cur.league, cup: cur.cup, cont: cur.cont, tower: cur.tower } };
}"""

DONE_JS = r"""() => {
  const G = DS.game, S = G.state(), SIM = window.__SIM;
  const st = S.lineup.map(id => S.squad.find(p => p.id === id)).filter(Boolean);
  return {
    seasons: SIM.seasons, log: SIM.log.slice(0, 20), finalMoney: S.money,
    finalPower: G.teamPower(), rep: G.rep(), season: S.season, division: S.division,
    squad: S.squad.map(p => ({ name: p.name, pos: p.pos, age: p.age, lv: p.level || 0, ovr: DS.ratingOf(p), pot: DS.potOf(p), aw: p.awaken || 0 })).sort((a, b) => b.ovr - a.ovr).slice(0, 14),
    starters: st.map(p => ({ name: p.name, pos: p.pos, age: p.age, lv: p.level || 0, ovr: DS.ratingOf(p), pot: DS.potOf(p) })),
    items: G.v42().items, mp: G.mp(), skills: G.skillsOwned(), research: Object.keys(G.v42().research),
    fac: S.facilities, formLv: G.formLv(), tower: G.tower(),
    v44: (function(){ var w = G.v44(); var r = G.race(); return {
      rival: w.rival, hist: w.rivalHist, missionDone: w.mission.done, missionLast: w.mission.last,
      u18: G.reserveLeague().teams, u18Mvp: G.reserveMVP(), u18Top: G.reserveTop(5),
      race: { top: (r.scorers[0]||null), myScorerRank: r.myScorerRank, myAssistRank: r.myAssistRank, progress: r.progress }
    }; })(),
    errs: window.__DS_ERRS
  };
}"""

srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.0)
out = {}
try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=CHROME, args=['--no-sandbox', '--disable-dev-shm-usage', '--autoplay-policy=no-user-gesture-required'])
        ctx = b.new_context(viewport={'width': 844, 'height': 390})
        pg = ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        URL = f'http://127.0.0.1:{PORT}/index.html?v={V}&b={B}'
        pg.goto(URL, wait_until='load')
        SEED = os.environ.get('SEED_SAVE')
        if SEED and os.path.exists(SEED):
            raw = open(SEED, encoding='utf-8').read()
            ctx.add_init_script("if(!localStorage.getItem('__seed44')){localStorage.setItem('dot-soccer-v3-save', %s);localStorage.setItem('__seed44','1');}" % json.dumps(raw))
        else:
            pg.evaluate("localStorage.clear()")
        pg.goto(URL, wait_until='load')
        pg.wait_for_timeout(1100)
        RESERVE = int(os.environ.get('RESERVE', '0'))
        out['start'] = pg.evaluate(INIT_JS, {'mode': MODE, 'seasons': [], 'reserve': RESERVE})
        pg.click('#screen-home [data-act="kickoff"]')
        pg.wait_for_timeout(1400)
        pg.evaluate("() => { const M = DS.Match; if (M.running) M.stop(); }")
        pg.evaluate("() => { window.__SIM.cur = {}; }")
        t0 = time.time()
        seasons_done = []
        for s in range(SEASONS):
            guard = 0
            while True:
                r = pg.evaluate(ROUND_JS, BATCH)
                guard += 1
                if r.get('n') is not None:
                    print('  batch', r['round'], 'rounds+', r['n'], 'fx', r.get('fixtures'), 'done', r['done'], 'tail', r.get('tail'))
                if r['done'] or guard > 12:
                    break
            out.setdefault('seasonEnds', []).append(pg.evaluate(SEASON_END_JS))
            try:
                raw = pg.evaluate("() => localStorage.getItem(DS.game.saveKey)")
                if raw:
                    open(os.environ.get('DUMP_SAVE', '/workspace/tmp/v44_sim_save.json'), 'w', encoding='utf-8').write(raw)
            except Exception as e:
                print('save dump fail', e)
            seasons_done = pg.evaluate("() => window.__SIM.seasons")
            print(f"season {s+1} done at {round(time.time()-t0,1)}s", flush=True)
            # 메모리 회수: 세이브만 남기고 페이지를 다시 띄운다
            if s < SEASONS - 1:
                pg.evaluate("() => { try { DS.game.save(); } catch (e) {} }")
                pg.reload(wait_until='load')
                pg.wait_for_timeout(1100)
                pg.evaluate(INIT_JS, {'mode': MODE, 'seasons': seasons_done, 'reserve': RESERVE})
                pg.evaluate("() => { window.__SIM.cur = {}; }")
                pg.click('#screen-home [data-act="kickoff"]')
                pg.wait_for_timeout(1300)
                pg.evaluate("() => { const M = DS.Match; if (M.running) M.stop(); }")
        out['final'] = pg.evaluate(DONE_JS)
        out['errs'] = errs[:10]
        out['dsErrs'] = pg.evaluate("window.__DS_ERRS")
        out['elapsed'] = round(time.time() - t0, 1)
        b.close()
finally:
    srv.terminate()
with open(OUT, 'w') as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print('saved', OUT, 'elapsed', out.get('elapsed'))
