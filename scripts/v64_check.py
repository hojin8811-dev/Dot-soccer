#!/usr/bin/env python3
"""v64 검증 — 순수 OVR 주급 계산 & 매 리그 라운드 주급 정산

① ver    : index/sw/manifest 가 v64(?v=64&b=67) 로 일관 갱신 · **viewport meta 유지**
② wage   : DS.wageOf 가 '순수 OVR' 만 본다(같은 OVR 이면 등급·나이와 무관하게 같은 주급) ·
           단조 증가 · 실측 표(55=50 · 85=190) · DS.totalWage
③ squad  : 마이팀 상단 주급 배지/카드 = 1군 18명 합계 · 844×390·915×412 넘침 0
④ settle : 실제 90분 리그 경기 완주 → S.money 변화 == 경기수입 - 주급 · 결과서 '경기 수입/선수단 주급/순수익'
⑤ nonleague : S매치·챌린지(리그 라운드 미소모)는 주급 미차감
⑥ short  : 잔액 부족 시 0원까지만 지급 · report.wage.short > 0 · 결과서 '일부 미지급'
⑦ balance: 초반 스쿼드 38R 시즌 시뮬 = +1.5만~+4.5만 흑자 · OVR 85 18명 1부 38R = 적자
⑧ regress: v63b 사선 경기장 · 토큰 22 · 콘솔/페이지 오류 0 · 4xx 0
⑨ layout : 844×390 · 844×360 · 915×412 가로 넘침 0 · 390×844 회전 안내

사용:
  python3 scripts/v64_check.py [출력폴더] [all|ver|wage|squad|settle|nonleague|short|balance|regress|layout|live]
  URL='https://hojin8811-dev.github.io/Dot-soccer/?v=64&b=67' python3 scripts/v64_check.py preview/v64 live
"""
import hashlib, json, os, subprocess, sys, time, urllib.parse, urllib.request

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/pw-browsers')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                      '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = os.environ.get('ROOT', '/workspace/work-v63')
PORT = int(os.environ.get('PORT') or (9720 + (os.getpid() % 200)))
OUT = sys.argv[1] if len(sys.argv) > 1 else f'{ROOT}/preview/v64'
MODE = sys.argv[2] if len(sys.argv) > 2 else 'all'
os.makedirs(OUT, exist_ok=True)
LIVE = os.environ.get('URL')
BASE = LIVE or f'http://127.0.0.1:{PORT}/index.html?v=64&b=67'
TAG = 'v64-live' if LIVE else 'v64'
PAGES = ['index.html', 'js/data.js', 'js/pvp.js', 'js/match.js', 'js/bgm.js', 'js/game.js',
         'css/style.css', 'sw.js', 'manifest.webmanifest']

srv = None
if not LIVE:
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.2)

RESULTS = []
ERRS = []
R4 = []


def ok(name, cond, detail=''):
    RESULTS.append((bool(cond), name, detail))
    print(('PASS ' if cond else 'FAIL ') + name + (' — ' + str(detail) if detail != '' else ''))


def shot(pg, name):
    pg.screenshot(path=f'{OUT}/{name}.png')


def goto(pg, url=None):
    pg.goto(url or BASE, wait_until='networkidle')
    time.sleep(0.9)


def js(pg, body, arg=None):
    return pg.evaluate("(a) => { try { return (function(){ " + body + " })(); } catch (e) { return { __err: String(e) + ' @ ' + String((e.stack || '').split('\\n')[1] || '') }; } }", arg)


def fresh(pg, url=None):
    goto(pg, url)
    pg.evaluate("""() => {
        try { localStorage.clear(); } catch (e) {}
        DS.game.closeModal();
        if (DS.Match && DS.Match.running) { DS.Match.stop(); }
        DS.game.defaultState();
        const S = DS.game.state();
        S.tut = { done: true, step: 0, runs: 1 };
        DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
        return true; }""")
    time.sleep(0.3)


def md5_local(rel):
    with open(os.path.join(ROOT, rel), 'rb') as f:
        return hashlib.md5(f.read()).hexdigest()


def md5_live(base, rel):
    u = urllib.parse.urlsplit(base)
    root = u.scheme + '://' + u.netloc + u.path.rstrip('/') + '/'
    req = urllib.request.Request(root + rel, headers={'Cache-Control': 'no-cache'})
    with urllib.request.urlopen(req, timeout=25) as r:
        return hashlib.md5(r.read()).hexdigest()


