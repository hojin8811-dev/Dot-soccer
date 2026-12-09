#!/usr/bin/env python3
"""v140 검수 — 경량화 은닉(사기·멘토링 / 전술 연구소 / 각성) · 등급별 잠재 고정(69/79/89/100) ·
리그별 AI 실제 전력 통일(2부 70~79 · 1부 80~89 · 최상위 1~2팀 89~91) · 7개 언어 문구.

  python3 scripts/v140_check.py            # 로컬(127.0.0.1:9140, 저장소 루트 서빙)
  python3 scripts/v140_check.py live       # 라이브(hojin8811-dev.github.io/Dot-soccer)
  DS_ONLY=ver,pot python3 scripts/v140_check.py   # 절 단위 실행

캡처: browser/v140/ (저장소에 커밋하지 않는다)
"""
import os, sys, re, json, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE = len(sys.argv) > 1 and sys.argv[1] == 'live'
PORT = int(os.environ.get('DS_PORT', '9140'))
SHOTS = os.path.join(REPO, 'browser', 'v140')
os.makedirs(SHOTS, exist_ok=True)
Q = '?v=140&b=154&notitle=1&noopening=1'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
RES, ERRS, ONLY = [], [], os.environ.get('DS_ONLY', '')


def ck(ok, name, detail=''):
    RES.append((name, bool(ok), str(detail)))
    print(('PASS ' if ok else 'FAIL ') + str(name) + (('  [' + str(detail)[:220] + ']') if detail != '' else ''), flush=True)


def rd(rel):
    return open(os.path.join(REPO, rel), encoding='utf-8').read()


def hook(pg):
    def _c(m):
        if m.type != 'error':
            return
        t = m.text[:200]
        if 'Failed to load resource' in t and ('404' in t or '503' in t):
            return
        ERRS.append('console: ' + t)
    pg.on('console', _c)
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:240]))


def boot(pg, w=844, h=390, lang='ko', save=None):
    url = BASE + Q + '&lang=' + lang
    pg.goto(url)
    pg.wait_for_timeout(1100)
    for _ in range(4):
        pg.evaluate("() => { var b = document.querySelector('[data-act=\"secclose\"]') || document.querySelector('#m-sec .sc-btn'); if (b) b.click(); }")
        pg.wait_for_timeout(120)
    pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
    pg.wait_for_timeout(200)


def tap(pg, sel, wait=280):
    ok = pg.evaluate("""(s) => { var e = document.querySelector(s); if (e) { e.click(); return true; } return false; }""", sel)
    pg.wait_for_timeout(wait)
    return ok


def text(pg, sel='body'):
    return pg.evaluate("""(s) => { var e = document.querySelector(s); return e ? (e.innerText || '') : ''; }""", sel)


HIDDEN_WORDS = ['라커룸 이벤트', '플레잉 코치', '1:1 멘토링', '멘토링', '전술 연구소', '훈련 교본', '전술 조각',
                '각성 코어', '한계 돌파', '패시브', 'AWAKEN', '라커룸 분위기', '팀 사기', '각성 +', '각성(한계', '교본', '조각']


def leaks(t, extra=None):
    hit = [w for w in HIDDEN_WORDS if w in t]
    if extra:
        hit += [w for w in extra if w in t]
    return hit


def overflow(pg):
    return pg.evaluate("""() => {
      var d = document.documentElement;
      var over = Math.max(0, (document.body.scrollWidth || 0) - window.innerWidth);
      var bad = [];
      [].forEach.call(document.querySelectorAll('.screen.on, #modal.on .sheet, #modal.on .sheet *'), function (e) {
        if (!e.getBoundingClientRect) { return; }
        var r = e.getBoundingClientRect();
        if (r.width > 0 && (r.right > window.innerWidth + 2 || r.left < -2)) { bad.push((e.className || e.tagName) + ':' + Math.round(r.left) + '~' + Math.round(r.right)); }
      });
      return { over: over, bad: bad.slice(0, 4) };
    }""")


