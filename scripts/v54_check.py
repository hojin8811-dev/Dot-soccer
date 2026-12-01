#!/usr/bin/env python3
"""v54 검증 — ①박스 안 침투·컷백 ②8대 세부 스탯 ③전 롤 11종 특이점 ④레전드 필살기
          ⑤유소년 은+ 입단·시즌 1명 승격·졸업 자동 매각 ⑥레벨업 보상 ⑦옛 세이브·레이아웃

사용:
  python3 scripts/v54_check.py [출력폴더] [all|stat|level|youth|role|legend|match|oldsave|layout|live]
  URL='https://hojin8811-dev.github.io/Dot-soccer/?v=54&b=56' python3 scripts/v54_check.py out live
"""
import hashlib, json, os, subprocess, sys, time, urllib.parse, urllib.request

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = ('/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                                 '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:'
                                 + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = os.environ.get('ROOT', '/workspace/ds-v54')
CHROME = '/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome'
PORT = int(os.environ.get('PORT') or (8900 + (os.getpid() % 400)))
OUT = sys.argv[1] if len(sys.argv) > 1 else f'{ROOT}/preview/v54'
MODE = sys.argv[2] if len(sys.argv) > 2 else 'all'
os.makedirs(OUT, exist_ok=True)
LIVE = os.environ.get('URL')
BASE = LIVE or f'http://127.0.0.1:{PORT}/index.html?v=54&b=56'
TAG = 'v54-live' if LIVE else 'v54'
PAGES = ['index.html', 'js/data.js', 'js/pvp.js', 'js/match.js', 'js/bgm.js', 'js/game.js', 'css/style.css', 'sw.js']

srv = None
if not LIVE:
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.2)

RESULTS = []
ERRS = []
CONS = []


def ok(name, cond, detail=''):
    RESULTS.append((bool(cond), name, detail))
    print(('PASS ' if cond else 'FAIL ') + name + (' — ' + str(detail) if detail != '' else ''))


def shot(pg, name):
    pg.screenshot(path=f'{OUT}/{name}.png')


def goto(pg, url=None):
    pg.goto(url or BASE, wait_until='networkidle')
    time.sleep(0.7)


def fresh(pg):
    goto(pg)
    pg.evaluate('localStorage.clear()')
    goto(pg)
    pg.evaluate("() => { const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 }; DS.game.save(); DS.game.renderAll(); }")


def no_overflow(pg):
    return pg.evaluate("""() => {
        const e = document.documentElement;
        return { sw: e.scrollWidth, w: window.innerWidth, over: e.scrollWidth > window.innerWidth + 1 }; }""")


def md5_local(rel):
    with open(os.path.join(ROOT, rel), 'rb') as f:
        return hashlib.md5(f.read()).hexdigest()


def md5_live(base, rel):
    u = urllib.parse.urlsplit(base)
    root = u.scheme + '://' + u.netloc + u.path.rstrip('/') + '/'
    req = urllib.request.Request(root + rel, headers={'Cache-Control': 'no-cache'})
    with urllib.request.urlopen(req, timeout=25) as r:
        return hashlib.md5(r.read()).hexdigest()