# 시즌 시뮬레이터 — 38라운드를 게임의 실제 정산 경로(finishMatch)로 돌린다
SEASON_JS = """(opts) => {
  const S = DS.game.state();
  opts = opts || {};
  const seed = opts.seed || 12345;
  let s = seed; const rnd = () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };
  function res(gf, ga) {
    const rat = S.lineup.map(id => { const p = S.squad.find(x => x.id === id);
      return p ? { id: p.id, name: p.name, rating: 6.5, pos: p.pos, role: p.role || 'CM' } : null; }).filter(Boolean);
    return { homeScore: gf, awayScore: ga, goals: [], cautions: [], ratings: rat,
      shots: { home: 8, away: 6 }, passes: 80, tackles: 12, saves: 3, possession: [52, 48],
      xg: [1.5, 1.1], cards: 2, half: { home: 1, away: 0 } };
  }
  const opp = { name: '상대FC', short: '상대', emblem: 'bolt', kit: { shirt: '#fff', trim: '#000' }, strength: 58 };
  let income = 0, wage = 0, rounds = 0, moneyLog = [];
  const m0 = S.money;
  for (let r = 0; r < 38; r++) {
    if (S.seasonOver) break;
    const pairs = S.fixtures[S.round]; let pair = null;
    for (const pr of pairs) { if (pr[0] === 'me' || pr[1] === 'me') { pair = pr; break; } }
    if (!pair) break;
    const homeW = pair[0] === 'me'; const oppId = homeW ? pair[1] : pair[0];
    const u = rnd(); let gf, ga;
    if (u < 0.45) { gf = 2; ga = 1; } else if (u < 0.70) { gf = 1; ga = 1; } else { gf = 0; ga = 1; }
    DS.game.finishMatch(res(gf, ga), opp, oppId, 'league', homeW, { venueHome: homeW });
    const rep = S.lastReport;
    income += rep.reward; if (rep.wage) { wage += rep.wage.bill; }
    rounds += 1; moneyLog.push(S.money);
  }
  return { rounds, income, wage, surplus: income - wage, startMoney: m0, endMoney: S.money,
    perRoundIncome: rounds ? Math.round(income / rounds) : 0,
    perRoundWage: rounds ? Math.round(wage / rounds) : 0,
    minMoney: Math.min.apply(null, moneyLog.concat([m0])), season: S.season, division: S.division };
}"""


# ───────────────────────── ① 버전 ─────────────────────────
def run_ver(pg):
    fresh(pg)
    v = js(pg, """return { d: document.querySelector('meta[name=viewport]') ? document.querySelector('meta[name=viewport]').getAttribute('content') : null,
        title: document.title,
        scripts: Array.from(document.querySelectorAll('script[src]')).map(s => s.getAttribute('src')),
        css: (document.querySelector('link[rel=stylesheet]') || {}).getAttribute ? document.querySelector('link[rel=stylesheet]').getAttribute('href') : null,
        sw: (window.__SWCACHE || null) };""")
    ok('ver · viewport meta 유지(필수)', v['d'] is not None and 'width=device-width' in (v['d'] or ''), v['d'])
    ok('ver · 타이틀 v64', 'v64' in (v['title'] or ''), v['title'])
    v64s = [s for s in v['scripts'] if '?v=64&b=67' in s]
    ok('ver · 스크립트 5개 모두 ?v=64&b=67', len(v64s) >= 5, v['scripts'])
    ok('ver · CSS ?v=64&b=67', '?v=64&b=67' in (v['css'] or ''), v['css'])
    sw = open(os.path.join(ROOT, 'sw.js'), encoding='utf-8').read()
    ok('ver · sw 캐시 v64', "'dot-soccer-v64-20261202'" in sw, sw.split('\n')[1][:60])
    ok('ver · sw 프리캐시 ?v=64&b=67', sw.count('?v=64&b=67') >= 5, sw.count('?v=64&b=67'))
    ok('ver · manifest 버전', '?v=64&b=67' in open(os.path.join(ROOT, 'manifest.webmanifest'), encoding='utf-8').read(),
       'manifest')