# ── [ver] ────────────────────────────────────────────────
def check_ver(pg):
    print('\n== ver: 버전·캐시·문서 ==', flush=True)
    idx = rd('index.html'); sw = rd('sw.js'); mf = rd('manifest.webmanifest')
    ck('?v=140&b=154' in idx, 'index.html ?v=140&b=154')
    ck('dot-soccer-v140-20261209-1' in sw, 'sw 캐시 이름 v140')
    ck('?v=140&b=154' in mf, 'manifest start_url v140')
    ck('v=140' in idx and idx.count('v140-en.js') == 1, 'v140 사전 6종 로드')
    for l in ['en', 'ja', 'zhtw', 'vi', 'es', 'pt']:
        ck(os.path.exists(os.path.join(REPO, 'js', 'i18n', 'v140-%s.js' % l)), 'js/i18n/v140-%s.js 존재' % l)
    t = rd('js/i18n.js')
    ck(t.count('v140') == 7, 'TITLES 7개 언어 v140', t.count('v140'))
    boot(pg)
    v = pg.evaluate("""() => ({ sw: !!navigator.serviceWorker, feat: DS.FEATURES,
      pot: DS.POT_RANGE, title: document.title.slice(0, 40) })""")
    ck(v['feat'] == {'morale': False, 'tacticsLab': False, 'awakening': False}, 'DS.FEATURES 3종 off', v['feat'])
    ck(v['pot']['legend'] == [100, 100], 'POT_RANGE legend 100', v['pot'])
    ck('v140' in v['title'], '화면 제목 v140', v['title'])


# ── [hide] ───────────────────────────────────────────────
def check_hide(pg):
    print('\n== hide: 감춘 3종이 화면에 없다 ==', flush=True)
    boot(pg)
    screens = []
    screens.append(('lobby', text(pg)))
    for tab in ['squad', 'club', 'shop', 'smatch', 'home']:
        tap(pg, '[data-act="tab"][data-tab="%s"]' % tab, 420)
        screens.append((tab, text(pg)))
        o = overflow(pg)
        ck(o['over'] == 0 and not o['bad'], 'hide[%s] 가로 넘침 0' % tab, o)
        pg.screenshot(path=os.path.join(SHOTS, 'v140-%s-844x390.png' % tab))
    tap(pg, '[data-act="tab"][data-tab="club"]', 420)
    hub = text(pg)
    ck('전술 연구소' not in hub, 'hide[클럽 허브] 전술 연구소 건물 없음(감독실)', hub[:60].replace('\n', ' '))
    ck('플레잉 코치' not in hub, 'hide[클럽 허브] 플레잉 코치 문구 없음')
    pg.screenshot(path=os.path.join(SHOTS, 'v140-club-hub-844x390.png'))
    for key in ['tactics', 'training', 'medical', 'youth', 'office', 'hof']:
        tap(pg, '[data-hub="club:%s"]' % key, 420)
        body = text(pg, '#modal')
        hit = leaks(body)
        ck(not hit, 'hide[클럽>%s] 감춘 시스템 글자 0' % key, hit)
        o = overflow(pg)
        ck(o['over'] == 0 and not o['bad'], 'hide[클럽>%s] 넘침 0' % key, o)
        pg.screenshot(path=os.path.join(SHOTS, 'v140-club-%s-844x390.png' % key))
        tap(pg, '#modal [data-act="closemodal"]', 240)
    # 백과 6탭
    tap(pg, '[data-act="guidesheet"]', 300)
    tap(pg, '[data-act="guidebook"]', 420)
    for k in ['grow', 'trait', 'tactic', 'club', 'tour', 'youth']:
        tap(pg, '[data-act="gbtab"][data-t="%s"]' % k, 260)
        body = text(pg, '#modal')
        hit = leaks(body, ['68~78', '75~84', '82~88', '88~94'])
        ck(not hit, 'hide[백과 %s] 감춘 시스템·옛 잠재 구간 0' % k, hit)
        if k == 'grow':
            ck('69' in body and '79' in body and '89' in body and '100' in body, 'hide[백과 grow] 잠재 69/79/89/100 표기')
    pg.screenshot(path=os.path.join(SHOTS, 'v140-book-844x390.png'))
    tap(pg, '#modal [data-act="closemodal"]', 240)
    # 마이팀 · 선수 상세
    tap(pg, '[data-act="tab"][data-tab="squad"]', 420)
    tap(pg, '[data-act="starter"]', 420)
    body = text(pg, '#modal')
    hit = leaks(body)
    ck(not hit, 'hide[선수 상세] 감춘 시스템 글자 0', hit)
    ck('노련미' in body or '능력치' in body, 'hide[선수 상세] 정상 렌더', len(body))
    pg.screenshot(path=os.path.join(SHOTS, 'v140-player-844x390.png'))
    tap(pg, '#modal [data-act="closemodal"]', 240)
    # 이적시장
    tap(pg, '[data-act="tab"][data-tab="shop"]', 500)
    body = text(pg, '#screen-shop')
    hit = leaks(body)
    ck(not hit, 'hide[이적시장] 감춘 시스템 글자 0', hit)
    for key in ['nego', 'scout', 'out']:
        tap(pg, '[data-hub="shop:%s"]' % key, 420)
        hit = leaks(text(pg, '#modal'))
        ck(not hit, 'hide[이적시장>%s] 감춘 시스템 글자 0' % key, hit)
        pg.screenshot(path=os.path.join(SHOTS, 'v140-shop-%s-844x390.png' % key))
        tap(pg, '#modal [data-act="closemodal"]', 240)
    # 740×360
    pg.set_viewport_size({'width': 740, 'height': 360})
    boot(pg)
    for tab in ['squad', 'club']:
        tap(pg, '[data-act="tab"][data-tab="%s"]' % tab, 420)
        o = overflow(pg)
        ck(o['over'] == 0 and not o['bad'], 'hide[740x360 %s] 넘침 0' % tab, o)
    pg.screenshot(path=os.path.join(SHOTS, 'v140-club-740x360.png'))
    pg.set_viewport_size({'width': 844, 'height': 390})


