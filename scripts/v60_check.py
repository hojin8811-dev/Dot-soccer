#!/usr/bin/env python3
"""v60 검증 — 감독 전술 개성화(능력치 동등화 + 전술 3축) · 100시즌 장기 순환

① axes    : 50명 감독 특기 총합 동일(6) · 등급 격차 제거 · 4 압박 스타일 / 4 루트 / 8 대형 · 4-4-2 감독끼리도 다른 축
② ui      : 감독실 3축 카드 3장 · 추천 롤/카드 · 능력치 동등 안내 · 마이팀/클럽 스트립 칩 · 넘침 0
③ engine  : 같은 대진에서 3축이 수비 라인·압박 반경·블록 간격·패스 선택·롤/카드 시너지를 실제로 바꾸는지
④ season  : 12시즌 시뮬 — 연대기·AI 생태계(신흥 강호/원더키드)·특수 룰 시즌(5·10)·계약·기록실
⑤ cwc     : 대륙 우승 → 다음 시즌 클럽 월드컵 해금 · 8강/4강/결승 · 우승 트로피 · 보상
⑥ legacy  : 통산 100경기/5시즌 레전드 은퇴 → 영구 결번 + 레전드 동상 + 구단 영구 버프
⑦ contract: 3년 계약 만료 → 재계약 / 타 구단 이적(새 챕터) — 명성·연대기 유지
⑧ record  : 클럽 · 기록 탭 100시즌 기록실 · 연대기 · 통산 TOP 10
⑨ layout  : 844×390 · 915×412 넘침 0 · 390×844 회전 안내
⑩ balance : 12경기 득점 대역 유지 · 콘솔 에러 0
⑪ live    : 라이브(?v=60&b=62) md5·타이틀·3축·기록실

사용:
  python3 scripts/v60_check.py [출력폴더] [all|axes|ui|engine|season|cwc|legacy|contract|record|layout|balance|live]
  URL='https://hojin8811-dev.github.io/Dot-soccer/?v=60&b=62' python3 scripts/v60_check.py out live
"""
import hashlib, json, os, subprocess, sys, time, urllib.parse, urllib.request

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = ('/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                                 '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:'
                                 + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = os.environ.get('ROOT', '/workspace/ds-v55')
PORT = int(os.environ.get('PORT') or (9800 + (os.getpid() % 200)))
OUT = sys.argv[1] if len(sys.argv) > 1 else f'{ROOT}/preview/v60'
MODE = sys.argv[2] if len(sys.argv) > 2 else 'all'
os.makedirs(OUT, exist_ok=True)
LIVE = os.environ.get('URL')
BASE = LIVE or f'http://127.0.0.1:{PORT}/index.html?v=60&b=62'
TAG = 'v60-live' if LIVE else 'v60'
PAGES = ['index.html', 'js/data.js', 'js/pvp.js', 'js/match.js', 'js/bgm.js', 'js/game.js', 'css/style.css', 'sw.js',
         'manifest.webmanifest']
PRESS_KEYS = ['press', 'counter', 'possession', 'direct']
ROUTE_KEYS = ['center', 'wing', 'half', 'target']

srv = None
if not LIVE:
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.2)

RESULTS = []
ERRS = []


def ok(name, cond, detail=''):
    RESULTS.append((bool(cond), name, detail))
    print(('PASS ' if cond else 'FAIL ') + name + (' — ' + str(detail) if detail != '' else ''))


def shot(pg, name):
    pg.screenshot(path=f'{OUT}/{name}.png')


def goto(pg, url=None):
    pg.goto(url or BASE, wait_until='networkidle')
    time.sleep(0.7)


def fresh(pg):
    """새 게임 상태로 되돌린다 — 페이지 이동(beforeunload 저장)에 덮이지 않도록 메모리에서 초기화한다."""
    goto(pg)
    pg.evaluate("""() => {
        try { localStorage.clear(); } catch (e) {}
        DS.game.closeModal();
        if (DS.Match && DS.Match.running) { DS.Match.stop(); }
        DS.game.defaultState();
        const S = DS.game.state();
        S.tut = { done: true, step: 0, runs: 1 };
        DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
        return true; }""")
    time.sleep(0.25)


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


def open_match(pg, back_home=True):
    """경기 화면을 한 번 열어 #m-pitch 를 만든 뒤 멈춘다(엔진 시뮬은 이 캔버스가 있어야 돈다)"""
    pg.evaluate("() => { const b = document.querySelector('#screen-home [data-act=\"kickoff\"]'); if (b) { b.click(); } }")
    time.sleep(1.7)
    pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } }")
    time.sleep(0.3)
    if back_home:
        pg.evaluate("() => DS.game.setTab('home')")
        time.sleep(0.2)


def scroll_to(pg, sel, pad=6):
    pg.evaluate("""(a) => { const m = document.getElementById('modal');
        const b = m.querySelector('.sheet-body'); const el = m.querySelector(a.sel);
        if (!b || !el) { return false; }
        const top = el.getBoundingClientRect().top - b.getBoundingClientRect().top + b.scrollTop - a.pad;
        b.scrollTop = Math.max(0, Math.round(top));
        return true; }""", {'sel': sel, 'pad': pad})
    time.sleep(0.25)


def scroll_card(pg, sel):
    """홈/클럽 화면에서 카드로 스크롤 (main 스크롤)"""
    return pg.evaluate("""(sel) => { const el = document.querySelector(sel); if (!el) { return false; }
        el.scrollIntoView({ block: 'center' }); return true; }""", sel)


def js(pg, body, arg=None):
    """페이지에서 실행하고 예외는 문자열로 돌려준다"""
    return pg.evaluate("(a) => { try { return (function(){ " + body + " })(); } catch (e) { return { __err: String(e) + ' @ ' + String((e.stack || '').split('\\n')[1] || '') }; } }", arg)


def get(pg, body):
    r = js(pg, 'return (' + body + ');')
    if isinstance(r, dict) and '__err' in r:
        return {'__err': r['__err']}
    return r


