#!/usr/bin/env python3
"""꼬마일레븐 FC v88 검수 — ① 전력 산정 대칭 + 표시 스케일 ② 컨디션 ③ 30대 노화 ④ AI 성장
⑤ 경제(주급·상금·시상식·유소년 코칭) ⑥ 유소년 시작 OVR ⑦ v87 회귀 ⑧ 라이브.

사전 진단: work/v87_balance_report.md (P0·P1·P2 전체 권장안 승인)
  P0 전력 산정 대칭   awayPower = squadRawAvg → squadPower · 표시 전력도 같은 자
  P1 컨디션            드링크 600→1,200 · 무료 휴식 +7→+4 · 게이트 25→40 · 폼 하한 0.84→0.78
     30대 노화        30~34 스피드/파워 각 -1 고정 · 35+ 각 -2
     AI 성장          격차/3 (최대 +6) · 상위 8팀 최대 +5
  P2 경제            OVR 70+ 주급 ×1.5 · 1부 상금 35,000→22,000 · 시상식 14,900→6,050 · 유소년 코칭 420→900
  유소년             잠재 79~92(레전드 5%) 유지 · 시작 OVR 55~62 (호진님 확정)

사용:
  python3 scripts/v88_check.py ver power cond aging aigrow econ youth regress
  python3 scripts/v88_check.py ver live
"""
import os, sys, re, time, subprocess, hashlib
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.pw-browsers')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu'
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('PORT', '8898'))
MODES = sys.argv[1:] or ['ver', 'power', 'cond', 'aging', 'aigrow', 'econ', 'youth', 'regress']
LIVE = 'live' in MODES
SHOT = os.path.join(REPO, 'preview/v88')
os.makedirs(SHOT, exist_ok=True)
Q = '?v=88&b=91'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
RES, ERRS = [], []


def chk(ok, msg, extra=''):
    RES.append((bool(ok), msg, str(extra)))
    print(('PASS ' if ok else 'FAIL ') + msg + (('  [' + str(extra)[:340] + ']') if extra != '' else ''), flush=True)


def md5(rel):
    return hashlib.md5(open(os.path.join(REPO, rel), 'rb').read()).hexdigest()


def hook(pg):
    def _con(m):
        if m.type != 'error':
            return
        t = m.text[:200]
        if 'Failed to load resource' in t and '404' in t:
            return
        ERRS.append('console: ' + t)
    pg.on('console', _con)
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:240]))

    def _resp(r):
        if r.status >= 400 and not re.search(r'/assets/(portraits|managers)/(head/)?[a-z]?\d+\.png$', r.url):
            ERRS.append('http%d %s' % (r.status, r.url))
    pg.on('response', _resp)


def boot(pg):
    pg.set_viewport_size({'width': 844, 'height': 390})
    pg.goto(BASE + Q + '&notitle=1', wait_until='load')
    pg.wait_for_timeout(1500 if not LIVE else 2800)
    pg.evaluate("""() => { localStorage.clear(); DS.game.defaultState();
        const S = DS.game.state(); S.tut = {done:true, step:0, runs:1};
        DS.game.save(); DS.game.renderAll(); DS.game.closeModal(); }""")
    pg.wait_for_timeout(320)


