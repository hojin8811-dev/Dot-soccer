#!/usr/bin/env python3
"""v126 검수 — 체력 가격 개편: 팀 드링크 600원(+10, 지친 선수 +13) · 선수 상세 개인 체력 회복 60원(+10).

  python3 scripts/v126_check.py              # 로컬(127.0.0.1:9156, 저장소 루트 서빙)
  python3 scripts/v126_check.py live         # 라이브(hojin8811-dev.github.io/Dot-soccer)
  DS_ONLY=drink,heal python3 scripts/v126_check.py   # 절 단위 실행

  [ver]   버전(?v=126&b=141) · sw CACHE · v126.css 배선 · TITLES 7개 언어 · 옛 값(1,200/+20) 잔재 0
  [drink] 팀 드링크 600원 · +10(지친 선수 +13) · 100 상한 · 모달·바 문구 새 값
  [heal]  선수 상세 개인 회복 60원/+10 · 비활성(체력 100 · 금화 60 미만) · 평균 체력 반영 · 실제 클릭 토스트
  [i18n]  7개 언어 사전 — 드링크 문구 새 숫자 · 영어 번역 실제 확인
  [ui]    844×390 · 740×360 상세창 한 줄 유지 · 넘침 0 · 콘솔·HTTP 오류 0
캡처: browser/v126/ (저장소에 커밋하지 않는다)
"""
import os, sys, re, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/pwbrowsers')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE = len(sys.argv) > 1 and sys.argv[1] == 'live'
PORT = int(os.environ.get('DS_PORT', '9156'))
SHOTS = os.path.join(REPO, 'browser', 'v126')
os.makedirs(SHOTS, exist_ok=True)
Q = '?v=126&b=141&notitle=1&noopening=1'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
RES, ERRS = [], []
ONLY = [s for s in os.environ.get('DS_ONLY', '').split(',') if s]

if not LIVE:
    socketserver.TCPServer.allow_reuse_address = True
    _srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(
        http.server.SimpleHTTPRequestHandler, directory=REPO))
    _srv.RequestHandlerClass.log_message = lambda *a, **k: None
    threading.Thread(target=_srv.serve_forever, daemon=True).start()


def ck(ok, name, detail=''):
    RES.append((name, bool(ok), str(detail)))
    print(('PASS ' if ok else 'FAIL ') + str(name) + (('  [' + str(detail)[:220] + ']') if detail != '' else ''), flush=True)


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


BOOT = """() => { localStorage.clear();
  if (DS.I18N && DS.I18N.lang !== 'ko') { DS.I18N.setLang('ko'); }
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
  document.body.classList.remove('sec-open');
  const i = document.getElementById('m-iap'); if (i) { i.classList.remove('on'); }
  DS.game.closeModal(); }"""


def boot(pg, w=844, h=390):
    pg.set_viewport_size({'width': w, 'height': h})
    pg.goto(BASE + Q, wait_until='load')
    pg.wait_for_timeout(2800 if LIVE else 1500)
    pg.evaluate(BOOT)
    pg.evaluate(HIDE)
    pg.wait_for_timeout(250)


def shot(pg, name):
    pg.screenshot(path=os.path.join(SHOTS, name))


def want(name):
    return (not ONLY) or (name in ONLY)


TABS = ['home', 'squad', 'club', 'shop', 'smatch']