# ─────────────────────────────  ① 감독 3축 데이터  ─────────────────────────────
def run_axes(pg):
    fresh(pg)
    d = get(pg, """(() => {
        const M = DS.MANAGERS;
        const sums = M.map(m => m.traits.reduce((a, t) => a + t.v, 0));
        const byRar = {};
        M.forEach(m => { const k = m.rarity; byRar[k] = byRar[k] || []; byRar[k].push(m.traits.reduce((a,t)=>a+t.v,0)); });
        const exps = {}; const youths = {};
        M.forEach(m => { exps[m.growth.expMult] = 1; youths[m.growth.youthMult] = 1; });
        const invalid = M.filter(m => {
            const ax = DS.mgrAxes(m);
            return !ax || ['press','counter','possession','direct'].indexOf(ax.press) < 0
                || ['center','wing','half','target'].indexOf(ax.route) < 0 || !DS.MGR_SHAPES[ax.shape]
                || !ax.roles || ax.roles.length < 2 || !ax.cards || ax.cards.length < 2;
        }).map(m => m.id);
        const badRole = [];
        M.forEach(m => { (DS.mgrAxes(m).roles || []).forEach(k => { if (!DS.roleOf(k) || !DS.roleOf(k).key) badRole.push(m.id + ':' + k); }); });
        const badCard = [];
        M.forEach(m => { (DS.mgrAxes(m).cards || []).forEach(k => { if (!DS.cardOf(k)) badCard.push(m.id + ':' + k); }); });
        const f442 = M.filter(m => DS.familyOf(m.formation) === '4-4-2').map(m => ({
            id: m.id, name: m.name, form: m.formation, alt: m.alt, press: DS.mgrAxes(m).press, route: DS.mgrAxes(m).route, shape: DS.mgrAxes(m).shape }));
        const names = {};
        M.forEach(m => { names[DS.mgrAxisLine(m)] = 1; });
        return { n: M.length, sums: [...new Set(sums)], byRar, exps: Object.keys(exps), youths: Object.keys(youths),
                 invalid, badRole, badCard, f442, axisLines: Object.keys(names).length,
                 pressKeys: Object.keys(DS.PRESS_STYLES), routeKeys: Object.keys(DS.ATTACK_ROUTES), shapeKeys: Object.keys(DS.MGR_SHAPES),
                 perRar: M.reduce((a, m) => { a[m.rarity] = (a[m.rarity] || 0) + 1; return a; }, {}) };
    })()""")
    print('   axes — ' + json.dumps({k: d[k] for k in ['n', 'sums', 'perRar', 'exps', 'youths']}, ensure_ascii=False))
    ok('axes · 감독 50명', d['n'] == 50, d['n'])
    ok('axes · 특기 총합 전원 동일(6점)', d['sums'] == [6], d['sums'])
    ok('axes · 등급별 특기 총합도 동일 — 등급 성능 격차 제거',
       all(all(v == 6 for v in d['byRar'][k]) for k in d['byRar']) and set(d['byRar'].keys()) == {'dong', 'eun', 'geum', 'legend'},
       d['byRar'])
    ok('axes · 육성 배율도 전원 동일(선수 EXP · 유소년 EXP)', len(d['exps']) == 1 and len(d['youths']) == 1,
       {'exp': d['exps'], 'youth': d['youths']})
    ok('axes · 압박 스타일 4종 · 주 공격 루트 4종', d['pressKeys'] == PRESS_KEYS and d['routeKeys'] == ROUTE_KEYS,
       [d['pressKeys'], d['routeKeys']])
    ok('axes · 변형 대형 8종(측면 플랫·좁은 다이아·하이 라인·로우 블록 등)', len(d['shapeKeys']) == 8, d['shapeKeys'])
    ok('axes · 50명 전원 3축·추천 롤·추천 카드 유효', d['invalid'] == [], d['invalid'])
    ok('axes · 추천 롤 11종 안에서만', d['badRole'] == [], d['badRole'])
    ok('axes · 추천 카드 18종 안에서만', d['badCard'] == [], d['badCard'])
    # 같은 4-4-2 안에서도 성향이 갈린다 (호진님 요구의 핵심)
    f = d['f442']
    ok('axes · 4-4-2 감독 6명이 서로 다른 3축을 갖는다',
       len(f) >= 5 and len({x['press'] for x in f}) >= 3 and len({x['route'] for x in f}) >= 3,
       {'n': len(f), 'press': sorted({x['press'] for x in f}), 'route': sorted({x['route'] for x in f})})
    ok('axes · 4-4-2 감독들이 4-4-2D(더블DM) / 4-4-2W(윙백·AM) 로 갈린다',
       len({x['form'] for x in f}) == 2 and {x['form'] for x in f} == {'4-4-2D', '4-4-2W'},
       [x['id'] + ':' + x['form'] for x in f])
    ok('axes · 감독별 3축 조합이 겹치지 않게 다양(25가지 이상)', d['axisLines'] >= 25, d['axisLines'])
    # applyAxes 수치
    a = get(pg, """(() => {
        const mb = DS.managerOf('m03');   /* 문태산 — 전방압박 · 측면 크로스 · 하이 라인 */
        const mc = DS.managerOf('m29');   /* 하태봉 — 선수비 후역습 · 타겟맨 롱볼 · 로우 블록 */
        const base = DS.tacticStyle('balanced');
        const A = DS.applyAxes(base, DS.mgrAxes(mb)), B = DS.applyAxes(base, DS.mgrAxes(mc));
        return { pressA: A.press, pressB: B.press, lineA: A.line, lineB: B.line,
                 blockA: A.blockBank, blockB: B.blockBank,
                 crossA: A.crossBias, crossB: B.crossBias, throughA: A.throughBias, throughB: B.throughBias,
                 longA: A.longBias, longB: B.longBias, widthA: A.width, widthB: B.width,
                 nameA: DS.mgrAxisLine(mb), nameB: DS.mgrAxisLine(mc) };
    })()""")
    print('   applyAxes — ' + json.dumps(a, ensure_ascii=False))
    ok('axes · 압박형은 압박 지표↑ (역습형 대비 +15 이상)', a['pressA'] - a['pressB'] >= 15, [a['pressA'], a['pressB']])
    ok('axes · 압박·하이 라인은 수비 라인↑, 역습·로우 블록은 ↓', a['lineA'] - a['lineB'] >= 10, [a['lineA'], a['lineB']])
    ok('axes · 두 줄 블록 간격도 다르다(역습형이 더 좁다)', a['blockA'] - a['blockB'] >= 2.5, [a['blockA'], a['blockB']])
    ok('axes · 측면 크로스 루트는 crossBias↑ · 타겟맨은 longBias↑',
       a['crossA'] > a['crossB'] and a['longB'] > a['longA'],
       {'cross': [a['crossA'], a['crossB']], 'long': [a['longA'], a['longB']]})
    # 루트만 바꿔 비교 (압박 스타일 고정)
    rt = get(pg, """(() => {
        const base = DS.tacticStyle('balanced');
        const mk = (route) => DS.applyAxes(base, { press: 'possession', route: route, shape: 'flat' });
        const c = mk('center'), w = mk('wing'), t = mk('target'), h = mk('half');
        return { through: [c.throughBias, w.throughBias, h.throughBias, t.throughBias],
                 cross: [c.crossBias, w.crossBias, h.crossBias, t.crossBias],
                 long: [c.longBias, w.longBias, h.longBias, t.longBias],
                 width: [c.width, w.width, h.width, t.width] };
    })()""")
    ok('axes · 중앙 침투 루트는 스루패스 성향이 가장 높다(측면·타겟보다↑)',
       rt['through'][0] > rt['through'][1] and rt['through'][0] > rt['through'][3], rt['through'])
    ok('axes · 측면 루트는 크로스·폭 성향이 가장 높다',
       rt['cross'][1] == max(rt['cross']) and rt['width'][1] == max(rt['width']), [rt['cross'], rt['width']])
    ok('axes · 타겟맨 루트는 롱볼 성향이 가장 높다', rt['long'][3] == max(rt['long']), rt['long'])
    ok('axes · 3축 이름 한 줄 표기', '전방 압박' in a['nameA'] and '선수비 후역습' in a['nameB'], [a['nameA'], a['nameB']])


# ─────────────────────────────  ② 감독실 · 마이팀 UI  ─────────────────────────────
def run_ui(pg):
    fresh(pg)
    # 마이팀 상단 스트립
    pg.evaluate("() => DS.game.setTab('squad')")
    time.sleep(0.5)
    s = get(pg, """(() => { const box = document.getElementById('screen-squad');
        const chips = [...box.querySelectorAll('.mgr .axchip')].map(e => e.textContent.trim());
        const over = box.scrollWidth > box.clientWidth + 1;
        return { chips: chips, over: over }; })()""")
    ok('ui · 마이팀 상단 감독 스트립에 3축 칩 3개', len(s['chips']) == 3, s['chips'])
    ok('ui · 마이팀 가로 넘침 0', s['over'] is False, s['over'])
    shot(pg, f'{TAG}-squad')
    # 클럽 탭 감독 카드 — 추천 롤/카드
    pg.evaluate("() => { DS.game.setTab('club'); DS.game.viewClub('team'); }")
    time.sleep(0.5)
    c = get(pg, """(() => { const box = document.getElementById('screen-club');
        const t = box.textContent || '';
        const chips = box.querySelectorAll('.mgr .axchip').length;
        return { pick: t.indexOf('추천 롤') >= 0, chips: chips }; })()""")
    ok('ui · 클럽 감독 카드에 추천 롤·카드 한 줄', c['pick'] is True, c)
    ok('ui · 클럽 감독 카드에도 3축 칩', c['chips'] == 3, c['chips'])
    # 감독실
    pg.evaluate("() => DS.game.managerRoom()")
    time.sleep(0.5)
    m = get(pg, """(() => {
        const mo = document.getElementById('modal');
        const cards = [...mo.querySelectorAll('.axcard')].map(e => ({ k: (e.querySelector('.axk')||{}).textContent || '',
            b: (e.querySelector('b')||{}).textContent || '' }));
        const pick = (mo.querySelector('.axpick') || {}).textContent || '';
        const eq = (mo.querySelector('.axeq') || {}).textContent || '';
        const rows = mo.querySelectorAll('.mrow .axchip').length;
        const cand = mo.querySelectorAll('.mcard .axchip').length;
        const over = mo.scrollWidth > mo.clientWidth + 1;
        return { cards: cards, pick: pick, eq: eq, rows: rows, cand: cand, over: over,
                 hero: (mo.querySelector('.mhero')||{}).textContent || '' };
    })()""")
    ok('ui · 감독실에 3축 카드 3장(수비·압박 / 주 공격 루트 / 변형 대형)',
       len(m['cards']) == 3 and '② 수비·압박' in m['cards'][0]['k'] and '③ 주 공격 루트' in m['cards'][1]['k']
       and '① 변형 대형' in m['cards'][2]['k'], m['cards'])
    ok('ui · 3축 카드가 지금 감독의 축을 보여준다(점유 조르기 · 중앙 2:1 침투 · 측면 플랫)',
       '점유 조르기' in m['cards'][0]['b'] and '중앙 2:1 침투' in m['cards'][1]['b'] and '측면 플랫' in m['cards'][2]['b'],
       [c['b'] for c in m['cards']])
    ok('ui · 추천 롤 · 추천 카드 표기', '레지스타' in m['pick'] and '가짜 9번' in m['pick'], m['pick'])
    ok('ui · "능력치는 동등" 안내', '동등' in m['eq'], m['eq'][:80])
    ok('ui · 보유 감독 목록에도 3축 칩(1명 × 3)', m['rows'] == 3, m['rows'])
    ok('ui · 영입 후보에도 3축 칩(4명 × 3)', m['cand'] == 12, m['cand'])
    ok('ui · 감독실 모달 가로 넘침 0', m['over'] is False, m['over'])
    shot(pg, f'{TAG}-mgrroom')
    # 다른 감독으로 바꿔 3축이 실제로 바뀌는지 (감독 교체 = 전술 교체)
    pg.evaluate("() => { DS.game.closeModal(); const S = DS.game.state(); S.managers.push('m03'); S.manager = 'm03'; DS.game.save(); DS.game.renderAll(); }")
    time.sleep(0.3)
    pg.evaluate("() => DS.game.setTab('squad')")
    time.sleep(0.4)
    s2 = get(pg, """(() => { const box = document.getElementById('screen-squad');
        return [...box.querySelectorAll('.mgr .axchip')].map(e => e.textContent.trim()); })()""")
    ok('ui · 감독 교체(m03 압박/측면/하이) 시 스트립 3축이 바뀐다',
       any('전방 압박' in x for x in s2) and any('측면 크로스' in x for x in s2), s2)
    shot(pg, f'{TAG}-squad-m03')