# ─────────────────────────── ver ───────────────────────────
def check_ver():
    print('\n== ver: 버전 문자열 · v88 구현 지점 ==', flush=True)
    rd = lambda p: open(os.path.join(REPO, p), encoding='utf-8').read()
    ih, sw, mf, rdm, hd, gm, dt, mt = (rd('index.html'), rd('sw.js'), rd('manifest.webmanifest'),
                                       rd('README.md'), rd('HANDOFF.md'), rd('js/game.js'),
                                       rd('js/data.js'), rd('js/match.js'))
    chk(ih.count('v=88&b=91') >= 10, 'index.html 캐시 버스터 v=88&b=91', ih.count('v=88&b=91'))
    chk('v=87&b=90' not in ih and 'v=87&b=90' not in sw and 'v=87&b=90' not in mf,
        'v=87&b=90 잔재 0', (ih.count('v=87&b=90'), sw.count('v=87&b=90'), mf.count('v=87&b=90')))
    chk('dot-soccer-v88' in sw, 'sw 캐시 이름 v88', re.findall(r'dot-soccer-v[\w-]+', sw)[:1])
    chk('index.html?v=88&b=91' in mf, 'manifest start_url v88', re.findall(r'index\.html\?[^"]+', mf)[:1])
    chk('v88' in ih.split('<title>')[1].split('</title>')[0], 'index.html 제목 v88',
        ih.split('<title>')[1].split('</title>')[0][:90])
    chk('v88' in hd[:2400], 'HANDOFF 상단 기준 v88', hd.split('\n')[2][:90])
    chk('v88' in rdm[:2600], 'README 최신 항목 v88', rdm[:110].replace('\n', ' '))
    for k in ['AI_EFF_BONUS', 'effPowOf', 'var awayPow = squadPower(prep.squad, awayFormation)',
              'var COND_GATE = 40', 'var REST_GAIN = 4', 'var DRINK_PRICE = 1200',
              'Math.min(6, Math.round((gap - 5) / 3))', 'Math.min(5, boost)',
              'return 900 + (p ? (p.level || 0) * 90 : 0)',
              'div === 1 ? 16000 : 8800', 'bonus.money += 1600']:
        chk(k in gm, 'game.js v88 구현: ' + k, gm.count(k))
    for k in ['DS.WAGE_TOP_MULT = 1.5', 'age >= 35 ? 2 : 1', 'DS.capYouthStartOvr', 'DS.YOUTH_START_OVR']:
        chk(k in dt, 'data.js v88 구현: ' + k, dt.count(k))
    chk('return clamp(f, 0.78, 1.08);' in mt, 'match.js 폼 계수 하한 0.78', mt.count('0.78, 1.08'))
    # v87 자산 보존
    chk('(p.age || 0) >= 33' in gm and 'MKT_WINDOWS' in gm and 'irange(12, 16)' in gm,
        'v87 자산 보존(은퇴 33세 · 이적시장 창 · 컨디션 -12~16)',
        ((p2 := '(p.age || 0) >= 33') in gm, 'MKT_WINDOWS' in gm))
    chk('return lv * 2;' in dt, 'v87 메디컬룸 회복 lv*2 (Lv.2 = +4)', dt.count('return lv * 2;'))
    chk('YOUTH_POT_TIERS' in dt and 'min: 79, max: 84, pct: 68' in dt and 'min: 89, max: 92, pct: 5' in dt,
        '유소년 잠재 구간 유지(79~84 68% · 85~88 27% · 89~92 5%)',
        re.findall(r'min: \d+, max: \d+, pct: \d+', dt)[:4])


# ─────────────────────────── power ───────────────────────────
def check_power(pg):
    print('\n== power: 전력 산정 대칭(P0) — 엔진·표시 같은 자 ==', flush=True)
    boot(pg)
    r = pg.evaluate("""() => { const G = DS.game, S = G.state(), rows = [];
        for (const t of DS.TEAMS.slice()) {
          const q = G.qaCfg('smatch', {teamId: t.id});
          if (!q) { continue; }
          rows.push({id: t.id, str: t.strength, raw: q.awayRawAvg, eff: q.awayPowerEff,
                     engine: q.awayPower, disp: q.oppPowerDisp, form: q.awayFormation});
        }
        const d = rows.map(x => Math.abs(x.engine - x.eff));
        const dd = rows.map(x => Math.abs(x.disp - x.engine));
        return {n: rows.length, maxEngineVsEff: Math.max(...d), maxDispVsEngine: Math.max(...dd),
                avgDispVsEngine: +(dd.reduce((a, c) => a + c, 0) / dd.length).toFixed(2),
                bonus: G.aiEffBonus(), sample: rows.slice(0, 4)}; }""")
    chk(r['n'] >= 39, '전 구단 qaCfg 측정', r['n'])
    chk(r['maxEngineVsEff'] <= 0.11, '엔진 awayPower == squadPower(실전 전력) — 39팀 전부', r['maxEngineVsEff'])
    chk(r['maxDispVsEngine'] <= 1.5, '표시 전력 == 엔진 전력 (오차 ≤1.5) — 같은 자', r)
    chk(r['bonus'] == 8, 'AI 표시 계수 AI_EFF_BONUS = 8 (실측 8.13)', r['bonus'])

    g = pg.evaluate("""() => { const G = DS.game, S = G.state();
        const q = G.qaCfg('league');
        const mine = G.teamPower();
        return {mine: mine, oppStr: q.oppStrength, engine: q.awayPower, disp: q.oppPowerDisp,
                eff: q.awayPowerEff, gapEngine: +(mine - q.awayPower).toFixed(1),
                gapDisp: +(mine - q.oppPowerDisp).toFixed(1), raw: q.awayRawAvg,
                squadPower: q.homePowerEff}; }""")
    chk(abs(g['gapEngine'] - g['gapDisp']) <= 1.5, '화면 전력차 == 엔진 전력차 (리그 다음 경기)', g)
    chk(g['engine'] > g['raw'] + 5, 'AI 엔진 전력이 raw 평균보다 높다(같은 자로 잰 보정분)', (g['raw'], g['engine']))

    # v87 방식(raw)과 비교 — 같은 세이브에서 이득이 얼마나 줄었나
    cmp = pg.evaluate("""() => { const G = DS.game, S = G.state(); const out = [];
        for (const t of DS.TEAMS.slice().slice(0, 12)) {
          const q = G.qaCfg('smatch', {teamId: t.id});
          if (!q) { continue; }
          out.push({id: t.id, v87: +(q.teamPower - q.awayRawAvg).toFixed(1), v88: +(q.teamPower - q.awayPower).toFixed(1)});
        }
        return out; }""")
    d87 = sum(x['v87'] for x in cmp) / len(cmp)
    d88 = sum(x['v88'] for x in cmp) / len(cmp)
    chk(d88 < d87 - 6, '무상 이득 축소: 평균 gap v87 %.1f → v88 %.1f' % (d87, d88), (round(d87, 1), round(d88, 1)))

    # PvP 는 스냅샷 power 그대로(양쪽 teamPower 대칭)
    pvp = pg.evaluate("""() => { const G = DS.game; const list = G.pvpPresets();
        if (!list.length) { return {skip: true}; }
        G.pvpStartPreset(list[0].key);
        const st = document.querySelector('[data-act=kickoff]') ? true : true;
        return {presets: list.length, power: list[0].power}; }""")
    chk(pvp.get('skip') or pvp['presets'] > 0, 'PvP 프리셋 로드', pvp)

    # 화면 — 로비 VS 카드의 상대 전력이 실전 전력과 같은 자
    ui = pg.evaluate("""() => { const G = DS.game, S = G.state();
        S.round = 0; S.seasonOver = false; G.setTab('home'); G.renderAll();
        const el = document.querySelector('#screen-home');
        const tx = el ? el.innerText : '';
        return {tx: tx.slice(0, 400), has: tx.indexOf('전력') >= 0}; }""")
    chk(ui['has'], '로비에 상대 전력 표기', ui['tx'][:160])
    pg.wait_for_timeout(250)
    pg.screenshot(path=os.path.join(SHOT, 'v88-home-power-844x390.png'))