# ─────────────────────  ① 8대 세부 스탯  ─────────────────────
def run_stat(pg):
    fresh(pg)
    info = pg.evaluate("""() => {
      const S = DS.game.state();
      const p = S.squad.find(x => x.pos === 'ST') || S.squad[0];
      const sub = DS.subStats(p);
      const keys = DS.SUBSTATS.map(x => x.key);
      const gk = S.squad.find(x => x.pos === 'GK');
      return {
        n: keys.length, keys: keys, names: DS.SUBSTATS.map(x => x.name),
        sub: sub, gkSub: gk ? DS.subStats(gk) : null,
        kFin: DS.subK(p, 'fin'), kDef: DS.subK(p, 'def'),
        bonus: DS.subBonusOf(p, DS.keySubOf(p)), key: DS.keySubOf(p)
      };
    }""")
    ok('stat · 8대 세부 스탯 키 8개', info['n'] == 8, info['keys'])
    ok('stat · 값 20~99', all(20 <= v <= 99 for v in info['sub'].values()), info['sub'])
    ok('stat · GK 는 GK선방이 높다', info['gkSub'] and info['gkSub']['gk'] >= 60, info['gkSub'])
    ok('stat · 경기 계수 0.86~1.14', 0.85 <= info['kFin'] <= 1.15 and 0.85 <= info['kDef'] <= 1.15,
       f"{info['kFin']:.3f} / {info['kDef']:.3f}")
    # 선수 상세 UI
    pg.evaluate('() => DS.game.setTab("club")')
    time.sleep(0.4)
    pg.evaluate("() => { const b = document.querySelector('#screen-club [data-act=\\'player\\']'); if (b) { b.click(); } }")
    time.sleep(0.5)
    ui = pg.evaluate("""() => { const m = document.getElementById('modal'); if (!m) { return null; }
      return { rows: m.querySelectorAll('.sub8-row').length, nums: Array.from(m.querySelectorAll('.sub8-num')).map(x => x.textContent.trim()),
               band: (m.innerText.indexOf('세부 능력치 8종') >= 0) }; }""")
    ok('stat · 선수 상세 8행 바', ui and ui['rows'] == 8, ui and ui['rows'])
    ok('stat · 상세 밴드 문구', ui and ui['band'])
    pg.evaluate("() => { const e = document.querySelector('#modal .sub8'); if (e) { e.scrollIntoView({ block: 'center' }); } }")
    time.sleep(0.4)
    shot(pg, f'{TAG}-detail-sub8')
    pg.evaluate('() => DS.game.closeModal()')
    # 이적시장 카드
    pg.evaluate('() => DS.game.setTab("shop")')
    time.sleep(0.5)
    mk = pg.evaluate("""() => { const s = document.getElementById('screen-shop');
      const first = s.querySelector('.mkt');
      return { cards: s.querySelectorAll('.mkt').length, sub: first ? first.querySelectorAll('.msub span').length : 0 }; }""")
    ok('stat · 이적시장 카드 8대 스탯 표기', mk['sub'] == 8, mk)
    shot(pg, f'{TAG}-market-sub8')


# ─────────────────────  ② 레벨업 보상  ─────────────────────
def run_level(pg):
    fresh(pg)
    r = pg.evaluate("""() => {
      const S = DS.game.state();
      const p = DS.makePlayer({ pos: 'ST', rarity: 'eun', age: 20, level: 0 });
      p.pot = 90; p.role = null;
      const before = DS.subStats(p).fin;
      const got1 = DS.levelBonusApply(p, 1);
      const got3 = p.mile.indexOf(3) >= 0 ? [] : DS.levelBonusApply(p, 3);
      const role3 = p.role;
      const got5 = DS.levelBonusApply(p, 5);
      const got8 = DS.levelBonusApply(p, 8);
      const after = DS.subStats(p).fin;
      const gm = DS.makePlayer({ pos: 'CM', rarity: 'eun', age: 24, level: 0 }); gm.pot = 90; gm.role = 'regista';
      const got3b = DS.levelBonusApply(gm, 3);
      const html = (function () { try { return DS.game.state() ? 1 : 0; } catch (e) { return 0; } })();
      return { before, after, got1, got3, got5, got8, role3, got3b, role3b: !!gm.role3,
               key: DS.keySubOf(p), next: DS.nextLevelReward(p), text: DS.levelRewardText(p, true),
               bonus: p.subB, mile: p.mile, ovr: DS.ratingOf(p), pot: DS.potOf(p) };
    }""")
    ok('level · Lv.1 주 스탯 보너스', r['after'] > r['before'], f"{r['before']} → {r['after']} ({r['got1']})")
    ok('level · Lv.3 롤 자동 각성', bool(r['role3']), r['role3'])
    ok('level · Lv.3 이미 롤 보유 → 집중력·체력 보너스', r['role3b'], r['got3b'])
    ok('level · Lv.5 특화 +2', any('특화' in x for x in r['got5']), r['got5'])
    ok('level · Lv.8 마스터', any('마스터' in x for x in r['got8']), r['got8'])
    ok('level · 잠재 상한 유지(OVR<=pot)', r['ovr'] <= r['pot'], f"{r['ovr']}/{r['pot']}")
    ok('level · 보상 문구', ('레벨업' in r['text'] and 'Lv.3' in r['text']), r['text'])
    # 실제 경기 EXP → 레벨업 경로 (강제 레벨업 1회)
    r2 = pg.evaluate("""() => {
      const S = DS.game.state();
      const p = S.squad.find(x => x.pos === 'ST');
      const lv0 = p.level || 0, sub0 = JSON.stringify(p.subB || {});
      p.exp = DS.expToNext(lv0) + 5;
      const ups = DS.addExp(p, 1, DS.game.state().manager, 'first');
      return { ups, lv0, lv: p.level, sub0, sub1: JSON.stringify(p.subB || {}), reward: p.lastReward || [] };
    }""")
    ok('level · 경기 EXP 경로에서 레벨업 보상', r2['ups'] >= 1 and r2['sub0'] != r2['sub1'], r2)
    # 상세창 표기
    pg.evaluate('() => DS.game.setTab("club")')
    time.sleep(0.4)
    pg.evaluate("() => { const b = document.querySelector('#screen-club [data-act=\\'player\\']'); if (b) { b.click(); } }")
    time.sleep(0.5)
    ui = pg.evaluate("""() => { const m = document.getElementById('modal'); if (!m) { return null; }
      const r = m.querySelector('.lv-reward');
      return { has: !!r, txt: r ? r.innerText.replace(/\\n/g, ' ') : '' }; }""")
    ok('level · 상세 GROWTH 에 다음 레벨 보상 1줄', ui and ui['has'], ui)
    pg.evaluate("() => { const e = document.querySelector('#modal .lv-reward'); if (e) { e.scrollIntoView({ block: 'center' }); } }")
    time.sleep(0.4)
    shot(pg, f'{TAG}-detail-level')
    pg.evaluate('() => DS.game.closeModal()')