# ───────────────────────── ② 주급 공식 ─────────────────────────
CURVE_JS = """() => {
  const mk = (ovr, rarity, age) => {
    const p = DS.makePlayer({ pos: 'CM', rarity: rarity || 'eun' });
    p.age = age || 26;
    let lo = 1, hi = 10;
    for (let k = 0; k < 26; k++) {
      const mid = (lo + hi) / 2; p.s = p.t = p.p = mid; p.stats = DS.statSheet(p);
      if (DS.rawRating(p) < ovr) { lo = mid; } else { hi = mid; }
    }
    p.s = p.t = p.p = (lo + hi) / 2; p.stats = DS.statSheet(p);
    p.pot = Math.max(p.pot || 0, 95);
    return p;
  };
  const out = {};
  for (const o of [40, 50, 55, 58, 60, 65, 70, 75, 80, 85, 90, 94]) { out[o] = DS.wageOf(mk(o)); }
  /* 같은 OVR 이면 등급·나이가 달라도 주급이 같아야 한다 → 잠재 상한(pot)으로 OVR 을 70 에 고정하고 비교 */
  const base = mk(73);
  const fix = (r, a) => { const q = JSON.parse(JSON.stringify(base)); q.rarity = r; q.age = a; q.pot = 70; return q; };
  const same = ['dong', 'eun', 'geum', 'legend'].map(r => DS.wageOf(fix(r, 26)));
  const ages = [19, 24, 29, 34].map(a => DS.wageOf(fix('eun', a)));
  const fixedOvr = ['dong', 'eun', 'geum', 'legend'].map(r => DS.ratingOf(fix(r, 26)));
  const list = [mk(60), mk(70), mk(80)];
  return { curve: out, same, ages, fixedOvr, total: DS.totalWage(list), sum: list.reduce((a, p) => a + DS.wageOf(p), 0),
    empty: DS.totalWage([]), nul: DS.wageOf(null), cfg: DS.WAGE_CFG };
}"""


def run_wage(pg):
    fresh(pg)
    w = pg.evaluate(CURVE_JS)
    if not w or w.get('__err'):
        ok('wage · 공식 실행', False, w['__err'])
        return
    c = w['curve']
    ok('wage · 초반 OVR 55 = 50원', c['55'] == 50, c['55'])
    ok('wage · 초반 OVR 58 = 60원', c['58'] == 60, c['58'])
    ok('wage · OVR 85 = 190원', c['85'] == 190, c['85'])
    ok('wage · OVR 90 = 230원', c['90'] == 230, c['90'])
    oks = [50, 55, 58, 60, 65, 70, 75, 80, 85, 90, 94]
    mono = all(c[str(a)] <= c[str(b)] for a, b in zip(oks, oks[1:]))
    ok('wage · OVR 이 오르면 주급도 오른다(단조 증가)', mono, [c[str(o)] for o in oks])
    ok('wage · 같은 OVR 이면 등급과 무관(동=은=금=레전드)', len(set(w['same'])) == 1 and set(w['fixedOvr']) == {70}, [w['same'], w['fixedOvr']])
    ok('wage · 같은 OVR 이면 나이와 무관', len(set(w['ages'])) == 1, w['ages'])
    ok('wage · 90 OVR / 55 OVR 비율 4~6배', 4.0 <= c['90'] / max(1, c['55']) <= 6.0, round(c['90'] / max(1, c['55']), 2))
    ok('wage · DS.totalWage = 개별 합', w['total'] == w['sum'] and w['total'] > 0, [w['total'], w['sum']])
    ok('wage · 빈 목록/ null 안전', w['empty'] == 0 and w['nul'] == 0, [w['empty'], w['nul']])
    ok('wage · 최소 주급 30원 하한', c['40'] >= 30, c['40'])