# ── [pot] ────────────────────────────────────────────────
def check_pot(pg):
    print('\n== pot: 등급별 잠재 고정 ==', flush=True)
    boot(pg)
    r = pg.evaluate("() => DS.game.v140.pot()")
    ck(r['dong']['pot'] == 69 and r['eun']['pot'] == 79 and r['geum']['pot'] == 89 and r['legend']['pot'] == 100,
       '생성 경로 잠재 69/79/89/100', {k: (r[k]['pot']) for k in ['dong', 'eun', 'geum', 'legend']})
    ck(r['fixed'] == {'dong': 69, 'eun': 79, 'geum': 89, 'legend': 100}, 'DS.POT_FIXED', r['fixed'])
    ck(set(r['youthRoll'].keys()) <= {'eun', 'geum', 'legend'}, '유소년 등급 분포(동 0%)', list(r['youthRoll'].keys()))
    bad = []
    for rar, m in r['youthRoll'].items():
        want = {'eun': '79', 'geum': '89', 'legend': '100', 'dong': '69'}[rar]
        for k in m:
            if k != want:
                bad.append(rar + ':' + k)
    ck(not bad, '유소년 잠재 = 등급 고정값', bad)
    # 상한 100 허용 · 각성 데이터가 있어도 크래시 없음(감춤)
    s = pg.evaluate("""() => {
      var p = DS.makePlayer({ pos: 'ST', rarity: 'legend' });
      p.pot = 100; p.awaken = 3;
      return { pot: DS.potOf(p), rating: DS.ratingOf(p) };
    }""")
    ck(s['pot'] == 100, 'potOf 상한 100(99 → 100)', s)
    # 옛 세이브: 등급 구간값(동 72 · 은 84 · 금 86 · 레전드 91)을 고정값으로 정리
    m = pg.evaluate("""() => {
      var S = DS.game.state();
      S.squad[0].rarity = 'dong'; S.squad[0].pot = 72; S.squad[0].s = 3; S.squad[0].t = 3; S.squad[0].p = 3;
      S.squad[1].rarity = 'eun'; S.squad[1].pot = 84; S.squad[1].s = 4; S.squad[1].t = 4; S.squad[1].p = 4;
      S.squad[2].rarity = 'geum'; S.squad[2].pot = 86; S.squad[2].s = 5; S.squad[2].t = 5; S.squad[2].p = 5;
      S.squad[3].rarity = 'legend'; S.squad[3].pot = 91; S.squad[3].s = 6; S.squad[3].t = 6; S.squad[3].p = 6;
      DS.game.save();
      return S.squad.slice(0, 4).map(function (p) { return p.rarity + ':' + p.pot; });
    }""")
    before = m[:]
    pg.reload()
    pg.wait_for_timeout(1300)
    after = pg.evaluate("() => DS.game.state().squad.slice(0, 4).map(function (p) { return p.rarity + ':' + p.pot; })")
    fix = ['dong:69', 'eun:79', 'geum:89', 'legend:100']
    ck(after[:4] == fix, '옛 세이브 잠재 → 고정값 정리', {'before': before, 'after': after})


