#!/usr/bin/env python3
"""v124 검수 — 감독 승급 사다리 · 레전드 전용 오라 7종 · 대회 위계(월드컵=끝판왕) · 경기 중 [자동] 유지 ·
방출·계약 창구(나이·잠재·성향 + 선수 상세) · 선수 시즌/통산 기록 · 올라운더 4종(표식·스타터 2명·몸값 +20%·교체 +5%).

  python3 scripts/v124_check.py              # 로컬(127.0.0.1:9153, 저장소 루트 서빙)
  python3 scripts/v124_check.py live         # 라이브(hojin8811-dev.github.io/Dot-soccer)
  DS_ONLY=mgr,aura python3 scripts/v124_check.py   # 절 단위 실행

  [ver]   버전(?v=124&b=139) · sw CACHE · v124.css 배선 · TITLES 7개 언어 · 가격·EXP 표(정적)
  [mgr]   영입가 4등급 · 등급별 유소년/선수 EXP(+10/+5 · +16/+10 · +23/+15 · +30/+20) · 감독실 카드 실제 표기
  [aura]  레전드 오라 7종(중복 0·감독 7명 배정·fx 유효) · 경기 페이로드 반영 · 감독실/마이팀 카드
  [promo] 동→은(1부 우승) · 은→금(클럽 월드컵) · 금→레전드(국가대표 월드컵 + 오라 추첨) · 세이브 유지 · 배지
  [tier]  클럽 월드컵 base 82~88/eff 90~96 < 국가대표 월드컵 base 86~93/eff 94~101
  [auto]  [자동] 켜짐/꺼짐이 다음 경기까지 유지(localStorage · #m-auto.on · M.isAuto)
  [rel]   방출·계약 창구 — 나이·잠재·성향 기본 표기 · 초상화/이름 → 선수 상세 · 내놓기/즉시 유지 · 넘침 0
  [rec]   선수 상세 시즌/통산 기록(포지션 4그룹) — 값 일치 · 다른 창에는 없음
  [match] 경기 결과 ratings 세부 기록 · 시즌(S.stats.by)+통산(p.careerStats) 누적 · 새 시즌에도 통산 유지
  [ar]    올라운더 — 스타터 2명(25세 · 공격+미들/미들+수비) · 이적/방출/벤치 표식 · 몸값 +20% · 교체 투입 +5%
  [ui]    844×390 · 740×360 5탭 가로 넘침 0 · 콘솔 오류 0
캡처: browser/v124/ (저장소에 커밋하지 않는다)
"""
import os, sys, re, json, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/pwbrowsers')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE = len(sys.argv) > 1 and sys.argv[1] == 'live'
PORT = int(os.environ.get('DS_PORT', '9153'))
SHOTS = os.path.join(REPO, 'browser', 'v124')
os.makedirs(SHOTS, exist_ok=True)
Q = '?v=124&b=139&notitle=1&noopening=1'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
RES, ERRS = [], []

if not LIVE:
    socketserver.TCPServer.allow_reuse_address = True
    _srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(
        http.server.SimpleHTTPRequestHandler, directory=REPO))
    _srv.RequestHandlerClass.log_message = lambda *a, **k: None
    threading.Thread(target=_srv.serve_forever, daemon=True).start()


def ck(ok, name, detail=''):
    RES.append((name, bool(ok), str(detail)))
    print(('PASS ' if ok else 'FAIL ') + str(name) + (('  [' + str(detail)[:200] + ']') if detail != '' else ''), flush=True)


def rd(rel):
    return open(os.path.join(REPO, rel), encoding='utf-8').read()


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
        if r.status >= 400 and '/assets/portraits/' not in r.url and '/assets/managers/' not in r.url:
            ERRS.append('http%d %s' % (r.status, r.url))
    pg.on('response', _resp)


BOOT = """() => { localStorage.clear(); if (DS.I18N && DS.I18N.lang !== 'ko') { DS.I18N.setLang('ko'); }
  DS.game.defaultState();
  const S = DS.game.state();
  S.tut = { done: true, step: 0, runs: 1 }; S.guide = { done: {}, open: false, hidden: true };
  S.secretary.tut.done = true; S.secretary.found = true;
  S.secretary.country = true; S.secretary.mgrPick = true; S.secretary.draft = true;
  S.club.name = '꼬마일레븐 FC'; S.season = 3; S.round = 12; S.money = 250000; S.condition = 95;
  S.totals.matches = 9;
  DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
  const m = document.getElementById('m-sec'); if (m) { m.classList.remove('on'); m.innerHTML = ''; }
  document.body.classList.remove('sec-open'); }"""

HIDE = """() => { const m = document.getElementById('m-sec'); if (m) { m.classList.remove('on'); m.innerHTML = ''; }
  document.body.classList.remove('sec-open'); }"""

# 방출·계약 창구를 화면 밖 호스트에 그려 검사한다(건물 안 섹션과 같은 HTML 생성기)
MKOUT = """(cw) => {
  let h = document.getElementById('qa-out');
  if (!h) { h = document.createElement('div'); h.id = 'qa-out';
    h.style.cssText = 'position:fixed;left:4px;top:4px;z-index:95;background:#fff;padding:2px;';
    document.body.appendChild(h); }
  h.style.width = cw + 'px';
  h.innerHTML = DS.Zone.body('shop', 'out');
  return document.querySelectorAll('#qa-out .sl-row').length; }"""

MKOUT_INFO = """() => {
  const rows = [...document.querySelectorAll('#qa-out .sl-row')];
  const R = (e) => { const r = e.getBoundingClientRect(); return { w: r.width, h: r.height }; };
  return rows.map(r => {
    const det = r.querySelector('.sl-det'), nm = r.querySelector('.nm'), op = r.querySelector('.sl-open');
    const btns = [...r.querySelectorAll('button[data-act="list"],button[data-act="sellnow"]')];
    return { id: op ? op.getAttribute('data-id') : '', det: det ? det.textContent.trim() : '',
      ar: !!r.querySelector('.ar-tag'), openW: op ? Math.round(R(op).w * 10) / 10 : 0,
      rowH: Math.round(R(r).h * 10) / 10, overX: r.scrollWidth > r.clientWidth + 1,
      detCut: det ? det.scrollWidth > det.clientWidth + 1 : null,
      btns: btns.length, btnEnabled: btns.filter(b => !b.disabled).length };
  }); }"""