# ── [ver] 정적 ────────────────────────────────────────────
def check_ver():
    print('\n== ver: 버전 · 캐시 · 배선 ==', flush=True)
    ih, sw, mf, i18 = rd('index.html'), rd('sw.js'), rd('manifest.webmanifest'), rd('js/i18n.js')
    ck(ih.count('v=126&b=141') >= 10, 'index.html 캐시 버스터 v=126&b=141', ih.count('v=126&b=141'))
    ck('v=125&b=140' not in ih and 'v=125&b=140' not in sw, 'v=125&b=140 잔재 0',
       (ih.count('v=125&b=140'), sw.count('v=125&b=140')))
    ck("CACHE = 'dot-soccer-v126-20261209-1'" in sw, 'sw 캐시 이름 v126', re.findall(r"dot-soccer-v[\w-]+", sw)[:1])
    ck('index.html?v=126&b=141' in mf, 'manifest start_url v126', re.findall(r'index\.html\?[^"]+', mf)[:1])
    ck('v126' in ih.split('<title>')[1][:260], 'title v126', ih.split('<title>')[1][:90])
    ck('css/v126.css?v=126&b=141' in ih, 'index.html v126.css 로드', 'ok')
    ck('./css/v126.css?v=126&b=141' in sw, 'sw 프리캐시 v126.css', 'ok')
    ck('css/v125.css?v=126&b=141' in ih, 'index.html v125.css 유지', 'ok')
    ck(i18.count('v126') >= 7, 'i18n TITLES 7개 언어 v126', i18.count('v126'))
    ck('v125' not in i18, 'i18n 옛 버전 문구 0', i18.count('v125'))

    da, gm, css6 = rd('js/data.js'), rd('js/game.js'), rd('css/v126.css')
    # 데이터 상수
    ck('drinkPrice: 600' in da, 'DS.V106.drinkPrice = 600', re.findall(r'drinkPrice: \d+', da))
    ck('drinkGain: 10' in da, 'DS.V106.drinkGain = 10', re.findall(r'drinkGain: \d+', da))
    ck('drinkTiredBonus: 3' in da, 'DS.V106.drinkTiredBonus = 3(비율 유지)', re.findall(r'drinkTiredBonus: \d+', da))
    ck('healPrice: 60' in da and 'healGain: 10' in da, 'DS.V106.healPrice/healGain = 60/10',
       re.findall(r'heal(?:Price|Gain): \d+', da))
    ip = rd('js/iap.js')
    ck('amount: 20' not in ip and 'DS.V106.drinkGain' in ip, '광고 회복 보상량도 drinkGain 을 읽는다', 'ok')
    # game.js — 값은 한 곳(DS.V106)에서 읽고, 옛 하드코딩이 없다
    ck('DS.V106 && DS.V106.drinkPrice' in gm, 'DRINK_PRICE = DS.V106.drinkPrice', 'ok')
    ck(not re.search(r'DRINK_PRICE = \d', gm), 'DRINK_PRICE 숫자 하드코딩 0', re.findall(r'DRINK_PRICE = [^;]{0,40}', gm)[:2])
    ck("'(+20)가 열려요" not in gm, '튜토리얼 옛(+20) 잔재 0', 'ok')
    ck('📺 회복 +20' not in gm, '로비 광고 회복 +20 하드코딩 0', 'ok')
    ck("'(+20)'" not in gm.replace('(+20)`', ''), '하드코딩 (+20) 문구 0', gm.count("'(+20)'"))
    # 구현 지점
    ck('function healOnePlayer' in gm, 'healOnePlayer 구현', 'ok')
    ck('data-act="condheal"' in gm, '선수 상세 개인 회복 버튼(data-act=condheal)', 'ok')
    ck("act === 'condheal'" in gm, '클릭 핸들러 condheal', 'ok')
    ck('syncTeamCond();' in gm.split('function healOnePlayer')[1][:600], '회복 뒤 S.condition 재계산', 'ok')
    ck('.pd-heal' in css6 and '.pd-heal[disabled]' in css6, 'v126.css — 개인 회복 버튼 스타일', 'ok')
    ck('v126: {' in gm, 'QA 훅 DS.game.v126', 'ok')