# ───────────────────────── ③ 마이팀 표시 ─────────────────────────
def run_squad(pg):
    fresh(pg)
    pg.evaluate("() => DS.game.setTab('squad')")
    time.sleep(0.5)
    d = js(pg, """const S = DS.game.state();
      const badge = document.querySelector('.sq-wage');
      const line = document.querySelector('.sq-wage-line');
      const mode = document.querySelector('.sq-mode');
      const mr = mode.getBoundingClientRect();
      return { total: DS.totalWage(S.squad), n: S.squad.length, round: S.round,
        badge: badge ? badge.textContent : null,
        badgeNum: badge ? +badge.getAttribute('data-wage') : null,
        line: line ? line.textContent : null,
        lineNum: line ? +line.querySelector('b').getAttribute('data-wage') : null,
        inside: badge ? (badge.getBoundingClientRect().right <= mr.right + 0.5) : false,
        modeOver: mode.scrollWidth - mode.clientWidth,
        mainOver: document.querySelector('main').scrollWidth - document.querySelector('main').clientWidth,
        bodyOver: document.body.scrollWidth - window.innerWidth };""")
    ok('squad · 1군 18명 주급 합계 1,050원', d['total'] == 1050 and d['n'] == 18, [d['total'], d['n']])
    ok('squad · 상단 배지에 주급 표시', d['badge'] is not None and d['badgeNum'] == d['total'], d['badge'])
    ok('squad · KPI 카드에 라운드당 주급 줄', d['line'] is not None and d['lineNum'] == d['total'], d['line'])
    ok('squad · 배지가 상단 줄 안에 들어옴', d['inside'] and d['modeOver'] <= 0, [d['inside'], d['modeOver']])
    ok('squad · 844×390 가로 넘침 0', d['mainOver'] <= 0 and d['bodyOver'] <= 0, [d['mainOver'], d['bodyOver']])
    shot(pg, f'{TAG}-squad-wage-844x390')
    pg.set_viewport_size({'width': 915, 'height': 412})
    time.sleep(0.5)
    d2 = js(pg, """const mode = document.querySelector('.sq-mode');
      const b = document.querySelector('.sq-wage');
      return { over: document.querySelector('main').scrollWidth - document.querySelector('main').clientWidth,
        inside: b ? (b.getBoundingClientRect().right <= mode.getBoundingClientRect().right + 0.5) : false };""")
    ok('squad · 915×412 넘침 0 · 배지 안쪽', d2['over'] <= 0 and d2['inside'], d2)
    pg.set_viewport_size({'width': 844, 'height': 390})
    time.sleep(0.3)


# ───────────────────────── ④ 실제 90분 리그 경기 ─────────────────────────
def open_match(pg):
    pg.evaluate("() => { const b = document.querySelector('#screen-home [data-act=\"kickoff\"]'); if (b) { b.click(); } }")
    time.sleep(2.0)
    return pg.evaluate("() => !!(DS.Match && DS.Match.running)")


def run_settle(pg):
    fresh(pg)
    before = js(pg, "const S=DS.game.state(); return {money:S.money, round:S.round};")
    assert open_match(pg), '경기 시작 실패'
    pg.set_viewport_size({'width': 844, 'height': 390})
    shot(pg, f'{TAG}-match-kickoff-844x390')
    # qaSim 으로 90분을 실제 엔진으로 끝까지 돌린다
    sim = js(pg, "const r = DS.Match.qaSim({maxMin:120}); return { phase: DS.Match.phase, clock: Math.round((DS.Match.clock||0)*10)/10 };")
    time.sleep(1.4)
    after = js(pg, """const S = DS.game.state(); const r = S.lastReport;
      return { money: S.money, round: S.round, reward: r && r.reward, wage: r && r.wage,
        score: r ? [r.homeScore, r.awayScore] : null,
        modal: document.getElementById('modal').className,
        errs: (window.__DS_ERRS || []).slice(0, 3) };""")
    ok('settle · 90분 완주(엔진 종료)', sim.get('phase') == 'ended', sim)
    ok('settle · 리그 라운드 +1', after['round'] == before['round'] + 1, [before['round'], after['round']])
    ok('settle · 결과서에 주급 정산 기록', isinstance(after['wage'], dict) and after['wage']['bill'] > 0, after['wage'])
    ok('settle · 잔액 변화 = 경기수입 - 주급',
       after['money'] == before['money'] + after['reward'] - after['wage']['bill'],
       [before['money'], after['reward'], after['wage']['bill'], after['money']])
    ok('settle · report.wage.net = 수입 - 주급', after['wage']['net'] == after['reward'] - after['wage']['bill'], after['wage'])
    # 결과서 화면(하프타임 패널을 닫고 다시 띄운다)
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"advstart\"], [data-act=\"halftime2\"]'); if (b) { b.click(); } }")
    time.sleep(0.6)
    pg.evaluate("() => { DS.game.closeModal(); DS.game.showReport(DS.game.state().lastReport); }")
    time.sleep(0.7)
    txt = js(pg, "const m=document.getElementById('modal'); return m ? m.innerText : '';" ) or ''
    ok('settle · 결과서에 경기 수입/선수단 주급/순수익', all(k in txt for k in ['경기 수입', '선수단 주급', '순수익']), txt[:80].replace('\n', ' '))
    ok('settle · 결과서 금액이 report 와 일치',
       ('+' + format(after['reward'], ',')) in txt and ('-' + format(after['wage']['bill'], ',')) in txt,
       [after['reward'], after['wage']['bill']])
    shot(pg, f'{TAG}-report-wage-844x390')
    pg.evaluate("() => { const s = document.querySelector('#modal .sheet-body'); if (s) { s.scrollTop = 250; } }")
    time.sleep(0.3)
    shot(pg, f'{TAG}-report-wage-detail-844x390')
    ok('settle · 경기 중/결과 내부 오류 0', after['errs'] == [], after['errs'])