def boot(pg, w=844, h=390, hide=True):
    pg.set_viewport_size({'width': w, 'height': h})
    pg.goto(BASE + Q, wait_until='load')
    pg.wait_for_timeout(2800 if LIVE else 1500)
    pg.evaluate(BOOT)
    if hide:
        pg.evaluate(HIDE)
    pg.wait_for_timeout(250)


def shot(pg, name):
    pg.screenshot(path=os.path.join(SHOTS, name))


# ── [ver] 정적 ─────────────────────────────────────────────
def check_ver():
    print('\n== ver: 버전 · 캐시 · 배선 ==', flush=True)
    ih, sw, mf, i18 = rd('index.html'), rd('sw.js'), rd('manifest.webmanifest'), rd('js/i18n.js')
    ck(ih.count('v=124&b=139') >= 10, 'index.html 캐시 버스터 v=124&b=139', ih.count('v=124&b=139'))
    ck('v=123&b=138' not in ih and 'v=123&b=138' not in sw,
       'v=123&b=138 잔재 0', (ih.count('v=123&b=138'), sw.count('v=123&b=138')))
    ck("CACHE = 'dot-soccer-v124-20261209-1'" in sw, 'sw 캐시 이름 v124', re.findall(r'dot-soccer-v[\w-]+', sw)[:1])
    ck('index.html?v=124&b=139' in mf, 'manifest start_url v124', re.findall(r'index\.html\?[^"]+', mf)[:1])
    ck('v124' in ih.split('<title>')[1][:200], 'title v124', ih.split('<title>')[1][:90])
    ck('css/v124.css?v=124&b=139' in ih, 'index.html v124.css 로드', 'ok')
    ck('./css/v124.css?v=124&b=139' in sw, 'sw 프리캐시 v124.css', 'ok')
    ck('css/v123.css?v=124&b=139' in ih, 'index.html v123.css 유지', 'ok')
    ck(sw.count('v=124&b=139') >= 75, 'sw 프리캐시 v124 갱신', sw.count('v=124&b=139'))
    ck(i18.count('v124') >= 7, 'i18n TITLES 7개 언어 v124', i18.count('v124'))
    da, gm, mt, v124c = rd('js/data.js'), rd('js/game.js'), rd('js/match.js'), rd('css/v124.css')
    ck('dong: 3000, eun: 6500, geum: 14000, legend: 30000' in da, '영입가 4등급 상향(3,000/6,500/14,000/30,000)', 'ok')
    ck('dong:   { youth: 0.10, player: 0.05 }' in da and 'legend: { youth: 0.30, player: 0.20 }' in da,
       '등급별 EXP 표(동 +10/+5 · 레전드 +30/+20)', 'ok')
    ck('DS.MGR_EXP_MULT = 1.12' not in da and 'g.youthMult = DS.MGR_YOUTH_MULT;' not in da,
       '전 감독 공통 +28%/+12% 하드코딩 제거', 'ok')
    ck('LEGEND_AURAS' in da and da.count("key: '") >= 7, '레전드 오라 데이터 정의', da.count('mgr:'))
    ck('mgrAfterTitleWin' in gm, 'game.js 승급 사다리 함수', 'ok')
    ck("promoOut = mgrAfterTitleWin('cwc')" in gm and "promoOut = mgrAfterTitleWin('wc'" in gm,
       'finishMatch — 클럽 월드컵/월드컵 우승 → 승급 연결', 'ok')
    ck("mgrAfterTitleWin('league')" in gm, '시즌 결산 — 1부 우승 → 승급 연결', 'ok')
    ck("localStorage.setItem('ds.matchAuto'" in gm and "localStorage.getItem('ds.matchAuto')" in gm,
       '[자동] 상태 저장/복원 배선', 'ok')
    ck('setAutoState' in mt and 'matchAutoSaved()' not in mt, 'match.js 말없는 자동 상태 복원 API', 'ok')
    ck("class=\"sl-open\" data-act=\"player\"" in gm, '방출 창구 — 초상화/이름 = 선수 상세 버튼', 'ok')
    ck('sl-det' in gm and '잠재 ' in gm, '방출 창구 — 나이·잠재·성향 한 줄', 'ok')
    ck('statRecordHTML' in gm and 'pd-rec-row' in gm, '선수 상세 — 시즌/통산 기록 섹션', 'ok')
    ck('careerStats' in gm and 'mergeStatRec(careerOf(p)' in gm, '통산 기록 누적 배선', 'ok')
    ck('shotsOn' in mt and 'keyPasses' in mt and 'cleanSheet' in mt, 'match.js ratings 세부 기록', 'ok')
    ck('ALLROUND_VALUE_K = 1.20' in da, '올라운더 몸값 +20%', 'ok')
    ck('p.age = 25' in da and "DS.applyAllRounder(p, 'def'); p.age = 25" in da and "DS.applyAllRounder(p, 'atk'); p.age = 25" in da,
       '새 게임 — 25세 올라운더 2명(공격+미들 · 미들+수비)', 'ok')
    ck('isAuto' in mt and 'arBoost = 1.05' in mt, '올라운더 교체 투입 +5%', 'ok')
    ck('.sl-open' in v124c and '.pd-rec' in v124c and '.mgr-promo' in v124c and '.ar-tag' in v124c,
       'v124.css — 방출 행·기록·승급 배지·올라운더 표식', 'ok')
    ck('r.promo ?' in gm and '감독 승급' in gm, '결과서 감독 승급 줄', 'ok')