# ── [ai] ─────────────────────────────────────────────────
def check_ai(pg):
    print('\n== ai: 리그별 실제 전력 ==', flush=True)
    boot(pg)
    r = pg.evaluate("() => DS.game.v140.ai()")
    mine = r['mine']
    ck(70 <= min(r['d2']) and max(r['d2']) <= 79, '2부 표시 전력 70~79', [min(r['d2']), max(r['d2']), len(r['d2'])])
    ck(80 <= min(r['d1']) and max(r['d1']) <= 91, '1부 표시 전력 80~89(+최상위 91)', [min(r['d1']), max(r['d1']), len(r['d1'])])
    top2 = sorted(r['d1'], reverse=True)[:2]
    ck(all(89 <= v <= 91 for v in top2), '1부 최상위 1~2팀 89~91', top2)
    p2 = [x['pow'] for x in r['rows'] if x['div'] == 2]
    p1 = [x['pow'] for x in r['rows'] if x['div'] == 1]
    ck(69.6 <= min(p2) and max(p2) <= 79.5, '2부 경기 엔진 전력 70~79(반올림)', [min(p2), max(p2)])
    ck(79.5 <= min(p1) and max(p1) <= 91.5, '1부 경기 엔진 전력 80~89(+91)(반올림)', [min(p1), max(p1)])
    gaps = [abs(x['eff'] - x['pow']) for x in r['rows']]
    ck(max(gaps) <= 1.3, '표시 전력 ≈ 엔진 전력(차 ≤ 1.3)', round(max(gaps), 2))
    ck(mine <= 80, '우리 초기 전력 75 수준(2부)', mine)
    # 성장 8단계 — 부별 상한 유지
    g = pg.evaluate("() => DS.game.v140.grow(8)")
    ck(all(x['d2max'] <= 79 for x in g), '성장 8회 뒤에도 2부 최대 79', [x['d2max'] for x in g])
    ck(all(x['d1max'] <= 91 for x in g), '성장 8회 뒤에도 1부 최대 91', [x['d1max'] for x in g])
    ck(all(x['d1min'] >= 80 for x in g), '성장 뒤 1부 최소 80', [x['d1min'] for x in g])
    # 승격·강등
    up = pg.evaluate("() => DS.game.v140.move('sancheon', 1)")
    down = pg.evaluate("() => DS.game.v140.move('hwangto', 2)")
    ck(80 <= up['eff'] <= 91, '2부 최약체 승격 → 1부 범위(80~91)', up)
    ck(70 <= down['eff'] <= 79, '1부 구단 강등 → 2부 범위(70~79)', down)
    ck(72 <= down['strength'] <= 71.01 or down['strength'] <= 71, '강등 뒤 strength ≤ 71(2부 상한)', down)


# ── [season] ─────────────────────────────────────────────
def check_season(pg):
    print('\n== season: 라운드 진행 · 시즌 전환 · AI 범위 ==', flush=True)
    boot(pg)
    r0 = pg.evaluate("() => DS.game.state().round")
    for i in range(3):
        pg.evaluate("() => { DS.game.admin.set(true); DS.game.admin.skip(); }")
        for _ in range(30):
            pg.wait_for_timeout(300)
            if not pg.evaluate("() => !!(DS.Match && DS.Match.running)"):
                break
        pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
        pg.wait_for_timeout(300)
    ck(pg.evaluate("() => DS.game.state().round") == r0 + 3, '리그 3라운드 진행', '%d → %d' % (r0, pg.evaluate("() => DS.game.state().round")))
    out = pg.evaluate("""() => {
      var S = DS.game.state();
      S.seasonOver = true; S.seasonReview = null;
      var ok = false, err = null;
      try { ok = DS.game.newSeason(); } catch (e) { err = String(e); }
      var a = DS.game.v140.ai();
      return { ok: ok, err: err, season: S.season, div: S.division, round: S.round,
        d1: [Math.min.apply(null, a.d1), Math.max.apply(null, a.d1)],
        d2: [Math.min.apply(null, a.d2), Math.max.apply(null, a.d2)] };
    }""")
    ck(out['err'] is None and out['season'] >= 2, '시즌 전환 예외 없음', out)
    ck(70 <= out['d2'][0] and out['d2'][1] <= 79, '시즌 전환 뒤 2부 70~79 유지', out['d2'])
    ck(80 <= out['d1'][0] and out['d1'][1] <= 91, '시즌 전환 뒤 1부 80~91 유지', out['d1'])
    hit = pg.evaluate("() => DS.game.v140.hidden()")
    ck(hit['hit'] == [], '시즌 전환 뒤에도 감춘 시스템 노출 0', hit)


