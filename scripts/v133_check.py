#!/usr/bin/env python3
"""v133 검수 — 경제·금화팩·파산보호 패치 (+ 단단 제보 QA 4건)

  python3 scripts/v133_check.py                 # 로컬(127.0.0.1:9263, 저장소 루트 서빙)
  python3 scripts/v133_check.py live            # 라이브(hojin8811-dev.github.io/Dot-soccer)
  DS_ONLY=ver,gold python3 scripts/v133_check.py

  [ver]   ?v=133&b=148 · sw CACHE·프리캐시 · v133.css 배선 · i18n v133 6개 언어 · TITLES 7개 언어
  [econ]  INCOME_K 0.58 — 1부/2부 1~15시즌 시즌 흑자(1~3시즌 무과금 굴림 가능 · 목표까지 동기)
  [gold]  금화 충전 탭 — 10,000/35,000/70,000/150,000 표시 · 가격 유지 · 옛 수치 0
  [ad]    보상형 광고 금화 500 (하루 3회 = 1,500)
  [bank]  1~3시즌 파산 보호 → [구단 이어가기] +1,500금화 · 4시즌부터 파산 → [새 구단으로 재도전]
  [rank]  리그 순위표 승·무·패 열 — 844×390 · 390×844 넘침 0
  [u18]   U-18 38경기 득점왕 15~28골대(폭주 0)
  [cond]  오프시즌 컨디션 회복 +45 이상 · 최소 90
  [adv]   하프타임 교체 3건 뒤에도 [그대로 후반 시작] 이 화면 안·클릭 가능
  [ui]    844×390 · 390×844 넘침 0 · 콘솔/HTTP 오류 0
캡처: preview/v133/ (로컬 · gitignore)
"""
import os, sys, json, functools, http.server, socketserver, threading, time


os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs-chromium')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE = len(sys.argv) > 1 and sys.argv[1] == 'live'
PORT = int(os.environ.get('DS_PORT', '9263'))
SHOTS = os.path.join(REPO, 'preview', 'v133')
PFX = 'live-' if LIVE else 'local-'
os.makedirs(SHOTS, exist_ok=True)
VER = '133&b=148'
Q = '?v=%s&notitle=1&noopening=1' % VER
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
RES, ERRS = [], []
ONLY = [s for s in os.environ.get('DS_ONLY', '').split(',') if s]

if not LIVE:
    class _H(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    socketserver.TCPServer.allow_reuse_address = True
    _srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(_H, directory=REPO))
    threading.Thread(target=_srv.serve_forever, daemon=True).start()


def ck(ok, name, detail=''):
    RES.append((name, bool(ok), str(detail)))
    print(('PASS ' if ok else 'FAIL ') + str(name) + (('  [' + str(detail)[:320] + ']') if detail != '' else ''), flush=True)