# ───────────────────────── ⑤ 비리그 경기 ─────────────────────────
def run_nonleague(pg):
    fresh(pg)
    d = js(pg, """const S = DS.game.state();
      function res(gf, ga) {
        const rat = S.lineup.map(id => { const p = S.squad.find(x => x.id === id);
          return p ? { id: p.id, name: p.name, rating: 6.5, pos: p.pos, role: p.role || 'CM' } : null; }).filter(Boolean);
        return { homeScore: gf, awayScore: ga, goals: [], cautions: [], ratings: rat, shots: { home: 8, away: 6 },
          passes: 80, tackles: 12, saves: 3, possession: [52, 48], xg: [1.5, 1.1], cards: 2, half: { home: 1, away: 0 } };
      }
      const opp = { name: '상대FC', short: '상대', emblem: 'bolt', kit: { shirt: '#fff', trim: '#000' }, strength: 58 };
      const out = [];
      for (const k of ['smatch', 'challenge', 'pvp']) {
        const m0 = S.money, r0 = S.round;
        DS.game.finishMatch(res(1, 0), opp, 't1', k, true, { venueHome: true });
        const r = S.lastReport;
        out.push({ kind: k, wage: r.wage, delta: S.money - m0, reward: r.reward, roundDelta: S.round - r0 });
      }
      DS.game.closeModal();
      return out;""")
    ok('nonleague · S매치/챌린지/PvP 는 주급 미차감', all(x['wage'] is None for x in d), d)
    ok('nonleague · 잔액 변화 = 경기 수입 그대로', all(x['delta'] == x['reward'] for x in d), [x['delta'] for x in d])
    ok('nonleague · 리그 라운드 소모 없음', all(x['roundDelta'] == 0 for x in d), [x['roundDelta'] for x in d])


# ───────────────────────── ⑥ 잔액 부족 ─────────────────────────
def run_short(pg):
    fresh(pg)
    d = js(pg, """const S = DS.game.state();
      function res(gf, ga) {
        const rat = S.lineup.map(id => { const p = S.squad.find(x => x.id === id);
          return p ? { id: p.id, name: p.name, rating: 6.5, pos: p.pos, role: p.role || 'CM' } : null; }).filter(Boolean);
        return { homeScore: gf, awayScore: ga, goals: [], cautions: [], ratings: rat, shots: { home: 6, away: 7 },
          passes: 70, tackles: 10, saves: 4, possession: [48, 52], xg: [0.6, 1.2], cards: 1, half: { home: 0, away: 1 },
          mvp: { name: rat[0].name }, mvpRating: 6.9 };
      }
      const opp = { name: '상대FC', short: '상대', emblem: 'bolt', kit: { shirt: '#fff', trim: '#000' }, strength: 58 };
      S.money = 0;
      const pairs = S.fixtures[S.round]; let pair = null;
      for (const pr of pairs) { if (pr[0] === 'me' || pr[1] === 'me') { pair = pr; break; } }
      DS.game.finishMatch(res(0, 1), opp, pair[1] || pair[0], 'league', false, { venueHome: false });
      const r = S.lastReport;
      DS.game.closeModal(); DS.game.showReport(r);
      const txt = document.getElementById('modal').innerText;
      return { money: S.money, wage: r.wage, txt: txt.indexOf('일부 미지급') >= 0, moneyText: /잔액 0/.test(txt) };""")
    ok('short · 잔액 0 이면 0원까지만 지급(파산 락 없음)', d['money'] == 0, d['money'])
    ok('short · 미지급액 기록(short > 0)', d['wage'] and d['wage']['short'] > 0, d['wage'])
    ok('short · 결과서에 일부 미지급 안내', d['txt'] and d['moneyText'], [d['txt'], d['moneyText']])
    shot(pg, f'{TAG}-report-short-844x390')