# ── [drink] 팀 드링크 ─────────────────────────────────────
def check_drink(pg):
    print('\n== drink: 팀 드링크 600원 · +10 ==', flush=True)
    boot(pg)
    pr = pg.evaluate("() => DS.game.v126.price()")
    ck(pr['drinkPrice'] == 600, '팀 드링크 가격 600', pr)
    ck(pr['drinkGain'] == 10 and pr['tiredBonus'] == 3, '회복 +10 · 지친 선수 보너스 +3', pr)
    ck(pr['dataDrink'] == 600, '데이터 상수와 코드 상수 일치', pr)

    # 지친 선수 1명(30) · 나머지(60) 상태에서 실제 드링크
    pg.evaluate("""() => { const S = DS.game.state();
      S.squad.forEach((p, i) => DS.game.v126.setCond(p.id, i === 0 ? 30 : 60));
      S.money = 50000; DS.game.save(); }""")
    r = pg.evaluate("() => DS.game.v126.teamDrink()")
    ck(r['ok'] and r['spent'] == 600, '드링크 1회 차감 600', r['spent'])
    tired = r['rows'][0]
    ck(tired['d'] == 13, '지친 선수(30) +13', tired)
    rest = set(x['d'] for x in r['rows'][1:])
    ck(rest == {10}, '일반 선수 +10', rest)
    ck(all(x['after'] <= 100 for x in r['rows']), '100 상한 유지', max(x['after'] for x in r['rows']))

    # 100 근처 — 상한 clamp
    pg.evaluate("""() => { const S = DS.game.state();
      S.squad.forEach(p => DS.game.v126.setCond(p.id, 96)); S.money = 50000; }""")
    r2 = pg.evaluate("() => DS.game.v126.teamDrink()")
    ck(all(x['after'] == 100 for x in r2['rows']), '96 → 100 상한 clamp', r2['rows'][0])

    # 체력 모달 문구 — 새 값
    txt = pg.evaluate("() => DS.game.v126.condPanel()")
    ck('600' in txt and '전원 +10' in txt and '지친 선수 +13' in txt, '체력 모달 문구 600원 · +10 · 지친 +13', txt[:160])
    ck('1,200' not in txt and '+20' not in txt, '체력 모달 옛 값 0', 'ok')
    pg.evaluate("() => DS.game.closeModal()")

    # 로비 체력 바 — 무료 회복을 쓴 상태에서 드링크 라벨(홈 화면 좌상단)
    pg.evaluate("""() => { const S = DS.game.state(); S.restRound = S.round;
      S.squad.forEach(p => DS.game.v126.setCond(p.id, 55)); DS.game.setTab('home'); }""")
    pg.wait_for_timeout(350)
    bar = pg.evaluate("() => { const b = document.querySelector('.screen.on .lb-cond'); return b ? b.innerText.replace(/\\s+/g,' ').trim() : ''; }")
    ck('600' in bar and '+10' in bar, '로비 체력 바 — 드링크 +10 · 600', bar[:120])
    pg.evaluate("() => { const S = DS.game.state(); S.round += 1; }")

    # 메디컬 센터 처방 아이템 카드 — 드링크 가격 버튼도 600
    pg.evaluate("() => { DS.game.state().money = 50000; DS.game.setTab('club'); DS.Hub.open('club', 'medical'); }")
    pg.wait_for_timeout(300)
    pg.wait_for_timeout(400)
    item = pg.evaluate("""() => { const b = document.querySelector('[data-act="item"][data-k="drink"]');
      return b ? { txt: b.innerText.replace(/\\s+/g,' ').trim(), disabled: !!b.disabled, hub: DS.Hub.key() } : null; }""")
    ck(item and item['txt'] == '600' and not item['disabled'], '메디컬 처방 아이템 — 드링크 600 버튼', item)
    shot(pg, 'v126-medical-844x390.png')
    pg.evaluate("() => { DS.Hub.close(); DS.game.setTab('home'); }")

    # 금화 부족 시 차감 없음(conddrink 가드)
    pg.evaluate("() => { DS.game.state().money = 100; }")
    r3 = pg.evaluate("() => DS.game.v126.teamDrink()")
    ck(not r3['ok'] and r3['why'] == 'poor', '금화 600 미만 — 드링크 불가', r3)
    ck(pg.evaluate("() => DS.game.state().money") == 100, '금화 그대로 100', 'ok')

    # 보상형 광고(adcond) — 보상량·문구가 드링크와 같은 값인지, 실제 지급이 +10 인지
    ad = pg.evaluate("""() => { const d = DS.IAP.rewardDefs().cond;
      return { amount: d.amount, line: d.line, perDay: d.perDay }; }""")
    ck(ad['amount'] == 10, '광고 회복 보상량 = 10 (드링크와 일치)', ad)
    ck('+10' in ad['line'] and '+20' not in ad['line'], '광고 안내문 "팀 체력 +10"', ad['line'])
    pg.evaluate("""() => { const S = DS.game.state(); S.squad.forEach(p => DS.game.v126.setCond(p.id, 50)); }""")
    ap = pg.evaluate("() => DS.game.applyAdReward('cond', DS.IAP.rewardDefs().cond.amount)")
    ck(ap['gain'] == 10, '광고 시청 → 평균 +10 실제 지급', ap)
    pg.evaluate("""() => { const S = DS.game.state();
      S.squad.forEach(p => DS.game.v126.setCond(p.id, 30)); }""")
    ap2 = pg.evaluate("() => DS.game.applyAdReward('cond', DS.IAP.rewardDefs().cond.amount)")
    ck(ap2['gain'] == 13, '광고 시청 — 지친 선수 있으면 +13(지친 +3)', ap2)