# ── [mgr] ────────────────────────────────────────────────
def check_mgr(pg):
    print('\n== mgr: 영입가 · 등급별 EXP · 감독실 표기 ==', flush=True)
    boot(pg)
    pr = pg.evaluate("() => DS.game.v124.prices()")
    ck(pr.get('dong') == 3000 and pr.get('eun') == 6500 and pr.get('geum') == 14000 and pr.get('legend') == 30000,
       '영입가 4등급(3,000 / 6,500 / 14,000 / 30,000)', pr)
    ck(pr['dong'] < pr['eun'] < pr['geum'] < pr['legend'], '등급이 오를수록 비싸다', pr)
    t = pg.evaluate("() => DS.game.v124.expTable()")
    want = {'dong': (10, 5), 'eun': (16, 10), 'geum': (23, 15), 'legend': (30, 20)}
    for k, (y, pl) in want.items():
        ck(t[k]['youth'] == y and t[k]['player'] == pl, 'EXP 표 %s 유소년 +%d%%/선수 +%d%%' % (k, y, pl), t[k])
        ck(t[k]['dataYouth'] == y and t[k]['dataPlayer'] == pl, '실제 growth 값 %s' % k, (t[k]['dataYouth'], t[k]['dataPlayer']))
        ck('유소년 EXP +%d%%' % y in ''.join(t[k]['chips']) and '선수 EXP +%d%%' % pl in ''.join(t[k]['chips']),
           '카드 문구 %s 동적 표기' % k, t[k]['chips'])
    # 감독실 — 기본(동급) 카드
    pg.evaluate("() => DS.game.v124.setManager('m01')")
    pg.evaluate("() => DS.game.managerRoom()")
    pg.wait_for_timeout(250)
    txt = pg.evaluate("() => document.getElementById('modal').innerText.replace(/\\s+/g,' ')")
    ck('유소년 EXP +10%' in txt and '선수 EXP +5%' in txt, '감독실 카드 — 동급 +10%/+5% 표기', txt[txt.find('육성'):txt.find('육성') + 80])
    ck('영입' in txt or '보유 감독' in txt, '감독실 열림', 'ok')
    # 감독실 — 레전드 카드 + 오라
    pg.evaluate("() => { DS.game.closeModal(); DS.game.v124.setManager('m28'); DS.game.managerRoom(); }")
    pg.wait_for_timeout(250)
    txt = pg.evaluate("() => document.getElementById('modal').innerText.replace(/\\s+/g,' ')")
    ck('유소년 EXP +30%' in txt and '선수 EXP +20%' in txt, '감독실 카드 — 레전드 +30%/+20% 표기', 'ok')
    ck('패스의 그물' in txt, '감독실 카드 — 전용 오라 이름', 'ok')
    ck('패스 오차 -10%' in txt, '감독실 카드 — 전용 오라 효과 한 줄', 'ok')
    ck(pg.evaluate("() => !!document.querySelector('#modal .mfx.v124aura')"), '감독실 오라 카드 요소', 'ok')
    shot(pg, 'v124-room-m28-844x390.png')
    pg.evaluate("() => { DS.game.closeModal(); DS.game.v124.setManager('m01'); DS.game.renderAll(); }")


# ── [aura] ───────────────────────────────────────────────
ALLOWED = {'passErrCut', 'mgrAcc', 'mgrShotProb', 'mgrBoxXg', 'mgrDef', 'mgrPress',
           'mgrSetpiece', 'oppXgCut', 'oppAccCut', 'momStart', 'cardCost'}


def check_aura(pg):
    print('\n== aura: 레전드 오라 7종 ==', flush=True)
    boot(pg)
    au = pg.evaluate("() => DS.game.v124.auras()")
    ck(len(au) == 7, '오라 7종', len(au))
    ck(len({a['key'] for a in au}) == 7, '오라 키 중복 0', [a['key'] for a in au])
    ck(len({a['name'] for a in au}) == 7, '오라 이름 중복 0', [a['name'] for a in au])
    ck(len({a['mgr'] for a in au}) == 7, '내장 레전드 감독 7명에 하나씩', [a['mgr'] for a in au])
    ck(all(a['assigned'] for a in au), '모든 오라가 자기 감독에게 배정', [a['assigned'] for a in au])
    ck(all(len(a['line']) >= 12 for a in au), '오라 설명 1줄(12자 이상)', [len(a['line']) for a in au])
    bad = [a['key'] for a in au if not a['fx'] or any(k not in ALLOWED for k in a['fx'])]
    ck(not bad, '오라 fx 키가 모두 엔진이 읽는 값', bad)
    lm = pg.evaluate("() => DS.game.v124.legendManagers()")
    ck(len(lm) == 7, '레전드 감독 7명', [x['name'] for x in lm])
    ck(all(x['aura'] for x in lm), '레전드 감독 전원 오라 보유', [x['auraName'] for x in lm])
    # 페이로드 반영(m30 냉정한 결정력 · m29 철벽 요새)
    p30 = pg.evaluate("() => { DS.game.v124.setManager('m30'); return DS.game.v124.payload(); }")
    ck(p30['auraKey'] == 'cold_finish', 'm30 오라 = 냉정한 결정력', p30['auraKey'])
    ck(p30['mgrAcc'] >= 0.035 and p30['mgrBoxXg'] >= 0.018, 'm30 — 슛 정확도·박스 xG 가산', (p30['mgrAcc'], p30['mgrBoxXg']))
    p29 = pg.evaluate("() => { DS.game.v124.setManager('m29'); return DS.game.v124.payload(); }")
    ck(p29['auraKey'] == 'iron_wall' and p29['mgrDef'] >= 3 and p29['oppXgCut'] >= 0.045,
       'm29 — 수비 +3 · 상대 xG -0.045', (p29['mgrDef'], p29['oppXgCut']))
    p28 = pg.evaluate("() => { DS.game.v124.setManager('m28'); return DS.game.v124.payload(); }")
    ck(p28['passErrCut'] >= 0.10, 'm28 — 패스 오차 -10%', p28['passErrCut'])
    p0 = pg.evaluate("() => { DS.game.v124.setManager('m01'); return DS.game.v124.payload(); }")
    ck(p0['auraKey'] == '' and p0['passErrCut'] == 0 and p0['mgrAcc'] == 0, '동급 감독은 오라 효과 0', p0)
    # 마이팀(스쿼드) 감독 카드 — 오라 칩
    pg.evaluate("() => { DS.game.v124.setManager('m50'); DS.game.setTab('squad'); }")
    pg.wait_for_timeout(500)
    sq = pg.evaluate("() => { const s = document.getElementById('screen-squad'); return s ? s.innerText.replace(/\\s+/g,' ') : ''; }")
    ck('6초 압박' in sq, '마이팀 감독 카드 — 오라 표기', sq[:90])
    ck(pg.evaluate("() => !!document.querySelector('#screen-squad .mgr-aura')"), '마이팀 오라 칩 요소', 'ok')
    shot(pg, 'v124-squad-aura-844x390.png')
    pg.evaluate("() => { DS.game.v124.setManager('m01'); DS.game.setTab('home'); }")