# ─────────────────────  ③ 유소년 (은+ 입단 · 1명 승격 · 졸업 매각)  ─────────────────────
def run_youth(pg):
    fresh(pg)
    y = pg.evaluate("""() => {
      const out = [];
      for (let i = 0; i < 40; i++) {
        const p = DS.makeYouthProspect({});
        out.push({ pot: p.pot, rarity: p.rarity, tier: p.potTier });
      }
      const bad = out.filter(x => x.rarity === 'dong' || x.pot < 79);
      return { n: out.length, bad: bad.length, min: Math.min.apply(null, out.map(x => x.pot)),
               max: Math.max.apply(null, out.map(x => x.pot)),
               rar: out.reduce((a, x) => { a[x.rarity] = (a[x.rarity] || 0) + 1; return a; }, {}) };
    }""")
    ok('youth · 동 등급 입단 0건 (최소 은)', y['bad'] == 0, y)
    ok('youth · 잠재 하한 79', y['min'] >= 79, f"{y['min']}~{y['max']}")
    lim = pg.evaluate("""() => {
      const S = DS.game.state();
      DS.game.setTab('club');
      const before = S.money;
      const id = S.youth.intake[0].id;
      // 정원 확보: 벤치 1명 방출
      if (S.squad.length >= 18) { const q = S.squad[S.squad.length - 1]; DS.game.releasePlayer ? DS.game.releasePlayer(q.id) : null; }
      return { n: S.youth.intake.length, id: id, money: before };
    }""")
    # 승격 1회는 액션으로, 2회째는 막히는지 (클럽 > 유소년 서브탭으로 이동)
    pg.evaluate("() => { const b = document.querySelectorAll('#screen-club .club-sub button')[1]; if (b) { b.click(); } }")
    time.sleep(0.5)
    pg.evaluate("""() => {
      const S = DS.game.state();
      if (S.squad.length > 17) { S.squad.pop(); S.bench = S.bench.filter(x => S.squad.indexOf(x) >= 0); }
      DS.game.renderAll();
    }""")
    time.sleep(0.3)
    pg.evaluate("() => { const b = document.querySelector('#screen-club [data-act=\\'youthpromote\\']'); if (b) { b.click(); } }")
    time.sleep(0.6)
    p1 = pg.evaluate("""() => { const S = DS.game.state(); return { promoN: S.youth.promoN, promoSeason: S.youth.promoSeason,
      youthN: S.youth.intake.length, squad: S.squad.length }; }""")
    ok('youth · 1군 승격 1회 성공', p1['promoN'] == 1, p1)
    pg.evaluate("() => { const b = document.querySelector('#screen-club [data-act=\\'youthpromote\\']'); if (b) { b.click(); } }")
    time.sleep(0.5)
    p2 = pg.evaluate("""() => { const S = DS.game.state(); return { promoN: S.youth.promoN, youthN: S.youth.intake.length,
      disabled: (function () { const b = document.querySelector('#screen-club [data-act=\\'youthpromote\\']'); return b ? b.disabled : null; })() }; }""")
    ok('youth · 2회째 승격 차단', p2['promoN'] == 1, p2)
    ok('youth · 승격 버튼 비활성 표기', p2['disabled'] is True, p2)
    shot(pg, f'{TAG}-youth-limit')
    # 졸업 자동 매각
    grad = pg.evaluate("""() => {
      const S = DS.game.state();
      const y = S.youth;
      if (!y.intake.length) { y.intake.push(DS.makeYouthProspect({ age: 21 })); }
      const q = y.intake[0];
      q.age = 22; q.pot = 86; q.level = 6;
      y.season = S.season - 1;
      const money0 = S.money, n0 = y.intake.length;
      DS.game.ensureYouthForQA ? DS.game.ensureYouthForQA() : null;
      return { money0: money0, n0: n0, name: q.name };
    }""")
    # ensureYouth 는 내부 함수 — 세이브를 구워 새로고침해 실제 경로로 태운다
    pg.evaluate("""() => {
      const S = DS.game.state();
      const y = S.youth;
      y.intake.push(Object.assign(DS.makeYouthProspect({ age: 22 }), { pot: 87, level: 5 }));
      y.season = S.season - 1;
      DS.game.save();
    }""")
    goto(pg)
    g2 = pg.evaluate("""() => { const S = DS.game.state(); const y = S.youth;
      return { money: S.money, grad: (y.gradLog || []).length, log: (S.log || []).slice(-2),
               notice: S.gradNotice || null, n: y.intake.length,
               ages: y.intake.map(x => x.age) }; }""")
    ok('youth · 21세 이상 졸업 처리', all(a < 21 for a in g2['ages']), g2['ages'])
    ok('youth · 졸업 자동 매각 기록', g2['grad'] >= 1, g2['grad'])
    ok('youth · 졸업 이적료가 구단 자금으로', g2['money'] > 0 and any('졸업' in str(x) for x in g2['log']), g2['log'])
    pg.evaluate('() => DS.game.setTab("club")')
    time.sleep(0.4)
    pg.evaluate("() => { const b = document.querySelector('.club-sub button:nth-child(2)'); if (b) { b.click(); } }")
    time.sleep(0.4)
    shot(pg, f'{TAG}-youth')
    pg.evaluate("() => { const e = document.querySelector('.yth-grad'); if (e) { e.scrollIntoView({ block: 'center' }); } }")
    time.sleep(0.4)
    shot(pg, f'{TAG}-youth-graduate')