# ─────────────────────────────  ③ 경기 엔진 — 3축이 피치를 바꾼다  ─────────────────────────────
ENGINE_JS = """(arg) => {
    const G = DS.game, M = DS.Match, S = G.state();
    if (M.running) { M.stop(); }
    M.setDeck && M.setDeck(arg.deck);
    const q = G.qaCfg('league');
    if (!q) { return { err: 'no cfg' }; }
    const cfg = q.cfg;
    cfg.onEnd = function () {};
    cfg.deck = arg.deck || cfg.deck;
    cfg.homeAxes = arg.axes;
    S.round = 0; S.seasonOver = false; S.seasonReview = null;
    M.start(cfg);
    let buffs = null;
    if (arg.card) { M.qaCard(arg.card); buffs = M.buffs(); }
    const r = M.qaSim();
    const v = M.v60();
    M.stop();
    return { home: r.home, away: r.away, shots: r.shots, v: v, buffs: buffs };
}"""


def engine_run(pg, axes, deck=None, card=None):
    return pg.evaluate(ENGINE_JS, {'axes': axes, 'deck': deck, 'card': card})


def run_engine(pg):
    fresh(pg)
    pg.evaluate("() => { const S = DS.game.state(); S.round = 0; S.seasonOver = false; S.seasonReview = null; DS.game.save(); }")
    open_match(pg)
    A = engine_run(pg, {'press': 'press', 'route': 'wing', 'shape': 'high', 'roles': ['wingback', 'b2b'], 'cards': ['gegen']})
    B = engine_run(pg, {'press': 'counter', 'route': 'target', 'shape': 'low', 'roles': ['target', 'bpd'], 'cards': ['counter']})
    C = engine_run(pg, {'press': 'possession', 'route': 'center', 'shape': 'diamond', 'roles': ['regista', 'false9'], 'cards': ['tikitaka']})
    ok('engine · 세 조합 모두 경기 완주(엔진 오류 0)', all(x.get('v') for x in (A, B, C)),
       [x.get('err') for x in (A, B, C)])
    if not all(x.get('v') for x in (A, B, C)):
        return
    la, lb, lc = A['v']['line']['home'], B['v']['line']['home'], C['v']['line']['home']
    print(f'   line home y — 압박/하이 {la} · 역습/로우 {lb} · 점유/다이아 {lc} (작을수록 높은 라인)')
    ok('engine · 압박+하이 라인이 역습+로우 블록보다 8 이상 높다(수비 라인이 실제로 올라간다)', lb - la >= 8, [la, lb])
    ok('engine · 하이 라인이 점유+다이아보다도 높다', la < lc, [la, lc])
    pa, pb = A['v']['press']['home'], B['v']['press']['home']
    ok('engine · 압박형 반경/지표가 역습형보다 크다', pa['radius'] > pb['radius'] and pa['press'] > pb['press'], [pa, pb])
    ba, bb = A['v']['style']['home']['blockBank'], B['v']['style']['home']['blockBank']
    ok('engine · 두 줄 블록 간격이 다르다(로우 블록이 더 좁다)', bb < ba, [ba, bb])
    ok('engine · 측면/하이 vs 타겟/로우 — 크로스·롱볼 성향이 갈린다',
       A['v']['style']['home']['crossBias'] > B['v']['style']['home']['crossBias']
       and B['v']['style']['home']['longBias'] > A['v']['style']['home']['longBias'],
       {'cross': [A['v']['style']['home']['crossBias'], B['v']['style']['home']['crossBias']],
        'long': [A['v']['style']['home']['longBias'], B['v']['style']['home']['longBias']]})
    ra, rc = A['v']['routes']['home'], C['v']['routes']['home']
    share = lambda r, k: (r.get(k, 0) / max(1, r.get('n', 1)))
    print('   routes share — 압박/측면 ' + json.dumps({k: round(share(ra, k), 3) for k in ('through', 'short', 'cross', 'switch', 'switchLong')})
          + ' · 점유/중앙 ' + json.dumps({k: round(share(rc, k), 3) for k in ('through', 'short', 'cross', 'switch', 'switchLong')}))
    ok('engine · 중앙 루트 경기의 엔진 throughBias 가 측면 루트보다 높다',
       C['v']['style']['home']['throughBias'] > A['v']['style']['home']['throughBias'],
       [C['v']['style']['home']['throughBias'], A['v']['style']['home']['throughBias']])
    ok('engine · 측면 루트 경기의 crossBias·폭이 중앙 루트보다 크다',
       A['v']['style']['home']['crossBias'] > C['v']['style']['home']['crossBias']
       and A['v']['style']['home']['width'] > C['v']['style']['home']['width'],
       [A['v']['style']['home']['crossBias'], C['v']['style']['home']['crossBias']])
    print('   switch share — 측면 ' + str(round(share(ra, 'switch'), 3)) + ' · 중앙 ' + str(round(share(rc, 'switch'), 3)) + ' (관측값)')
    # 추천 롤 · 카드 시너지
    D = engine_run(pg, {'press': 'possession', 'route': 'center', 'shape': 'flat', 'roles': ['regista', 'false9'], 'cards': ['tikitaka']},
                   deck=['tikitaka', 'false9', 'gegen', 'atk', 'def', 'build'])
    rs = D['v']['roleSyn']['home']
    ok('engine · 추천 롤 시너지가 선발과 맞물린다(레지스타·폴스나인 보유 시 1명 이상)', rs >= 1, rs)
    ok('engine · 덱에 추천 카드를 넣으면 카드 시너지가 켜진다', D['v']['cardSyn'] >= 1, D['v']['cardSyn'])
    E = engine_run(pg, {'press': 'possession', 'route': 'center', 'shape': 'flat', 'roles': ['regista', 'false9'], 'cards': ['tikitaka']},
                   deck=['tikitaka', 'false9', 'gegen', 'atk', 'def', 'build'], card='tikitaka')
    ok('engine · 추천 카드는 지속시간도 길다(+18%)', E.get('buffs') and E['buffs'].get('tiki', 0) > 20, E.get('buffs'))