# ───────────────────────── ⑦ 38R 시즌 경제 ─────────────────────────
def run_balance(pg):
    fresh(pg)
    s1 = pg.evaluate(SEASON_JS, {})
    print('   season1 — ' + json.dumps(s1, ensure_ascii=False))
    ok('balance · 초반 38R 완주', s1['rounds'] == 38, s1['rounds'])
    ok('balance · 초반 주급 합계 4.0~5.0만', 40000 <= s1['wage'] <= 50000, s1['wage'])
    ok('balance · 초반 1시즌 흑자 +1.5만~+4.5만', 15000 <= s1['surplus'] <= 45000, s1['surplus'])
    ok('balance · 초반 잔액이 시즌 내내 0으로 떨어지지 않음', s1['minMoney'] > 0, s1['minMoney'])
    ok('balance · 라운드 수입 1,500~2,100원', 1500 <= s1['perRoundIncome'] <= 2100, s1['perRoundIncome'])
    pg.evaluate("() => { DS.game.closeModal(); }")
    shot(pg, f'{TAG}-balance-ok-844x390')

    # ── 1부 + OVR 85 스쿼드: 주급 부담이 수입을 넘는가
    hi = pg.evaluate("""() => {
      const step = (fit) => {
        const S = DS.game.state();
        while (!S.seasonOver) {
          const pairs = S.fixtures[S.round]; let pair = null;
          for (const pr of pairs) { if (pr[0] === 'me' || pr[1] === 'me') { pair = pr; break; } }
          const homeW = pair[0] === 'me';
          const rat = S.lineup.map(id => { const p = S.squad.find(x => x.id === id);
            return p ? { id: p.id, name: p.name, rating: 7.2, pos: p.pos, role: p.role || 'CM' } : null; }).filter(Boolean);
          DS.game.finishMatch({ homeScore: 3, awayScore: 0, goals: [], cautions: [], ratings: rat,
            shots: { home: 12, away: 4 }, passes: 90, tackles: 12, saves: 2, possession: [58, 42], xg: [2.4, 0.5],
            cards: 1, half: { home: 2, away: 0 } },
            { name: '상대FC', short: '상대', emblem: 'bolt', kit: { shirt: '#fff', trim: '#000' }, strength: 58 },
            homeW ? pair[1] : pair[0], 'league', homeW, { venueHome: homeW });
        }
        DS.game.closeModal();
        DS.game.newSeason();
        DS.game.closeModal();
        return DS.game.state();
      };
      // ① 시즌1 결산 → 시즌2(2부) ② 전승 시즌 → 1부 승격
      let S = DS.game.state();
      if (S.seasonOver) { step(); } else { DS.game.newSeason(); DS.game.closeModal(); }
      S = DS.game.state();
      if (S.division === 2) { S = step(); }
      if (S.seasonOver) { DS.game.newSeason(); DS.game.closeModal(); S = DS.game.state(); }
      // ② 스쿼드 18명을 OVR 85 로(잠재 상한 85 로 고정 → 정확히 85)
      for (const p of S.squad) {
        p.s = 10; p.t = 10; p.p = 10; p.pot = 85; p.stats = DS.statSheet(p);
      }
      DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
      return { division: S.division, season: S.season, round: S.round,
        ovr: S.squad.map(p => DS.ratingOf(p)), wage: DS.totalWage(S.squad), fans: S.fans, money: S.money };
    }""")
    time.sleep(0.4)
    s2 = pg.evaluate(SEASON_JS, {})
    print('   highOVR — ' + json.dumps({k: hi[k] for k in ['division', 'ovr', 'wage', 'fans', 'money']}, ensure_ascii=False))
    print('   season2 — ' + json.dumps(s2, ensure_ascii=False))
    ok('balance · 1부로 승격됨', hi['division'] == 1, hi['division'])
    ok('balance · 스쿼드 18명 OVR 85', len(hi['ovr']) == 18 and min(hi['ovr']) >= 85, hi['ovr'])
    ok('balance · OVR 85 18명 주급 = 3,420원/R', hi['wage'] == 3420, hi['wage'])
    ok('balance · 1부 38R 에서 주급 > 경기수입(적자)', s2['wage'] > s2['income'], [s2['wage'], s2['income']])
    ok('balance · 1부 적자 폭 -3만 이상(압박)', s2['surplus'] <= -30000, s2['surplus'])
    ok('balance · 1부 라운드 수입 2,000~3,000원', 2000 <= s2['perRoundIncome'] <= 3000, s2['perRoundIncome'])
    pg.evaluate("() => { DS.game.closeModal(); }")
    shot(pg, f'{TAG}-balance-highovr-844x390')