# ── [keep] ───────────────────────────────────────────────
def check_keep(pg):
    print('\n== keep: 유지 항목 ==', flush=True)
    boot(pg)
    r = pg.evaluate("""() => ({
      fire: (DS.V107 && DS.V107.FIRE) ? Object.keys(DS.V107.FIRE).length : 0,
      emb: (DS.V107 && DS.V107.EMB) ? Object.keys(DS.V107.EMB).length : 0,
      ticket: (DS.IAP && DS.IAP.productsOf) ? DS.IAP.productsOf('pass').filter(function (p) { return p.price === 990; }).map(function (p) { return p.name; }) : [],
      locks: (DS.LOCKER || []).length,
      mu: (DS.V109 && DS.V109.MATCHUP) ? Object.keys(DS.V109.MATCHUP).length : 0,
      synergies: (DS.SYNERGY || DS.SYN || []).length,
      roles: (DS.ROLES ? Object.keys(DS.ROLES).length : (DS.ROLE_LIST ? DS.ROLE_LIST.length : 0)),
      smatch: !!document.getElementById('screen-smatch')
    })""")
    ck(r['fire'] == 5, '폭죽 스킨 5종', r['fire'])
    ck(r['emb'] >= 1, '엠블럼 스킨', r['emb'])
    ck(any('성향 변경권' in (x or '') for x in r['ticket']), '990원 성향 변경권 상품', r['ticket'])
    ck(r['locks'] == 7, '7종 성향', r['locks'])
    tap(pg, '[data-act="tab"][data-tab="club"]', 400)
    tap(pg, '[data-hub="club:tactics"]', 400)
    body = text(pg, '#modal')
    ck('감독실' in body and ('스킬트리' in body or '숙련도' in body), '감독실(스킬트리·숙련도) 유지', body[:50].replace('\n', ' '))
    ck('MP' in body, 'MP 교환 유지', '')
    tap(pg, '#modal [data-act="closemodal"]', 240)
    tap(pg, '[data-act="tab"][data-tab="smatch"]', 500)
    body = text(pg, '#screen-smatch')
    ck('S매치' in body or 'S1' in body, 'S매치 모드 유지', body[:40].replace('\n', ' '))
    tap(pg, '[data-act="tab"][data-tab="squad"]', 500)
    body = text(pg, '#screen-squad')
    ck('성향' in body or '시너지' in body, '마이팀 성향/시너지 표시 유지', '')


# ── [match] ──────────────────────────────────────────────
def check_match(pg):
    print('\n== match: 한 경기 완주 · 보상 문구 ==', flush=True)
    boot(pg)
    pg.evaluate("() => { DS.game.admin.set(true); DS.game.admin.skip(); }")
    st = None
    for _ in range(40):
        pg.wait_for_timeout(400)
        st = pg.evaluate("() => { var S = DS.game.state(); return { run: !!(DS.Match && DS.Match.running), res: !!S.lastResult, round: S.round }; }")
        if not st['run'] and st['res']:
            break
    ck(bool(st and st['res']), '리그 1경기 완주(결과 있음)', st)
    pg.wait_for_timeout(900)
    body = text(pg, '#modal')
    hit = leaks(body)
    ck(not hit, 'match[결과서] 감춘 시스템 보상 문구 0', hit)
    pg.screenshot(path=os.path.join(SHOTS, 'v140-result-844x390.png'))
    pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
    pg.wait_for_timeout(1200)
    o = overflow(pg)
    ck(o['over'] == 0, 'match[결과 뒤] 가로 넘침 0', o)
    # 옛 세이브 호환 — 감춘 시스템 데이터가 남아 있어도 열리고 숨는다
    m = pg.evaluate("""() => {
      var S = DS.game.state();
      S.v42.mentor = { mId: S.squad[0].id, pId: S.squad[1].id, start: 0, rounds: 4, transferKind: 'lock', lock: 'fight' };
      S.v42.items.book = 12; S.v42.items.shard = 7; S.v42.items.core = 3;
      S.events = { lastRound: 0, pending: 'clash', log: [], auto: -1 };
      S.squad[2].awaken = 2; S.squad[2].pass = [{ k: 'pass_a', lv: 2 }, null];
      DS.game.save();
      return { mentor: S.v42.mentor.mId, book: S.v42.items.book, awaken: S.squad[2].awaken };
    }""")
    pg.reload()
    pg.wait_for_timeout(1500)
    after = pg.evaluate("""() => { var S = DS.game.state(); return {
      mentor: S.v42.mentor ? S.v42.mentor.mId : null, book: S.v42.items.book, shard: S.v42.items.shard,
      core: S.v42.items.core, awaken: S.squad[2].awaken, pending: S.events.pending,
      hidden: DS.game.v140.hidden() }; }""")
    ck(after['mentor'] == m['mentor'] and after['book'] == 12 and after['core'] == 3, '옛 세이브 데이터 보존(삭제 없음)', after)
    ck(after['hidden']['hit'] == [], '옛 세이브를 열어도 감춘 시스템 노출 0', after['hidden'])
    pg.screenshot(path=os.path.join(SHOTS, 'v140-old-save-844x390.png'))