# ─────────────────────────────  ④ 12시즌 시뮬레이션  ─────────────────────────────
SEASON_JS = """(arg) => {
    const G = DS.game, S = G.state();
    const out = [];
    for (let n = 0; n < arg.n; n++) {
        S.round = 38; S.seasonOver = true;
        G.ensureSeasonReview();
        G.newSeason();
        G.closeModal();
        if (S.long.rule && !S.long.rule.key) { G.v60RulePick(S.long.rule.opts[0]); }
        const v = G.v60();
        out.push({ s: S.season, stars: v.stars.total, almanac: v.almanac.length,
                   rule: v.rule ? { key: v.rule.key, grand: v.rule.grand } : null,
                   cwc: v.cwc.q, ctLeft: v.contract.left, offers: !!v.offers,
                   eco: v.eco ? { wonder: v.eco.wonder && v.eco.wonder.name, ovr: v.eco.wonder && v.eco.wonder.ovr,
                                  surprise: v.eco.surprise && v.eco.surprise.name, boost: v.eco.boost } : null });
    }
    return out;
}"""


def run_season(pg):
    fresh(pg)
    # ① 3시즌 — 계약 만료 전
    r3 = pg.evaluate(SEASON_JS, {'n': 3})
    print('   season 1~3 — ' + json.dumps(r3, ensure_ascii=False))
    ok('season · 3시즌 연속 진행(오류 0)', len(r3) == 3 and r3[-1]['s'] == 4, [x['s'] for x in r3])
    ok('season · 연대기가 시즌마다 쌓인다', r3[-1]['almanac'] == 3, [x['almanac'] for x in r3])
    eco = r3[-1]['eco']
    ok('season · 매 시즌 AI 원더키드가 생성된다', all(x['eco'] and x['eco']['wonder'] for x in r3), [x['eco'] and x['eco']['wonder'] for x in r3])
    ok('season · 매 시즌 신흥 강호가 지정된다', all(x['eco'] and x['eco']['surprise'] for x in r3), [x['eco'] and x['eco']['surprise'] for x in r3])
    ok('season · 3년 계약이 만료되어 오퍼가 뜬다', r3[-1]['offers'] is True and r3[-1]['ctLeft'] == 0, r3[-1])
    # ② 5시즌 룰 시즌
    r = pg.evaluate(SEASON_JS, {'n': 3})   # S5, S6, S7
    s5 = [x for x in r if x['s'] == 5]
    ok('season · S5 특수 룰 시즌이 열린다', bool(s5) and s5[0]['rule'] and not s5[0]['rule']['grand'], s5)
    ok('season · 룰 시즌이 아닌 시즌에는 룰이 없다', all((x['rule'] is None) for x in r if x['s'] in (6, 7)),
       [(x['s'], x['rule']) for x in r])
    # ③ 10시즌 마일스톤
    r2 = pg.evaluate(SEASON_JS, {'n': 3})  # S8, S9, S10
    s10 = [x for x in r2 if x['s'] == 10]
    ok('season · S10 은 10시즌 마일스톤 룰(보상 ×1.6)', bool(s10) and s10[0]['rule'] and s10[0]['rule']['grand'], s10)
    st = get(pg, "(() => DS.game.v60())()")
    ok('season · 연대기 9시즌 기록', len(st['almanac']) == 9, len(st['almanac']))
    ok('season · AI 상향 평준화 누적(boost 기록)', st['eco'] and 'boost' in st['eco'], st['eco'] and st['eco'].get('boost'))
    # ④ AI 전력 성장 확인
    g = get(pg, """(() => { const t = DS.TEAMS.slice().sort((a,b)=>b.strength-a.strength); return { top: t[0].strength, avg: Math.round(t.reduce((a,x)=>a+x.strength,0)/t.length*10)/10 }; })()""")
    ok('season · 10시즌 뒤 AI 전력이 성장했다(최강 94 상한 근접)', g['top'] >= 90 and g['avg'] >= 68, g)
    shot(pg, f'{TAG}-home-season')
    # ⑤ 특수 룰 — 준수/위반 집계와 결산 보상
    rl = get(pg, """(() => {
        const G = DS.game, S = G.state();
        G.v60RuleForce('u21');
        const before = G.v60().rule;
        const okLineup = G.v60RuleOk();
        /* 룰 강제 후 3경기 집계(엔진 없이 카운터만) */
        const m1 = G.v60RuleMatch(), m2 = G.v60RuleMatch();
        const rec = G.v60().rule;
        const settle = G.v60RuleSettle();
        return { before: before, lineupOk: okLineup, rec: rec, settle: settle, money: S.money }; })()""")
    print('   rule — ' + json.dumps({k: rl[k] for k in ('lineupOk', 'rec', 'settle')}, ensure_ascii=False)[:400])
    ok('rule · 룰 시즌 강제 · 준수 집계(played/comply)', rl['rec'] and rl['rec']['played'] == 2, rl['rec'])
    ok('rule · 룰 결산이 보상 또는 미달을 기록', rl['settle'] and ('ok' in rl['settle']), rl['settle'])
    # 준수 경로 — 21세 이하 선발을 채우면 위반이 사라지고 보상이 지급된다
    CP_JS = """(() => {
        const G = DS.game, S = G.state();
        G.v60RuleForce('u21');
        /* 10시즌을 보낸 선수단이라 21세 이하가 없다 — QA 표본으로 3명을 20세로 맞춘다 */
        S.squad.filter(p => S.lineup.indexOf(p.id) < 0).slice(0, 3).forEach(p => { p.age = 20; });
        G.save();
        const before = { ok: G.v60RuleOk(), money: S.money };
        const ids = S.squad.filter(p => p.age <= 21).map(p => p.id);
        let k = 0;
        for (let i = 0; i < S.lineup.length && k < ids.length; i++) {
            const p = S.squad.find(x => x.id === S.lineup[i]);
            if (p && p.age <= 21) { continue; }
            const tgt = ids[k++];
            if (S.lineup.indexOf(tgt) < 0) { S.lineup[i] = tgt; }
        }
        S.bench = S.squad.filter(p => S.lineup.indexOf(p.id) < 0).slice(0, 7).map(p => p.id);
        G.save();
        const after = { ok: G.v60RuleOk(),
            u21: S.lineup.map(id => S.squad.find(p => p.id === id)).filter(p => p && p.age <= 21).length };
        G.v60RuleMatch(); G.v60RuleMatch();
        const rec = G.v60().rule;
        const settle = G.v60RuleSettle();
        return { before: before, after: after, rec: rec, settle: settle, money: S.money }; })()"""
    cp = get(pg, CP_JS)
    print('   rule-comply — ' + json.dumps({'before': cp['before'], 'after': cp['after'], 'settle': cp['settle']}, ensure_ascii=False)[:400])
    ok('rule · 위반 → 21세 이하 3명 선발로 준수 전환', cp['before']['ok'] is False and cp['after']['ok'] is True and cp['after']['u21'] >= 3,
       [cp['before'], cp['after']])
    ok('rule · 준수 2/2 → 결산 보상 지급', cp['settle'] and cp['settle']['ok'] is True and cp['settle']['reward']['money'] > 0,
       cp['settle'])
    ok('rule · 보상 금액이 실제로 들어왔다', cp['money'] > cp['before']['money'], [cp['before']['money'], cp['money']])
    PEN_JS = """(() => {
        const G = DS.game, S = G.state();
        G.v60RuleForce('u21');
        for (let i = 0; i < S.lineup.length; i++) {
            const p = S.squad.find(x => x.id === S.lineup[i]);
            if (p && p.age <= 21) {
                const rep = S.bench.concat(S.squad.map(q => q.id)).find(bid => {
                    const q = S.squad.find(x => x.id === bid);
                    return q && q.age > 21 && S.lineup.indexOf(bid) < 0; });
                if (rep) { S.lineup[i] = rep; }
            }
        }
        S.bench = S.squad.filter(p => S.lineup.indexOf(p.id) < 0).slice(0, 7).map(p => p.id);
        G.save();
        const v = G.v42Payload('league', {});
        return { ok: G.v60RuleOk(), rule: v.rule, tag: v.ruleTag }; })()"""
    pen = get(pg, PEN_JS)
    ok('rule · 위반 선발이면 경기 엔진에 xG·패스 패널티가 실린다',
       pen['ok'] is False and pen['rule'] and pen['rule']['xg'] < 1 and pen['rule']['passErr'] > 1, pen)