# ───────────────────────── ⑧ v63b 회귀 ─────────────────────────
def run_regress(pg):
    fresh(pg)
    assert open_match(pg)
    time.sleep(0.6)
    v = js(pg, "const f = DS.Match.v63 ? DS.Match.v63() : null; return f ? { on: f.on, span: f.span, canvas: f.canvas, tilt: f.tilt } : null;")
    ok('regress · v63 사선 경기장 유지', v is not None and v['on'] is True, v)
    ok('regress · 사선 세로 92%↑', v and v['span']['y'] >= v['canvas']['h'] * 0.92, v and v['span'])
    tok = js(pg, "const f = DS.Match.v63(); return { players: f.players, drawn: f.drawn, visible: f.visible, mini: f.minimap };")
    sim = js(pg, "DS.Match.qaSim({maxMin:120}); return { phase: DS.Match.phase };")
    time.sleep(0.2)
    errs = pg.evaluate("() => window.__DS_ERRS || []")
    ok('regress · 선수 22명 렌더 · 미니맵 유지', tok and tok['players'] == 22 and tok['drawn'] >= 20 and tok['mini']['w'] > 60, tok)
    ok('regress · 90분 완주', sim.get('phase') == 'ended', sim)
    ok('regress · 내부 오류 0', errs == [], errs[:3])
    pg.evaluate("() => { DS.game.closeModal(); }")


# ───────────────────────── ⑨ 레이아웃 ─────────────────────────
def run_layout(pg):
    for w, h, tag in [(844, 390, '844x390'), (844, 360, '844x360'), (915, 412, '915x412')]:
        fresh(pg)
        pg.set_viewport_size({'width': w, 'height': h})
        time.sleep(0.4)
        pg.evaluate("() => DS.game.setTab('squad')")
        time.sleep(0.4)
        d = js(pg, """const main = document.querySelector('main'), body = document.body;
          return { mainOver: main.scrollWidth - main.clientWidth, bodyOver: body.scrollWidth - window.innerWidth,
            badge: !!document.querySelector('.sq-wage'), line: !!document.querySelector('.sq-wage-line'),
            bar: document.querySelector('.topbar') ? Math.round(document.querySelector('.topbar').getBoundingClientRect().height) : null };""")
        ok(f'layout · {tag} 가로 넘침 0', d['mainOver'] <= 0 and d['bodyOver'] <= 0, d)
        ok(f'layout · {tag} 주급 표시 2곳', d['badge'] and d['line'], [d['badge'], d['line']])
        if tag == '844x390':
            shot(pg, f'{TAG}-layout-844x390')
    pg.set_viewport_size({'width': 390, 'height': 844})
    fresh(pg)
    time.sleep(0.4)
    rot = js(pg, "const r = document.getElementById('rotate'); const cs = getComputedStyle(r); return { display: cs.display, opacity: cs.opacity };")
    ok('layout · 390×844 회전 안내', rot['display'] == 'flex' and float(rot['opacity']) > 0.5, rot)
    shot(pg, f'{TAG}-rotate-390x844')
    pg.set_viewport_size({'width': 844, 'height': 390})