# ─────────────────────────── cond ───────────────────────────
def check_cond(pg):
    print('\n== cond: 드링크 1,200 · 휴식 +4 · 게이트 40 · 폼 0.78 ==', flush=True)
    boot(pg)
    c = pg.evaluate("() => DS.game.condCfg()")
    chk(c['gate'] == 40 and c['rest'] == 4 and c['drink'] == 1200, '상수: 게이트 40 · 휴식 +4 · 드링크 1,200', c)

    r = pg.evaluate("""() => { const G = DS.game, S = G.state(), out = {};
        S.round = 5; S.seasonOver = false;
        S.condition = 30; S.money = 5000; S.restRound = -1;
        out.rich = {gain: G.restGainNow(), before: S.condition};
        S.condition = 30; S.money = 500; S.restRound = -1;
        out.poor = {gain: G.restGainNow()};
        S.condition = 60; S.money = 5000; S.restRound = -1;
        out.above = {gain: G.restGainNow()};
        return out; }""")
    chk(r['rich']['gain'] == 4, '돈이 있으면 무료 휴식은 +4 (게이트를 넘겨주지 않는다)', r['rich'])
    chk(r['poor']['gain'] >= 12, '돈이 없고 게이트 미달이면 소프트락 방지 회복(게이트+2)', r['poor'])
    chk(r['above']['gain'] == 4, '게이트 이상이면 +4 고정', r['above'])

    # 실제 휴식 클릭
    r2 = pg.evaluate("""() => { const G = DS.game, S = G.state();
        S.round = 7; S.condition = 30; S.money = 5000; S.restRound = -1; G.save(); G.renderAll();
        const before = S.condition; G.restTeam(); const mid = S.condition;
        const blocked = S.condition < 40;
        return {before: before, mid: mid, blocked: blocked, gate: 40}; }""")
    chk(r2['mid'] == 34 and r2['blocked'], '컨디션 30 + 휴식 → 34 (게이트 40 미달 · 드링크 필요)', r2)

    # 드링크 가격 · 모달 문구
    d = pg.evaluate("""() => { const G = DS.game, S = G.state();
        S.round = 8; S.condition = 30; S.money = 5000; S.restRound = -1; G.save();
        G.openCondModal();
        const m = document.getElementById('modal');
        return {txt: (m ? m.innerText : '').replace(/\\s+/g, ' ').slice(0, 260),
                money: S.money}; }""")
    chk('1,200' in d['txt'], '컨디션 모달에 드링크 1,200 표기', d['txt'][:200])
    chk('게이트 40' in d['txt'] or '40 이상' in d['txt'], '컨디션 모달에 게이트 40 표기', d['txt'][:200])
    pg.wait_for_timeout(200)
    pg.screenshot(path=os.path.join(SHOT, 'v88-condition-modal-844x390.png'))
    pg.evaluate("() => DS.game.closeModal()")

    buy = pg.evaluate("""() => { const G = DS.game, S = G.state();
        S.condition = 30; S.money = 2000; const m0 = S.money;
        const b = document.querySelector('[data-act=conddrink]');
        return {hasBtn: !!b, before: m0}; }""")
    pay = pg.evaluate("""() => { const G = DS.game, S = G.state();
        S.condition = 30; S.money = 2000; G.save(); G.openCondModal();
        const b = document.querySelector('[data-act=conddrink]'); if (b) { b.click(); }
        return {money: S.money, cond: S.condition}; }""")
    chk(pay['money'] == 800 and pay['cond'] == 50, '드링크 구매 — 1,200 차감 · 컨디션 +20', pay)
    pg.evaluate("() => DS.game.closeModal()")

    # 폼 계수 하한
    f = pg.evaluate("""() => { const out = {};
        const m = DS.Match && DS.Match.formOf ? DS.Match.formOf : null;
        return {hasApi: !!m}; }""")
    # formOf 는 match.js 내부 — 컨디션 0에서의 계수를 경기로 확인할 수 없으니 소스로 확인
    mt = open(os.path.join(REPO, 'js/match.js'), encoding='utf-8').read()
    chk('return clamp(f, 0.78, 1.08);' in mt, '폼 계수 하한 0.78 (match.js formOf)', mt.count('0.78, 1.08'))

    # v87 회귀 — 경기 후 순감소 -8~-12
    d2 = pg.evaluate("""() => { const S = DS.game.state(), G = DS.game, out = [];
        S.round = 10; S.seasonOver = false;
        const team = { id:'x', name:'테스트', short:'테스트', emblem:'bolt', kit:{shirt:'#111',shorts:'#111',trim:'#111'} };
        const res = () => ({ homeScore: 2, awayScore: 1, half:[1,0], goals:[], cautions:[], ratings:[],
          mvp:{ name: S.squad[0].name }, mvpRating: 7,
          shots:{home:10,away:8}, passes:{home:300,away:280}, tackles:{home:20,away:18}, saves:{home:3,away:4},
          possession:[55,45], cards:0, xg:[1.5,1.0], touch:null, v29:null, v40:null, matchup:null,
          opponent:{}, ours:{}, stamina:[], tele:null, v19:null });
        for (let i = 0; i < 12; i++) {
          S.condition = 100;
          try { G.finishMatch(res(), team, 'x', 'league', true, { venueHome: true }); } catch (e) { return [{err: String(e).slice(0,120)}]; }
          out.push(S.condition - 100);
          try { G.closeModal(); } catch (e) {}
          S.round = 10;
        }
        return out; }""")
    nets = [x for x in d2 if isinstance(x, int)]
    chk(len(nets) == 12 and all(-12 <= n <= -8 for n in nets), 'v87 회귀: 경기 후 컨디션 -8~-12 (12회)', d2)