# ─────────────────────  ④ 전 롤 11종 · 레전드 필살기  ─────────────────────
BUILD_JS = r"""
(opts) => {
  const O = opts || {};
  const f = DS.FORMATIONS[O.formation || '4-2-3-1'];
  function mk(pos, idx, tag, ovr, role, rarity) {
    let best = null, bestD = 99;
    for (let v = 1; v <= 10; v += 0.05) {
      const p = DS.makePlayer({ pos: pos, s: v, t: v, p: v, pot: 99, rarity: rarity || 'eun',
        trait: 'diligent', lock: 'fight', age: 26, tenure: 2, number: idx + 1, name: tag + '-' + (idx + 1) });
      const r = DS.ratingOf(p), d = Math.abs(r - ovr);
      if (d < bestD) { bestD = d; best = p; }
      if (r === ovr) { break; }
    }
    best.lock = 'fight'; best.trait = 'diligent';
    best.role = role || null;
    best.pic = (idx * 7 + (tag === 'H' ? 1 : 3)) % 500 + 1;
    return best;
  }
  const ROLE_BY_POS = { GK: 'sweeper', CB: 'bpd', LB: 'wingback', RB: 'ifb', LWB: 'wingback', RWB: 'ifb',
    DM: 'regista', CM: 'b2b', AM: 'mezzala', LWF: 'inverted', RWF: 'inverted', ST: 'poacher', CF: 'target' };
  const home = [], awayP = [];
  for (let i = 0; i < 11; i++) {
    const s = f.slots[i];
    let role = (O.roles === false) ? null : (ROLE_BY_POS[s.pos] || null);
    if (s.pos === 'DM') { role = (i === 5) ? 'regista' : 'b2b'; }
    if (s.pos === 'ST' && O.stRole) { role = O.stRole; }
    if (s.pos === 'AM' && O.amRole) { role = O.amRole; }
    const rar = (O.legendPos && O.legendPos.indexOf(s.pos) >= 0) ? 'legend' : 'eun';
    home.push({ player: mk(s.pos, i, 'H', O.hovr || 66, role, rar), role: s.role, pos: s.pos, x: s.x, y: s.y });
    awayP.push(mk(s.pos, i, 'A', O.aovr || 66, ROLE_BY_POS[s.pos], 'eun'));
  }
  // 11종 롤을 모두 한 팀에: ST=poacher, CF=target 은 4-2-3-1 에 없으므로 홈 ST 한 명을 target/false9 로 교체 배치
  if (O.allRoles) {
    home[6].player.role = 'regista';   // DM
    home[7].player.role = 'b2b';       // DM
    home[8].player.role = 'mezzala';   // AM 자리(LWF) → mezzala 는 CM/AM 만
    home[8].player.role = 'inverted';
  }
  const cfg = {
    homeName: 'H', awayName: 'A', homeShort: 'H', awayShort: 'A',
    homeKit: '#2f8dff', awayKit: '#ff4b4b', homeEmblem: 1, awayEmblem: 2,
    lineup: home, bench: [], homeFormation: O.formation || '4-2-3-1',
    awayPlayers: awayP, awayFormation: O.formation || '4-2-3-1',
    homeTacticStyle: 'balanced', awayTacticStyle: 'balanced',
    homePower: O.hovr || 66, awayPower: O.aovr || 66,
    tactics: 'balanced', condition: 80, morale: 66,
    ctac: { line: 50, press: 50, wide: 50 }, deck: [], managerFx: {}, roles: {}, kind: 'league'
  };
  return cfg;
}
"""


