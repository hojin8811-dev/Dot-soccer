#!/usr/bin/env python3
"""v173 검수 — 전술 카드 해금(보급형 3장 + 6,000/10,000/15,000) · 기존 세이브 호환 · 컨디션 드링크 버프(-15%).

  A ver    — index.html ?v=173&b=204(251곳) · sw CACHE dot-soccer-v173-20261214-1 · manifest
             css/v173.css · js/i18n/v173-*.js 6개 · data.js 보급형 3장/가격표 · game.js·match.js 표식
  B syntax — js 전 파일 new Function 문법 오류 0
  C new    — 844×390 실클릭 창단: 금화 7,200 · 덱 보급형 3장만 · 보유 3/27 · 잠금 24장 · 다음 해금 6,000
  D unlock — 덱 편성에서 [6,000 해금] 실클릭: 금화 7,200→1,200 · 보유 4/27 · 다음 10,000 ·
             잠금 카드는 덱에 못 들어가고 잠긴 채 남는다 · 금화 부족 시 차감 0 안내
  E ladder — 세이브(금화 60,000)에서 4장 연속 해금: 6,000 → 10,000 → 15,000 → 15,000(상한) ·
             해금 카드를 덱에 넣고 실제 경기 손패·발동까지
  F compat — 기존 세이브(S.deck 6장 · S.cards 없음): 덱 6장 그대로 · 6장 자동 해금(보유 9/27) ·
             잠금 18장 · 경기 손패에 잠긴 카드 0
  G drink  — 드링크 실클릭 → 버프 표시(로비 배지·컨디션 바·컨디션 팝업) → 실제 경기 체력 소모 ×0.85 실측 →
             경기 후 버프 1회 소모(해제) · 결과서 -15% 표시 · 다음 경기 배율 1.0 복귀
  H i18n   — 영어 화면: 새 문구(잠금·해금·보유·드링크 버프) 영어, 한글 잔재 0
  I vert   — 390×844 세로: 가로 전환 안내 · NaN 0 · 콘솔 오류 0 · HTTP 404 0

  python3 scripts/v173_check.py
  DS_ONLY=ver,new python3 scripts/v173_check.py
"""
import os, sys, json, copy, functools, http.server, socketserver, threading, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/localdeb/root/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9573'))
ONLY = [s for s in os.environ.get('DS_ONLY', '').split(',') if s]
OUT = os.environ.get('OUT', '/workspace/downloads/v173')
os.makedirs(OUT, exist_ok=True)
BASE = 'http://127.0.0.1:%d/' % PORT
Q = '?v=173&b=204'
RES, ERRS, HERR = [], [], []


def want(sec):
    return (not ONLY) or (sec in ONLY)


def ck(ok, name, detail=''):
    RES.append((name, bool(ok), str(detail)))
    print(('PASS ' if ok else 'FAIL ') + name + (('  [' + str(detail)[:340] + ']') if detail != '' else ''), flush=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()


def hook(pg):
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:240]))

    def _resp(r):
        try:
            if r.status >= 400 and 'favicon' not in r.url:
                HERR.append('%s %s' % (r.status, r.url))
        except Exception:
            pass
    pg.on('response', _resp)

    def _con(m):
        if m.type != 'error':
            return
        t = m.text[:200]
        if 'Failed to load resource' in t or 'favicon' in t or 'mangomarket' in t:
            return
        ERRS.append('console: ' + t)
    pg.on('console', _con)


def shot(pg, name):
    p = os.path.join(OUT, name + '.png')
    pg.screenshot(path=p)
    return p


def new_ctx(b, w=844, h=390, lang='ko'):
    ctx = b.new_context(viewport={'width': w, 'height': h}, locale='ko-KR' if lang == 'ko' else 'en-US')
    pg = ctx.new_page()
    hook(pg)
    return ctx, pg


BASE_SAVE = json.loads(json.load(open('/workspace/ds-v167-work/v167-save.json', encoding='utf-8'))['dot-soccer-v3-save'])


def make_save(money=20000, cond=100, rest_used=False, deck=None, no_cards=True):
    """검수용 세이브 — 덱·금화·컨디션만 맞춘다(전력·일정·선수는 원본 그대로)."""
    s = copy.deepcopy(BASE_SAVE)
    s['division'] = 2
    s['startFix'] = 102
    s['totals']['matches'] = 1
    s['transfer'] = {'season': -1, 'round': -1, 'listings': [], 'myListings': [], 'sold': 0, 'bought': 0}
    for f in ('found', 'country', 'mgrPick', 'draft'):
        s.setdefault('secretary', {})[f] = True
    s['openLegend'] = {'seen': True, 'got': True, 'pic': 11, 'name': ''}
    sq = copy.deepcopy(s['squad'][:18])
    s['squad'] = sq
    s['lineup'] = [p['id'] for p in sq[:11]]
    s['bench'] = [p['id'] for p in sq[11:18]]
    y = s['youth']
    y['intake'] = []
    y['promoN'] = 0
    y['promoSeason'] = 0
    y['gradAsk'] = []
    s['v44'] = {'ceremony': None}
    s['money'] = money
    s['condition'] = cond
    for p in s['squad']:
        p['cond'] = cond
    if rest_used:
        s['restRound'] = s.get('round', 0)
    if deck is not None:
        s['deck'] = list(deck)
    if no_cards:
        s.pop('cards', None)
        s.pop('cardBuys', None)
        s.pop('drinkBuff', None)
    return s