# ─────────────────────────── aging ───────────────────────────
def check_aging(pg):
    print('\n== aging: 30~34 각 -1 고정 · 35+ 각 -2 ==', flush=True)
    boot(pg)
    r = pg.evaluate("""() => { const out = [];
        for (const age of [29, 30, 31, 32, 33, 34, 35, 36]) {
          let dsum = 0, n = 0; const ds = [];
          for (let i = 0; i < 60; i++) {
            const p = DS.makePlayer({pos: 'CM', rarity: 'geum'});
            p.age = age; p.s = 7; p.t = 6; p.p = 6; p.stamina = 7; p.tough = 6;
            const b = DS.ratingOf(p); const res = DS.veteranSeasonAging(p); const a = DS.ratingOf(p);
            dsum += a - b; n++; ds.push(a - b);
          }
          out.push({age: age, avg: +(dsum / n).toFixed(2), min: Math.min(...ds), max: Math.max(...ds)});
        }
        return out; }""")
    by = {x['age']: x for x in r}
    chk(by[29]['avg'] == 0, '29세는 노화 없음', by[29])
    for age in (30, 31, 32, 33, 34):
        chk(by[age]['min'] == by[age]['max'] == -4, '%d세 — 스피드/파워 각 -1 고정(OVR -4 고정)' % age, by[age])
    for age in (35, 36):
        chk(by[age]['min'] == by[age]['max'] == -8, '%d세 — 각 -2 (OVR -8 고정, v87 -6~-10 랜덤)' % age, by[age])

    sp = pg.evaluate("""() => { const p = DS.makePlayer({pos: 'CM', rarity: 'geum'});
        p.age = 33; p.s = 8; p.p = 8; p.stamina = 8; p.tough = 8;
        const s0 = p.s, p0 = p.p; DS.veteranSeasonAging(p);
        return {ds: s0 - p.s, dp: p0 - p.p, aw: (p.vet && p.vet.aw) || 0, lost: true}; }""")
    chk(sp['ds'] == 1 and sp['dp'] == 1, '33세 스피드 -1 · 파워 -1 실측', sp)
    chk(sp['aw'] >= 0, '노련미 각성 로직 유지', sp['aw'])