# ─────────────────────────────  ⑤ 클럽 월드컵  ─────────────────────────────
def run_cwc(pg):
    fresh(pg)
    # 대륙 챔피언스 우승 → 다음 시즌 해금
    u = get(pg, """(() => {
        const G = DS.game, S = G.state();
        const v42 = S.v42;
        v42.cont = v42.cont || {};
        v42.cont.q = true; v42.cont.init = true; v42.cont.champion = 'me'; v42.cont.best = 4;
        v42.cont.last = { champion: true, round: '결승', won: true };
        S.round = 38; S.seasonOver = true;
        G.ensureSeasonReview(); G.newSeason(); G.closeModal();
        return { cwcQ: G.v60().cwc.q, season: S.season }; })()""")
    ok('cwc · 대륙 챔피언스 우승 → 다음 시즌 클럽 월드컵 해금', u['cwcQ'] is True, u)
    card = get(pg, """(() => { DS.game.setTab('home'); const c = document.querySelector('.cwc-card');
        const t = c ? c.textContent.replace(/\\s+/g, ' ') : '';
        return { has: !!c, text: t.slice(0, 220), btn: !!(c && c.querySelector('[data-act=\\"cwc\\"]')) || !!(c && c.querySelector('[data-act=\\"cwcbracket\\"]')) }; })()""")
    ok('cwc · 홈에 클럽 월드컵 카드(8강 · 대진)', card['has'] and '8강' in card['text'], card['text'][:120])
    scroll_card(pg, '.cwc-card')
    time.sleep(0.3)
    shot(pg, f'{TAG}-cwc')
    b = get(pg, """(() => { DS.game.act('cwcbracket', document.createElement('div'));
        const mo = document.getElementById('modal');
        return { on: String(mo.className).indexOf('on') >= 0, ties: mo.querySelectorAll('.bk-tie').length,
                 rounds: mo.querySelectorAll('.bk-col').length, txt: (mo.textContent||'').replace(/\\s+/g,' ').slice(0,120) }; })()""")
    ok('cwc · 대진표 8강 4경기(8팀) · 3라운드', b['on'] and b['ties'] == 8 and b['rounds'] == 3 and '4경기' in b['txt'], b)
    pg.evaluate("() => DS.game.closeModal()")
    time.sleep(0.2)
    shot(pg, f'{TAG}-cwc-bracket') if False else None
    # 3라운드 우승 (QA 훅으로 결과를 확정)
    w = get(pg, """(() => {
        const G = DS.game, S = G.state(); const out = [];
        for (let i = 0; i < 5; i++) {
            const nx = G.v60CwcNext();
            if (!nx) { break; }
            const r = G.v60CwcApply(3, 0);
            out.push({ round: r.round, won: r.won, prize: r.prize, champ: !!r.champion });
            if (r.champion) { break; }
        }
        return { out: out, cwc: G.v60().cwc, money: S.money }; })()""")
    print('   cwc — ' + json.dumps(w['out'], ensure_ascii=False))
    ok('cwc · 8강 → 4강 → 결승 세 라운드를 치른다', len(w['out']) == 3 and [x['round'] for x in w['out']] == ['8강', '4강', '결승'],
       [x['round'] for x in w['out']])
    ok('cwc · 우승 시 트로피 누적', w['cwc']['trophies'] == 1 and w['cwc']['champion'] == 'me', w['cwc'])
    ok('cwc · 라운드 상금 + 우승 보너스 지급', sum(x['prize'] for x in w['out']) >= 48000 + 9000 + 16000 + 32000 - 1,
       [x['prize'] for x in w['out']])
    champ = get(pg, """(() => { DS.game.setTab('home'); const c = document.querySelector('.cwc-card');
        return c ? c.textContent.replace(/\\s+/g, ' ') : ''; })()""")
    ok('cwc · 홈 카드가 우승 트로피를 표시', '우승' in champ and '🏆' in champ, champ[:140])
    scroll_card(pg, '.cwc-card')
    time.sleep(0.3)
    shot(pg, f'{TAG}-cwc-champion')


# ─────────────────────────────  ⑥ 영구 결번 · 레전드 동상  ─────────────────────────────
def run_legacy(pg):
    fresh(pg)
    l = get(pg, """(() => {
        const G = DS.game, S = G.state();
        const p = S.squad.find(x => x.pos !== 'GK');
        p.apps = 128; p.goals = 44; p.assists = 21; p.age = 34; p.years = 6; p.number = 10;
        G.save();
        G.retire(p.id);
        const v = G.v60();
        return { nums: v.legacy.numbers, buff: v.legacy.buff, squad: S.squad.length, coach: (S.v42.coaches||[]).length }; })()""")
    print('   legacy — ' + json.dumps(l, ensure_ascii=False)[:300])
    ok('legacy · 통산 100경기 레전드 은퇴 → 등번호 영구 결번', len(l['nums']) == 1 and l['nums'][0]['no'] == 10, l['nums'])
    ok('legacy · 결번 1명 = 구단 영구 버프 훈련·사기·유소년 +1%',
       l['buff'] == {'train': 1, 'morale': 1, 'youth': 1}, l['buff'])
    rec = get(pg, """(() => { DS.game.setTab('club'); DS.game.viewClub('record');
        const box = document.getElementById('screen-club');
        const t = box.textContent || '';
        return { chronicle: t.indexOf('100시즌 기록실') >= 0, relic: t.indexOf('영구 결번') >= 0,
                 name: t.indexOf('동상') >= 0, buff: t.indexOf('+1%') >= 0,
                 rows: box.querySelectorAll('.lg-relic').length }; })()""")
    time.sleep(0.3)
    ok('record · 클럽 기록 탭에 영구 결번·동상 카드', rec['relic'] and rec['name'] and rec['rows'] == 1, rec)
    ok('record · 구단 영구 버프 +1% 표기', rec['buff'] is True, rec['buff'])
    shot(pg, f'{TAG}-legacy')


# ─────────────────────────────  ⑦ 3년 계약 · 이적 오퍼  ─────────────────────────────
def run_contract(pg):
    fresh(pg)
    o = get(pg, """(() => {
        const G = DS.game, S = G.state();
        S.long.contract.end = S.season + 2;
        for (let n = 0; n < 3; n++) { S.round = 38; S.seasonOver = true; G.ensureSeasonReview(); G.newSeason(); G.closeModal(); }
        const v = G.v60();
        return { offers: v.offers, ct: v.contract, season: S.season, money: S.money }; })()""")
    print('   contract — ' + json.dumps(o, ensure_ascii=False)[:300])
    ok('contract · 3년 계약 만료 시 오퍼가 생성된다', bool(o['offers']) and len(o['offers']['list']) >= 2,
       o['offers'] and [x['key'] for x in o['offers']['list']])
    kinds = [x['kind'] for x in (o['offers']['list'] if o['offers'] else [])]
    ok('contract · 재계약 + 이적 오퍼(2부 몰락 명문 / 1부 새 도전) 모두 제시', 'renew' in kinds and 'move' in kinds, kinds)
    pg.evaluate("() => DS.game.closeModal()")
    time.sleep(0.2)
    pg.evaluate("() => DS.game.v60OfferModal()")
    time.sleep(0.4)
    m = get(pg, """(() => { const mo = document.getElementById('modal');
        return { on: String(mo.className).indexOf('on') >= 0, cards: mo.querySelectorAll('.offer-card').length,
                 txt: (mo.textContent || '').replace(/\\s+/g, ' ').slice(0, 200),
                 over: mo.scrollWidth > mo.clientWidth + 1 }; })()""")
    ok('contract · 오퍼 모달 — 선택지 카드', m['on'] and m['cards'] >= 3 and not m['over'], m)
    shot(pg, f'{TAG}-contract-offer')
    # 이적 수락 → 새 챕터
    mv = get(pg, """(() => {
        const G = DS.game, S = G.state();
        const before = { club: S.club.name, div: S.division, chapter: G.v60().contract.chapter, almanac: G.v60().almanac.length };
        const off = G.v60Season().offers.list.find(x => x.kind === 'move');
        G.v60Take(off.key); G.closeModal();
        const after = { club: S.club.name, div: S.division, chapter: G.v60().contract.chapter,
                        almanac: G.v60().almanac.length, stars: G.v60().stars.total, end: G.v60().contract.end,
                        round: S.round, fixtures: S.fixtures.length };
        return { before: before, after: after, off: off }; })()""")
    print('   take — ' + json.dumps(mv, ensure_ascii=False)[:400])
    ok('contract · 이적 수락 → 구단명·리그가 바뀐 새 챕터',
       mv['after']['club'] != mv['before']['club'] and mv['after']['chapter'] == mv['before']['chapter'] + 1, mv['after'])
    ok('contract · 이적해도 100시즌 연대기·명성은 유지', mv['after']['almanac'] == mv['before']['almanac'], mv['after']['almanac'])
    ok('contract · 새 구단에서 3년 계약 새로 시작', mv['after']['end'] == o['season'] + 2, [mv['after']['end'], o['season']])
    ok('contract · 새 리그 대진표 38라운드 재편성', mv['after']['fixtures'] == 38 and mv['after']['round'] == 0, mv['after'])
    ren = get(pg, """(() => {
        const G = DS.game, S = G.state();
        S.long.contract.end = S.season - 1;
        S.round = 38; S.seasonOver = true; G.ensureSeasonReview(); G.newSeason(); G.closeModal();
        const off = (G.v60Season().offers || { list: [] }).list.find(x => x.kind === 'renew');
        const before = { ch: G.v60().contract.chapter, end: G.v60().contract.end };
        if (off) { G.v60Take(off.key); G.closeModal(); }
        return { off: !!off, before: before, after: { ch: G.v60().contract.chapter, end: G.v60().contract.end, season: S.season } }; })()""")
    ok('contract · 재계약 → 챕터 유지 · 3년 연장', ren['off'] and ren['after']['ch'] == ren['before']['ch'] and ren['after']['end'] == ren['after']['season'] + 2, ren)