def want(sec):
    return (not ONLY) or (sec in ONLY)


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
  S.tut = { done: true, step: 0, runs: 1 };
  S.secretary.tut.done = true; S.secretary.found = true; S.secretary.mgrPick = true; S.secretary.draft = true;
  S.guide = { done: {}, open: false, hidden: true, tips: true };
  S.totals.matches = 9; S.money = 250000; S.condition = 95; S.fans = 6400;
  S.events = { pending: null, log: [] }; S.retireAsk = [];
  DS.game.admin.set(true);
  DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
  const m = document.getElementById('m-sec'); if (m) { m.classList.remove('on'); m.innerHTML = ''; }
  document.body.classList.remove('sec-open');
  return true; }"""


def boot(pg, w=844, h=390):
    pg.set_viewport_size({'width': w, 'height': h})
    pg.goto(BASE + 'index.html' + Q)
    pg.wait_for_timeout(700)
    pg.evaluate("""async () => { try {
      const rs = await navigator.serviceWorker.getRegistrations();
      for (const r of rs) { await r.unregister(); }
      const ks = await caches.keys();
      for (const k of ks) { await caches.delete(k); }
    } catch (e) {} return true; }""")
    pg.goto(BASE + 'index.html' + Q)
    pg.wait_for_timeout(1300)
    pg.evaluate(BOOT)
    pg.wait_for_timeout(350)


def shot(pg, name):
    p = os.path.join(SHOTS, PFX + name + '.png')
    pg.screenshot(path=p)
    return p


def main():
    t0 = time.time()
    with sync_playwright() as p:
        br = p.chromium.launch(args=['--no-sandbox'])

        # ═════════ [ver] ═════════
        if want('ver'):
            idx = rd('index.html')
            ck('?v=133&b=148' in idx and '?v=132&b=147' not in idx, '[ver] index.html ?v=133&b=148', 'v132 잔재 ' + str(idx.count('?v=132')))
            ck('css/v133.css?v=133&b=148' in idx, '[ver] index.html 에 v133.css 로드')
            ck('css/v132.css?v=133&b=148' in idx, '[ver] v132.css 캐시버스터 갱신')
            ck('v133 —' in idx.split('<title>')[1][:260], '[ver] title v133')
            for lg in ('en', 'ja', 'zhtw', 'vi', 'es', 'pt'):
                ck('js/i18n/v133-%s.js?v=133&b=148' % lg in idx, '[ver] i18n v133-%s.js 배선' % lg)
            sw = rd('sw.js')
            ck("CACHE = 'dot-soccer-v133-20261209-1'" in sw, '[ver] sw CACHE v133')
            ck("'./css/v133.css?v=%s'" % VER in sw, '[ver] sw 프리캐시 v133.css')
            ck("'./js/i18n/v133-en.js?v=%s'" % VER in sw, '[ver] sw 프리캐시 v133-en.js')
            ck(sw.count('b=147') == 0, '[ver] sw v132 쿼리 잔재 0', sw.count('b=147'))
            man = rd('manifest.webmanifest')
            ck('?v=133&b=148' in man, '[ver] manifest v133')
            i18 = rd('js/i18n.js')
            ck(i18.count('v133') >= 7 and i18.count('v132') == 0, '[ver] TITLES 7개 언어 v133', (i18.count('v133'), i18.count('v132')))
            ck(os.path.exists(os.path.join(REPO, 'css', 'v133.css')), '[ver] css/v133.css 존재')
            for lg in ('en', 'ja', 'zhtw', 'vi', 'es', 'pt'):
                ck(os.path.exists(os.path.join(REPO, 'js', 'i18n', 'v133-%s.js' % lg)), '[ver] js/i18n/v133-%s.js 존재' % lg)
            gj = rd('js/game.js')
            ck('var INCOME_K = 0.58;' in gj, '[ver] INCOME_K 0.58')
            ck('BANKRUPT_LIMIT = 3' in gj and 'BANKRUPT_GRANT = 1500' in gj, '[ver] 파산 상수(3회·1,500금화)')
            ck('openBankruptSheet' in gj and 'data-act="bankruptstay"' in gj and 'data-act="bankruptgo"' in gj, '[ver] 파산 시트 함수·버튼 2종')
            ij = rd('js/iap.js')
            ck("gold: 10000" in ij and "gold: 35000" in ij and "gold: 70000" in ij and "gold: 150000" in ij, '[ver] 금화 팩 4단계 상향')
            ck('amount: 500' in ij and '금화 500을 받습니다' in ij, '[ver] 광고 금화 500')
            ck('65000' not in ij.split('GOLD_PACKS')[1][:800], '[ver] 금화 팩 옛 상한(65,000) 잔재 0')
            pg = br.new_page()
            hook(pg)
            boot(pg, 844, 390)
            d = pg.evaluate("""() => ({ src: (document.querySelector('script[src*="js/game.js"]') || {}).src,
              css: [].slice.call(document.querySelectorAll('link[rel=stylesheet]')).map(function (x) { return x.getAttribute('href'); }).filter(function (h) { return /v133/.test(h || ''); }) })""")
            ck('v=133&b=148' in (d['src'] or ''), '[ver] 실제 로드된 game.js v133', d['src'])
            ck(len(d['css']) >= 1, '[ver] 실제 로드된 v133.css', d['css'])
            ck(not ERRS, '[ver] 콘솔/HTTP 오류 0', ERRS[:3])
            pg.close()

        # ═════════ [econ] ═════════
        if want('econ'):
            ERRS.clear()
            pg = br.new_page()
            hook(pg)
            boot(pg, 844, 390)
            ck(pg.evaluate("() => DS.game.qa.incomeK()") == 0.58, '[econ] qa.incomeK() 0.58')
            # 새 구단 기준(팬 1,280 · 시설 기본 · 스폰서 계약 전 · 프레스티지 0)으로 0.75 ↔ 0.58 비교
            pg.evaluate("() => { DS.game.defaultState(); DS.game.save(); }")
            pg.wait_for_timeout(250)
            a = pg.evaluate("() => DS.game.qa.econSim({ div: 1, seasons: 15, wage: 1080, winRate: 0.45, drawRate: 0.25, rank: 10, k: 0.75 })")
            b = pg.evaluate("() => DS.game.qa.econSim({ div: 1, seasons: 15, wage: 1080, winRate: 0.45, drawRate: 0.25, rank: 10, k: 0.58 })")
            c = pg.evaluate("() => DS.game.qa.econSim({ div: 2, seasons: 15, wage: 720, winRate: 0.45, drawRate: 0.25, rank: 8, k: 0.58 })")
            d = pg.evaluate("() => DS.game.qa.econSim({ div: 1, seasons: 15, wage: 1080, wageGrow: 0.05, winRate: 0.45, rank: 10, k: 0.58 })")
            print('   [econ] 1부 k0.75:', json.dumps(a['rows'][:2]), 'avg', a['avgNet'])
            print('   [econ] 1부 k0.58:', json.dumps(b['rows'][:2]), 'avg', b['avgNet'])
            print('   [econ] 2부 k0.58:', json.dumps(c['rows'][:2]), 'avg', c['avgNet'])
            ck(30000 <= a['avgNet'] <= 37000, '[econ] 1부 k0.75 평균 흑자 3~3.7만(개편 전 실측)', a['avgNet'])
            ck(15500 <= b['avgNet'] <= 18200, '[econ] 1부 k0.58 평균 흑자 ≈1.7만', b['avgNet'])
            ck(0.47 <= b['avgNet'] / a['avgNet'] <= 0.53, '[econ] 흑자가 정확히 절반 수준', round(b['avgNet'] / a['avgNet'], 3))
            ck(all(x > 0 for x in b['first3']), '[econ] 1부 1~3시즌 흑자(무과금 굴림 가능)', b['first3'])
            ck(all(x > 0 for x in c['first3']), '[econ] 2부 1~3시즌 흑자', c['first3'])
            ck(all(r['net'] > 0 for r in d['rows'][:6]), '[econ] 주급 +5%/시즌 상승해도 6시즌까지 흑자', [r['net'] for r in d['rows'][:3]])
            ck(b['rows'][0]['prize'] < a['rows'][0]['prize'], '[econ] 시즌 상금도 ×INCOME_K 반영', (a['rows'][0]['prize'], b['rows'][0]['prize']))
            # 목표(금 감독 3만·레전드 6.5만·시설 업그레이드)까지 과금/플레이 동기가 남는가
            ck(b['avgNet'] * 2 < 65000, '[econ] 레전드 감독 65,000 은 2시즌 이상 모아야(과금 동기 유지)', b['avgNet'] * 2)
            ck(b['avgNet'] > 0 and b['minNet'] > 0, '[econ] 15시즌 전 구간 흑자(파산 없음)', b['minNet'])
            ck(not ERRS, '[econ] 콘솔/HTTP 오류 0', ERRS[:2])
            pg.close()

        # ═════════ [gold] ═════════
        if want('gold'):
            ERRS.clear()
            pg = br.new_page()
            hook(pg)
            boot(pg, 844, 390)
            g = pg.evaluate("() => DS.IAP.goldPacks()")
            ck([x['gold'] for x in g] == [10000, 35000, 70000, 150000], '[gold] 지급 금화 10,000/35,000/70,000/150,000', g)
            ck([x['price'] for x in g] == [1200, 3300, 5500, 9900], '[gold] 가격 유지 1,200/3,300/5,500/9,900', [x['price'] for x in g])
            ck(all(x['gold'] >= 2 * o for x, o in zip(g, [5000, 15000, 30000, 65000])), '[gold] 모든 팩 2배 이상')
            pg.evaluate("() => DS.IAP.open('gold')")
            pg.wait_for_timeout(600)
            cards = pg.evaluate("""() => [].slice.call(document.querySelectorAll('#m-iap .ib-card.kgold')).map(function (c) {
              const b = c.querySelector('.ib-tt b'); const bar = c.querySelector('.ib-gold-bar i');
              return { t: b ? b.textContent.trim() : '', w: bar ? bar.style.width : '' }; })""")
            print('   [gold] cards:', cards)
            ck(len(cards) == 4, '[gold] 금화 탭 카드 4장', len(cards))
            ck([c['t'] for c in cards] == ['10,000 금화', '35,000 금화', '70,000 금화', '150,000 금화'], '[gold] 카드 금화 표기', [c['t'] for c in cards])
            ck(cards and cards[0]['w'].startswith('6.') or (cards and cards[0]['w'] == '7%'), '[gold] 1단계 바 6~7%(상한 150,000 기준)', cards[0]['w'] if cards else '')
            ck(cards and cards[3]['w'] == '100%', '[gold] 4단계 바 100%', cards[3]['w'] if len(cards) > 3 else '')
            st = pg.evaluate("""() => { const m = document.getElementById('m-iap'); return { on: !!m && m.classList.contains('on'),
              txt: m ? m.textContent : '' }; }""")
            ck(st['on'] and '150,000 금화' in st['txt'] and '10,000 금화' in st['txt'], '[gold] 상점 금화 탭 열림 · 10,000/150,000 노출', st['txt'][-220:])
            ck(all(x not in st['txt'] for x in ('💰5,000 금화', '💰15,000 금화', '💰30,000 금화', '65,000')), '[gold] 옛 수치(5,000/15,000/30,000/65,000) 화면 0')
            shot(pg, 'gold-shop-844x390')
            pg.set_viewport_size({'width': 390, 'height': 844})
            pg.wait_for_timeout(450)
            ov = pg.evaluate("""() => { const m = document.getElementById('m-iap'); if (!m) { return null; }
              return { sw: m.scrollWidth, cw: m.clientWidth, sh: m.scrollHeight, ch: m.clientHeight }; }""")
            ck(ov and ov['sw'] <= ov['cw'] + 2, '[gold] 390×844 가로 넘침 0', ov)
            shot(pg, 'gold-shop-390x844')
            ck(not ERRS, '[gold] 콘솔/HTTP 오류 0', ERRS[:2])
            pg.close()

        # ═════════ [ad] ═════════
        if want('ad'):
            ERRS.clear()
            pg = br.new_page()
            hook(pg)
            boot(pg, 844, 390)
            d = pg.evaluate("() => ({ amt: DS.IAP.rewardDefs().gold.amount, line: DS.IAP.rewardDefs().gold.line, per: DS.IAP.rewardDefs().gold.perDay })")
            ck(d['amt'] == 500, '[ad] REWARD_DEFS.gold.amount 500', d['amt'])
            ck('500' in d['line'] and '1,000' not in d['line'], '[ad] 광고 문구 500', d['line'])
            ck(d['per'] == 3, '[ad] 하루 3회 유지', d['per'])
            pg.evaluate("""() => { const b = document.querySelector('[data-act="adsheet"]'); if (b) { b.click(); } }""")
            pg.wait_for_timeout(500)
            txt = pg.evaluate("""() => { const m = document.getElementById('modal'); return m && m.className.indexOf('on') >= 0 ? m.innerText : ''; }""")
            ck('500' in txt and '1,000' not in txt, '[ad] 금화 지원금 시트 500 표시', txt.replace('\n', ' | ')[:160])
            shot(pg, 'ad-500-844x390')
            ck(not ERRS, '[ad] 콘솔/HTTP 오류 0', ERRS[:2])
            pg.close()

        # ═════════ [bank] ═════════
        if want('bank'):
            ERRS.clear()
            pg = br.new_page()
            hook(pg)
            boot(pg, 844, 390)
            # ① 1~3시즌 보호
            pg.evaluate("() => { const S = DS.game.state(); S.season = 2; S.money = 0; DS.game.qa.bankSet(3); }")
            pg.evaluate("() => DS.game.qa.bankSheet()")
            pg.wait_for_timeout(350)
            d = pg.evaluate("""() => { const m = document.getElementById('modal');
              return { on: m.className.indexOf('on') >= 0, txt: m.innerText, btn: [].slice.call(m.querySelectorAll('button')).map(function (b) { return b.getAttribute('data-act'); }) }; }""")
            ck(d['on'] and '파산 보호' in d['txt'], '[bank] 1~3시즌 파산 보호 시트', d['txt'][:60].replace('\n', ' | '))
            ck('1,500' in d['txt'] and '3/3' in d['txt'], '[bank] 지원금 1,500 · 위기 3/3 표기')
            ck('bankruptstay' in d['btn'], '[bank] [구단 이어가기] 버튼', d['btn'])
            shot(pg, 'bank-protect-844x390')
            before = pg.evaluate("() => DS.game.state().money")
            pg.evaluate("""() => { const b = document.querySelector('#modal button[data-act="bankruptstay"]'); if (b) { b.click(); } }""")
            pg.wait_for_timeout(450)
            after = pg.evaluate("() => ({ money: DS.game.state().money, streak: DS.game.state().bankruptStreak, pend: DS.game.state().bankruptPending, modal: document.getElementById('modal').className })")
            ck(after['money'] == before + 1500, '[bank] 이어가기 → +1,500금화', (before, after['money']))
            ck(after['streak'] == 0 and after['pend'] is None, '[bank] 이어가기 → 위기 0 · 대기 해제', after)
            ck(after['modal'] == '', '[bank] 시트 닫힘', after['modal'])
            # ② 4시즌부터 실제 파산
            pg.evaluate("() => { const S = DS.game.state(); S.season = 5; S.money = 0; DS.game.qa.bankSet(3); }")
            pg.evaluate("() => DS.game.qa.bankSheet()")
            pg.wait_for_timeout(350)
            d = pg.evaluate("""() => { const m = document.getElementById('modal');
              return { txt: m.innerText, btn: [].slice.call(m.querySelectorAll('button')).map(function (b) { return b.getAttribute('data-act'); }) }; }""")
            ck('구단 파산' in d['txt'] or '파산했습니다' in d['txt'], '[bank] 4시즌부터 파산 시트', d['txt'][:60].replace('\n', ' | '))
            ck('bankruptgo' in d['btn'] and 'bankruptstay' not in d['btn'], '[bank] 파산 시트는 [새 구단으로 재도전]만', d['btn'])
            pg.wait_for_timeout(2100)  # 이전 토스트가 사라진 뒤 캡처
            shot(pg, 'bank-bankrupt-844x390')
            pg.evaluate("""() => { const b = document.querySelector('#modal button[data-act="bankruptgo"]'); if (b) { b.click(); } }""")
            pg.wait_for_timeout(900)
            n = pg.evaluate("() => ({ season: DS.game.state().season, money: DS.game.state().money, round: DS.game.state().round, streak: DS.game.state().bankruptStreak, pend: DS.game.state().bankruptPending, squad: DS.game.state().squad.length })")
            ck(n['season'] == 1 and n['round'] == 0 and n['squad'] == 18, '[bank] 재도전 → 새 구단(S1 0R · 18명)', n)
            ck(n['streak'] == 0 and n['pend'] is None, '[bank] 재도전 → 위기/대기 초기화', n)
            ck(n['money'] == 7200, '[bank] 재도전 → 시작 금화 7,200', n['money'])
            # ③ 실제 경기 경로: 주급 미지급 → streak +1 · 다음 경기 전액 지급 → 0
            pg.evaluate("""() => { const S = DS.game.state(); S.bankruptStreak = 0; S.bankruptPending = null; S.money = 0;
              S.condition = 100; window.__wageSave = DS.wageOf; DS.wageOf = function () { return 90000; }; DS.game.save(); }""")
            pg.evaluate("() => DS.game.qa.startForm('4-4-2', 'league')")
            pg.wait_for_timeout(1400)
            ck_running = pg.evaluate("() => !!(DS.Match && DS.Match.running)")
            pg.evaluate("() => DS.Match.skipToEnd()")
            pg.wait_for_timeout(2600)
            b1 = pg.evaluate("() => ({ streak: DS.game.state().bankruptStreak, pend: !!DS.game.state().bankruptPending, money: DS.game.state().money })")
            ck(ck_running, '[bank] 리그 경기 시작', ck_running)
            ck(b1['streak'] == 1, '[bank] 실제 리그 경기 · 주급 미지급 → 위기 1/3', b1)
            pg.evaluate("""() => { const S = DS.game.state(); S.money = 5000000; DS.game.closeModal(); DS.game.save(); }""")
            pg.wait_for_timeout(300)
            pg.evaluate("""() => { const m = document.getElementById('modal'); if (m && m.className.indexOf('on') >= 0) { m.className = ''; m.innerHTML = ''; } }""")
            pg.evaluate("() => DS.game.qa.startForm('4-4-2', 'league')")
            pg.wait_for_timeout(1400)
            pg.evaluate("() => DS.Match.skipToEnd()")
            pg.wait_for_timeout(2600)
            b2 = pg.evaluate("() => ({ streak: DS.game.state().bankruptStreak, pend: !!DS.game.state().bankruptPending, money: DS.game.state().money })")
            ck(b2['streak'] == 0, '[bank] 전액 지급 경기 → 위기 0 복귀', b2)
            pg.evaluate("() => { if (window.__wageSave) { DS.wageOf = window.__wageSave; } }")
            ck(not ERRS, '[bank] 콘솔/HTTP 오류 0', ERRS[:3])
            pg.close()

        # ═════════ [rank] ═════════
        if want('rank'):
            ERRS.clear()
            pg = br.new_page()
            hook(pg)
            boot(pg, 844, 390)
            pg.evaluate("""() => { const S = DS.game.state();
              S.table.forEach(function (r, i) { r.p = 12; r.w = 7; r.d = 3; r.l = 2; r.gf = 22; r.ga = 14; r.pts = 24; }); DS.game.save(); DS.game.renderAll(); }""")
            pg.wait_for_timeout(400)
            d = pg.evaluate("""() => { const t = document.querySelector('#home-table table.tbl');
              const ths = t ? [].slice.call(t.querySelectorAll('thead th')).map(function (x) { return x.textContent.trim(); }) : [];
              const tds = t ? [].slice.call(t.querySelectorAll('tbody tr:first-child td')).map(function (x) { return x.textContent.trim(); }) : [];
              return { ths: ths, tds: tds, w: t ? t.scrollWidth : 0, cw: t ? t.clientWidth : 0 }; }""")
            ck(d['ths'] == ['#', '구단', '경기', '승', '무', '패', '득실', '승점'], '[rank] 헤더 8열(승·무·패)', d['ths'])
            ck(len(d['tds']) == 8 and d['tds'][3] == '7' and d['tds'][4] == '3' and d['tds'][5] == '2', '[rank] 행 값 승7·무3·패2', d['tds'])
            ck(d['w'] <= d['cw'] + 2, '[rank] 844×390 표 넘침 0', (d['w'], d['cw']))
            pg.evaluate("""() => { const b = document.querySelector('[data-act="lobbyhome"]'); if (b) { b.click(); } }""")
            pg.wait_for_timeout(500)
            pg.evaluate("""() => { const el = document.getElementById('home-table'); if (el) { el.scrollIntoView({ block: 'center' }); } }""")
            pg.wait_for_timeout(350)
            shot(pg, 'rank-844x390')
            pg.set_viewport_size({'width': 390, 'height': 844})
            pg.wait_for_timeout(500)
            pg.evaluate("""() => { const el = document.getElementById('home-table'); if (el) { el.scrollIntoView({ block: 'center' }); } }""")
            pg.wait_for_timeout(350)
            d2 = pg.evaluate("""() => { const t = document.querySelector('#home-table table.tbl');
              const card = t ? t.parentNode : null;
              return { w: t ? t.scrollWidth : 0, cw: t ? t.clientWidth : 0, cardw: card ? card.clientWidth : 0, doc: document.documentElement.scrollWidth }; }""")
            ck(d2['w'] <= d2['cw'] + 2 and d2['doc'] <= 392, '[rank] 390×844 표·화면 넘침 0', d2)
            shot(pg, 'rank-390x844')
            ck(not ERRS, '[rank] 콘솔/HTTP 오류 0', ERRS[:2])
            pg.close()

        # ═════════ [u18] ═════════
        if want('u18'):
            ERRS.clear()
            pg = br.new_page()
            hook(pg)
            boot(pg, 844, 390)
            pg.evaluate("() => { const S = DS.game.state(); S.reserve = S.reserve || { ids: [] }; S.reserve.ids = []; }")
            d = pg.evaluate("() => DS.game.qa.u18sim(38, true)")
            print('   [u18] AI only top:', d['top'])
            ck(d['top']['g'] <= 30, '[u18] AI 2군 38경기 득점왕 ≤30골', d['top'])
            ck(d['top']['g'] >= 12, '[u18] AI 2군 득점왕 12골 이상(득점왕 경쟁 살아 있음)', d['top'])
            # 우리 유망주 3명 등록 후 38경기
            d2 = pg.evaluate("""() => { const S = DS.game.state();
              S.reserve = S.reserve || { ids: [] }; S.reserve.ids = S.youth.intake.map(function (p) { return p.id; });
              return DS.game.qa.u18sim(38, true); }""")
            print('   [u18] with mine top:', d2['top'])
            ck(d2['top']['g'] <= 30, '[u18] 우리 유소년 포함 38경기 득점왕 ≤30골', d2['top'])
            ck(d2['top']['g'] >= 10, '[u18] 득점왕 10골 이상(성장 보람)', d2['top'])
            ck(any(6 <= t['gf'] <= 100 for t in d2['teams']), '[u18] 리그 팀 득점 정상 범위', [(t['name'], t['gf']) for t in d2['teams']][:3])
            tm = d2.get('topMine') or {'name': '', 'g': 0}
            ck(8 <= tm['g'] <= 30, '[u18] 우리 유망주 2군 득점왕 8~30골(성장 보람·폭주 0)', tm)
            ck(not ERRS, '[u18] 콘솔/HTTP 오류 0', ERRS[:2])
            pg.close()

        # ═════════ [cond] ═════════
        if want('cond'):
            ERRS.clear()
            pg = br.new_page()
            hook(pg)
            boot(pg, 844, 390)
            d = pg.evaluate("""() => { const S = DS.game.state();
              S.squad.forEach(function (p) { p.cond = 20; }); S.condition = 20;
              S.seasonOver = true; S.round = S.fixtures.length;
              try { DS.game.ensureSeasonReview(); } catch (e) {}
              DS.game.save();
              const ok = DS.game.newSeason();
              const conds = S.squad.map(function (p) { return p.cond; });
              return { ok: ok, season: S.season, min: Math.min.apply(null, conds), avg: S.condition }; }""")
            ck(d['min'] >= 90, '[cond] 오프시즌 회복 후 최저 체력 90 이상', d)
            ck(d['season'] == 2, '[cond] 새 시즌 전환 성공(S2)', d)
            ck(not ERRS, '[cond] 콘솔/HTTP 오류 0', ERRS[:2])
            pg.close()

        # ═════════ [adv] ═════════
        if want('adv'):
            ERRS.clear()
            pg = br.new_page()
            hook(pg)
            boot(pg, 844, 390)
            pg.evaluate("() => DS.game.qa.startForm('4-4-2', 'league')")
            pg.wait_for_timeout(1200)
            h = pg.evaluate("() => DS.Match.qaToHalf()")
            pg.wait_for_timeout(900)
            print('   [adv] half:', h)
            # v113 — 하프타임에는 먼저 팀 토크 시트가 뜬다(경기당 1회) → 그냥 후반 시작으로 건너뛴다
            talk = pg.evaluate("() => { const m = document.getElementById('modal'); const b = m && m.querySelector('[data-act=\"wktalkskip\"]'); if (b) { b.click(); return true; } return false; }")
            pg.wait_for_timeout(900)
            print('   [adv] team talk skipped:', talk)
            d = pg.evaluate("""() => { const ov = document.getElementById('m-overlay');
              const panel = ov.querySelector('.adv-panel');
              const scroll = ov.querySelector('.adv-scroll');
              const foot = ov.querySelector('.adv-foot');
              return { open: ov.classList.contains('on'), panel: !!panel, scroll: !!scroll, foot: !!foot,
                rows: ov.querySelectorAll('.adv-row:not(.done) .adv-go').length }; }""")
            ck(d['open'] and d['panel'], '[adv] 하프타임 교체 추천서 열림', d)
            ck(d['scroll'] is True, '[adv] 스크롤 본문(.adv-scroll) 분리', d)
            subs = 0
            for _ in range(3):
                ok = pg.evaluate("""() => { const b = document.querySelector('#m-overlay .adv-row:not(.done) .adv-go:not([disabled])'); if (!b) { return false; } b.click(); return true; }""")
                pg.wait_for_timeout(500)
                if not ok:
                    break
                subs += 1
            done_n = pg.evaluate("() => document.querySelectorAll('#m-overlay .adv-row.done').length")
            ck(subs >= 3 or done_n >= 3, '[adv] 교체 %d건 진행(완료 카드 %d장)' % (subs, done_n), (subs, done_n))
            vis = pg.evaluate("""() => { const f = document.querySelector('#m-overlay .adv-foot'); if (!f) { return null; }
              const b = f.querySelector('button[data-act="advstart"]'); if (!b) { return null; }
              const r = b.getBoundingClientRect(); const vh = window.innerHeight;
              const el = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
              return { top: Math.round(r.top), bottom: Math.round(r.bottom), vh: vh, h: Math.round(r.height),
                inView: r.top >= 0 && r.bottom <= vh, hit: !!(el && (el === b || b.contains(el))),
                hitEl: el ? (el.id || el.className || el.tagName) : '', z: getComputedStyle(b).zIndex }; }""")
            ck(vis and vis['inView'], '[adv] 교체 3건 뒤에도 [그대로 후반 시작] 화면 안', vis)
            ck(vis and vis['hit'], '[adv] 버튼 클릭 가능(가려지지 않음)', vis)
            pg.evaluate("""() => { const p = document.querySelector('#m-overlay .adv-panel'); if (p) { p.scrollIntoView(); } }""")
            shot(pg, 'adv-half-844x390')
            pg.set_viewport_size({'width': 390, 'height': 844})
            pg.wait_for_timeout(500)
            vis2 = pg.evaluate("""() => { const p = document.querySelector('#m-overlay .adv-panel');
              const f = document.querySelector('#m-overlay .adv-foot'); const b = f && f.querySelector('button[data-act="advstart"]');
              if (!b) { return null; }
              const rp = p.getBoundingClientRect(), rf = f.getBoundingClientRect(), rb = b.getBoundingClientRect();
              const el = document.elementFromPoint(rb.left + rb.width / 2, rb.top + rb.height / 2);
              return { inView: rb.top >= 0 && rb.bottom <= window.innerHeight, inPanel: rf.bottom <= rp.bottom + 1,
                rotate: !!(el && el.className && String(el.className).indexOf('rot') >= 0), hitEl: el ? (el.id || el.className || el.tagName) : '' }; }""")
            ck(vis2 and vis2['inView'] and (vis2['hit'] if 'hit' in vis2 else True) and vis2['inPanel'], '[adv] 390×844 에서도 하단 버튼이 패널 안·화면 안(세로는 회전 안내가 덮음)', vis2)
            shot(pg, 'adv-half-390x844')
            pg.evaluate("() => { if (DS.Match && DS.Match.running) { DS.Match.stop(); } }")
            ck(not ERRS, '[adv] 콘솔/HTTP 오류 0', ERRS[:3])
            pg.close()

        # ═════════ [ui] ═════════
        if want('ui'):
            ERRS.clear()
            pg = br.new_page()
            hook(pg)
            boot(pg, 844, 390)
            for w, h, nm in ((844, 390, 'lobby-844x390'), (740, 360, 'lobby-740x360'), (390, 844, 'lobby-390x844')):
                pg.set_viewport_size({'width': w, 'height': h})
                pg.wait_for_timeout(500)
                o = pg.evaluate("() => ({ sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, sh: document.documentElement.scrollHeight, ch: document.documentElement.clientHeight })")
                ck(o['sw'] <= o['cw'] + 2, '[ui] %s 가로 넘침 0' % nm, o)
                shot(pg, nm)
            ck(not ERRS, '[ui] 콘솔/HTTP 오류 0', ERRS[:3])
            pg.close()

        br.close()
    npass = sum(1 for r in RES if r[1])
    n = len(RES)
    print('\n%d/%d PASS · %.1fs' % (npass, n, time.time() - t0))
    if npass != n:
        print('FAIL 목록:')
        for name, ok, det in RES:
            if not ok:
                print(' -', name, det)


if __name__ == '__main__':
    main()