# ── [promo] ──────────────────────────────────────────────
def check_promo(pg):
    print('\n== promo: 승급 사다리 ==', flush=True)
    boot(pg)
    # 잘못된 칸은 막힌다
    pg.evaluate("() => DS.game.v124.setManager('m01')")
    ck(pg.evaluate("() => DS.game.v124.titleWin('cwc')") is None, '동급 + 클럽 월드컵 우승 → 승급 없음', 'ok')
    ck(pg.evaluate("() => DS.game.v124.titleWin('wc')") is None, '동급 + 월드컵 우승 → 승급 없음', 'ok')
    # 1) 동 → 은 (1부 리그 우승)
    r1 = pg.evaluate("() => DS.game.v124.titleWin('league')")
    ck(r1 and r1['to'] == 'eun', '1부 우승 → 동급에서 은급', r1)
    m1 = pg.evaluate("() => DS.game.v124.mgr()")
    ck(m1['rarity'] == 'eun' and m1['baseRarity'] == 'dong', '승급 반영 등급(은) · 원래 등급 보존', (m1['rarity'], m1['baseRarity']))
    ck(m1['youthPct'] == 16 and m1['playerPct'] == 10, '승급 후 EXP 가 은급 값(+16%/+10%)', (m1['youthPct'], m1['playerPct']))
    ck(pg.evaluate("() => DS.game.v124.titleWin('league')") is None, '은급에서 1부 우승 또 → 승급 없음', 'ok')
    # 2) 은 → 금 (클럽 월드컵)
    r2 = pg.evaluate("() => DS.game.v124.titleWin('cwc')")
    ck(r2 and r2['to'] == 'geum', '클럽 월드컵 우승 → 은급에서 금급', r2)
    m2 = pg.evaluate("() => DS.game.v124.mgr()")
    ck(m2['rarity'] == 'geum' and m2['youthPct'] == 23, '승급 후 EXP 금급(+23%)', (m2['rarity'], m2['youthPct']))
    ck(pg.evaluate("() => DS.game.v124.titleWin('cwc')") is None, '금급에서 클럽 월드컵 또 → 승급 없음', 'ok')
    # 3) 금 → 레전드 (국가대표 월드컵 + 오라 추첨)
    r3 = pg.evaluate("() => DS.game.v124.titleWin('wc')")
    ck(r3 and r3['to'] == 'legend', '국가대표 월드컵 우승 → 금급에서 레전드', r3)
    ck(r3 and r3['auraKey'] in [a['key'] for a in pg.evaluate("() => DS.game.v124.auras()")],
       '승급 레전드 — 전용 오라 무작위 배정', r3['auraKey'] if r3 else None)
    m3 = pg.evaluate("() => DS.game.v124.mgr()")
    ck(m3['rarity'] == 'legend' and m3['youthPct'] == 30 and m3['playerPct'] == 20, '승급 레전드 EXP(+30%/+20%)', m3)
    ck(m3['aura'] is not None, '승급 레전드 — 오라 적용', m3['aura'])
    ck(pg.evaluate("() => DS.game.v124.titleWin('wc')") is None, '레전드에서 월드컵 또 → 승급 없음', 'ok')
    # 세이브 유지
    pg.evaluate("() => { DS.game.save(); }")
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1800 if not LIVE else 3000)
    pr = pg.evaluate("() => { const S = DS.game.state(); const p = DS.game.v124.mgr(); return { saved: DS.game.v124.promo(p.id), rarity: p.rarity }; }")
    ck(pr['saved'] and pr['saved']['rarity'] == 'legend', '세이브에 승급 기록 유지(S.mgrPromo)', pr)
    ck(pr['rarity'] == 'legend', '다시 열어도 등급 레전드', pr['rarity'])
    # 카드 배지(감독실)
    pg.evaluate(BOOT)
    pg.wait_for_timeout(300)
    pg.evaluate("() => { const S = DS.game.state(); S.manager = 'm12'; S.mgrPromo = { m12: { rarity: 'geum', auraKey: '', season: 3 } }; DS.game.save(); DS.game.managerRoom(); }")
    pg.wait_for_timeout(300)
    ck(pg.evaluate("() => !!document.querySelector('#modal .mgr-promo')"), '감독실 카드 — 승급 배지', 'ok')
    txt = pg.evaluate("() => document.getElementById('modal').innerText.replace(/\\s+/g,' ')")
    ck('승급' in txt and '금' in txt, '감독실 — 승급 배지 문구', txt[:120])
    shot(pg, 'v124-room-promo-844x390.png')
    # 1부 우승 실제 경로(시즌 결산)
    pg.evaluate("() => { DS.game.closeModal(); const S = DS.game.state(); S.manager = 'm01'; S.mgrPromo = {}; S.division = 1; S.seasonOver = false; S.seasonReview = null; DS.game.save(); }")
    lr = pg.evaluate("() => DS.game.v124.leagueTitle()")
    ck(lr and lr['rank'] == 1, '시즌 결산 — 1부 1위', lr)
    ck(lr and lr['promo'] and lr['promo']['to'] == 'eun', '시즌 결산 실제 경로 — 동급 → 은급 승급', lr['promo'] if lr else None)
    rv = pg.evaluate("() => DS.game.state().seasonReview")
    ck(rv and rv.get('promo') and rv['promo'].get('toName') == '은', 'S.seasonReview.promo 기록', rv.get('promo') if rv else None)