# ─────────────────────────────  ⑧ 기록실 UI  ─────────────────────────────
def run_record(pg):
    fresh(pg)
    r = get(pg, """(() => {
        const G = DS.game, S = G.state();
        /* 몇 시즌 + 몇 경기 기록을 만든 뒤 기록실을 본다 */
        for (let n = 0; n < 4; n++) { S.round = 38; S.seasonOver = true; G.ensureSeasonReview(); G.newSeason(); G.closeModal(); }
        const p = S.squad[0]; p.goals = 61; p.assists = 30; p.apps = 150; G.save();
        G.v60Records();
        G.setTab('club'); G.viewClub('record');
        const box = document.getElementById('screen-club');
        const t = box.textContent || '';
        return { chronicle: t.indexOf('100시즌 기록실') >= 0, almanac: G.v60().almanac.length,
                 rows: box.querySelectorAll('.lg-row').length, kpi: box.querySelectorAll('.lg-kpi').length,
                 records: G.v60().records, top: (box.querySelector('.lg-row') || {}).textContent || '' }; })()""")
    print('   record — ' + json.dumps({k: r[k] for k in ['chronicle', 'almanac', 'rows', 'kpi']}, ensure_ascii=False),
          ' goals top:', json.dumps(r['records']['goals'][:2], ensure_ascii=False))
    ok('record · 클럽 · 기록 탭에 100시즌 기록실', r['chronicle'] is True, r['chronicle'])
    ok('record · 시즌 연대기 4줄 이상', r['almanac'] == 4 and r['rows'] >= 4, [r['almanac'], r['rows']])
    ok('record · 통산 최다 득점 TOP에 61골 기록', any(x['g'] == 61 for x in r['records']['goals']), r['records']['goals'][:2])
    ok('record · 별·1부 우승·대륙 KPI 3칸', r['kpi'] >= 3, r['kpi'])
    shot(pg, f'{TAG}-record')
    ov = no_overflow(pg)
    ok('record · 가로 넘침 0', ov['over'] is False, ov)