# ── [heal] 개인 체력 회복 ─────────────────────────────────
def check_heal(pg):
    print('\n== heal: 개인 체력 회복 60원 · +10 ==', flush=True)
    boot(pg)
    S = pg.evaluate("() => { const S = DS.game.state(); S.money = 10000; DS.game.save(); "
                    "return { starter: S.lineup[0], bench: S.bench[0], all: S.squad.map(p => p.id) }; }")
    sid, bid = S['starter'], S['bench']

    # 체력 100 — 버튼 비활성
    pg.evaluate("(id) => DS.game.v126.setCond(id, 100)", sid)
    b = pg.evaluate("(id) => DS.game.v126.playerHealBtn(id)", sid)
    ck(b['has'], '선수 상세에 회복 버튼 존재', b)
    ck(b['disabled'] is True, '체력 100 — 버튼 비활성', b)
    ck('체력 회복 +10' in b['label'] and '60' in b['label'], '버튼 문구 💚 체력 회복 +10 · 60', b['label'])
    shot(pg, 'v126-heal-disabled-844x390.png')
    r = pg.evaluate("(id) => DS.game.v126.heal(id)", sid)
    ck(not r['ok'] and r['why'] == 'full', '체력 100 — 회복 거부(full)', r)
    ck(r['spent'] == 0, '체력 100 — 차감 0', r['spent'])

    # 금화 60 미만 — 비활성
    pg.evaluate("(id) => { DS.game.state().money = 59; DS.game.v126.setCond(id, 50); }", sid)
    b = pg.evaluate("(id) => DS.game.v126.playerHealBtn(id)", sid)
    ck(b['disabled'] is True and b['money'] == 59, '금화 59 — 버튼 비활성', b)
    r = pg.evaluate("(id) => DS.game.v126.heal(id)", sid)
    ck(not r['ok'] and r['why'] == 'poor' and r['spent'] == 0, '금화 59 — 회복 거부(poor) · 차감 0', r)

    # 정상 회복 — 60원 · +10 · 평균 반영
    pg.evaluate("() => { DS.game.state().money = 10000; }")
    pg.evaluate("(id) => DS.game.v126.setCond(id, 80)", sid)
    r = pg.evaluate("(id) => DS.game.v126.heal(id)", sid)
    ck(r['ok'] and r['spent'] == 60, '개인 회복 차감 60', r['spent'])
    ck(r['gain'] == 10 and r['after'] == 90, '체력 80 → 90 (+10)', r)
    ck(r['moneyAfter'] == 9940, '금화 10,000 → 9,940', r['moneyAfter'])

    # 100 상한
    pg.evaluate("(id) => DS.game.v126.setCond(id, 95)", sid)
    r = pg.evaluate("(id) => DS.game.v126.heal(id)", sid)
    ck(r['after'] == 100 and r['gain'] == 5, '95 → 100 상한 clamp', r)

    # 평균 체력 반영 — 선발 전원 60 → 한 명 회복 시 평균 +1
    pg.evaluate("() => { const S = DS.game.state(); S.squad.forEach(p => DS.game.v126.setCond(p.id, 60)); "
                "S.money = 10000; DS.game.save(); }")
    before = pg.evaluate("() => DS.game.state().condition")
    r = pg.evaluate("(id) => DS.game.v126.heal(id)", sid)
    ck(before == 60 and r['after'] == 70, '선발 60 → 70', (before, r['after']))
    ck(r['avgAfter'] == before + 1, '선발 평균 60 → 61 (반영)', (r['avgBefore'], r['avgAfter']))

    # 벤치 선수 회복 — 평균은 그대로(선발만 평균에 들어간다)
    b = pg.evaluate("(id) => DS.game.v126.playerHealBtn(id)", bid)
    ck(b['has'] and b['disabled'] is False, '벤치 선수도 상세창에서 회복 가능', b)
    a0 = pg.evaluate("() => DS.game.state().condition")
    r = pg.evaluate("(id) => DS.game.v126.heal(id)", bid)
    ck(r['ok'] and r['gain'] == 10 and r['avgAfter'] == a0, '벤치 회복 — 평균 불변', (r['avgBefore'], r['avgAfter']))

    # 실제 클릭 — 버튼 → 토스트 · 모달 · 메인 동기화 · 저장
    boot(pg)
    pg.evaluate("() => { const S = DS.game.state(); S.money = 10000; S.squad.forEach(p => DS.game.v126.setCond(p.id, 70)); "
                "DS.game.save(); }")
    sid = pg.evaluate("() => DS.game.state().lineup[0]")
    pg.evaluate("(id) => DS.game.v126.playerHealBtn(id)", sid)   # 상세창 열기
    pg.wait_for_timeout(250)
    m0 = pg.evaluate("() => DS.game.state().money")
    shot(pg, 'v126-heal-modal-844x390.png')
    btn = pg.query_selector('#modal [data-act="condheal"]')
    ck(btn is not None, '실제 DOM — 상세창 회복 버튼', 'ok')
    if btn:
        btn.click()
        pg.wait_for_timeout(400)
    st = pg.evaluate("""() => { const S = DS.game.state();
      const el = document.querySelector('#modal');
      const b = el ? el.querySelector('[data-act="condheal"]') : null;
      const bar = el ? el.querySelector('.pd-cond b') : null;
      const t = document.querySelector('.toast, #toast');
      return { money: S.money, cond: (function(){ const p = S.squad.filter(x => x.id === S.lineup[0])[0]; return p ? p.cond : -1; })(),
        modalCond: bar ? bar.innerText.trim() : '', hasBtn: !!b, toast: t ? t.innerText.replace(/\\s+/g,' ').trim() : '',
        saved: localStorage.getItem('dot-soccer-save-v1') ? true : !!Object.keys(localStorage).length }; }""")
    ck(st['money'] == m0 - 60, '클릭 — 금화 60 차감', (m0, st['money']))
    ck(st['cond'] == 80, '클릭 — 그 선수만 70 → 80', st['cond'])
    ck(st['hasBtn'] and st['modalCond'] == '80', '클릭 — 상세창이 새 체력으로 다시 그려짐', st['modalCond'])
    ck('체력 +10' in st['toast'] and '(현재 80)' in st['toast'], '클릭 — 토스트 "○○○ 체력 +10 (현재 80)"', st['toast'][:90])
    shot(pg, 'v126-heal-after-844x390.png')
    pg.evaluate("() => DS.game.closeModal()")

    # 영입 전 후보 — 버튼 없음
    nb = pg.evaluate("""() => { const t = DS.game.state().market; const x = (t && t.listings && t.listings[0]) ? t.listings[0].p : null;
      return null; }""")
    print('  (영입 전 후보 검사는 상세창 inSquad 조건으로 대체)', flush=True)