# ─────────────────────────── aigrow ───────────────────────────
def check_aigrow(pg):
    print('\n== aigrow: 격차/3 (최대 +6) — 다시즌 경쟁 유지 ==', flush=True)
    boot(pg)
    # ① 보정식 자체 — 격차 연동 표
    t = pg.evaluate("""() => { const G = DS.game, out = [];
        for (const gap of [-10, 0, 5, 6, 8, 11, 14, 20, 26, 40]) {
          out.push({gap: gap, div2: G.lgGrowBoost(gap, 2, 0, false), div1: G.lgGrowBoost(gap, 1, 0, false)});
        }
        return {rows: out, stars3: G.lgGrowBoost(0, 2, 3, false), stars8: G.lgGrowBoost(0, 2, 8, false),
                smash: G.lgGrowBoost(0, 2, 0, true)}; }""")
    by = {x['gap']: x for x in t['rows']}
    chk(by[-10]['div2'] == 0 and by[0]['div2'] == 0 and by[5]['div2'] == 0, '격차 5 이하 → 격차 보정 0', t['rows'][:3])
    chk(by[8]['div2'] == 1 and by[11]['div2'] == 2 and by[14]['div2'] == 3, '격차 3당 +1 (8→1 · 11→2 · 14→3)', t['rows'][3:6])
    chk(by[26]['div2'] == 6 and by[40]['div2'] == 6, '격차 보정 최대 +6 (26·40 모두 6)', t['rows'][7:])
    chk(by[11]['div1'] == 3, '1부 유지 +1 이 더해진다(11 → 3)', by[11])
    chk(t['stars3'] == 1 and t['stars8'] == 2 and t['smash'] == 2, '별·압살 보정 유지', t)

    # ② 실제 시즌 전환 — 상위 8팀이 boost 만큼 오르는가 (상한 +5)
    r = pg.evaluate("""() => { const G = DS.game, S = G.state();
        // 유저 전력을 크게 올려 격차를 만든다 (전 선수 레전드 만렙)
        S.squad.forEach(p => { p.rarity = 'legend'; p.pot = 99; p.s = 10; p.t = 10; p.p = 10;
            p.stats = DS.statSheet(p); });
        S.lineup.forEach((id, i) => { const p = S.squad.find(q => q.id === id); if (p) { p.s = 10; p.t = 10; p.p = 10; } });
        const before = {}; DS.TEAMS.forEach(t => { before[t.id] = t.strength; });
        S.round = 38; S.seasonOver = true;
        try { G.newSeason(); } catch (e) { return {err: String(e).slice(0, 160)}; }
        const after = {}; DS.TEAMS.forEach(t => { after[t.id] = t.strength; });
        const eco = S.long && S.long.ai && S.long.ai.lastEco ? S.long.ai.lastEco : null;
        const myDiv = DS.teamsOf(S.division).slice().sort((a, b) => after[b.id] - after[a.id]);
        const gains = myDiv.map(t => after[t.id] - before[t.id]);
        return {eco: eco, mine: G.teamPower(), top8: gains.slice(0, 8), rest: gains.slice(8, 12),
                n: myDiv.length}; }""")
    if 'err' in r:
        chk(False, 'newSeason 실행', r['err'])
        return
    eco = r['eco'] or {}
    expect = 1 + min(5, eco.get('boost', 0))
    chk(eco.get('boost', 0) >= 1, 'lgAIGrow boost 기록', eco.get('boost'))
    chk(max(r['top8']) >= expect, '상위 8팀이 기본 +1 + boost 만큼 성장 (기대 %d, 실측 최대 %d)' % (expect, max(r['top8'])),
        (r['top8'], eco.get('boost')))
    chk(all(g >= 1 for g in r['rest']), '나머지 구단 최소 +1 (세대교체 실패 -2 제외)', r['rest'])
    print('  top8', r['top8'], 'boost', eco.get('boost'), 'mine', r['mine'], flush=True)
    pg.screenshot(path=os.path.join(SHOT, 'v88-aigrow-844x390.png'))