# ───────────────────────── ⑩ 라이브 ─────────────────────────
def run_live(pg):
    goto(pg)
    try:
        sw = urllib.request.urlopen(urllib.request.Request(
            BASE.split('/index.html')[0].rsplit('/', 1)[0] + '/sw.js', headers={'Cache-Control': 'no-cache'}), timeout=25).read().decode('utf-8')
    except Exception as e:
        sw = ''
        print('   sw fetch fail', e)
    ok('live · sw 캐시 v64', "'dot-soccer-v64-20261202'" in sw, sw.split('\n')[1][:60] if sw else '')
    same = 0
    for rel in PAGES:
        try:
            if md5_live(BASE, rel) == md5_local(rel):
                same += 1
        except Exception as e:
            print('   md5 fail', rel, e)
    ok('live · 자산 md5 9/9 일치', same == len(PAGES), f'{same}/{len(PAGES)}')
    fresh(pg)
    pg.evaluate("() => DS.game.setTab('squad')")
    time.sleep(0.6)
    d = js(pg, "const b = document.querySelector('.sq-wage'); const S = DS.game.state(); return { badge: b ? b.textContent : null, num: b ? +b.getAttribute('data-wage') : null, total: DS.totalWage(S.squad) };")
    ok('live · 라이브 마이팀 주급 배지', d['badge'] is not None and d['num'] == d['total'], d)
    shot(pg, f'{TAG}-squad-wage-844x390')
    d2 = js(pg, """const S = DS.game.state();
      const pairs = S.fixtures[S.round]; let pair = null;
      for (const pr of pairs) { if (pr[0] === 'me' || pr[1] === 'me') { pair = pr; break; } }
      const homeW = pair[0] === 'me';
      const rat = S.lineup.map(id => { const p = S.squad.find(x => x.id === id);
        return p ? { id: p.id, name: p.name, rating: 7, pos: p.pos, role: p.role || 'CM' } : null; }).filter(Boolean);
      const m0 = S.money;
      DS.game.finishMatch({ homeScore: 2, awayScore: 1, goals: [], cautions: [], ratings: rat, shots: { home: 9, away: 6 },
        passes: 88, tackles: 14, saves: 3, possession: [54, 46], xg: [1.8, 1.1], cards: 2, half: { home: 1, away: 0 } },
        { name: '상대FC', short: '상대', emblem: 'bolt', kit: { shirt: '#fff', trim: '#000' }, strength: 58 },
        homeW ? pair[1] : pair[0], 'league', homeW, { venueHome: homeW });
      const r = S.lastReport;
      DS.game.closeModal(); DS.game.showReport(r);
      return { reward: r.reward, wage: r.wage, money: S.money, delta: S.money - m0 };""")
    ok('live · 라이브 리그 정산 동작', d2['wage'] and d2['delta'] == d2['reward'] - d2['wage']['bill'], d2)
    time.sleep(0.4)
    shot(pg, f'{TAG}-report-wage-844x390')
    errs = pg.evaluate("() => window.__DS_ERRS || []")
    ok('live · 라이브 내부 오류 0', errs == [], errs[:3])


ALL = {'ver': run_ver, 'wage': run_wage, 'squad': run_squad, 'settle': run_settle, 'nonleague': run_nonleague,
       'short': run_short, 'balance': run_balance, 'regress': run_regress, 'layout': run_layout, 'live': run_live}
try:
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                             is_mobile=False, has_touch=True)
        pg = ctx.new_page()
        pg.on('console', lambda m: ERRS.append('console:' + m.text) if (m.type == 'error' and '404' not in m.text) else None)
        pg.on('pageerror', lambda e: ERRS.append('pageerror:' + str(e)))
        pg.on('response', lambda r: R4.append(f'{r.status} {r.url}') if (r.status >= 400 and '/assets/portraits/' not in r.url and '/icons/' not in r.url) else None)
        goto(pg)
        if MODE == 'all':
            order = ['ver', 'wage', 'squad', 'settle', 'nonleague', 'short', 'balance', 'regress', 'layout']
        elif MODE == 'live':
            order = ['live']
        else:
            order = [MODE]
        for name in order:
            print(f'\n== {name} ==')
            ALL[name](pg)
        ok('공통 · 콘솔 error 0', ERRS == [], ERRS[:4])
        ok('공통 · pageerror 0', not any(e.startswith('pageerror') for e in ERRS), ERRS[:4])
        ok('공통 · HTTP 4xx/5xx 0', R4 == [], R4[:4])
        br.close()
finally:
    if srv:
        srv.terminate()

p = sum(1 for r in RESULTS if r[0]); n = len(RESULTS)
print(f'\n=== v64 {MODE}: {p}/{n} PASS' + ('' if p == n else ' — FAIL 있음') + ' ===')
for good, name, det in RESULTS:
    if not good:
        print('  FAIL', name, det)
sys.exit(0 if p == n else 1)