def run_role(pg):
    fresh(pg)
    pg.click('#screen-home [data-act="kickoff"]')
    time.sleep(2.0)
    res = pg.evaluate("""(buildSrc) => {
      const M = DS.Match;
      const build = eval('(' + buildSrc + ')');
      // 1) 4-2-3-1 기본 롤 배치 (GK 스위퍼 · bpd · wingback · ifb · regista · b2b · mezzala · inverted · poacher)
      const runs = [
        { formation: '4-2-3-1' },
        { formation: '4-2-3-1', stRole: 'target', amRole: 'false9' }
      ];
      const roles = { home: [], away: [] }, agg = { poachRun: 0, targetHold: 0, f9Drop: 0, f9Burst: 0, boxPct: [] };
      let last = null;
      runs.forEach(function (o) {
        if (M.running) { M.stop(); }
        const cfg = build(Object.assign({ hovr: 66, aovr: 66, legendPos: [] }, o));
        M.start(cfg);
        const r = M.qaSim();
        const v = M.v54();
        (v.lineupRoles.home || []).forEach(k => { if (roles.home.indexOf(k) < 0) { roles.home.push(k); } });
        (v.lineupRoles.away || []).forEach(k => { if (roles.away.indexOf(k) < 0) { roles.away.push(k); } });
        agg.poachRun += (v.poachRun.home || 0);
        agg.targetHold += (v.targetHold.home || 0);
        agg.f9Drop += (v.f9Drop.home || 0);
        agg.f9Burst += (v.f9Burst.home || 0);
        agg.boxPct.push((v.boxPct.home || 0));
        last = { score: [r.home, r.away], shots: r.shots, boxPct: v.boxPct };
      });
      return { roles: roles, agg: agg, last: last };
    }""", BUILD_JS)
    roles = set(res['roles']['home'])
    want = ['poacher', 'target', 'false9', 'inverted', 'b2b', 'regista', 'mezzala', 'bpd', 'ifb', 'wingback', 'sweeper']
    ok('role · 11종 롤이 모두 등장', len(set(want) & roles) == 11, sorted(set(want) & roles))
    a = res['agg']
    ok('role · 포처 뒷공간 침투', a['poachRun'] > 0, a['poachRun'])
    ok('role · 타겟맨 등지기', a['targetHold'] > 0, a['targetHold'])
    ok('role · 폴스나인 하강/침투', a['f9Drop'] > 0 and a['f9Burst'] > 0, f"drop {a['f9Drop']} burst {a['f9Burst']}")
    ok('role · 박스 안 슈팅 비중 30% 이상', max(a['boxPct']) >= 30, a['boxPct'])