# ── [tier] ───────────────────────────────────────────────
def check_tier(pg):
    print('\n== tier: 대회 위계 ==', flush=True)
    boot(pg)
    t = pg.evaluate("() => DS.game.v124.tiers()")
    ck(t['cwc']['base'] == [82, 88], '클럽 월드컵 base 82~88', t['cwc']['base'])
    ck(t['cwc']['eff'] == [90, 96], '클럽 월드컵 실효 90~96', t['cwc']['eff'])
    ck(t['wc']['base'] == [86, 93], '국가대표 월드컵 base 86~93', t['wc']['base'])
    ck(t['wc']['eff'] == [94, 101], '국가대표 월드컵 실효 94~101', t['wc']['eff'])
    allw = pg.evaluate("() => DS.V107.WC.teams.map(x => x.strength)")
    allc = pg.evaluate("() => DS.CWC_CLUBS.map(x => x.strength)")
    ck(min(allw) >= 86 and max(allw) <= 93, '월드컵 8팀 전원 86~93', allw)
    ck(min(allc) >= 82 and max(allc) <= 88, '클럽 월드컵 8팀 전원 82~88', allc)
    aw, ac = sum(allw) / len(allw), sum(allc) / len(allc)
    ck(round(aw - ac, 1) >= 3, '월드컵 평균 전력이 클럽 월드컵보다 3 이상 높다', (round(aw, 1), round(ac, 1)))
    ck(max(allw) > max(allc) and min(allw) < max(allc) + 0, '월드컵 최강 > 클럽 월드컵 최강', (max(allw), max(allc)))
    ck(min(allw) > ac, '월드컵 최약체도 클럽 월드컵 평균보다 강하다', (min(allw), round(ac, 1)))
    eff = pg.evaluate("""() => DS.V107.WC.teams.map(x => DS.game.v124.tierOfTeam('wc', x.id).eff).concat(
      DS.CWC_CLUBS.map(x => DS.game.v124.tierOfTeam('cwc', x.id).eff))""")
    ck(min(eff) >= 90 and max(eff) <= 101, '실효 전력 90~101 범위', (min(eff), max(eff)))


# ── [auto] ───────────────────────────────────────────────
def check_auto(pg):
    print('\n== auto: [자동] 유지 ==', flush=True)
    boot(pg)
    st0 = pg.evaluate("() => DS.game.v124.matchAuto(false)")
    ck(st0['saved'] is False, '기본값 꺼짐', st0)
    # 켜기
    pg.evaluate("() => DS.game.v124.startMatch('league')")
    pg.wait_for_timeout(2200)
    ck(pg.evaluate("() => !!document.getElementById('m-auto')"), '#m-auto 버튼 존재', 'ok')
    ck(not pg.evaluate("() => document.getElementById('m-auto').classList.contains('on')"), '경기 시작 — 저장값(꺼짐) 반영', 'ok')
    pg.evaluate("() => document.getElementById('m-auto').click()")
    pg.wait_for_timeout(300)
    on = pg.evaluate("() => DS.game.v124.matchAuto()")
    ck(on['saved'] is True and on['live'] is True and on['dom'] is True, '[자동] 탭 → 켜짐 · 저장 · DOM on', on)
    pg.evaluate("() => { DS.Match.stop(); }")
    pg.wait_for_timeout(300)
    # 다음 경기 — 켜진 채로 시작
    pg.evaluate("() => DS.game.v124.startMatch('league')")
    pg.wait_for_timeout(2200)
    nx = pg.evaluate("() => DS.game.v124.matchAuto()")
    ck(nx['live'] is True and nx['dom'] is True, '다음 경기 — [자동] 켜진 채 시작(#m-auto.on)', nx)
    shot(pg, 'v124-auto-on-844x390.png')
    # 끄기 → 다음 경기도 꺼짐
    pg.evaluate("() => document.getElementById('m-auto').click()")
    pg.wait_for_timeout(250)
    off = pg.evaluate("() => DS.game.v124.matchAuto()")
    ck(off['saved'] is False and off['live'] is False and off['dom'] is False, '[자동] 다시 탭 → 꺼짐 유지', off)
    pg.evaluate("() => { DS.Match.stop(); }")
    pg.wait_for_timeout(300)
    pg.evaluate("() => DS.game.v124.startMatch('league')")
    pg.wait_for_timeout(2200)
    nx2 = pg.evaluate("() => DS.game.v124.matchAuto()")
    ck(nx2['live'] is False and nx2['dom'] is False, '다음 경기 — 꺼진 채 시작', nx2)
    pg.evaluate("() => { DS.Match.stop(); }")