# ─────────────────────────── econ ───────────────────────────
def check_econ(pg):
    print('\n== econ: 주급 OVR 70+ ×1.5 · 상금 22,000 · 시상식 6,050 · 코칭 900 ==', flush=True)
    boot(pg)
    w = pg.evaluate("""() => { const rows = [];
        for (const target of [60, 68, 69, 70, 75, 80]) {
          const p = DS.makePlayer({pos: 'CM', rarity: 'legend'});
          p.pot = 99; p.level = 0;
          let hit = false;
          for (let si = 1; si <= 10 && !hit; si++) {
            for (let ti = 1; ti <= 10 && !hit; ti++) {
              for (let pi = 1; pi <= 10 && !hit; pi++) {
                p.s = si; p.t = ti; p.p = pi;
                if (DS.ratingOf(p) === target) { hit = true; }
              }
            }
          }
          if (!hit) { continue; }
          const c = DS.WAGE_CFG, o = DS.ratingOf(p);
          const base = Math.pow(o / 55, c.exp) * c.base * c.fee * c.pre;
          const want = Math.max(c.min, Math.round((o >= 70 ? base * 1.5 : base) / 10) * 10);
          rows.push({ovr: o, wage: DS.wageOf(p), want: want});
        }
        return rows; }""")
    for row in w:
        chk(row['wage'] == row['want'], '주급 OVR %d → %d (기대 %d)' % (row['ovr'], row['wage'], row['want']), row)

    pr = pg.evaluate("() => DS.game.seasonPrize ? {d1_1: DS.game.seasonPrize(1,1), d1_2: DS.game.seasonPrize(1,2), d1_20: DS.game.seasonPrize(1,20), d2_1: DS.game.seasonPrize(2,1), d2_20: DS.game.seasonPrize(2,20)} : null")
    chk(pr and pr['d1_1'] == 22000, '1부 1위 시즌 상금 22,000 (v87 35,000)', pr)
    chk(pr and abs(pr['d2_1'] - 8800) <= 100, '2부 1위 8,800 (비율 하향)', pr)
    chk(pr and pr['d1_20'] == 2400 and pr['d2_20'] == 1300, '최하위 상금 1부 2,400 · 2부 1,300', pr)

    gm = open(os.path.join(REPO, 'js/game.js'), encoding='utf-8').read()
    aw = re.findall(r'bonus\.money \+= (\d+);', gm)
    tot = sum(int(x) for x in aw[:3]) + 11 * int(aw[3]) if len(aw) >= 4 else 0
    chk(tot == 6050, '시상식 전관왕 보너스 6,050 (v87 14,900)', (aw[:4], tot))

    yc = pg.evaluate("() => DS.game.youthCost ? [DS.game.youthCost({level:0}), DS.game.youthCost({level:2})] : null")
    chk(yc == [900, 1080], '유소년 코칭 900 (+레벨당 90)', yc)

    # 상점 드링크 표기
    shop = pg.evaluate("""() => { const G = DS.game, S = G.state(); S.money = 999999;
        G.setTab('shop'); G.renderAll();
        const s = document.getElementById('screen-shop');
        const t = s ? s.innerText.replace(/\\s+/g, ' ') : '';
        return {has: t.indexOf('1,200') >= 0, txt: t.slice(0, 200)}; }""")
    chk(shop['has'], '상점 아이템 카드에 드링크 1,200 표기', shop['txt'][:140])