def seed(pg, save, lang='ko'):
    d = {'dot-soccer-v3-save': json.dumps(save, ensure_ascii=False), 'dot-soccer-lang': lang}
    pg.goto(BASE + 'manifest.webmanifest', wait_until='domcontentloaded')
    pg.evaluate("(js)=>{ localStorage.clear(); eval(js); }",
                ''.join('localStorage.setItem(%s,%s);' % (json.dumps(k), json.dumps(v)) for k, v in d.items()))


def mtext(pg):
    return pg.evaluate("()=>{const m=document.getElementById('modal'); return (m&&m.className.indexOf('on')>=0)?m.innerText.replace(/\\s+/g,' '):'';}")


def body(pg):
    return pg.evaluate("()=>(document.body.innerText||'').replace(/\\s+/g,' ')")


def dismiss(pg, n=12):
    """화면을 덮은 시트·비서 창·주간 정산 창을 실제로 닫는다(유저가 눌러야 하는 것과 같은 버튼)."""
    for _ in range(n):
        acted = False
        for sel in ['[data-act="fdbrief"]', '[data-act="sectskip"]', '[data-act="advstart"]', '#m-sec .sc-x',
                    '#modal [data-act="wktalkskip"]', '#modal [data-act="closemodal"]',
                    '#modal .x', '#op-skip']:
            el = pg.query_selector(sel)
            if el and el.is_visible():
                try:
                    el.click(timeout=1500)
                    acted = True
                    pg.wait_for_timeout(380)
                except Exception:
                    pass
        if not acted:
            break


def close_adv(pg):
    """하프타임 추천서만 닫는다([그대로 후반 시작]) — 결과서는 건드리지 않는다."""
    for _ in range(3):
        el = pg.query_selector('[data-act="advstart"]')
        if el and el.is_visible():
            try:
                el.click(timeout=2000)
                pg.wait_for_timeout(400)
            except Exception:
                pass
        else:
            break


def click_user(pg, sel, label, tries=5, wait=600, nodismiss=False):
    """덮인 창을 닫은 뒤 그 요소를 '실제 마우스 클릭'으로 누른다.
    같은 data-act 가 다른 탭에도 있으므로(예: 전술 덱 버튼이 로비·마이팀 양쪽) 보이는 것만 누른다."""
    for _ in range(tries):
        if not nodismiss:
            dismiss(pg, 4)
        els = pg.query_selector_all(sel)
        for el in els:
            try:
                if not el.is_visible():
                    continue
            except Exception:
                continue
            try:
                el.click(timeout=2500)
                pg.wait_for_timeout(wait)
                return True
            except Exception:
                continue
        pg.wait_for_timeout(400)
    ck(False, 'CLICK ' + label, sel)
    return False


def to_lobby(pg, save, lang='ko', extra=''):
    seed(pg, save, lang)
    pg.goto(BASE + 'index.html?lang=%s&noopening=1%s&' % (lang, extra) + Q[1:], wait_until='load')
    pg.wait_for_timeout(2600)
    if pg.query_selector('#title-start'):
        try:
            pg.click('#title-start', timeout=5000)
            pg.wait_for_timeout(2200)
        except Exception:
            pass          # 세로 화면(390×844)은 회전 안내가 덮어 클릭이 막힌다 — 화면 확인만 한다
    try:
        dismiss(pg)
    except Exception:
        pass
    return pg


def found_club(pg, club='테스트 FC'):
    """새 구단 창단 — 유저가 누르는 버튼만으로 끝까지(국가 → 구단명 → 감독 → 신인 5장)."""
    pg.goto(BASE + 'index.html?lang=ko&noopening=1&' + Q[1:], wait_until='load')
    pg.wait_for_timeout(2500)
    if pg.query_selector('#title-start'):
        pg.click('#title-start', timeout=5000)
        pg.wait_for_timeout(2300)
    dismiss(pg)
    if pg.query_selector('[data-act="fdcountry"][data-c="KR"]'):
        pg.click('[data-act="fdcountry"][data-c="KR"]', timeout=5000)
        pg.wait_for_timeout(1300)
        dismiss(pg)
    if pg.query_selector('#fdw-name'):
        pg.fill('#fdw-name', club)
        pg.wait_for_timeout(200)
        pg.click('[data-act="fddone"]', timeout=5000)
        pg.wait_for_timeout(1300)
        dismiss(pg)
    if pg.query_selector('.fdm-card'):
        pg.click('.fdm-card', timeout=5000)
        pg.wait_for_timeout(1500)
        dismiss(pg)
    for i in range(5):
        el = pg.query_selector('[data-act="fddflip"][data-i="%d"]' % i)
        if el:
            el.click(timeout=3000)
            pg.wait_for_timeout(260)
    if pg.query_selector('#fdd-done'):
        pg.click('#fdd-done', timeout=5000)
        pg.wait_for_timeout(1300)
        dismiss(pg)
    if pg.query_selector('[data-act="fddcommit"]'):
        pg.click('[data-act="fddcommit"]', timeout=5000)
        pg.wait_for_timeout(1600)
    dismiss(pg)
    return pg


def st_cards(pg):
    return pg.evaluate("""()=>({money:DS.game.state().money, deck:(DS.game.state().deck||[]).slice(),
      cards:(DS.game.state().cards||[]).slice(), buys:DS.game.cards.buys(),
      owned:DS.game.cards.owned(), total:DS.game.cards.total(), price:DS.game.cards.price(),
      locked:DS.game.cards.locked(),
      drinkBuff:DS.game.state().drinkBuff||0, cond:DS.game.state().condition})""")


def open_deck(pg):
    return click_user(pg, '[data-act="deck"]', '전술 덱 버튼')


def kickoff(pg):
    ok = click_user(pg, '[data-act="kickoff"]', '킥오프 버튼', tries=4, wait=1800)
    dismiss(pg, 3)
    return ok