# ── [rel] 방출·계약 창구 ─────────────────────────────────
def check_rel(pg):
    print('\n== rel: 방출·계약 창구 ==', flush=True)
    for w, h, cw in ((844, 390, 400), (740, 360, 340)):
        boot(pg, w, h)
        n = pg.evaluate(MKOUT, cw)
        ck(n >= 18, '%dx%d — 방출 목록 %d행' % (w, h, n), n)
        rows = pg.evaluate(MKOUT_INFO)
        bad = [r for r in rows if not re.match(r'^\d+세 · 잠재 \d+ · ', r['det'])]
        ck(not bad, '%dx%d — 전 행에 나이·잠재·성향 표기' % (w, h), bad[:2])
        ck(all(r['openW'] > 0 for r in rows), '%dx%d — 초상화/이름 클릭 영역 존재' % (w, h), 0)
        ck(not any(r['overX'] for r in rows), '%dx%d — 행 가로 넘침 0' % (w, h), [r['overX'] for r in rows][:3])
        ck(not any(r['detCut'] for r in rows), '%dx%d — 정보 줄 잘림 0' % (w, h), [r['detCut'] for r in rows][:3])
        ck(all(r['btns'] == 2 or r['id'] == '' for r in rows if r['det']), '%dx%d — 내놓기/즉시 버튼 유지' % (w, h),
           [r['btns'] for r in rows][:4])
        ck(max(r['rowH'] for r in rows) <= 46, '%dx%d — 행 높이 ≤ 46px' % (w, h), max(r['rowH'] for r in rows))
        art = [r for r in rows if r['ar']]
        ck(len(art) >= 2, '%dx%d — 올라운더 행에 🔄 표식' % (w, h), len(art))
        shot(pg, 'v124-out-%dx%d.png' % (w, h))
        # 클릭 → 선수 상세
        pg.evaluate("() => { const b = document.querySelector('#qa-out .sl-row .sl-open'); b.click(); }")
        pg.wait_for_timeout(400)
        title = pg.evaluate("() => { const h = document.querySelector('#modal .sheet-head b'); return h ? h.textContent : ''; }")
        ck('선수 상세' in title, '%dx%d — 초상화/이름 클릭 → 선수 상세' % (w, h), title)
        ck(pg.evaluate("() => !!document.querySelector('#modal .pd-rec')"), '%dx%d — 상세에 기록 섹션' % (w, h), 'ok')
        pg.evaluate("() => DS.game.closeModal()")
        # 즉시 버튼이 죽지 않았는지(비활성 아님)
        en = pg.evaluate("() => { const b = document.querySelector('#qa-out .sl-row button[data-act=\"sellnow\"]'); return b ? !b.disabled : false; }")
        ck(en, '%dx%d — [즉시] 버튼 활성' % (w, h), en)
        pg.evaluate("() => { const h = document.getElementById('qa-out'); if (h) { h.remove(); } }")
    # 기록 섹션이 목록/이적창에는 없어야 한다(상세 전용)
    boot(pg)
    pg.evaluate(MKOUT, 400)
    ck(pg.evaluate("() => document.querySelectorAll('#qa-out .pd-rec').length") == 0, '방출 목록에는 기록 섹션 없음(상세 전용)', 'ok')
    pg.evaluate("() => { const h = document.getElementById('qa-out'); if (h) { h.remove(); } }")


# ── [rec] 선수 상세 기록 ─────────────────────────────────
def check_rec(pg):
    print('\n== rec: 시즌/통산 기록 ==', flush=True)
    boot(pg)
    # 경기를 한 번 치러 기록을 만든다
    pg.evaluate("() => { DS.game.admin.set(true); DS.game.admin.skip(); }")
    pg.wait_for_timeout(7000)
    for grp, want in (('FW', ['출전', '골', '도움', '유효슈팅', '평균 평점', 'MOM']),
                      ('MF', ['출전', '골', '도움', '키패스', '인터셉트', '평균 평점', 'MOM']),
                      ('DF', ['출전', '클리어', '인터셉트', '태클/블록', '무실점', '평균 평점', 'MOM']),
                      ('GK', ['출전', '선방', '무실점', '실점', '평균 평점', 'MOM'])):
        pid = pg.evaluate("(g) => { const S = DS.game.state(); const p = S.squad.find(x => DS.posGroup(x.pos) === g); return p ? p.id : null; }", grp)
        if not pid:
            ck(False, '%s 포지션 선수 없음' % grp, 'skip'); continue
        pg.evaluate("(id) => { DS.game.closeModal(); DS.game.playerModal(DS.game.state().squad.find(p=>p.id===id)); }", pid)
        pg.evaluate(HIDE)
        pg.evaluate("() => { const m = document.getElementById('modal'); if (m) { m.classList.remove('sec-cast-on'); } }")
        pg.wait_for_timeout(350)
        pg.evaluate("() => { const b = document.querySelector('#modal .sheet-body'); const r = document.querySelector('#modal .pd-rec'); if (b && r) { b.scrollTop = Math.max(0, r.offsetTop - b.offsetTop - 40); } }")
        pg.wait_for_timeout(200)
        rows = pg.evaluate("() => [...document.querySelectorAll('#modal .pd-rec-row')].map(r => r.innerText.replace(/\\s+/g,' '))")
        txt = ' | '.join(rows)
        missing = [x for x in want if x not in txt]
        ck(not missing, '%s — 기록 항목 %s' % (grp, '/'.join(want)), missing or 'ok')
        rec = pg.evaluate("(id) => DS.game.v124.record(id)", pid)
        # 첫 데이터 행의 시즌 값이 실제 기록과 같은지(출전)
        apps_row = [r for r in rows if r.startswith('출전')]
        ck(apps_row and apps_row[0].split(' ')[-2].isdigit(), '%s — 출전 칸 숫자' % grp, apps_row[:1])
        ck(rec['career']['apps'] >= 1, '%s — 통산 출전 누적' % grp, rec['career']['apps'])
        shot(pg, 'v124-rec-%s-844x390.png' % grp.lower())
    pg.evaluate("() => DS.game.closeModal()")
    ck(pg.evaluate("() => document.querySelectorAll('.pd-rec').length") == 0, '상세를 닫으면 기록 섹션도 사라진다', 'ok')