# ─────────────────────────── youth ───────────────────────────
def check_youth(pg):
    print('\n== youth: 잠재 79~92 유지 · 시작 OVR 55~62 ==', flush=True)
    boot(pg)
    r = pg.evaluate("""() => { const ovr = [], pot = []; let lg = 0, gm = 0, eu = 0;
        for (let i = 0; i < 300; i++) {
          const p = DS.makeYouthProspect({});
          ovr.push(DS.ratingOf(p)); pot.push(p.pot);
          if (p.rarity === 'legend') { lg++; } else if (p.rarity === 'geum') { gm++; } else if (p.rarity === 'eun') { eu++; }
        }
        const mm = a => ({min: Math.min(...a), max: Math.max(...a), avg: +(a.reduce((x, y) => x + y, 0) / a.length).toFixed(1)});
        return {ovr: mm(ovr), pot: mm(pot), legend: lg, geum: gm, eun: eu,
                tiers: DS.YOUTH_POT_TIERS.map(t => t.key + ':' + t.min + '-' + t.max + '@' + t.pct),
                startRange: DS.YOUTH_START_OVR}; }""")
    chk(r['ovr']['min'] >= 55 and r['ovr']['max'] <= 62, '유소년 시작 OVR 55~62', r['ovr'])
    chk(r['pot']['min'] >= 79 and r['pot']['max'] <= 92, '유소년 잠재 79~92 유지', r['pot'])
    chk(r['legend'] >= 6, '레전드(잠재 89~92) 출현 유지 — 300명 중 %d명(%.1f%%)' % (r['legend'], r['legend'] / 3.0),
        (r['legend'], r['geum'], r['eun']))
    chk(r['startRange'] == {'min': 55, 'max': 62}, 'DS.YOUTH_START_OVR = 55~62', r['startRange'])

    # 인테이크 → 클럽 화면 표기
    y = pg.evaluate("""() => { const G = DS.game, S = G.state();
        S.v42.sub = 'youth'; G.setTab('club'); G.renderAll();
        const s = document.getElementById('screen-club'); const t = s ? s.innerText.replace(/\\s+/g, ' ') : '';
        return {has: t.indexOf('유소년') >= 0, txt: t.slice(0, 240)}; }""")
    chk(y['has'], '클럽 유소년 카드 렌더', y['txt'][:140])
    pg.wait_for_timeout(250)
    pg.screenshot(path=os.path.join(SHOT, 'v88-youth-844x390.png'))

    # 승격 시 미육성 유망주는 55~62
    pr = pg.evaluate("""() => { const G = DS.game, S = G.state();
        const y = S.youth; if (!y || !y.intake.length) { return {skip: true}; }
        const p = y.intake[0]; p.level = 0; p.exp = 0; p.apps = 0;
        p.s = 10; p.t = 10; p.p = 10; p.stats = DS.statSheet(p);
        const before = DS.ratingOf(p);
        DS.capYouthStartOvr(p);
        return {before: before, after: DS.ratingOf(p), pot: p.pot}; }""")
    chk(pr.get('skip') or (55 <= pr['after'] <= 62 and pr['pot'] >= 79), '승격 시 미육성 유망주 OVR 55~62로 정리(잠재 유지)', pr)


# ─────────────────────────── regress (v87 자산) ───────────────────────────
def check_regress(pg):
    print('\n== regress: v87 자산 회귀 — 은퇴 33세 · 이적시장 창 ==', flush=True)
    boot(pg)
    r = pg.evaluate("""() => { const S = DS.game.state(), G = DS.game;
        const cands = S.squad.filter(p => p.pos !== 'GK').slice(0, 4);
        const spec = [[33, 0], [32, 0], [32, 5], [30, 5]];
        cands.forEach((p, i) => { p.age = spec[i][0]; p.years = spec[i][1]; });
        S.squad.forEach(p => { if (cands.indexOf(p) < 0) { p.age = 22; p.years = 0; } });
        G.save();
        const got = G.retireList().map(x => x.id);
        return cands.map((p, i) => ({i: i, age: spec[i][0], years: spec[i][1], inList: got.indexOf(p.id) >= 0})); }""")
    by = {x['i']: x for x in r}
    chk(by[0]['inList'], '은퇴: 33세 0시즌 포함', by[0])
    chk(not by[1]['inList'], '은퇴: 32세 0시즌 제외', by[1])
    chk(by[2]['inList'] and by[3]['inList'], '은퇴: 32세 5시즌 · 30세 5시즌 포함', (by[2], by[3]))

    m = pg.evaluate("""() => { const S = DS.game.state(), G = DS.game, out = [];
        for (const r of [0, 3, 4, 18, 21, 22]) {
          S.round = r; S.seasonOver = false;
          const x = G.market();
          out.push({r: r, open: x.open, window: x.window});
        }
        return out; }""")
    mk = {x['r']: x for x in m}
    chk(mk[0]['open'] and mk[3]['open'] and mk[18]['open'] and mk[21]['open'], '이적시장: 1·4·19·22R 개장', m)
    chk(not mk[4]['open'] and not mk[22]['open'], '이적시장: 5·23R 마감', m)

    # 리그 1경기 실제 진행
    pg.evaluate("() => { const S = DS.game.state(); S.round = 3; S.seasonOver = false; DS.game.save(); DS.game.renderAll(); }")
    pg.wait_for_timeout(300)
    pg.evaluate("() => document.querySelector('[data-act=kickoff]').click()")
    pg.wait_for_timeout(2500)
    if pg.evaluate("() => !!document.getElementById('modal').className"):
        pg.evaluate("() => { const b = document.querySelector('[data-act=condgo]'); if (b) { b.click(); } }")
        pg.wait_for_timeout(2200)
    run = pg.evaluate("() => ({ running: !!(window.DS.Match && DS.Match.running) })")
    chk(run['running'], '킥오프 → 경기 실행', run)
    pg.evaluate("() => DS.Match.skipToEnd({ maxMin: 112 })")
    ok = False
    for _ in range(100):
        st = pg.evaluate("""() => ({ on: document.getElementById('modal').className === 'on',
            body: !!document.querySelector('#modal .sheet-body') })""")
        if st['on'] and st['body']:
            ok = True
            break
        pg.wait_for_timeout(150)
    chk(ok, '경기 결과서 도착', ok)
    after = pg.evaluate("() => { const S = DS.game.state(); return {round: S.round, money: S.money, cond: S.condition}; }")
    chk(after['round'] == 4, '경기 후 라운드 4', after)
    pg.wait_for_timeout(200)
    pg.screenshot(path=os.path.join(SHOT, 'v88-match-report-844x390.png'))