# ── [i18n] ───────────────────────────────────────────────
KEYS = [
    '성장·잠재',
    'OVR은 출전·훈련으로 자라고 잠재력(POT)에서 멈춥니다. 잠재는 등급이 정하는 고정값 — 같은 등급이면 누구나 그 수치까지 자랍니다. 33세부터는 세대교체를 준비하세요.',
    '잠재는 랜덤 구간이 아니라 등급 고정값입니다(동 69·은 79·금 89·레전드 100). 같은 등급이면 뽑기 운과 상관없이 누구나 그 수치까지 자랍니다.',
    '등급이 잠재 고정값과 완숙 나이를 정한다',
    '감독실·스폰서와 아카데미를 확인한다',
]


def check_i18n(pg):
    print('\n== i18n: 7개 언어 문구 ==', flush=True)
    for lang in ['en', 'ja', 'zh-TW', 'vi', 'es', 'pt']:
        boot(pg, lang=lang)
        miss = pg.evaluate("""(keys) => { var out = []; var d = DS.I18N.DICT[DS.I18N.lang] || {};
          keys.forEach(function (k) { if (d[k] == null) { out.push(k.slice(0, 24)); } }); return out; }""", KEYS)
        ck(not miss, 'i18n[%s] v140 새 문구 번역 있음' % lang, miss)
        pg.evaluate("() => { DS.I18N.misses = {}; }")
        tap(pg, '[data-act="guidesheet"]', 260)
        tap(pg, '[data-act="guidebook"]', 420)
        body = text(pg, '#modal')
        hangul = len(re.findall(r'[\uac00-\ud7a3]', body))
        ck(hangul == 0, 'i18n[%s] 백과(grow) 한글 0자' % lang, hangul)
        pg.screenshot(path=os.path.join(SHOTS, 'v140-i18n-%s.png' % lang))
        tap(pg, '#modal [data-act="closemodal"]', 200)
        tap(pg, '[data-act="tab"][data-tab="club"]', 420)
        hub = text(pg, '#screen-club')
        ck('전술 연구소' not in hub and '감독실' not in hub, 'i18n[%s] 클럽 허브 감춤 유지' % lang, hub[:40].replace('\n', ' '))
    boot(pg)


# ── run ──────────────────────────────────────────────────
def main():
    if not LIVE:
        socketserver.TCPServer.allow_reuse_address = True
        srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(http.server.SimpleHTTPRequestHandler, directory=REPO))
        srv.RequestHandlerClass.log_message = lambda *a, **k: None
        threading.Thread(target=srv.serve_forever, daemon=True).start()
    sections = [('ver', check_ver), ('hide', check_hide), ('pot', check_pot),
                ('ai', check_ai), ('keep', check_keep), ('match', check_match),
                ('season', check_season), ('i18n', check_i18n)]
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(viewport={'width': 844, 'height': 390}, locale='ko-KR')
        hook(pg)
        for name, fn in sections:
            if ONLY and name not in ONLY.split(','):
                continue
            ERRS.clear()
            fn(pg)
            ck(not ERRS, '[%s] 콘솔·페이지 오류 0' % name, ERRS[:3])
        b.close()
    ok = sum(1 for _, v, _ in RES if v)
    print('\n결과 %d/%d PASS' % (ok, len(RES)), flush=True)
    for n, v, d in RES:
        if not v:
            print('  FAIL', n, d, flush=True)
    sys.exit(0 if ok == len(RES) else 1)


if __name__ == '__main__':
    main()