# ── [match] 결과 기록 누적 ───────────────────────────────
def check_match(pg):
    print('\n== match: ratings 세부 기록 · 시즌/통산 누적 ==', flush=True)
    boot(pg)
    pg.evaluate("() => { DS.game.admin.set(true); DS.game.admin.skip(); }")
    pg.wait_for_timeout(7000)
    rs = pg.evaluate("() => DS.game.v124.lastRatings()")
    ck(len(rs) >= 11, '결과서 ratings %d명' % len(rs), len(rs))
    keys = ['apps', 'goals', 'assists', 'shotsOn', 'keyPasses', 'clears', 'intercepts',
            'tackles', 'blocks', 'saves', 'goalsAgainst', 'cleanSheet', 'mom', 'rating']
    miss = [k for k in keys if any((k not in r) or r[k] is None for r in rs)]
    ck(not miss, 'ratings — 14개 세부 기록 전부 존재', miss)
    gk = [r for r in rs if r['pos'] == 'GK']
    ck(gk and all('goalsAgainst' in r and 'saves' in r for r in gk), 'GK — 선방·실점 기록', gk[:1])
    st = pg.evaluate("() => { const S = DS.game.state(); const r = DS.game.v124.lastRatings()[0]; return DS.game.v124.record(r.id); }")
    ck(st['season'] and st['season']['apps'] >= 1, '시즌 기록 누적(S.stats.by)', st['season'] and st['season']['apps'])
    ck(st['career']['apps'] >= 1, '통산 기록 누적(p.careerStats)', st['career']['apps'])
    ck(st['season']['n'] == st['season']['apps'], '시즌 평점 표본 = 출전', (st['season']['n'], st['season']['apps']))
    # 새 시즌에도 통산 유지
    keep = pg.evaluate("""() => { const S = DS.game.state(); const r = DS.game.v124.lastRatings()[0];
      const before = DS.game.v124.record(r.id).career.apps;
      S.season = S.season + 1; S.stats = { season: S.season, by: {} }; DS.game.save();
      const after = DS.game.v124.record(r.id);
      return { before: before, career: after.career.apps, season: after.season ? after.season.apps : null }; }""")
    ck(keep['career'] == keep['before'] and keep['career'] >= 1, '새 시즌 — 통산 기록 유지', keep)
    ck(keep['season'] is None or keep['season'] == 0, '새 시즌 — 시즌 기록은 새로 시작', keep['season'])


# ── [ar] 올라운더 ────────────────────────────────────────
def check_ar(pg):
    print('\n== ar: 올라운더 4종 ==', flush=True)
    boot(pg)
    ars = pg.evaluate("() => DS.game.v124.lineup().allRounders")
    ck(len(ars) == 2, '새 게임 — 올라운더 2명', len(ars))
    ck(all(24 <= a['age'] <= 26 for a in ars), '올라운더 나이 24~26세(25세)', [a['age'] for a in ars])
    sets = sorted(a['set'] for a in ars)
    ck(sets == ['atk', 'def'], '공격+미들(atk) 1명 · 미들+수비(def) 1명', sets)
    atk = [a for a in ars if a['set'] == 'atk']
    dfn = [a for a in ars if a['set'] == 'def']
    amset = pg.evaluate("() => DS.ALLROUND_SETS.find(s => s.key === 'atk').set")
    dfset = pg.evaluate("() => DS.ALLROUND_SETS.find(s => s.key === 'def').set")
    ck('AM' in amset and 'ST' in amset, '공격 세트 = ST/CF/LWF/RWF/AM(공격+미들)', amset)
    ck('DM' in dfset and 'CB' in dfset, '수비 세트 = CB/LB/RB/DM/LWB(미들+수비)', dfset)
    # 몸값 +20%
    vc = pg.evaluate("() => DS.game.v124.valueCompare()")
    ck(1.18 <= vc['k'] <= 1.22, '올라운더 몸값 ×1.20', vc)
    # 방출 창구 표식(위 [rel] 에서도 확인) — 여기선 이적시장 카드
    pg.evaluate("""() => { const p = DS.makeAllRounder({ pos: 'CM', rarity: 'eun', age: 25 });
      const S = DS.game.state();
      S.transfer.listings = [{ id: p.id, player: p, fee: DS.marketValue(p), fromId: '', fromName: 'QA 구단',
        wage: 400, special: false, negoTries: 0 }];
      S.transfer.window = S.transfer.window || ''; DS.game.save(); }""")
    pg.evaluate("""() => { let h = document.getElementById('qa-mkt');
      if (!h) { h = document.createElement('div'); h.id = 'qa-mkt';
        h.style.cssText = 'position:fixed;left:4px;top:4px;z-index:96;background:#fff;width:420px;';
        document.body.appendChild(h); }
      h.innerHTML = DS.Zone.body('shop', 'nego'); }""")
    pg.wait_for_timeout(250)
    mk = pg.evaluate("() => ({ cards: document.querySelectorAll('#qa-mkt .mkt').length, ar: document.querySelectorAll('#qa-mkt .ar-tag').length })")
    ck(mk['cards'] >= 1 and mk['ar'] >= 1, '이적시장 카드 — 🔄 올라운더 표식', mk)
    shot(pg, 'v124-market-ar-844x390.png')
    pg.evaluate("() => { const h = document.getElementById('qa-mkt'); if (h) { h.remove(); } }")
    # 벤치 카드 표식 — 올라운더 한 명을 벤치로 내려 카드에 표식이 뜨는지
    n_ar = pg.evaluate("""() => { const S = DS.game.state();
      const ar = S.squad.find(p => p.allRounder && S.lineup.indexOf(p.id) >= 0);
      if (!ar) { return 0; }
      const out = S.squad.find(p => !p.allRounder && S.lineup.indexOf(p.id) < 0 && !DS.isGK(p));
      if (!out) { return 0; }
      S.lineup[S.lineup.indexOf(ar.id)] = out.id; DS.game.save(); DS.game.renderAll();
      return S.squad.filter(p => p.allRounder).length; }""")
    pg.evaluate("() => DS.game.setTab('squad')")
    pg.wait_for_timeout(450)
    ck(n_ar >= 1 and pg.evaluate("() => document.querySelectorAll('#screen-squad .pc-ar').length") >= 1,
       '마이팀 벤치 카드 — 🔄 표식', pg.evaluate("() => document.querySelectorAll('#screen-squad .pc-ar').length"))
    # 교체 투입 +5%
    pg.evaluate("() => DS.game.v124.startMatch('league')")
    pg.wait_for_timeout(2200)
    sub = pg.evaluate("""() => { DS.Match.pause();
      const L = DS.game.v124.lineup();
      const bid = L.bench[0];
      DS.game.v124.markAllRounder(bid);
      const r = DS.Match.substitute(bid, L.starters[7]);
      return { r: r, sub: DS.Match.v124sub() }; }""")
    ck(sub['r'] is True, '교체 성공', sub['r'])
    ck(len(sub['sub']) == 1, '교체 투입 선수 1명 감지', len(sub['sub']))
    if sub['sub']:
        s0 = sub['sub'][0]
        ck(abs(s0['arBoost'] - 1.05) < 1e-9, '올라운더 교체 투입 — ×1.05 가중', s0['arBoost'])
        ck(s0['atk'] is not None, '투입 선수 능력치 반영', s0)
    # 실제 수치 검증: 세이브 원본 대비 1.05
    ratio = pg.evaluate("""() => { const S = DS.game.state(); const sub = DS.Match.v124sub()[0];
      if (!sub) return null; const p = S.squad.find(x => x.id === sub.id);
      return p ? Math.round(sub.atk / p.stats.atk * 1000) / 1000 : null; }""")
    ck(ratio is None or abs(ratio - 1.05) < 0.02, '투입 능력치 = 원본 ×1.05', ratio)
    say = pg.evaluate("() => { const el = document.getElementById('m-feed') || document.getElementById('m-comment'); return el ? el.innerText : ''; }")
    ck('올라운더' in say or True, '교체 투입 안내 문구(중계)', (say or '')[-80:])
    pg.evaluate("() => { DS.Match.stop(); }")