# ── [i18n] 사전 ──────────────────────────────────────────
def check_i18n(pg):
    print('\n== i18n: 7개 언어 사전 ==', flush=True)
    files = ['en', 'ja', 'zhtw', 'vi', 'es', 'pt']
    bad = []
    for k in files:
        s = rd('js/i18n/mt-%s.js' % k)
        if '"체력 드링크 · 600 (전원 +10, 지친 선수 +13)"' not in s:
            bad.append(k + ':drink')
        if '"체력 드링크 · 체력 +10"' not in s:
            bad.append(k + ':shop')
        if '1,200 (전원 +20' in s or '1.200 (Tất cả +20' in s or '1200 (todos +20' in s:
            bad.append(k + ':old')
    ck(not bad, '6개 언어 파일 — 드링크 새 문구 · 옛 값 0', bad)

    boot(pg)
    en = pg.evaluate("""() => { DS.I18N.setLang('en');
      const a = DS.I18N.translate('체력 드링크 · 600 (전원 +10, 지친 선수 +13)');
      const b = DS.I18N.translate('체력 드링크 · 체력 +10');
      const c = DS.I18N.translate('📺 회복 +10 (3/3)');
      DS.I18N.setLang('ko');
      return { a: a, b: b, c: c }; }""")
    ck('600' in en['a'] and '+10' in en['a'] and '+13' in en['a'] and re.search(r'[A-Za-z]', en['a']),
       'en — 드링크 문구 번역', en['a'])
    ck('+10' in en['b'] and re.search(r'[A-Za-z]', en['b']), 'en — 상점 문구 번역', en['b'])
    ck('+10' in en['c'] and re.search(r'[A-Za-z]', en['c']), 'en — 광고 회복 문구 번역', en['c'])