def run_legend(pg):
    fresh(pg)
    pg.click('#screen-home [data-act="kickoff"]')
    time.sleep(2.0)
    res = pg.evaluate("""(buildSrc) => {
      const M = DS.Match;
      const build = eval('(' + buildSrc + ')');
      const cfg = build({ formation: '4-4-2', hovr: 70, aovr: 70, legendPos: ['ST', 'CM', 'CB', 'GK'] });
      if (M.running) { M.stop(); }
      M.start(cfg);
      const before = M.v54();
      let r = null, guard = 0;
      // 10경기 돌려 필살기 발동 로그를 모은다
      const logs = [];
      for (let g = 0; g < 10; g++) {
        M.start(build({ formation: '4-4-2', hovr: 70, aovr: 70, legendPos: ['ST', 'CM', 'CB', 'GK'] }));
        r = M.qaSim();
        const vv = M.v54();
        (vv.legendLog || []).forEach(x => logs.push(x));
      }
      return { legends: before.legends, logs: logs.slice(0, 12), n: logs.length,
               kinds: Array.from(new Set(logs.map(x => x.key))) };
    }""", BUILD_JS)
    ok('legend · 레전드 4명 필살기 배정', len(res['legends']) >= 4, [x['skillName'] for x in res['legends']])
    ok('legend · 필살기 발동(10경기)', res['n'] > 0, f"{res['n']}회 · {res['kinds']}")
    ok('legend · 포지션별 종류 다양', len(res['kinds']) >= 2, res['kinds'])
    # 컷인 배너 확인
    cut = pg.evaluate("""() => {
      const M = DS.Match;
      const q = M.qaLegend ? M.qaLegend('home') : null;
      const host = document.getElementById('m-cutin');
      return { q: q, cls: host ? host.className : '', has: !!(host && host.querySelector('.lcutin')),
               name: host && host.querySelector('.cutin-name') ? host.querySelector('.cutin-name').textContent : '' };
    }""")
    ok('legend · 황금 컷인 배너 표시', cut['has'] is True, cut)
    time.sleep(0.4)
    shot(pg, f'{TAG}-legend-cutin')
    # 선수 상세 배지 (레전드를 1군에 넣고 모달)
    badge = pg.evaluate("""() => {
      const S = DS.game.state();
      const p = DS.makePlayer({ pos: 'ST', rarity: 'legend' });
      p.pot = 92; p.level = 4;
      S.squad.push(p); DS.game.renderAll();
      DS.game.playerModal(p);
      const m = document.getElementById('modal');
      return { badge: m.querySelectorAll('.lg-skill').length, chip: m.innerText.indexOf('캐논 감아차기') >= 0,
               txt: (m.querySelector('.lg-skill') || {}).innerText || '' };
    }""")
    ok('legend · 선수 상세 필살기 배지', badge['badge'] == 1 and badge['chip'], badge['txt'].replace('\n', ' '))
    shot(pg, f'{TAG}-legend-detail')
    pg.evaluate('() => DS.game.closeModal()')


# ─────────────────────  ⑤ 실제 경기 90분  ─────────────────────
def run_match(pg):
    fresh(pg)
    # ① 하네스 경로 — 90분 완주 · 박스 슛 계측
    pg.evaluate("() => { const b = document.querySelector('#screen-home [data-act=\"kickoff\"]'); if (b) { b.click(); } }")
    time.sleep(2.0)
    r = pg.evaluate("() => DS.Match.qaSim({ maxMin: 110 })")
    ok('match · 90분 완주(qaSim)', bool(r) and r.get('phase') == 'ended', r and r.get('phase'))
    info = pg.evaluate("""() => { const M = DS.Match; const v = M.v54();
      return { score: [M.homeScore, M.awayScore], box: v.boxShot, shot: v.shot, boxPct: v.boxPct,
               errs: (window.__DS_ERRS || []).length, cut: v.cutback }; }""")
    ok('match · 콘솔 오류 0', info['errs'] == 0, info['errs'])
    ok('match · 박스 안 슈팅 기록', (info['box']['home'] + info['box']['away']) > 0, info)
    # ② 실시간 경로 — 결과서 · 스크린샷 · fps
    pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } }")
    fresh(pg)
    pg.evaluate("() => { DS.game.setTab('squad'); const b = document.querySelector('#screen-squad [data-act=\"autolineup\"]'); if (b) { b.click(); } DS.game.setTab('home'); }")
    time.sleep(0.4)
    pg.evaluate("() => { const b = document.querySelector('#screen-home [data-act=\"kickoff\"]'); if (b) { b.click(); } }")
    time.sleep(2.2)
    shot(pg, f'{TAG}-match-live')
    pg.evaluate("() => { DS.Match.qaTurbo(true); DS.Match.setSpeed(3); }")
    t0 = time.time()
    done = None
    half = 0
    while time.time() - t0 < 170:
        st = pg.evaluate("() => ({ running: !!DS.Match.running, phase: DS.Match.phase, clk: DS.Match.clock, paused: !!DS.Match.paused })")
        if not st['running'] and st['phase'] == 'ended':
            done = st
            break
        # 하프타임: 실제 플레이처럼 '그대로 후반 시작'을 누른다
        if st['paused'] and half < 3:
            clicked = pg.evaluate("() => { const b = document.querySelector('[data-act=\"advstart\"]') || document.querySelector('[data-act=\"halftime2\"]'); if (b) { b.click(); return true; } return false; }")
            if clicked:
                half += 1
                time.sleep(1.0)
                continue
        time.sleep(0.6)
    ok('match · 실시간 90분 완주', bool(done), done)
    ok('match · 하프타임 후반 시작 경로', half >= 1, half)
    time.sleep(1.2)
    rep = pg.evaluate("() => { const m = document.getElementById('modal'); return { on: m ? m.classList.contains('on') : false, txt: m ? m.innerText.slice(0, 120) : '', errs: (window.__DS_ERRS || []).length }; }")
    ok('match · 결과서 표시', rep['on'] is True, rep['txt'].replace('\n', ' ')[:60])
    ok('match · __DS_ERRS 0', rep['errs'] == 0, rep['errs'])
    shot(pg, f'{TAG}-match-report')
    ok('match · pageerror 0', len(ERRS) == 0, ERRS[:3])