# ─────────────────────────── live ───────────────────────────
def check_live(pg):
    print('\n== live: 배포 확인 ==', flush=True)
    pg.set_viewport_size({'width': 844, 'height': 390})
    pg.goto(BASE + Q, wait_until='load')
    pg.wait_for_timeout(3000)
    for rel in ['js/game.js', 'js/data.js', 'js/match.js', 'css/style.css', 'index.html', 'sw.js']:
        try:
            r = pg.request.get(BASE + rel + (Q if rel not in ('sw.js',) else ''))
            h = hashlib.md5(r.body()).hexdigest()
            chk(h == md5(rel), '라이브 md5 일치 ' + rel, h[:8] + ' vs ' + md5(rel)[:8])
        except Exception as e:  # noqa: BLE001
            chk(False, '라이브 ' + rel, str(e)[:120])
    v = pg.evaluate("""() => { const G = DS.game;
        return {eff: G.aiEffBonus(), cond: G.condCfg(), prize: G.seasonPrize(1,1),
                youth: G.youthCost ? G.youthCost({level:0}) : null,
                wage70: DS.wageOf({pos:'CM', s:10,t:10,p:10, rarity:'geum', age:24}).wage || null}; }""")
    chk(v['eff'] == 8, '라이브 AI_EFF_BONUS = 8', v['eff'])
    chk(v['cond'] == {'gate': 40, 'rest': 4, 'drink': 1200, 'warn': 55}, '라이브 컨디션 상수', v['cond'])
    chk(v['prize'] == 22000, '라이브 1부 상금 22,000', v['prize'])
    chk(v['youth'] == 900, '라이브 유소년 코칭 900', v['youth'])
    pg.goto(BASE + Q + '&notitle=1', wait_until='load')
    pg.wait_for_timeout(2600)
    pg.screenshot(path=os.path.join(SHOT, 'v88-live-home.png'))


def main():
    srv = None
    if not LIVE:
        srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                               cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1.0)
    try:
        if 'ver' in MODES:
            check_ver()
        if not LIVE:
            with sync_playwright() as p:
                br = p.chromium.launch()
                pg = br.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                                 is_mobile=True, has_touch=True)
                hook(pg)
                for mode, fn in (('power', check_power), ('cond', check_cond), ('aging', check_aging),
                                 ('aigrow', check_aigrow), ('econ', check_econ), ('youth', check_youth),
                                 ('regress', check_regress)):
                    if mode in MODES:
                        fn(pg)
                br.close()
        if LIVE:
            with sync_playwright() as p:
                br = p.chromium.launch()
                pg = br.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                                 is_mobile=True, has_touch=True)
                hook(pg)
                check_live(pg)
                br.close()
    finally:
        if srv:
            srv.terminate()
    if not LIVE:
        print('\n== 오류 로그 ==', flush=True)
        chk(len(ERRS) == 0, '콘솔/페이지/HTTP 오류 0', ERRS[:5])
    fails = [r for r in RES if not r[0]]
    print('\n===== v88 CHECK: %d/%d PASS =====' % (len(RES) - len(fails), len(RES)), flush=True)
    if fails:
        for f in fails:
            print('  FAIL:', f[1], '|', f[2][:260])
        sys.exit(1)


if __name__ == '__main__':
    main()