# ─────────────────────────────  ⑫ 포메이션 세분화 (4-4-2 · 4-3-3 · 4-2-3-1 · 3-5-2 …)  ─────────────────────────────
def run_formation(pg):
    fresh(pg)
    d = get(pg, """(() => {
        const all = Object.keys(DS.FORMATIONS);
        const bad = all.filter(k => {
            const f = DS.FORMATIONS[k];
            const n = f.slots.length;
            const gk = f.slots.filter(s => s.pos === 'GK').length;
            const badPos = f.slots.filter(s => !DS.POS || !DS.POS[s.pos]).map(s => s.pos);
            return n !== 11 || gk !== 1 || badPos.length > 0;
        });
        const fams = {};
        all.forEach(k => { const fam = DS.familyOf(k); (fams[fam] = fams[fam] || []).push(k); });
        const famList = Object.keys(fams).map(f => ({ f: f, n: fams[f].length, keys: fams[f] }));
        const mgrBad = DS.MANAGERS.filter(m => !DS.FORMATIONS[m.formation] || !DS.FORMATIONS[m.alt]).map(m => m.id);
        const mgrOnVariant = DS.MANAGERS.filter(m => DS.FORMATIONS[m.formation].variant).length;
        const perFamMgr = {};
        DS.MANAGERS.forEach(m => { const f = DS.familyOf(m.formation); perFamMgr[f] = (perFamMgr[f] || 0) + 1; });
        /* 같은 가족 안에서 포지션 구성이 실제로 다른가 */
        const dupes = [];
        famList.forEach(x => {
            const lines = x.keys.map(k => DS.formationLineup(k));
            if (new Set(lines).size !== lines.length) { dupes.push(x.f); }
        });
        return { total: all.length, variants: all.filter(k => DS.FORMATIONS[k].variant).length,
                 bad: bad, fams: famList, mgrBad: mgrBad, mgrOnVariant: mgrOnVariant, perFamMgr: perFamMgr, dupes: dupes,
                 l442D: DS.formationLineup('4-4-2D'), l442W: DS.formationLineup('4-4-2W'),
                 c442D: DS.formationCounts('4-4-2D'), c442W: DS.formationCounts('4-4-2W'),
                 l433D: DS.formationLineup('4-3-3D'), l433W: DS.formationLineup('4-3-3W'),
                 l4231D: DS.formationLineup('4-2-3-1D'), l4231W: DS.formationLineup('4-2-3-1W'),
                 l352D: DS.formationLineup('3-5-2D'), l352W: DS.formationLineup('3-5-2W'),
                 l532D: DS.formationLineup('5-3-2D'), l532W: DS.formationLineup('5-3-2W'),
                 l4141D: DS.formationLineup('4-1-4-1D'), l4141W: DS.formationLineup('4-1-4-1W'),
                 l424D: DS.formationLineup('4-2-4D'), l424W: DS.formationLineup('4-2-4W'),
                 m442: DS.MANAGERS.filter(m => DS.familyOf(m.formation) === '4-4-2').map(m => m.id + ':' + m.formation + '/' + m.alt) };
    })()""")
    print('   formation — ' + json.dumps({'total': d['total'], 'variants': d['variants'], 'fams': [(x['f'], x['n']) for x in d['fams']],
                                          'mgrOnVariant': d['mgrOnVariant']}, ensure_ascii=False))
    ok('form · 포메이션 42종(가족 14 × 3)', d['total'] == 42 and len(d['fams']) == 14, [d['total'], len(d['fams'])])
    ok('form · 세분화 변형 28종', d['variants'] == 28, d['variants'])
    ok('form · 모든 포메이션이 GK 1명 포함 11명 · 포지션 코드 유효', d['bad'] == [], d['bad'])
    ok('form · 가족마다 원형 + 변형 2종(3가지)', all(x['n'] == 3 for x in d['fams']), [(x['f'], x['n']) for x in d['fams']])
    ok('form · 같은 가족 안에서 11명 포지션 구성이 서로 다르다', d['dupes'] == [], d['dupes'])
    # 호진님 지정 4-4-2 두 가지
    ok('form · 4-4-2 수비형 = ST2 · CM2 · DM2 · CB2 · LB · RB',
       d['l442D'] == 'ST2 · CM2 · DM2 · CB2 · LB · RB', d['l442D'])
    ok('form · 4-4-2 공격형 = ST2 · AM2 · DM2 · CB2 · LWB · RWB',
       d['l442W'] == 'ST2 · AM2 · DM2 · CB2 · LWB · RWB', d['l442W'])
    ok('form · 4-4-2 수비형은 LB·RB(풀백) · 공격형은 LWB·RWB(윙백)',
       d['c442D'].get('LB') == 1 and d['c442D'].get('RB') == 1 and d['c442D'].get('LWB', 0) == 0
       and d['c442W'].get('LWB') == 1 and d['c442W'].get('RWB') == 1 and d['c442W'].get('LB', 0) == 0,
       [d['c442D'], d['c442W']])
    # 다른 가족도 수비형/공격형이 갈린다
    ok('form · 4-3-3 정통(1DM·2CM·윙어) vs 2AM·윙백',
       d['l433D'] == 'ST · LWF · RWF · CM2 · DM · CB2 · LB · RB' and d['l433W'] == 'CF · LWF · RWF · AM2 · DM · CB2 · LWB · RWB',
       [d['l433D'], d['l433W']])
    ok('form · 4-2-3-1 더블DM·2CM vs 윙백·3AM',
       d['l4231D'] == 'ST · AM · CM2 · DM2 · CB2 · LB · RB' and d['l4231W'] == 'ST · LWF · RWF · AM · DM2 · CB2 · LWB · RWB',
       [d['l4231D'], d['l4231W']])
    ok('form · 3-5-2 더블DM·CF vs 윙백·2ST',
       d['l352D'] == 'ST · CF · AM · DM2 · CB3 · LWB · RWB' and d['l352W'] == 'ST2 · AM · CM2 · CB3 · LWB · RWB',
       [d['l352D'], d['l352W']])
    ok('form · 5-3-2 풀백·더블DM vs 윙백·공미',
       d['l532D'] == 'ST2 · CM · DM2 · CB3 · LB · RB' and d['l532W'] == 'ST2 · AM · CM · DM · CB3 · LWB · RWB',
       [d['l532D'], d['l532W']])
    ok('form · 4-1-4-1 더블 피벗 vs 윙백·2AM',
       d['l4141D'] == 'ST · AM · CM2 · DM2 · CB2 · LB · RB' and d['l4141W'] == 'ST · AM2 · CM2 · DM · CB2 · LWB · RWB',
       [d['l4141D'], d['l4141W']])
    ok('form · 4-2-4 더블DM vs 윙백·CF',
       d['l424D'] == 'ST2 · LWF · RWF · DM2 · CB2 · LB · RB' and d['l424W'] == 'ST · CF · LWF · RWF · CM2 · CB2 · LWB · RWB',
       [d['l424D'], d['l424W']])
    # 감독 배치
    ok('form · 50명 전원이 유효한 변형 주 포메이션 + 두 번째 포메이션', d['mgrBad'] == [], d['mgrBad'])
    ok('form · 50명 전원이 세분화 변형(-D/-W)을 주 포메이션으로 갖는다', d['mgrOnVariant'] == 50, d['mgrOnVariant'])
    ok('form · 14가족 모두 감독이 최소 1명씩 대표', all(x['f'] in d['perFamMgr'] for x in d['fams']),
       [(x['f'], d['perFamMgr'].get(x['f'], 0)) for x in d['fams']])
    # UI — 마이팀 포메이션 카드
    pg.evaluate("() => DS.game.setTab('squad')")
    time.sleep(0.4)
    pg.evaluate("() => { DS.game.act('formation', Object.assign(document.createElement('div'), { getAttribute: function(){ return '4-4-2D'; } })); }")
    time.sleep(0.5)
    ui = get(pg, """(() => { const box = document.getElementById('screen-squad');
        const fam = [...box.querySelectorAll('.fchip.fam')].map(e => e.textContent.trim());
        const vars = [...box.querySelectorAll('.fchip.var')].map(e => e.textContent.replace(/\\s+/g, ' ').trim());
        const line = (box.querySelector('.fln') || {}).textContent || '';
        const tokens = box.querySelectorAll('.tok').length;
        const over = box.scrollWidth > box.clientWidth + 1;
        const right = box.querySelector('.sq-right');
        return { fam: fam.length, vars: vars, line: line, cur: DS.game.state().formation, tokens: tokens, over: over,
                 hasLineupChips: vars.filter(v => /ST2|ST ·/.test(v)).length }; })()""")
    print('   squad form UI — ' + json.dumps(ui, ensure_ascii=False)[:400])
    ok('form · 마이팀에 가족 칩 8개', ui['fam'] == 8, ui['fam'])
    ok('form · 선택한 4-4-2 변형 3칩(원형·수비형·공격형)에 11명 구성 표기', len(ui['vars']) >= 3 and ui['hasLineupChips'] >= 2, ui['vars'])
    ok('form · 현재 포메이션 4-4-2D 적용 · 11명 구성 줄 표시', ui['cur'] == '4-4-2D' and 'ST2 · CM2 · DM2 · CB2 · LB · RB' in ui['line'], ui['line'])
    ok('form · 전술판 토큰 11명 · 가로 넘침 0', ui['tokens'] == 11 and ui['over'] is False, [ui['tokens'], ui['over']])
    shot(pg, f'{TAG}-form-442d')
    # 공격형 변형으로 바꾼다
    pg.evaluate("() => { DS.game.act('formation', Object.assign(document.createElement('div'), { getAttribute: function(){ return '4-4-2W'; } })); }")
    time.sleep(0.5)
    ui2 = get(pg, """(() => { const box = document.getElementById('screen-squad');
        const S = DS.game.state();
        const line = (box.querySelector('.fln') || {}).textContent || '';
        const slots = DS.FORMATIONS[S.formation].slots.map(x => x.pos);
        const toks = [...box.querySelectorAll('.tok')].map(e => e.getAttribute('data-slot'));
        return { cur: S.formation, line: line, slots: slots, toks: toks.length,
                 over: box.scrollWidth > box.clientWidth + 1 }; })()""")
    ok('form · 4-4-2W 적용 시 전술판 자리 배치가 LWB·RWB 로 바뀐다',
       ui2['cur'] == '4-4-2W' and 'LWB' in ui2['slots'] and 'RWB' in ui2['slots'] and 'LB' not in ui2['slots']
       and 'ST2 · AM2 · DM2 · CB2 · LWB · RWB' in ui2['line'] and ui2['toks'] == 11,
       [ui2['cur'], ui2['line'], ui2['slots']])
    ok('form · 변형 전환 넘침 0', ui2['over'] is False, ui2['over'])
    shot(pg, f'{TAG}-form-442w')
    # 감독실 — 구성·특화 표시
    pg.evaluate("() => DS.game.managerRoom()")
    time.sleep(0.5)
    mr = get(pg, """(() => { const mo = document.getElementById('modal');
        const t = (mo.querySelector('.mhero') || {}).textContent || '';
        return { form: t.indexOf('11명 구성') >= 0, lineup: /ST2|ST ·/.test(t), over: mo.scrollWidth > mo.clientWidth + 1,
                 html: t.replace(/\\s+/g, ' ').slice(0, 180) }; })()""")
    ok('form · 감독실에 고유 포메이션 11명 구성 표기', mr['form'] and mr['lineup'], mr['html'])
    ok('form · 감독실 넘침 0', mr['over'] is False, mr['over'])
    scroll_to(pg, '.axbox', 10)
    shot(pg, f'{TAG}-mgrroom-formation')
    pg.evaluate("() => DS.game.closeModal()")

# ─────────────────────────────  ⑨ 화면 크기  ─────────────────────────────
def run_layout(pg):
    for w, h, name in [(844, 390, '844x390'), (915, 412, '915x412')]:
        pg.set_viewport_size({'width': w, 'height': h})
        fresh(pg)
        pg.evaluate("() => { DS.game.setTab('home'); }")
        time.sleep(0.4)
        h1 = no_overflow(pg)
        ok(f'layout · {name} 홈 넘침 0', h1['over'] is False, h1)
        pg.evaluate("() => DS.game.managerRoom()")
        time.sleep(0.4)
        mm = get(pg, """(() => { const mo = document.getElementById('modal');
            const cards = [...mo.querySelectorAll('.axcard')].map(e => Math.round(e.getBoundingClientRect().height));
            return { over: mo.scrollWidth > mo.clientWidth + 1, cards: cards,
                     oneRow: (() => { const rs = [...mo.querySelectorAll('.axcard')].map(e => Math.round(e.getBoundingClientRect().top)); return new Set(rs).size; })() }; })()""")
        ok(f'layout · {name} 감독실 3축 카드 한 줄 · 넘침 0', mm['over'] is False and mm['oneRow'] == 1, mm)
        pg.evaluate("() => DS.game.closeModal()")
        pg.evaluate("() => { DS.game.setTab('club'); DS.game.viewClub('record'); }")
        time.sleep(0.4)
        c1 = no_overflow(pg)
        ok(f'layout · {name} 기록실 넘침 0', c1['over'] is False, c1)
        shot(pg, f'{TAG}-layout-{name}')
    pg.set_viewport_size({'width': 390, 'height': 844})
    goto(pg)
    time.sleep(0.5)
    rot = pg.evaluate("() => { const r = document.getElementById('rotate'); return r ? getComputedStyle(r).display : 'none'; }")
    ok('layout · 390×844 세로는 회전 안내', rot not in ('none', ''), rot)
    shot(pg, f'{TAG}-rotate')
    pg.set_viewport_size({'width': 844, 'height': 390})