# ─────────────────────  ⑥ 옛 세이브  ─────────────────────
def run_oldsave(pg):
    fresh(pg)
    pg.evaluate("""() => {
      const S = DS.game.state();
      // v53 세이브 흉내: v54 필드 제거 + aptV 53 + 레벨 6 선수(보너스 없음)
      S.squad.forEach(p => { delete p.subB; delete p.mile; delete p.mileV; p.aptV = 53; p.level = 6; delete p.lv5; delete p.role3; });
      S.squad[0].level = 4;
      S.youth.promoN = undefined; delete S.youth.promoSeason; delete S.youth.gradLog;
      S.youth.intake.forEach(p => { delete p.subB; delete p.mile; delete p.mileV; p.aptV = 53; });
      DS.game.save();
    }""")
    goto(pg)
    r = pg.evaluate("""() => {
      const S = DS.game.state();
      const p = S.squad[0];
      const sub = DS.subStats(p);
      const pairs = [];
      S.squad.forEach(q => {
        if (!q.apt) { return; }
        if (q.foot === '왼발') { pairs.push([q.apt.LWF, q.apt.RWF, q.foot]); }
        if (q.foot === '오른발') { pairs.push([q.apt.LWF, q.apt.RWF, q.foot]); }
      });
      return { mileV: p.mileV, subB: p.subB, aptV: p.aptV, sub: sub,
               promo: typeof S.youth.promoN, grad: Array.isArray(S.youth.gradLog),
               errs: (window.__DS_ERRS || []).length,
               pairs: pairs.slice(0, 6) };
    }""")
    ok('oldsave · 레벨 보상 보정(mileV 54)', r['mileV'] == 54, r['mileV'])
    ok('oldsave · 세부 스탯 보너스 지급', bool(r['subB']) and sum(r['subB'].values()) > 0, r['subB'])
    ok('oldsave · 적성표 v54 재계산', r['aptV'] == 54, r['aptV'])
    ok('oldsave · 유소년 새 필드 보정', r['promo'] == 'number' and r['grad'] is True, f"promoType {r['promo']} grad {r['grad']}")
    ok('oldsave · 오류 0', r['errs'] == 0, r['errs'])
    # 외발 좌우 차이 2점 이상
    foot = pg.evaluate("""() => {
      const out = { ok: 0, bad: [] };
      for (let i = 0; i < 60; i++) {
        const p = DS.makePlayer({ pos: ['LB','RB','LWF','RWF','LWB','RWB'][i % 6] });
        const foot = p.foot; if (foot === '양발') { continue; }
        const a = p.apt.LWF, b = p.apt.RWF;
        const main = foot === '왼발' ? a : b, wrong = foot === '왼발' ? b : a;
        if (main - wrong >= 2) { out.ok++; } else { out.bad.push([foot, a, b]); }
      }
      return out;
    }""")
    ok('oldsave/apt · 외발 좌우 적성 차이 2점 이상', len(foot['bad']) == 0, f"통과 {foot['ok']} · 위반 {foot['bad'][:3]}")