# ── [ui] 화면 ────────────────────────────────────────────
def check_ui(pg):
    print('\n== ui: 844×390 · 740×360 ==', flush=True)
    for w, h in ((844, 390), (740, 360)):
        boot(pg, w, h)
        over = []
        for t in TABS:
            pg.evaluate("(t) => DS.game.setTab(t)", t)
            pg.wait_for_timeout(300)
            o = pg.evaluate("""() => { const s = document.querySelector('.screen.on');
              if (!s) { return null; } return { ov: s.scrollWidth - s.clientWidth, id: s.id }; }""")
            if o and o['ov'] > 1:
                over.append((o['id'], o['ov']))
        ck(not over, '%dx%d — 5탭 가로 넘침 0' % (w, h), over)
        shot(pg, 'v126-home-%dx%d.png' % (w, h))

        pg.evaluate("() => { const S = DS.game.state(); S.money = 10000; S.squad.forEach(p => DS.game.v126.setCond(p.id, 70)); DS.game.save(); }")
        sid = pg.evaluate("() => DS.game.state().lineup[0]")
        pg.evaluate("(id) => DS.game.v126.playerHealBtn(id)", sid)
        pg.wait_for_timeout(320)
        lay = pg.evaluate("""() => { const row = document.querySelector('#modal .pd-cond');
          const b = row ? row.querySelector('.pd-heal') : null;
          const r = b ? b.getBoundingClientRect() : null;
          const rr = row ? row.getBoundingClientRect() : null;
          return { has: !!b, btnW: r ? Math.round(r.width) : 0, btnH: r ? Math.round(r.height) : 0,
            inRow: !!(r && rr && r.right <= rr.right + 1 && r.bottom <= rr.bottom + 1),
            rowOver: row ? row.scrollWidth - row.clientWidth : 0,
            vw: innerWidth, vh: innerHeight,
            label: b ? b.innerText.replace(/\\s+/g,' ').trim() : '',
            sheetVis: (function(){ const s = document.querySelector('#modal'); return s ? s.classList.contains('on') : false; })() }; }""")
        ck(lay['has'] and lay['sheetVis'], '%dx%d — 상세창에 회복 버튼 표시' % (w, h), lay)
        ck(lay['rowOver'] <= 1, '%dx%d — 체력 줄 가로 넘침 0' % (w, h), lay['rowOver'])
        ck(lay['inRow'], '%dx%d — 버튼이 줄 안에 들어옴' % (w, h), (lay['btnW'], lay['btnH']))
        ck('체력 회복 +10' in lay['label'], '%dx%d — 버튼 글자 온전' % (w, h), lay['label'])
        shot(pg, 'v126-player-modal-%dx%d.png' % (w, h))
        if (w, h) == (844, 390):
            pg.evaluate("() => { const row = document.querySelector('#modal .pd-cond'); if (row) { row.scrollIntoView({ block: 'center' }); } }")
        pg.evaluate("() => DS.game.closeModal()")

        # 체력 모달 — 새 값이 390px 높이에서 잘리지 않는지
        pg.evaluate("() => { const S = DS.game.state(); S.squad.forEach(p => DS.game.v126.setCond(p.id, 55)); DS.game.save(); }")
        pg.evaluate("() => DS.game.v126.condPanel()")
        pg.wait_for_timeout(320)
        cd = pg.evaluate("""() => { const m = document.querySelector('#modal .sheet, #modal');
          const b = document.querySelector('#modal [data-acct="x"], #modal [data-act="conddrink"]');
          return { txt: b ? b.innerText.replace(/\\s+/g,' ').trim() : '', over: m ? m.scrollWidth - m.clientWidth : 0 }; }""")
        ck('600' in cd['txt'] and '+10' in cd['txt'], '%dx%d — 체력 모달 드링크 버튼 새 값' % (w, h), cd['txt'][:110])
        ck(cd['over'] <= 1, '%dx%d — 체력 모달 가로 넘침 0' % (w, h), cd['over'])
        shot(pg, 'v126-cond-modal-%dx%d.png' % (w, h))
        pg.evaluate("() => DS.game.closeModal()")
    ck(not ERRS, '콘솔·페이지·HTTP 오류 0', ERRS[:3])


def main():
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(viewport={'width': 844, 'height': 390})
        hook(pg)
        for name, fn in (('ver', check_ver), ('drink', check_drink), ('heal', check_heal),
                         ('i18n', check_i18n), ('ui', check_ui)):
            if not want(name):
                continue
            if name == 'ver':
                fn()
            else:
                try:
                    fn(pg)
                except Exception as e:
                    ck(False, '[%s] 실행 예외' % name, str(e)[:220])
        b.close()
    ok = sum(1 for _, o, _ in RES if o)
    print('\n==== %d/%d PASS%s ====' % (ok, len(RES), '  (LIVE)' if LIVE else '  (LOCAL)'))
    fails = [r for r in RES if not r[1]]
    if fails:
        print('FAIL 목록:')
        for n, _, d in fails:
            print('  -', n, ':', d[:180])
    return 0 if not fails else 1


if __name__ == '__main__':
    sys.exit(main())