# ─────────────────────────────  ⑩ 밸런스  ─────────────────────────────
BAL_JS = """(n) => {
  const G = DS.game, M = DS.Match;
  let h = 0, a = 0, sh = { home: 0, away: 0 }, cnt = 0, zero = 0;
  for (let i = 0; i < n; i++) {
    const q = G.qaCfg('league'); if (!q) { break; }
    if (M.running) { M.stop(); }
    M.start(q.cfg);
    const r = M.qaSim(); if (!r) { break; }
    h += r.home; a += r.away;
    if (!r.home && !r.away) { zero++; }
    sh.home += (r.shots || {}).home || 0; sh.away += (r.shots || {}).away || 0;
    cnt++;
    if (M.running) { M.stop(); }
  }
  const d = v => Math.round(v / Math.max(1, cnt) * 100) / 100;
  return { n: cnt, total: d(h + a), zero: zero, shots: { home: d(sh.home), away: d(sh.away) },
           poss: null };
}"""


def run_balance(pg):
    fresh(pg)
    open_match(pg, back_home=False)
    r = pg.evaluate(BAL_JS, 12)
    print('   balance — ' + json.dumps(r, ensure_ascii=False))
    ok('balance · 12경기 완주', r['n'] == 12, r['n'])
    ok('balance · 경기당 합계 골 1.4~3.2 (v59 대역 유지)', 1.4 <= r['total'] <= 3.2, r['total'])
    ok('balance · 0:0 경기 3/12 이하', r['zero'] <= 3, r['zero'])
    ok('balance · 슈팅 경기당 8개 이상', (r['shots']['home'] + r['shots']['away']) >= 8, r['shots'])
    pg.evaluate("() => { const b = document.querySelector('#screen-home [data-act=\\\"kickoff\\\"]'); if (b) { b.click(); } }")
    time.sleep(1.6)
    shot(pg, f'{TAG}-match')
    pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } }")


# ─────────────────────────────  ⑪ 라이브  ─────────────────────────────
def run_live(pg):
    for rel in PAGES:
        try:
            a, b = md5_local(rel), md5_live(BASE, rel)
            ok('live · md5 ' + rel, a == b, a[:8] + ' / ' + b[:8])
        except Exception as e:
            ok('live · md5 ' + rel, False, str(e)[:80])
    goto(pg)
    ok('live · URL v=60&b=62', 'v=60&b=62' in pg.url, pg.url)
    pg.evaluate('localStorage.clear()')
    goto(pg)
    pg.evaluate("() => { const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 }; DS.game.save(); DS.game.renderAll(); }")
    t = get(pg, """(() => ({ title: document.title,
        n: DS.MANAGERS.length,
        sums: [...new Set(DS.MANAGERS.map(m => m.traits.reduce((a, t) => a + t.v, 0)))],
        axes: (() => { const ax = DS.mgrAxes(DS.managerOf('m03')); return ax.press + '/' + ax.route + '/' + ax.shape; })(),
        line: DS.mgrAxisLine(DS.managerOf('m29')),
        cwc: DS.CWC_CLUBS.length, rules: DS.SEASON_RULES.length,
        v60: !!DS.game.v60(), ct: DS.game.v60().contract }))()""")
    ok('live · v60 타이틀', 'v60' in t['title'], t['title'])
    ok('live · 감독 50명 · 특기 총합 6 동일', t['n'] == 50 and t['sums'] == [6], [t['n'], t['sums']])
    ok('live · 3축 로드(압박/루트/대형)', t['axes'] == 'press/wing/high', t['axes'])
    ok('live · 클럽 월드컵 8팀 · 특수 룰 3종', t['cwc'] == 8 and t['rules'] == 3, [t['cwc'], t['rules']])
    ok('live · 3년 계약 로드', bool(t['ct']) and t['ct']['end'] >= t['ct']['start'], t['ct'])
    fm = get(pg, """(() => ({ total: Object.keys(DS.FORMATIONS).length,
        variants: Object.keys(DS.FORMATIONS).filter(k => DS.FORMATIONS[k].variant).length,
        m442d: DS.formationLineup('4-4-2D'), m442w: DS.formationLineup('4-4-2W'),
        mgrVar: DS.MANAGERS.filter(m => DS.FORMATIONS[m.formation].variant).length,
        fams: Object.keys(DS.FORMATIONS).reduce((a, k) => { a[DS.familyOf(k)] = 1; return a; }, {}) }))()""")
    ok('live · 포메이션 42종(가족 14) · 변형 28종', fm['total'] == 42 and fm['variants'] == 28 and len(fm['fams']) == 14, fm['total'])
    ok('live · 4-4-2D/W 11명 구성 라이브 일치',
       fm['m442d'] == 'ST2 · CM2 · DM2 · CB2 · LB · RB' and fm['m442w'] == 'ST2 · AM2 · DM2 · CB2 · LWB · RWB',
       [fm['m442d'], fm['m442w']])
    ok('live · 감독 50명 전원 변형 포메이션 배치', fm['mgrVar'] == 50, fm['mgrVar'])
    pg.evaluate("() => { const S = DS.game.state(); S.formation = '4-4-2W'; DS.game.save(); DS.game.setTab('squad'); DS.game.renderAll(); }")
    time.sleep(0.6)
    ui = get(pg, """(() => { const box = document.getElementById('screen-squad');
        return { fam: box.querySelectorAll('.fchip.fam').length, vars: box.querySelectorAll('.fchip.var').length,
                 line: (box.querySelector('.fln') || {}).textContent || '' }; })()""")
    ok('live · 마이팀 가족 칩 8 · 변형 칩 3 · 구성 줄', ui['fam'] == 8 and ui['vars'] == 3 and 'LWB' in ui['line'], ui)
    shot(pg, f'{TAG}-form')
    pg.evaluate("() => DS.game.managerRoom()")
    time.sleep(0.5)
    mm = get(pg, """(() => { const mo = document.getElementById('modal');
        return { cards: mo.querySelectorAll('.axcard').length, eq: (mo.querySelector('.axeq')||{}).textContent || '' }; })()""")
    ok('live · 감독실 3축 카드 · 동등 안내', mm['cards'] == 3 and '동등' in mm['eq'], mm)
    shot(pg, f'{TAG}-mgrroom')
    pg.evaluate("() => DS.game.closeModal()")
    pg.evaluate("() => { DS.game.setTab('club'); DS.game.viewClub('record'); }")
    time.sleep(0.5)
    ok('live · 기록실 렌더', pg.evaluate("() => (document.getElementById('screen-club').textContent || '').indexOf('100시즌 기록실') >= 0"), True)
    shot(pg, f'{TAG}-record')
    ok('live · 콘솔 에러 0', len(ERRS) == 0, ERRS[:3])


SECTIONS = {'axes': run_axes, 'ui': run_ui, 'formation': run_formation, 'engine': run_engine, 'season': run_season, 'cwc': run_cwc,
            'legacy': run_legacy, 'contract': run_contract, 'record': run_record, 'layout': run_layout,
            'balance': run_balance, 'live': run_live}


def main():
    try:
        with sync_playwright() as pw:
            b = pw.chromium.launch(args=['--no-sandbox'])
            ctx = b.new_context(viewport={'width': 844, 'height': 390})
            pg = ctx.new_page()

            def on_err(e):
                ERRS.append('pageerror: ' + str(e))

            def on_con(m):
                if m.type == 'error':
                    ERRS.append('console.error: ' + m.text)

            pg.on('pageerror', on_err)
            pg.on('console', on_con)
            names = [k for k in SECTIONS.keys() if k != 'live'] if MODE == 'all' else [x.strip() for x in MODE.split(',')]
            for nm in names:
                fn = SECTIONS.get(nm)
                if not fn:
                    print('?? unknown section', nm)
                    continue
                print('\n── ' + nm + ' ──')
                fn(pg)
            ok('전체 · 콘솔/페이지 에러 0', len(ERRS) == 0, ERRS[:6])
            b.close()
    finally:
        if srv:
            srv.terminate()
    bad = [r for r in RESULTS if not r[0]]
    print('\n=== ' + str(len(RESULTS) - len(bad)) + '/' + str(len(RESULTS)) + ' PASS ===')
    for r in bad:
        print('FAIL', r[1], '—', r[2])
    sys.exit(1 if bad else 0)


main()