# ─────────────────────  ⑦ 레이아웃  ─────────────────────
def run_layout(pg):
    fresh(pg)
    for tab in ['home', 'league', 'shop', 'squad', 'club']:
        pg.evaluate(f'() => DS.game.setTab("{tab}")')
        time.sleep(0.35)
        o = no_overflow(pg)
        ok(f'layout · {tab} 가로 넘침 0 (844×390)', not o['over'], o)
    pg.evaluate('() => DS.game.setTab("club")')
    time.sleep(0.4)
    for i, label in [(1, 'team'), (2, 'youth'), (3, 'record')]:
        pg.evaluate(f"() => {{ const b = document.querySelectorAll('#screen-club .club-sub button')[{i-1}]; if (b) {{ b.click(); }} }}")
        time.sleep(0.35)
        o = no_overflow(pg)
        ok(f'layout · 클럽 {label} 탭 넘침 0', not o['over'], o)
    pg.set_viewport_size({'width': 390, 'height': 844})
    time.sleep(0.4)
    rot = pg.evaluate("() => { const r = document.getElementById('rotate'); return r ? getComputedStyle(r).display : null; }")
    ok('layout · 390×844 회전 안내', rot == 'flex', rot)
    shot(pg, f'{TAG}-rotate-390x844')
    pg.set_viewport_size({'width': 844, 'height': 390})
    # 915×412
    pg.set_viewport_size({'width': 915, 'height': 412})
    time.sleep(0.4)
    o = no_overflow(pg)
    ok('layout · 915×412 넘침 0', not o['over'], o)
    pg.set_viewport_size({'width': 844, 'height': 390})


# ─────────────────────  ⑧ 라이브  ─────────────────────
def run_live(pg):
    md = {}
    for rel in PAGES:
        a = md5_local(rel)
        b = md5_live(BASE, rel)
        md[rel] = (a == b)
    ok('live · 자산 md5 8/8 일치', all(md.values()), md)
    info = pg.evaluate("""() => {
      const d = { subs: (DS.SUBSTATS || []).length, youthMin: DS.YOUTH_POT_MIN,
                  levels: DS.LEVEL_MILE, legend: !!DS.LEGEND_SKILLS,
                  cache: null };
      return d;
    }""")
    ok('live · v54 데이터 로드(8대 스탯·유소년 79~·마일스톤)', info['subs'] == 8 and info['youthMin'] == 79 and info['legend'], info)
    _u = urllib.parse.urlsplit(BASE)
    _root = _u.scheme + '://' + _u.netloc + _u.path.rstrip('/') + '/'
    sw = urllib.request.urlopen(_root + 'sw.js', timeout=20).read().decode('utf8')
    ok('live · 서비스워커 캐시 v54', 'dot-soccer-v54' in sw, sw.split('\n')[1][:80])
    ok('live · 콘솔 오류 0', len(ERRS) == 0, ERRS[:3])
    shot(pg, f'{TAG}-live-home')


def main():
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=CHROME)
        pg = b.new_page(viewport={'width': 844, 'height': 390})
        pg.on('pageerror', lambda e: ERRS.append(str(e)[:300]))
        pg.on('console', lambda m: CONS.append(m.type + ':' + m.text[:200]) if m.type == 'error' else None)
        pg.on('response', lambda r: CONS.append('HTTP%d:%s' % (r.status, r.url[-60:])) if r.status >= 400 else None)
        try:
            if MODE in ('all', 'live') and LIVE:
                goto(pg)
                run_live(pg)
            else:
                if MODE in ('all', 'stat'):
                    run_stat(pg)
                if MODE in ('all', 'level'):
                    run_level(pg)
                if MODE in ('all', 'youth'):
                    run_youth(pg)
                if MODE in ('all', 'role', 'legend'):
                    run_role(pg)
                if MODE in ('all', 'legend'):
                    run_legend(pg)
                if MODE in ('all', 'match'):
                    run_match(pg)
                if MODE in ('all', 'oldsave'):
                    run_oldsave(pg)
                if MODE in ('all', 'layout'):
                    run_layout(pg)
        finally:
            b.close()
    if CONS:
        print('HTTP/console:', CONS[:8])
    p = sum(1 for r in RESULTS if r[0])
    print(f'\n== {p}/{len(RESULTS)} PASS ==')
    if srv:
        srv.terminate()
    sys.exit(0 if p == len(RESULTS) else 1)


main()