def sim(pg, minutes):
    pg.evaluate("(m)=>{try{DS.Match.qaSim({maxMin:m});}catch(e){}}", minutes)
    pg.wait_for_timeout(500)


def wait_report(pg, tmax=30):
    t0 = time.time()
    rtxt = ''
    while time.time() - t0 < tmax:
        rtxt = mtext(pg)
        if '경기 결과' in rtxt or 'Match report' in rtxt:
            break
        pg.wait_for_timeout(400)
    return rtxt


def nan_check(pg):
    return pg.evaluate("""()=>{
      const bad=[]; const body=(document.body.innerText||'');
      if (/NaN|undefined%|Infinity/.test(body)) bad.push('body');
      try { const s=JSON.stringify(DS.game.state()); if (/NaN/.test(s)) bad.push('state'); } catch(e){}
      try { const m=document.getElementById('modal'); if (m && /NaN|undefined%/.test(m.innerText||'')) bad.push('modal'); } catch(e){}
      return bad;
    }""")


# ═══════════════════════════ 실행 ═══════════════════════════
with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--no-sandbox'])

    # ── A. 버전·캐시·코드 표식 ────────────────────────────────
    if want('ver'):
        idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
        sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
        man = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
        dj = open(os.path.join(REPO, 'js/data.js'), encoding='utf-8').read()
        gj = open(os.path.join(REPO, 'js/game.js'), encoding='utf-8').read()
        mj = open(os.path.join(REPO, 'js/match.js'), encoding='utf-8').read()
        ck(idx.count('?v=173&b=204') >= 250, 'A1 index.html 쿼리 ?v=173&b=204', idx.count('?v=173&b=204'))
        ck('?v=172&b=203' not in idx, 'A2 옛 쿼리 b=203 잔재 0', idx.count('?v=172&b=203'))
        ck("var CACHE = 'dot-soccer-v173-20261214-1';" in sw, 'A3 sw CACHE dot-soccer-v173-20261214-1', '')
        ck('./css/v173.css?v=173&b=204' in sw, 'A4 sw 프리캐시 v173 css', '')
        ck('./js/i18n/v173-en.js?v=173&b=204' in sw, 'A5 sw 프리캐시 v173 사전', '')
        ck('?v=173&b=204' in man, 'A6 manifest start_url v173', '')
        ck('css/v173.css?v=173&b=204' in idx, 'A7 index 가 css/v173.css 로드', '')
        ck(idx.count('js/i18n/v173-') == 6, 'A8 index 에 v173 사전 6줄', idx.count('js/i18n/v173-'))
        ck("DS.BASIC_CARDS = ['bpress', 'bguard', 'bpass']" in dj, 'A9 data.js 보급형 기본 카드 3장', '')
        ck("DS.CARD_UNLOCK_PRICES = [6000, 10000, 15000]" in dj, 'A10 data.js 해금 가격표 6,000/10,000/15,000', '')
        ck("cost: 34, dur: 14" in dj and "cost: 32, dur: 16" in dj and "cost: 30, dur: 16" in dj,
           'A11 보급형 3장은 해금 카드보다 코스트 높고 지속 짧다', '')
        ck('function cardUnlock(' in gj and 'function cardMigrate(' in gj, 'A12 game.js 카드 해금·세이브 호환', '')
        ck("data-act=\\\"cardunlock\\\"" in gj or 'data-act="cardunlock"' in gj, 'A13 덱 편성 [해금] 버튼', '')
        ck('DRINK_BUFF_K = 0.85' in gj and 'drinkBuffTake' in gj, 'A14 game.js 드링크 버프(×0.85 · 1경기)', '')
        ck('v42cfg.drinkDrainK' in mj, 'A15 match.js 엔진 체력 소모 배율', '')
        ck('d.money = 7200' in gj or 'money: 7200' in gj, 'A16 시작 금화 7,200 유지', '')

    # ── B. JS 문법 ───────────────────────────────────────────
    if want('syntax'):
        ctx, pg = new_ctx(br)
        pg.goto(BASE + 'manifest.webmanifest', wait_until='domcontentloaded')
        files = []
        for root, _dirs, fs in os.walk(os.path.join(REPO, 'js')):
            for f in fs:
                if f.endswith('.js'):
                    files.append(os.path.relpath(os.path.join(root, f), REPO).replace('\\', '/'))
        bad = pg.evaluate("""(files)=>{const out=[]; for (const f of files){ try{ new Function(f.src); }catch(e){ out.push(f+' :: '+e.message); } } return out;}""",
                          [{'src': open(os.path.join(REPO, f), encoding='utf-8').read()} for f in files])
        ck(len(files) >= 190, 'B1 js 파일 수', len(files))
        ck(not bad, 'B2 js 문법 오류 0 (new Function)', json.dumps(bad, ensure_ascii=False)[:280])
        ctx.close()

    # ── C. 새 구단 — 금화 7,200 · 보급형 3장 ───────────────────
    if want('new'):
        ERRS.clear(); HERR.clear()
        ctx, pg = new_ctx(br)
        found_club(pg)
        s = st_cards(pg)
        ck(s['money'] == 7200, 'C1 새 구단 시작 금화 7,200', s['money'])
        ck(s['deck'] == ['bpress', 'bguard', 'bpass'], 'C2 시작 덱 = 보급형 3장', s['deck'])
        ck(s['owned'] == 3 and s['total'] == 27 and len(s['locked']) == 24,
           'C3 보유 3/27 · 잠금 24장', '%s/%s · locked %s' % (s['owned'], s['total'], len(s['locked'])))
        ck(s['price'] == 6000 and s['buys'] == 0, 'C4 첫 해금 가격 6,000', '%s (buys %s)' % (s['price'], s['buys']))
        ck(s['cards'] == [], 'C5 S.cards 비어 있음(기본 3장은 항상 보유)', s['cards'])
        open_deck(pg)
        t = mtext(pg)
        ck('전술 카드 덱 · 3/6' in t, 'C6 덱 편성 — 보급형 3장 편성', t[:60])
        ck('보유 카드 3/27장' in t and '다음 해금 6,000' in t, 'C7 보유 3/27 · 다음 해금 6,000 표시', t[:120])
        nlock = pg.evaluate("()=>document.querySelectorAll('#modal .deckrow.lock').length")
        nrow = pg.evaluate("()=>document.querySelectorAll('#modal .deckrow').length")
        ck(nlock == 24 and nrow == 27, 'C8 잠긴 카드 행 24개 / 전체 27행', '%s / %s' % (nlock, nrow))
        nun = pg.evaluate("()=>document.querySelectorAll('#modal .deckrow .dunlock').length")
        ck(nun == 24, 'C9 [해금] 버튼 24개', nun)
        ck('보급형 압박' in t and '보급형 수비' in t and '보급형 짧은 패스' in t, 'C10 보급형 3장 이름', '')
        pg.evaluate("()=>{const b=document.querySelector('#modal .sheet-body'); if(b) b.scrollTop=0;}")
        pg.wait_for_timeout(250)
        shot(pg, 'v173-01-new-deck')
        # 잠긴 카드를 덱에 넣으려 하면 막힌다(잠금 행은 편성 버튼이 아니라 해금 버튼만 있다)
        ck(pg.query_selector('#modal .deckrow.lock [data-act="deckpick"]') is None,
           'C11 잠긴 카드 행에 [추가] 버튼 없음(해금 버튼만)', '')
        ck(not nan_check(pg), 'C12 NaN/undefined 0', nan_check(pg))
        ck(not ERRS, 'C13 콘솔 오류 0', ' | '.join(ERRS[:3]))
        ck(not HERR, 'C14 HTTP 404 0', ' | '.join(HERR[:3]))

        # ── D. 첫 해금 6,000 + 금화 부족 ──────────────────────
        if want('unlock'):
            m0 = s['money']
            click_user(pg, '#modal .deckrow.lock .dunlock[data-k="gegen"]', '게겐프레싱 6,000 해금', wait=900, nodismiss=True)
            s1 = st_cards(pg)
            ck(s1['money'] == m0 - 6000, 'D1 첫 해금 6,000 차감 (7,200 → 1,200)', s1['money'])
            ck('gegen' in s1['cards'] and s1['owned'] == 4, 'D2 게겐프레싱 해금 · 보유 4/27', s1['cards'])
            ck(s1['buys'] == 1 and s1['price'] == 10000, 'D3 다음 해금 가격 10,000', '%s (buys %s)' % (s1['price'], s1['buys']))
            t1 = mtext(pg)
            on_row = pg.evaluate("()=>{const r=document.querySelector('#modal .deckrow[data-k=\"gegen\"]'); return r?(r.className.indexOf('on')>=0):false;}")
            ck('전술 카드 덱 · 4/6' in t1 and on_row, 'D4 해금한 카드가 덱 초안에 바로 편성(4/6)', '%s · %s' % (t1[:40], on_row))
            t2 = mtext(pg)
            ck('보유 카드 4/27장' in t2 and '다음 해금 10,000' in t2, 'D5 해금 뒤 요약 줄 갱신', t2[:110])
            nlock2 = pg.evaluate("()=>document.querySelectorAll('#modal .deckrow.lock').length")
            ck(nlock2 == 23, 'D6 잠금 23장으로 감소', nlock2)
            shot(pg, 'v173-02-unlock-6000')
            # 금화 1,200 — 2장째(10,000)는 살 수 없다: 눌러도 차감 0 + 안내
            click_user(pg, '#modal .deckrow.lock .dunlock[data-k="build"]', '두 번째 해금 시도(금화 부족)', wait=700, nodismiss=True)
            s2 = st_cards(pg)
            toast = pg.evaluate("()=>{const t=document.getElementById('toast'); return t?t.innerText.replace(/\\s+/g,' '):'';}")
            ck(s2['money'] == 1200, 'D7 금화 부족 시 차감 0', s2['money'])
            ck(s2['buys'] == 1 and s2['owned'] == 4, 'D8 금화 부족 시 해금 안 됨', s2['owned'])
            ck('금화가 부족합니다' in toast, 'D9 금화 부족 안내 토스트', toast[:120])
            shot(pg, 'v173-03-unlock-poor')
            ck(not ERRS, 'D10 콘솔 오류 0', ' | '.join(ERRS[:3]))
        ctx.close()

    # ── E. 해금 사다리 6,000 → 10,000 → 15,000 → 15,000 ──────
    if want('ladder'):
        ERRS.clear(); HERR.clear()
        ctx, pg = new_ctx(br)
        to_lobby(pg, make_save(money=60000, cond=100, deck=['bpress', 'bguard', 'bpass']))
        s0 = st_cards(pg)
        ck(s0['money'] == 60000, 'E1 세이브 금화 60,000', s0['money'])
        ck(s0['deck'] == ['bpress', 'bguard', 'bpass'], 'E1b 보급형 3장 덱에서 시작(빈자리 3칸)', s0['deck'])
        open_deck(pg)
        want_keys = ['setpiece', 'trigger', 'offside', 'roar']
        prices = [6000, 10000, 15000, 15000]
        for i, k in enumerate(want_keys):
            before = st_cards(pg)
            click_user(pg, '#modal .deckrow.lock .dunlock[data-k="%s"]' % k, '%s 해금' % k, wait=800, nodismiss=True)
            after = st_cards(pg)
            ck(after['money'] == before['money'] - prices[i], 'E2-%d %s 해금 가격 %s' % (i + 1, k, prices[i]),
               '%s → %s' % (before['money'], after['money']))
            ck(after['buys'] == i + 1, 'E3-%d 해금 장수 %d' % (i + 1, i + 1), after['buys'])
            if i < 3:
                ck(after['price'] == prices[i + 1] if i + 1 < 3 else after['price'] == 15000,
                   'E4-%d 다음 해금 가격 %s' % (i + 1, prices[min(i + 1, 3)]), after['price'])
        s3 = st_cards(pg)
        ck(s3['money'] == 60000 - sum(prices), 'E5 네 장 합계 46,000 차감', s3['money'])
        ck(s3['price'] == 15000, 'E6 3장째 이후 15,000 상한 고정', s3['price'])
        ck(all(k in s3['cards'] for k in want_keys), 'E7 네 장 모두 보유 목록에', s3['cards'])
        shot(pg, 'v173-04-ladder-15000')
        # 덱에 넣고 저장 → 실제 경기 손패/발동
        click_user(pg, '#modal [data-act="decksave"]', '덱 저장', wait=800, nodismiss=True)
        s4 = st_cards(pg)
        ck(len(s4['deck']) == 6 and len(set(want_keys) & set(s4['deck'])) >= 3,
           'E8 덱 6장 저장(해금 카드 포함)', s4['deck'])
        kickoff(pg)
        ck(pg.evaluate("()=>!!(DS.Match&&DS.Match.running)"), 'E9 경기 시작', '')
        hand = pg.evaluate("()=>{try{return DS.Match.v173().hand;}catch(e){return null;}}")
        ck(bool(hand) and len(hand) == 3, 'E10 손패 3장', hand)
        ck(bool(hand) and all(h in s4['deck'] for h in hand), 'E11 손패는 덱에서만', hand)
        sim(pg, 70)
        dismiss(pg, 6)
        mom = pg.evaluate("()=>{try{return DS.Match.handState().momentum;}catch(e){return -1;}}")
        fired = None
        t0 = time.time()
        while time.time() - t0 < 25 and fired is None:
            for k in hand or []:
                for el in pg.query_selector_all('#m-hand [data-act="playcard"][data-k="%s"]' % k):
                    try:
                        if not el.is_visible() or el.is_disabled():
                            continue
                        el.click(timeout=2000)
                        pg.wait_for_timeout(350)
                        vchk = pg.evaluate("()=>{try{return DS.Match.v173().cards;}catch(e){return [];}}")
                        if k in vchk:
                            fired = k
                            break
                    except Exception:
                        continue
                if fired:
                    break
            if fired is None:
                sim(pg, 3)
        ck(mom >= 0, 'E11b 경기 중 모멘텀 측정', mom)
        v173 = pg.evaluate("()=>{try{return DS.Match.v173();}catch(e){return null;}}")
        ck(bool(v173) and (fired in (v173 or {}).get('cards', [])) if fired else False,
           'E12 손패 카드 실클릭 발동', '%s / %s' % (fired, (v173 or {}).get('cards')))
        shot(pg, 'v173-05-match-hand')
        sim(pg, 45)
        rtxt = wait_report(pg)
        ck('경기 결과' in rtxt, 'E13 경기 결과서', rtxt[:70])
        s5 = st_cards(pg)
        ck(s5['money'] >= 0, 'E14 경기 뒤 금화 정상', s5['money'])
        ck(not nan_check(pg), 'E15 NaN/undefined 0', nan_check(pg))
        ck(not ERRS, 'E16 콘솔 오류 0', ' | '.join(ERRS[:3]))
        ctx.close()

    # ── F. 기존 세이브 호환 — 덱 카드 자동 해금 ────────────────
    if want('compat'):
        ERRS.clear(); HERR.clear()
        ctx, pg = new_ctx(br)
        old_deck = ['gegen', 'halfspace', 'isolate', 'build', 'tikitaka', 'longshot']
        to_lobby(pg, make_save(money=20000, cond=100, deck=old_deck))
        s = st_cards(pg)
        ck(s['deck'] == old_deck, 'F1 기존 덱 6장 그대로', s['deck'])
        ck(s['owned'] == 9 and len(s['locked']) == 18, 'F2 덱 6장 자동 해금(보유 9/27 · 잠금 18)',
           '%s · %s' % (s['owned'], len(s['locked'])))
        ck(all(k in s['cards'] for k in old_deck), 'F3 덱 카드가 S.cards 에 자동 등록', s['cards'])
        ck(s['buys'] == 0 and s['price'] == 6000, 'F4 자동 해금은 구매로 세지 않음(첫 해금 6,000)', '%s/%s' % (s['buys'], s['price']))
        open_deck(pg)
        t = mtext(pg)
        ck('전술 카드 덱 · 6/6' in t, 'F5 덱 편성 6/6 유지', t[:50])
        ck('보유 카드 9/27장' in t and '다음 해금 6,000' in t, 'F6 보유 9/27 · 다음 해금 6,000', t[:110])
        nlock = pg.evaluate("()=>document.querySelectorAll('#modal .deckrow.lock').length")
        ck(nlock == 18, 'F7 잠금 18행', nlock)
        shot(pg, 'v173-06-compat-deck')
        click_user(pg, '#modal [data-act="closemodal"]', '덱 닫기', wait=600, nodismiss=True)
        kickoff(pg)
        ck(pg.evaluate("()=>!!(DS.Match&&DS.Match.running)"), 'F8 기존 세이브로 경기 시작', '')
        hand = pg.evaluate("()=>{try{return DS.Match.v173().hand;}catch(e){return null;}}")
        ck(bool(hand) and all(h in old_deck for h in hand), 'F9 손패가 기존 덱 카드', hand)
        ck(bool(hand) and not any(h in s['locked'] for h in hand), 'F10 손패에 잠긴 카드 0', hand)
        sim(pg, 95)
        wait_report(pg)
        ck(not ERRS, 'F11 콘솔 오류 0', ' | '.join(ERRS[:3]))
        ctx.close()

    # ── G. 드링크 버프 — 표시 → 엔진 ×0.85 실측 → 경기 후 해제 ──
    if want('drink'):
        ERRS.clear(); HERR.clear()
        drops = {}
        for tag in ['off', 'on']:
            ctx, pg = new_ctx(br)
            to_lobby(pg, make_save(money=20000, cond=90, rest_used=True))
            b0 = st_cards(pg)
            ck(b0['drinkBuff'] == 0, 'G%s1 시작 시 드링크 버프 없음' % tag, b0['drinkBuff'])
            if tag == 'on':
                ck(pg.query_selector('.lb-badges .lb-drinkbuff') is None, 'Gon2 드링크 전 배지 없음', '')
                click_user(pg, '.lb-cond[data-act="conddrink"]', '로비 컨디션 드링크', wait=900)
                s1 = st_cards(pg)
                ck(s1['drinkBuff'] == 1, 'Gon3 드링크 → 버프 1경기 켜짐', s1['drinkBuff'])
                ck(s1['money'] == b0['money'] - 600, 'Gon4 드링크 600원 차감', '%s → %s' % (b0['money'], s1['money']))
                ck(s1['cond'] > b0['cond'], 'Gon5 컨디션 회복도 함께', '%s → %s' % (b0['cond'], s1['cond']))
                badge = pg.evaluate("()=>{const e=document.querySelector('.lb-badges .lb-drinkbuff'); return e?e.innerText.replace(/\\s+/g,' '):'';}")
                ck('-15%' in badge, 'Gon6 로비 배지에 버프 표시', badge)
                bw = pg.evaluate("()=>{const e=document.querySelector('.lb-badges .lb-drinkbuff'); if(!e) return null; const r=e.getBoundingClientRect(); const row=e.parentNode.getBoundingClientRect(); return {w:r.width, right:r.right, rowRight:row.right, clipped:e.scrollWidth>e.clientWidth+1};}")
                ck(bool(bw) and not bw['clipped'] and bw['right'] <= bw['rowRight'] + 0.5, 'Gon6b 배지가 잘리거나 넘치지 않음', bw)
                sub = pg.evaluate("()=>{const e=document.querySelector('.lb-cond'); return e?e.innerText.replace(/\\s+/g,' '):'';}")
                ck('-15%' in sub, 'Gon7 컨디션 바에 -15% 표시', sub)
                shot(pg, 'v173-07-lobby-drinkbuff')
                # 컨디션 팝업에서도 버프가 보인다(게이트 팝업 실경로: 컨디션 30 미만일 때)
                open_cond = pg.evaluate("()=>{try{DS.game.openCondModal('league'); return true;}catch(e){return false;}}")
                pg.wait_for_timeout(600)
                ct = mtext(pg)
                ck('드링크 버프 적용 중' in ct and '-15%' in ct, 'Gon8 컨디션 팝업에 버프 줄', ct[:120])
                shot(pg, 'v173-08-cond-modal-buff')
                dismiss(pg)
            kickoff(pg)
            ck(pg.evaluate("()=>!!(DS.Match&&DS.Match.running)"), 'G%s9 경기 시작' % tag, '')
            v0 = pg.evaluate("()=>{try{return DS.Match.v173();}catch(e){return null;}}")
            ck((v0 or {}).get('drainK') == (0.85 if tag == 'on' else 0),
               'G%s10 엔진 체력 소모 배율 %s' % (tag, '0.85' if tag == 'on' else '없음(1.0)'), (v0 or {}).get('drainK'))
            sim(pg, 60)
            rows = pg.evaluate("()=>{try{return DS.Match.v130().players.filter(p=>p.side==='home'&&!p.off);}catch(e){return [];}}")
            drop = sum([(r['stam0'] or 0) - (r['stam'] or 0) for r in rows])
            drops[tag] = (drop, len(rows))
            ck(drop > 0 and len(rows) >= 10, 'G%s11 60분 체력 소모 실측' % tag, '%s (%s명)' % (drop, len(rows)))
            sim(pg, 40)
            close_adv(pg)           # 하프타임 추천서가 남아 있으면 유저처럼 [그대로 후반 시작]으로 닫는다
            rtxt = wait_report(pg)
            ck('경기 결과' in rtxt, 'G%s12 결과서' % tag, rtxt[:60])
            cond = pg.evaluate("()=>{const r=DS.game.state().lastReport; return r&&r.cond?r.cond:null;}")
            if tag == 'on':
                ck((cond or {}).get('buff') == 15, 'Gon13 결과서에 드링크 버프 -15% 기록', (cond or {}).get('buff'))
                ck('드링크 버프 -15% 적용' in rtxt, 'Gon14 결과서 문구', '')
                base = {'W': (10, 12), 'D': (13, 15), 'L': (17, 20)}.get((cond or {}).get('result'), (10, 12))
                cost = (cond or {}).get('cost')
                okc = any(abs(cost - b * 0.85) <= 0.06 for b in range(base[0], base[1] + 1))
                ck(okc, 'Gon15 경기 후 컨디션 소모도 ×0.85', '%s (%s)' % (cost, (cond or {}).get('result')))
                s2 = st_cards(pg)
                ck(s2['drinkBuff'] == 0, 'Gon16 경기 종료로 버프 1회 소모', s2['drinkBuff'])
                close_adv(pg)
                pg.wait_for_timeout(300)
                # 결과서 아래쪽 '컨디션' 줄(드링크 버프 -15% 적용)이 보이게 끝까지 스크롤해 촬영
                rline = pg.evaluate("""()=>{
                  const t=(document.getElementById('modal')||{}).innerText||'';
                  const b=document.querySelector('#modal .sheet-body');
                  if (b) { b.scrollTop = b.scrollHeight; }
                  const m=t.match(/컨디션[^]{0,120}/);
                  return m?m[0].replace(/\s+/g,' '):'';}""")
                pg.wait_for_timeout(350)
                ck('드링크 버프 -15% 적용' in rline, 'Gon14b 결과서 컨디션 줄에 -15% 적용 표시', rline[:120])
                shot(pg, 'v173-09-report-drinkbuff')
            else:
                ck((cond or {}).get('buff') in (0, None), 'Goff13 버프 없으면 기록 0', (cond or {}).get('buff'))
            if tag == 'on':
                dismiss(pg)
                badge2 = pg.evaluate("()=>!!document.querySelector('.lb-badges .lb-drinkbuff')")
                ck(not badge2, 'Gon17 경기 뒤 로비 배지 사라짐', badge2)
                shot(pg, 'v173-10-lobby-after-match')
                # 다음 경기는 배율 1.0 으로 돌아온다
                kickoff(pg)
                v2 = pg.evaluate("()=>{try{return DS.Match.v173();}catch(e){return null;}}")
                ck((v2 or {}).get('drainK') in (0, None), 'Gon18 다음 경기는 배율 없음(1.0)', (v2 or {}).get('drainK'))
                sim(pg, 10)
                ck(not nan_check(pg), 'Gon19 NaN/undefined 0', nan_check(pg))
            ck(not ERRS, 'G%s20 콘솔 오류 0' % tag, ' | '.join(ERRS[:3]))
            ctx.close()
        # ── G22 — 같은 시작 체력에서 엔진 배율만 재는 대조 실측(2회씩).
        #    시작 컨디션을 100 으로 맞춰야 drainKOf 가 같아진다. 'on' 은 드링크가 세우는 것과
        #    같은 상태(S.drinkBuff=1)를 QA 훅으로 세운다 — UI 경로는 위 Gon3~Gon8 이 이미 확인했다.
        pts = {'off': [], 'on': []}
        for tag in ['off', 'on', 'off', 'on', 'off', 'on']:
            ctx2, pg2 = new_ctx(br)
            to_lobby(pg2, make_save(money=20000, cond=100))
            if tag == 'on':
                pg2.evaluate("()=>{DS.game.drinkBuff.arm(true);}")
            kickoff(pg2)
            v0 = pg2.evaluate("()=>{try{return DS.Match.v173();}catch(e){return null;}}")
            ck((v0 or {}).get('drainK') == (0.85 if tag == 'on' else 0), 'G22 배율 확인(%s)' % tag, (v0 or {}).get('drainK'))
            """40분(하프타임 팀 토크 영향 전)까지 돌려 소모 합을 잰다"""
            sim(pg2, 40)
            rows = pg2.evaluate("()=>{try{return DS.Match.v130().players.filter(p=>p.side==='home'&&!p.off);}catch(e){return [];}}")
            d = sum([(r['stam0'] or 0) - (r['stam'] or 0) for r in rows if r['stam0'] == 100])
            ck(d > 0, 'G22 40분 소모 실측(%s)' % tag, d)
            pts[tag].append(d)
            ctx2.close()
        if pts['off'] and pts['on'] and sum(pts['off']) > 0:
            r1 = pts['on'][0] / float(pts['off'][0]) if pts['off'][0] else 0
            mo = sum(pts['on']) / float(len(pts['on']))
            mf = sum(pts['off']) / float(len(pts['off']))
            ratio = mo / mf if mf else 0
            ck(0.82 <= ratio <= 0.88, 'G21 같은 시작 체력에서 실제 소모 비율 ≈ 0.85(15~17% 감소)',
               'on %s / off %s = %.3f (회차 %s vs %s)' % (mo, mf, ratio, pts['on'], pts['off']))

    # ── H. 영어 화면 ────────────────────────────────────────
    if want('i18n'):
        ERRS.clear(); HERR.clear()
        ctx, pg = new_ctx(br, lang='en')
        to_lobby(pg, make_save(money=20000, cond=90, rest_used=True), lang='en')
        open_deck(pg)
        t = mtext(pg)
        ck('Locked — unlock it to add this card to your deck' in t, 'H1 잠금 문구 영어', t[:80])
        ck('Cards owned' in t and 'Next unlock' in t, 'H2 보유/다음 해금 영어', t[:140])
        ck('Unlock' in t, 'H3 [해금] 영어', '')
        ck('잠금 —' not in t and '보유 카드' not in t and '다음 해금' not in t, 'H4 새 문구 한글 잔재 0', '')
        shot(pg, 'v173-11-en-deck')
        dismiss(pg)
        click_user(pg, '.lb-cond[data-act="conddrink"]', '영어 화면 드링크', wait=900)
        badge = pg.evaluate("()=>{const e=document.querySelector('.lb-badges .lb-drinkbuff'); return e?e.innerText.replace(/\\s+/g,' '):'';}")
        ck('-15%' in badge, 'H5 드링크 배지 영어', badge)
        shot(pg, 'v173-12-en-lobby-drink')
        ck(not ERRS, 'H6 콘솔 오류 0', ' | '.join(ERRS[:3]))
        ctx.close()

    # ── R. v168c~v172 기능 회귀(훼손 0) ─────────────────────
    if want('regress'):
        ERRS.clear(); HERR.clear()
        gj = open(os.path.join(REPO, 'js/game.js'), encoding='utf-8').read()
        mj = open(os.path.join(REPO, 'js/match.js'), encoding='utf-8').read()
        v13 = open(os.path.join(REPO, 'js/v113.js'), encoding='utf-8').read()
        ck('function rotateLineup' in gj and 'data-act="condrotate"' in gj, 'R1 v172 벤치 로테이션 코드 유지', '')
        ck('function skipNewBlocked' in gj, 'R2 v172 스킵 연타 가드 유지', '')
        ck('function shareMatchOn' in gj and "shareSeasonOn" in gj, 'R3 v170 결과 공유 유지', '')
        ck('css/v171.css' in open(os.path.join(REPO, 'index.html'), encoding='utf-8').read(), 'R4 v171 PC 프레임 css 유지', '')
        ck("V.TALK_KEYS = { fire: 1, lock: 1, pace: 1, wing: 1, save: 1, clutch: 1 };" in v13, 'R5 v172 하프타임 토크 6종 유지', '')
        # 실기 — 컨디션 게이트 → [벤치 로테이션] 실클릭
        low = make_save(money=20000, cond=90)
        low['formation'] = '4-4-2D'     # 감독 고유 대형과 같게 두어 로드 때 선발 재배치(autoLineup)가 끼어들지 않게
        for i, pid in enumerate(low['lineup']):
            for q in low['squad']:
                if q['id'] == pid:
                    q['cond'] = 24 + (i % 6)
        for i, pid in enumerate(low['bench']):
            for q in low['squad']:
                if q['id'] == pid:
                    q['cond'] = 92
        low['condition'] = 27
        ctx, pg = new_ctx(br)
        to_lobby(pg, low)
        click_user(pg, '[data-act="kickoff"]', '킥오프(게이트 확인)', wait=1500)   # 뒤에 뜨는 게이트 창을 닫지 않는다
        ct = mtext(pg)
        ck('선발 평균 컨디션' in ct, 'R6 컨디션 게이트 팝업(회귀)', ct[:60])
        c0 = pg.evaluate("()=>DS.game.state().condition")
        click_user(pg, '[data-act="condrotate"]', '벤치 로테이션', wait=800, nodismiss=True)
        c1 = pg.evaluate("()=>DS.game.state().condition")
        ck(c1 > c0, 'R7 벤치 로테이션 실클릭 → 선발 평균 상승(회귀)', '%s → %s' % (c0, c1))
        shot(pg, 'v173-14-regress-rotate')
        gobtn = pg.query_selector('[data-act="condgo"]')
        ck(gobtn is not None, 'R8 [이 컨디션으로 킥오프] 버튼 유지(회귀)', '')
        if gobtn and not gobtn.is_disabled():
            gobtn.click()
            pg.wait_for_timeout(1600)
            ck(pg.evaluate("()=>!!(DS.Match&&DS.Match.running)"), 'R9 로테이션 뒤 킥오프(회귀)', '')
            gk = pg.evaluate("()=>{try{return DS.Match.v168b();}catch(e){return null;}}")
            ck((gk or {}).get('gkDrain') == 1 and (gk or {}).get('gkMatchCond') == 1, 'R10 v172 GK 소모 배율 1 유지', gk)
            pg.evaluate("()=>{try{DS.Match.qaToHalf();}catch(e){}}")   # 하프타임까지 실제 step으로
            pg.wait_for_timeout(900)
            for _ in range(12):
                if pg.query_selector('.adv-panel .tt-in'):
                    break
                pg.wait_for_timeout(300)
            n = pg.evaluate("()=>document.querySelectorAll('.adv-panel .tt-in').length")
            ck(n == 6, 'R11 하프타임 팀 토크 6종(회귀)', n)
            shot(pg, 'v173-15-regress-talk6')
        ck(not ERRS, 'R12 콘솔 오류 0', ' | '.join(ERRS[:3]))
        ctx.close()

    # ── I. 390×844 세로 ────────────────────────────────────
    if want('vert'):
        ERRS.clear(); HERR.clear()
        ctx, pg = new_ctx(br, 390, 844)
        to_lobby(pg, make_save(money=20000, cond=90, rest_used=True))
        rot = pg.evaluate("()=>{const e=document.getElementById('rotate'); if(!e) return null; const r=e.getBoundingClientRect(); return {vis:getComputedStyle(e).display!=='none'&&r.width>0, txt:(e.innerText||'').replace(/\\s+/g,' ')};}")
        ck(bool(rot) and rot['vis'] and ('가로' in (rot or {}).get('txt', '')), 'I1 세로 화면 가로 전환 안내가 덮음', (rot or {}).get('txt', '')[:80])
        ck(not nan_check(pg), 'I2 NaN/undefined 0', nan_check(pg))
        ck(not ERRS, 'I3 콘솔 오류 0', ' | '.join(ERRS[:3]))
        shot(pg, 'v173-13-portrait')
        ctx.close()

    br.close()

# ── 결과 요약 ──────────────────────────────────────────────
p = sum(1 for _n, ok, _d in RES if ok)
f = len(RES) - p
print('\n==== v173 RESULT: %d PASS / %d FAIL ====' % (p, f), flush=True)
for n, ok, d in RES:
    if not ok:
        print('FAIL ' + n + (('  [' + d[:200] + ']') if d else ''), flush=True)
sys.exit(1 if f else 0)