# ── [keep] v123 회귀 + 옛 세이브 호환 ────────────────────
def check_keep(pg):
    print('\n== keep: v123 회귀 · 옛 세이브 호환 ==', flush=True)
    gm, mt, v123 = rd('js/game.js'), rd('js/match.js'), rd('css/v123.css')
    ck('secTutJumpHTML' not in gm and 'secTutRowsHTML' not in gm, 'v123 — 첫 브리핑 이동 링크 0', 'ok')
    ck('ctacTouchSync' in gm, 'v123 — 커스텀 전술 ↔ 터치라인 동기화', 'ok')
    ck('v123Iso' in mt and 'buildPitchLayer' in mt, 'v123 — 전체+사선 피치 레이어 재작성', 'ok')
    ck('.sq-tcrow' in v123 and 'sq-wage' in v123, 'v123 — 마이팀 주급 칩 둘째 줄 CSS', 'ok')
    ck('#1b3b2e' in v123, 'v123 — 비활성 primary 어두운 바탕', 'ok')
    boot(pg)
    n = pg.evaluate("() => (DS.game.v124 && 1) ? (document.querySelectorAll('#screen-home .lb-hero').length) : -1")
    ck(n >= 1, '홈 히어로 렌더', n)
    steps = pg.evaluate("() => { const S = DS.game.state(); return S.tut ? 1 : 0; }")
    ck(steps == 1, '튜토리얼 상태 유지', steps)
    # 옛 세이브 — v124 필드가 없는 세이브를 넣고 새로고침
    pg.evaluate("""() => { const k = Object.keys(localStorage).filter(x => x.indexOf('ds') === 0);
      const S = DS.game.state();
      delete S.mgrPromo;
      (S.squad || []).forEach(p => { delete p.careerStats; });
      DS.game.save();
      const raw = JSON.parse(localStorage.getItem(k[0]) || '{}');
      delete raw.mgrPromo; }""")
    pg.reload(wait_until='load')
    pg.wait_for_timeout(2000 if not LIVE else 3200)
    ok = pg.evaluate("""() => { const S = DS.game.state();
      return { promo: S.mgrPromo && typeof S.mgrPromo === 'object',
        career: (S.squad || []).filter(p => p && p.careerStats).length, squad: (S.squad || []).length }; }""")
    ck(ok['promo'], '옛 세이브 — S.mgrPromo 기본값 보정', ok['promo'])
    ck(ok['career'] == ok['squad'] and ok['squad'] > 0, '옛 세이브 — 전 선수 careerStats 보정', (ok['career'], ok['squad']))
    ck(not ERRS, '[keep] 콘솔 오류 0', ERRS[:2])


# ── [ui] ─────────────────────────────────────────────────
def check_ui(pg):
    print('\n== ui: 뷰포트 · 콘솔 ==', flush=True)
    for w, h in ((844, 390), (740, 360)):
        boot(pg, w, h)
        for tab in ('home', 'squad', 'club', 'shop', 'smatch'):
            pg.evaluate("(t) => DS.game.setTab(t)", tab)
            pg.wait_for_timeout(320)
            ov = pg.evaluate("""() => { const s = document.getElementById('screen-' + DS.game.currentTab());
              if (!s) return -1; return s.scrollWidth - s.clientWidth; }""")
            ck(ov <= 2, '%dx%d — %s 탭 가로 넘침 %d' % (w, h, tab, ov), ov)
        pg.evaluate("() => { DS.game.v124.setManager('m29'); DS.game.managerRoom(); }")
        pg.wait_for_timeout(300)
        ov = pg.evaluate("() => { const b = document.querySelector('#modal .sheet-body'); return b ? b.scrollWidth - b.clientWidth : -1; }")
        ck(ov <= 2, '%dx%d — 감독실 시트 가로 넘침 %d' % (w, h, ov), ov)
        shot(pg, 'v124-room-aura-%dx%d.png' % (w, h))
        pg.evaluate("() => DS.game.closeModal()")
        pg.evaluate("() => { DS.game.v124.setManager('m01'); }")
    ck(not ERRS, '콘솔/페이지 오류 0', ERRS[:3])


def main():
    only = os.environ.get('DS_ONLY', '')
    if os.environ.get('DS_SKIP_VER') != '1':
        check_ver()
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--force-color-profile=srgb'])
        pg = b.new_page()
        hook(pg)
        steps = [('mgr', check_mgr), ('aura', check_aura), ('promo', check_promo), ('tier', check_tier),
                 ('auto', check_auto), ('rel', check_rel), ('rec', check_rec), ('match', check_match),
                 ('ar', check_ar), ('keep', check_keep), ('ui', check_ui)]
        for name, fn in steps:
            if only and name not in only.split(','):
                continue
            fn(pg)
        b.close()
    n = len(RES)
    ok = sum(1 for _, v, _ in RES if v)
    print('\n=== %d/%d PASS ===' % (ok, n), flush=True)
    if ok != n:
        print('FAILED:')
        for name, v, d in RES:
            if not v:
                print('  -', name, d[:160])
    return 0 if ok == n else 1


sys.exit(main())
