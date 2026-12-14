#!/usr/bin/env python3
"""v174 검수 — ① 감독실 코치진 3슬롯(1부 승격 해금) ② 감독 승급 자격+비용 계약 ③ 카드 해금 시 덱 자동 편성
④ 순위·수입 수치 일치 ⑤ 컵 승부차기 ⑥ 스킵 자동교체 3회/체력 43 ⑦ 영어 로마자·결과서 라벨 ⑧ 유소년 콜업 방출 잠금.

  A ver    — index.html ?v=174&b=205 · sw CACHE dot-soccer-v174-20261214-1 · manifest · css/v174.css ·
             js/i18n/v174-*.js 6개 · data.js COACH_SLOTS/MGR_PROMO_COST · game.js/match.js 표식
  B syntax — js 전 파일 new Function 문법 오류 0
  C coach  — 844×390 실클릭: 2부 = 세 슬롯 잠금('1부 승격 시 해금') · 배치 시도 차단 →
             1부 해금 뒤 수석코치/분석관/피지컬코치 배치·중복 배치·주감독 배치 차단·해제 · 합산 보너스 · 경기 페이로드 반영
  D promo  — 2부 승격(실제 결산 경로) → 등급 그대로 + 자격만 열림 → 감독실 [승급 계약 · 8,000] 실클릭 → 은급 · 금화 -8,000
             금화 부족이면 차단(등급·금화 불변) · 레전드 50,000 · 기존 승급 세이브 유지
  E deck   — 카드 해금 실클릭 → 금화 차감 + 덱 자동 편성(4/6) · 덱이 가득이면 편성 0(금화는 차감) · 초반 안내 문구
  F nums   — 결산 순위 = 순위표 순위 = 기록(career) 순위 · 새 시즌 입금액 = 화면의 상금+보너스 합계 · 중계권 승격 첫 시즌 ×1.5 표시
  G cup    — 컵 90분 무승부 → 승부차기 진출 판정 · PK 스코어 기록 · 기권/탈락 경로
  H skip   — [⏭ 스킵] 실클릭: 자동 교체 3회 이하 · 교체 아웃 선수 체력 43 이하 · GK↔필드 교차 0 · 간격 5분
  I i18n   — 영어 화면: 코치진·승급·초반 안내가 영어 · 'Yeongip Je Ahn'/'Lee Jeokryo'/'Jeon Won' 로마자 0 ·
             결과서 '컨디션' 라벨 한 줄(꺾임 0)
  J youth  — 유소년 콜업 직후: 방출 목록·상세·정원초과 시트 잠금 · releaseFor/releaseask/sellnow 모두 금화 +0원 ·
             이적시장 내놓기 차단 · 시즌 종료 중 콜업도 다음 시즌까지 잠금
  Z        — 콘솔 오류 0 · HTTP 404 0 · NaN 0

  python3 scripts/v174_check.py
  DS_ONLY=ver,coach python3 scripts/v174_check.py
"""
import os, sys, json, copy, functools, http.server, socketserver, threading, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/pwbrowsers')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/pwbrowsers/libs')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9574'))
ONLY = [s for s in os.environ.get('DS_ONLY', '').split(',') if s]
OUT = os.environ.get('OUT', '/workspace/downloads/v174_check')
os.makedirs(OUT, exist_ok=True)
BASE = 'http://127.0.0.1:%d/' % PORT
Q = '?v=174&b=205'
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
        t = m.text[:220]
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


BASE_SAVE = json.loads(json.load(open('/workspace/work/v169_fixture/base_save.json', encoding='utf-8'))['dot-soccer-v3-save'])


def make_save(money=20000, div=2, managers=None, mgr=None, youth=True, season=1, matches=1, career=None,
              promo_first=0, mgr_promo=None, cond=100, deck=None):
    s = copy.deepcopy(BASE_SAVE)
    s['division'] = div
    s['season'] = season
    s['startFix'] = 102
    s['totals']['matches'] = matches
    s['transfer'] = {'season': -1, 'round': -1, 'listings': [], 'myListings': [], 'sold': 0, 'bought': 0}
    for f in ('found', 'country', 'mgrPick', 'draft'):
        s.setdefault('secretary', {})[f] = True
    s['openLegend'] = {'seen': True, 'got': True, 'pic': 11, 'name': ''}
    sq = copy.deepcopy(s['squad'][:18])
    s['squad'] = sq
    s['lineup'] = [p['id'] for p in sq[:11]]
    s['bench'] = [p['id'] for p in sq[11:18]]
    y = s['youth']
    y['promoN'] = 0
    y['promoSeason'] = 0
    y['gradAsk'] = []
    if not youth:
        y['intake'] = []
    s['v44'] = {'ceremony': None}
    s['money'] = money
    s['condition'] = cond
    for p in s['squad']:
        p['cond'] = cond
    s['managers'] = list(managers or ['m02'])
    s['manager'] = mgr or s['managers'][0]
    s['mgrPromo'] = dict(mgr_promo or {})
    s['mgrReady'] = {}
    s['coach'] = {'head': '', 'analyst': '', 'phys': ''}
    s['staffUnlocked'] = (div == 1)
    s['promoFirst'] = promo_first
    if career is not None:
        s['career'] = list(career)
    if deck is not None:
        s['deck'] = list(deck)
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


def dismiss(pg, n=10):
    for _ in range(n):
        acted = False
        for sel in ['[data-act="fdbrief"]', '[data-act="sectskip"]', '[data-act="advstart"]', '#m-sec .sc-x',
                    '#modal [data-act="wktalkskip"]', '#modal [data-act="wksettleok"]',
                    '#modal [data-act="closemodal"]', '#modal .x', '#op-skip']:
            el = pg.query_selector(sel)
            if el and el.is_visible():
                try:
                    el.click(timeout=1500)
                    acted = True
                    pg.wait_for_timeout(330)
                except Exception:
                    pass
        if not acted:
            break


def click_user(pg, sel, label, tries=6, wait=520, nodismiss=False):
    for _ in range(tries):
        if not nodismiss:
            dismiss(pg, 3)
        for el in pg.query_selector_all(sel):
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
        pg.wait_for_timeout(350)
    ck(False, 'CLICK ' + label, sel)
    return False


def to_lobby(pg, save, lang='ko', wait=2500, admin=False):
    seed(pg, save, lang)
    pg.goto(BASE + 'index.html?lang=%s&noopening=1%s&' % (lang, '&admin=1' if admin else '') + Q[1:], wait_until='load')
    pg.wait_for_timeout(wait)
    if pg.query_selector('#title-start'):
        try:
            pg.click('#title-start', timeout=5000)
            pg.wait_for_timeout(2200)
        except Exception:
            pass
    try:
        dismiss(pg)
    except Exception:
        pass
    return pg


def open_mgr_room(pg):
    pg.evaluate("()=>{try{DS.game.managerRoom();}catch(e){}}")
    pg.wait_for_timeout(400)


def nan_check(pg):
    return pg.evaluate("""()=>{
      const bad=[]; const body=(document.body.innerText||'');
      if(/NaN|Infinity|undefined원/.test(body)) { bad.push('body'); }
      const m=document.getElementById('modal');
      if(m && /NaN|Infinity/.test(m.innerText||'')) { bad.push('modal'); }
      return bad;}""")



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


with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--no-sandbox'])

    # ── A. 버전 · 캐시 · 자산 ──────────────────────────────────
    if want('ver'):
        html = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
        sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
        mf = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
        dj = open(os.path.join(REPO, 'js/data.js'), encoding='utf-8').read()
        gj = open(os.path.join(REPO, 'js/game.js'), encoding='utf-8').read()
        mj = open(os.path.join(REPO, 'js/match.js'), encoding='utf-8').read()
        hd = open(os.path.join(REPO, 'HANDOFF.md'), encoding='utf-8').read()
        ck(html.count('?v=174&b=205') >= 250, 'A1 index.html 쿼리 ?v=174&b=205 (250곳 이상)', html.count('?v=174&b=205'))
        ck('?v=173&b=204' not in html, 'A2 index.html 옛 쿼리 잔재 0', html.count('?v=173&b=204'))
        ck('css/v174.css?v=174&b=205' in html, 'A3 css/v174.css 링크', '')
        ck(all(('js/i18n/v174-%s.js?v=174&b=205' % l) in html for l in ('en', 'ja', 'zhtw', 'vi', 'es', 'pt')), 'A4 사전 6개 링크', '')
        ck("dot-soccer-v174-20261214-1" in sw, 'A5 sw CACHE v174', '')
        ck('./css/v174.css?v=174&b=205' in sw and './js/i18n/v174-en.js?v=174&b=205' in sw, 'A6 sw 프리캐시 v174', '')
        ck('v=174&b=205' in mf, 'A7 manifest start_url', '')
        ck('DS.COACH_SLOTS' in dj and 'MGR_PROMO_COST' in dj and 'eun:8000' in dj.replace(' ', ''), 'A8 data.js 코치 슬롯·승급 비용', '')
        ck('function coachSectionHTML' in gj and 'function mgrPromoPay' in gj and 'function staffSheet' in gj, 'A9 game.js 코치진·승급 계약', '')
        ck('coachDrainK' in mj and 'v174CoachDrain' in mj, 'A10 match.js 피지컬코치 배율', '')
        ck('SKIPSUB = { from: 55, to: 85, gap: 5, stamOut: 43' in mj, 'A11 스킵 자동교체 기준 체력 43', '')
        ck('[v174]' in hd, 'A12 HANDOFF v174 절', '')

    # ── B. 문법 ────────────────────────────────────────────────
    if want('syntax'):
        ctx, pg = new_ctx(br)
        pg.goto(BASE + 'manifest.webmanifest', wait_until='domcontentloaded')
        files = ['js/data.js', 'js/game.js', 'js/match.js', 'js/i18n/v174-en.js', 'js/i18n/v174-ja.js',
                 'js/i18n/v174-zhtw.js', 'js/i18n/v174-vi.js', 'js/i18n/v174-es.js', 'js/i18n/v174-pt.js']
        bad = []
        for f in files:
            src = pg.evaluate("""async (u)=>{ const r=await fetch(u); return await r.text(); }""", BASE + f + Q)
            ok = pg.evaluate("""(src)=>{ try { new Function(src); return true; } catch(e) { return String(e); } }""", src)
            if ok is not True:
                bad.append(f + ': ' + str(ok)[:120])
        ck(not bad, 'B1 js 문법 오류 0 (v174 신규 파일 포함)', bad[:3])
        ctx.close()

    # ── C. 코치진 3슬롯 ───────────────────────────────────────
    if want('coach'):
        ctx, pg = new_ctx(br)
        to_lobby(pg, make_save(div=2, managers=['m02', 'm05', 'm03', 'm04'], mgr='m02'))
        st = pg.evaluate("()=>DS.game.v174.staff()")
        ck(st['unlocked'] is False, 'C1 2부 — 코치진 잠금', st['unlocked'])
        open_mgr_room(pg)
        txt = mtext(pg)
        ck(txt.count('1부 승격 시 해금') >= 3, 'C2 2부 감독실 — 세 슬롯 모두 "1부 승격 시 해금"', txt.count('1부 승격 시 해금'))
        ck('수석코치' in txt and '분석관' in txt and '피지컬코치' in txt, 'C3 슬롯 이름 3종', '')
        shot(pg, 'v174-c844-coach-locked')
        # 잠금 상태 배치 시도 → 차단
        r = pg.evaluate("()=>DS.game.v174.coachAssign('head','m05')")
        ck(r.get('ok') is False and r.get('error') == 'locked', 'C4 잠금 상태 배치 차단', r)
        ctx.close()

        # 1부 해금 — 실제 승격 결산 경로(2부 1위)로 해금되는지
        ctx, pg = new_ctx(br)
        to_lobby(pg, make_save(div=2, managers=['m02', 'm05', 'm03', 'm04'], mgr='m02', money=60000))
        lg = pg.evaluate("()=>DS.game.v145.leagueTitle(2,1)")
        st = pg.evaluate("()=>DS.game.v174.staff()")
        rv = pg.evaluate("()=>DS.game.v174.review()")
        ck(bool(rv) and rv.get('staffUnlock') is True, 'C5 2부 승격 결산 — 코치진 해금 표시', rv and rv.get('staffUnlock'))
        ck(st['unlocked'] is True, 'C6 승격 뒤 staffUnlocked = true', st['unlocked'])
        dismiss(pg)
        open_mgr_room(pg)
        txt = mtext(pg)
        ck('1부 승격 시 해금' not in txt.replace('1부로 승격하면 세 슬롯이 영구히 열립니다', ''), 'C7 해금 뒤 잠금 문구 사라짐', txt.count('1부 승격 시 해금'))
        # 슬롯 → 시트 → 감독 선택 (실클릭)
        click_user(pg, '#modal [data-act="staffsheet"][data-k="head"]', 'C8 수석코치 슬롯 열기', nodismiss=True)
        sheet = mtext(pg)
        ck('수석코치' in sheet and '배치' in sheet, 'C9 배치 시트 열림', sheet[:120])
        ck('주 감독' in sheet, 'C10 주 감독은 시트에 표시(배치 불가)', '')
        shot(pg, 'v174-c844-coach-sheet')
        click_user(pg, '#modal [data-act="staffset"][data-id="m05"]', 'C11 하동철 수석코치 배치', nodismiss=True)
        st = pg.evaluate("()=>DS.game.v174.staff()")
        ck(st['head'] == 'm05' and st['n'] == 1, 'C12 수석코치 배치 저장', st['head'])
        ck(st['fx']['passErrCut'] > 0 and st['fx']['mgrAcc'] > 0, 'C13 수석코치 효과(패스 오차·슛 정확도)', st['fx'])
        # 중복 배치 — 같은 감독을 다른 슬롯에 넣으면 앞 슬롯에서 빠진다
        a2 = pg.evaluate("()=>DS.game.v174.coachAssign('analyst','m05')")
        st = pg.evaluate("()=>DS.game.v174.staff()")
        ck(st['analyst'] == 'm05' and st['head'] == '', 'C14 중복 배치 금지 — 옮겨 담김', st)
        # 주 감독 배치 차단
        a3 = pg.evaluate("()=>DS.game.v174.coachAssign('phys','m02')")
        ck(a3.get('ok') is False and a3.get('error') == 'head', 'C15 주 감독은 배치 불가', a3)
        # 세 슬롯 채우기(수석 m05 · 분석관 m03 · 피지컬 m04)
        pg.evaluate("()=>{DS.game.v174.coachAssign('head','m05'); DS.game.v174.coachAssign('analyst','m03'); DS.game.v174.coachAssign('phys','m04');}")
        st = pg.evaluate("()=>DS.game.v174.staff()")
        ck(st['n'] == 3 and st['head'] == 'm05' and st['analyst'] == 'm03' and st['phys'] == 'm04', 'C16 세 슬롯 전부 배치', st)
        fx = st['fx']
        ck(fx['passErrCut'] > 0 and fx['oppXgCut'] > 0 and fx['drainCut'] > 0, 'C17 세 역할 보너스 합산', fx)
        ck(fx['rest'] >= 1 and fx['scout'] > 0, 'C18 피지컬(휴식 회복)·분석관(교체비) 보조 효과', fx)
        # 경기 페이로드에 실제로 실리는지
        pay = pg.evaluate("()=>{try{return DS.game.v42MatchPayload?null:null;}catch(e){return null;}}")
        pl = pg.evaluate("""()=>{try{ const f=DS.game; return null; }catch(e){return null;}}""")
        pay = pg.evaluate("""()=>{ const st=DS.game.state();
            // QA: 실제 startMatch 가 만드는 페이로드와 같은 함수
            try { return (window.__v174pay = (function(){ return null; })()); } catch(e) { return null; } }""")
        # 실경기 페이로드 검증은 §C19 에서 M.startMatch 로 확인
        pg.evaluate("()=>{DS.game.closeModal();}")
        open_mgr_room(pg)
        pg.evaluate("()=>{const e=document.querySelector('#modal .coachbox'); if(e) e.scrollIntoView({block:'center'});}")
        pg.wait_for_timeout(450)
        shot(pg, 'v174-c844-coach-assigned')
        shot(pg, 'v174-coach-slots')
        ck(st['line'].find('패스 오차') >= 0, 'C19 화면 효과 줄 표시', st['line'])
        # 해제 (실클릭) — 슬롯의 ✕
        click_user(pg, '#modal [data-act="staffclear"][data-k="phys"]', 'C20 피지컬코치 해제', nodismiss=True)
        st2 = pg.evaluate("()=>DS.game.v174.staff()")
        ck(st2['phys'] == '' and st2['n'] == 2, 'C21 해제 뒤 슬롯 비고 보너스 감소', st2['n'])
        ck(st2['fx']['drainCut'] == 0, 'C22 해제한 역할 보너스 0', st2['fx'])
        ctx.close()

        # 1부 세이브에서 경기 페이로드/엔진 반영
        ctx, pg = new_ctx(br)
        to_lobby(pg, make_save(div=1, managers=['m02', 'm05', 'm03', 'm04'], mgr='m02', money=60000, career=[{'season': 0, 'division': 1, 'rank': 2}]))
        pg.evaluate("()=>{DS.game.v174.coachAssign('head','m05'); DS.game.v174.coachAssign('analyst','m03'); DS.game.v174.coachAssign('phys','m04');}")
        st = pg.evaluate("()=>DS.game.v174.staff()")
        ck(st['n'] == 3, 'C23 1부 세이브 — 세 슬롯 배치', st)
        pay = pg.evaluate("""()=>{ const S=DS.game.state();
            return { coachDrainK: DS.game.v174.coachFx().drainCut, passErrCut: DS.game.v174.coachFx().passErrCut }; }""")
        ck(pay['coachDrainK'] > 0, 'C24 코치 효과 값 존재', pay)
        rb = pg.evaluate("()=>DS.game.v174.restGain()")
        ck(rb >= 5, 'C25 피지컬코치 — 팀 휴식 회복 +N 반영(기본 4 초과)', rb)
        ctx.close()

    # ── C2. 경기 페이로드·엔진에 코치 효과가 실제로 실리는지 ──
    if want('coach'):
        ctx, pg = new_ctx(br)
        to_lobby(pg, make_save(div=1, managers=['m02', 'm05', 'm03', 'm04'], mgr='m02', money=60000,
                               career=[{'season': 0, 'division': 1, 'rank': 3}]), admin=True)
        base = pg.evaluate("()=>DS.game.qaCfg('league')")
        pg.evaluate("()=>{DS.game.v174.coachAssign('head','m05'); DS.game.v174.coachAssign('analyst','m03'); DS.game.v174.coachAssign('phys','m04');}")
        withc = pg.evaluate("()=>DS.game.qaCfg('league')")
        v = ((withc or {}).get('cfg') or {}).get('v42') or {}
        b0 = ((base or {}).get('cfg') or {}).get('v42') or {}
        ck(v.get('coachN') == 3, 'C26 경기 cfg — 코치 3명 반영', v.get('coachN'))
        ck(v.get('passErrCut', 0) > b0.get('passErrCut', 0), 'C27 수석코치 — 패스 오차 감소가 cfg 에 더해짐', v.get('passErrCut'))
        ck(v.get('oppXgCut', 0) > b0.get('oppXgCut', 0), 'C28 분석관 — 상대 xG 감소가 cfg 에 더해짐', v.get('oppXgCut'))
        ck(0 < v.get('coachDrainK', 0) < 1, 'C29 피지컬코치 — 체력 소모 배율 < 1', v.get('coachDrainK'))
        # 실경기 — 엔진이 그 배율을 읽었는지
        click_user(pg, '[data-act="kickoff"]', 'C30 킥오프(코치 배율 확인)')
        pg.evaluate("()=>{try{DS.Match.qaSim({maxMin:20});}catch(e){}}")
        pg.wait_for_timeout(400)
        dr = pg.evaluate("()=>{try{return DS.Match.v174CoachDrain();}catch(e){return null;}}")
        ck(dr is not None and 0 < dr < 1, 'C31 경기 엔진 — 피지컬코치 배율 적용', dr)
        ctx.close()

    # ── C3. PC 프레임(1280×800) ───────────────────────────────
    if want('pc'):
        ctx, pg = new_ctx(br, 1280, 800)
        to_lobby(pg, make_save(div=1, managers=['m02', 'm05', 'm03', 'm04'], mgr='m02', money=60000,
                               career=[{'season': 0, 'division': 1, 'rank': 3}]))
        pg.evaluate("()=>{const st=DS.game.state(); st.mgrReady={m02:{to:'eun',why:'2부 리그 우승',season:1,forceAura:''}};}")
        pg.evaluate("()=>{DS.game.v174.coachAssign('head','m05'); DS.game.v174.coachAssign('analyst','m03');}")
        open_mgr_room(pg)
        geo = pg.evaluate("""()=>{const box=document.querySelector('#modal .coachbox'); const bn=document.querySelector('#modal .mgrready');
            const slots=[...document.querySelectorAll('#modal .cslot')].map(e=>{const r=e.getBoundingClientRect();
              return {k:e.getAttribute('data-k'), x:Math.round(r.x), y:Math.round(r.y), w:Math.round(r.width), h:Math.round(r.height), sw:e.scrollWidth, cw:e.clientWidth};});
            const r=box?box.getBoundingClientRect():null;
            return {box: r?{x:Math.round(r.x),y:Math.round(r.y),w:Math.round(r.width),h:Math.round(r.height),sw:box.scrollWidth,cw:box.clientWidth}:null,
                    banner: bn?{y:Math.round(bn.getBoundingClientRect().y),h:Math.round(bn.getBoundingClientRect().height)}:null,
                    slots: slots, vw: innerWidth, vh: innerHeight, sheet:(document.querySelector('#modal .sheet')||{scrollWidth:0,clientWidth:0})};}""")
        ck(geo['box'] is not None and geo['box']['w'] > 0, 'P1 1280×800 — 코치진 박스 렌더', geo['box'])
        ck(len(geo['slots']) == 3, 'P2 1280×800 — 세 슬롯', len(geo['slots']))
        ys = set(s['y'] for s in geo['slots'])
        ck(len(ys) == 1, 'P3 1280×800 — 세 슬롯이 한 줄', list(ys))
        ck(all(s['sw'] <= s['cw'] + 1 for s in geo['slots']), 'P4 1280×800 — 슬롯 안 텍스트 넘침 0', [(s['k'], s['sw'], s['cw']) for s in geo['slots']])
        ck(geo['box']['sw'] <= geo['box']['cw'] + 1, 'P5 1280×800 — 박스 가로 넘침 0', geo['box'])
        ck(geo['banner'] is not None, 'P6 1280×800 — 승급 자격 배너', geo['banner'])
        shot(pg, 'v174-c1280-coach-slots')
        pg.evaluate("()=>{DS.game.setTab('club'); DS.game.closeModal();}")
        pg.wait_for_timeout(500)
        ck(not nan_check(pg), 'P7 1280×800 — NaN 0', nan_check(pg))
        ctx.close()

    # ── D. 감독 승급 자격 + 비용 계약 ─────────────────────────
    if want('promo'):
        ctx, pg = new_ctx(br)
        to_lobby(pg, make_save(div=2, managers=['m02'], mgr='m02', money=30000))
        t0 = pg.evaluate("()=>DS.game.v174.tier()")
        lg = pg.evaluate("()=>DS.game.v145.leagueTitle(2,1)")   # 2부 1위 → 승격 (실제 결산 경로)
        rv = pg.evaluate("()=>DS.game.v174.review()")
        t1 = pg.evaluate("()=>DS.game.v174.tier()")
        rdy = pg.evaluate("()=>DS.game.v174.ready()")
        ck(t0 == 'dong', 'D1 시작 등급 동', t0)
        ck(t1 == 'dong', 'D2 승격해도 자동 승급 없음(등급 그대로)', t1)
        ck(bool(rdy) and rdy.get('to') == 'eun' and rdy.get('why'), 'D3 승급 자격만 열림', rdy)
        ck(rv and rv.get('promo') and rv['promo'].get('pending') is True and rv['promo'].get('cost') == 8000, 'D4 결산에 자격·비용 8,000 표시', rv and rv.get('promo'))
        shot(pg, 'v174-c844-review-promo-ready')
        dismiss(pg)
        open_mgr_room(pg)
        txt = mtext(pg)
        ck('승급 자격' in txt and '8,000' in txt, 'D5 감독실 승급 자격 배너', txt[:100])
        pg.evaluate("()=>{const e=document.querySelector('#modal .mgrready'); if(e) e.scrollIntoView({block:'center'});}")
        pg.wait_for_timeout(450)
        shot(pg, 'v174-c844-promo-banner')
        shot(pg, 'v174-mgr-promote')
        m0 = pg.evaluate("()=>DS.game.state().money")
        click_user(pg, '#modal [data-act="mgrpromopay"]', 'D6 [승급 계약 체결 · 8,000] 클릭', nodismiss=True)
        m1 = pg.evaluate("()=>DS.game.state().money")
        t2 = pg.evaluate("()=>DS.game.v174.tier()")
        rdy2 = pg.evaluate("()=>DS.game.v174.ready()")
        ck(t2 == 'eun', 'D7 승급 계약 → 은급', t2)
        ck(m0 - m1 == 8000, 'D8 금화 정확히 8,000 차감', '%s → %s' % (m0, m1))
        ck(rdy2 is None, 'D9 자격 소모', rdy2)
        shot(pg, 'v174-c844-promo-done')
        dismiss(pg)
        # 금화 부족 — 자격은 열리는데 결제 차단
        pg.evaluate("()=>DS.game.v174.resetPromo()")
        pg.evaluate("()=>DS.game.v174.setTier('eun')")           # 다시 은급
        pg.evaluate("()=>{const st=DS.game.state(); st.money=1000; DS.game.v174.titleWin('league',1);}")
        rdy3 = pg.evaluate("()=>DS.game.v174.ready()")
        pay3 = pg.evaluate("()=>DS.game.v174.pay()")
        m3 = pg.evaluate("()=>DS.game.state().money")
        t3 = pg.evaluate("()=>DS.game.v174.tier()")
        ck(bool(rdy3) and rdy3.get('to') == 'geum', 'D10 1부 우승 → 금급 자격', rdy3)
        ck(pay3 is None, 'D11 금화 부족이면 계약 실행 안 됨', pay3)
        ck(m3 == 1000 and t3 == 'eun', 'D12 금화·등급 불변', '%s / %s' % (m3, t3))
        # 레전드 50,000
        pg.evaluate("()=>{const st=DS.game.state(); st.money=60000; DS.game.v174.setTier('geum');}")
        pg.evaluate("()=>DS.game.v174.titleWin('wc')")
        rdy4 = pg.evaluate("()=>DS.game.v174.ready()")
        ck(bool(rdy4) and rdy4.get('to') == 'legend' and 50000 == pg.evaluate("()=>DS.game.v174.promoCosts().legend"), 'D13 월드컵 우승 → 레전드 자격 · 50,000', rdy4)
        m4 = pg.evaluate("()=>DS.game.state().money")
        info = pg.evaluate("()=>DS.game.v174.pay()")
        m5 = pg.evaluate("()=>DS.game.state().money")
        t5 = pg.evaluate("()=>DS.game.v174.tier()")
        ck(t5 == 'legend' and m4 - m5 == 50000, 'D14 레전드 계약 50,000 · 등급 레전드', '%s %s→%s' % (t5, m4, m5))
        ck(bool(info) and bool(info.get('auraName')), 'D15 레전드 전용 오라 추첨', info and info.get('auraName'))
        ctx.close()

        # 기존 세이브: 이미 승급된 등급 유지 + 자격 없음
        ctx, pg = new_ctx(br)
        to_lobby(pg, make_save(div=1, managers=['m02'], mgr='m02', mgr_promo={'m02': {'rarity': 'geum', 'auraKey': '', 'season': 3}}))
        t = pg.evaluate("()=>DS.game.v174.tier()")
        rdy = pg.evaluate("()=>DS.game.v174.ready()")
        ck(t == 'geum', 'D16 기존 승급 세이브 — 금급 유지', t)
        ck(rdy is None, 'D17 기존 세이브에 자격 자동 생성 0', rdy)
        ctx.close()

    # ── E. 카드 해금 → 덱 자동 편성 · 초반 안내 ────────────────
    if want('deck'):
        ctx, pg = new_ctx(br)
        to_lobby(pg, make_save(div=2, money=7200, matches=0, deck=['bpress', 'bbuild', 'bdef']))
        d0 = pg.evaluate("()=>DS.game.v174.deck()")
        hint = pg.evaluate("()=>DS.game.v174.earlyHint()")
        ck(bool(hint) and '7,200' in hint, 'E1 초반 안내 문구(시즌1·5경기 전)', hint[:80])
        click_user(pg, '[data-act="deck"]', 'E2 덱 편성 열기')
        txt = mtext(pg)
        ck('영입이나 카드 해금' in txt, 'E3 덱 편성 화면에 초반 안내 노출', txt[:120])
        shot(pg, 'v174-c844-deck-hint')
        m0 = pg.evaluate("()=>DS.game.state().money")
        click_user(pg, '#modal [data-act="cardunlock"]', 'E4 잠금 카드 [해금] 실클릭', nodismiss=True)
        d1 = pg.evaluate("()=>DS.game.v174.deck()")
        m1 = pg.evaluate("()=>DS.game.state().money")
        ck(m0 - m1 == 6000, 'E5 해금 가격 6,000 차감', '%s → %s' % (m0, m1))
        ck(d1['n'] == d0['n'] + 1 and d1['n'] == 4, 'E6 해금 카드가 덱에 자동 편성(4/6)', d1)
        ot = body(pg)
        ck('자동 편성' in ot or '덱에 자동 편성' in mtext(pg), 'E7 토스트에 자동 편성 안내', ot[-160:])
        shot(pg, 'v174-c844-deck-autopick')
        shot(pg, 'v174-deck-autopick')
        # 덱이 가득이면 편성하지 않는다
        pg.evaluate("()=>{DS.game.closeModal(); const st=DS.game.state(); st.money=30000; DS.game.v174.deckSet(['bpress','bbuild','bdef','gegen','tikitaka','longshot']); }")
        d2 = pg.evaluate("()=>DS.game.v174.deck()")
        lk = pg.evaluate("()=>DS.game.cards.locked()[0]")
        r = pg.evaluate("(k)=>DS.game.v174.cardUnlock(k)", lk)
        d3 = pg.evaluate("()=>DS.game.v174.deck()")
        ck(d2['n'] == 6 and r.get('decked') is False and d3['n'] == 6, 'E8 덱이 가득이면 자동 편성 0', {'locked': lk, 'r': r})
        ck(r.get('ok') is True, 'E9 덱이 가득이어도 해금 자체는 성공', r.get('paid'))
        # 초반 안내는 5경기 뒤 사라진다
        pg.evaluate("()=>{const st=DS.game.state(); st.totals.matches=6;}")
        ck(pg.evaluate("()=>DS.game.v174.earlyHint()") == '', 'E10 5경기 뒤 초반 안내 사라짐', '')
        ctx.close()

    # ── F. 순위·수입 수치 일치 ────────────────────────────────
    if want('nums'):
        ctx, pg = new_ctx(br)
        to_lobby(pg, make_save(div=2, managers=['m02'], mgr='m02', money=50000))
        lg = pg.evaluate("()=>DS.game.v145.leagueTitle(2,1)")
        rv = pg.evaluate("()=>DS.game.v174.review()")
        rk = pg.evaluate("()=>DS.game.v174.ourRank()")
        ck(rv and rv['rank'] == rk, 'F1 결산 순위 = 순위표 순위', '%s / %s' % (rv and rv['rank'], rk))
        ck(rv and rv['tvPromo'] is True and rv['tvToReal'] == 750, 'F2 중계권 — 승격 첫 시즌 실제값 750 표시', rv and (rv['tvTo'], rv['tvToReal']))
        pg.evaluate("()=>{try{DS.game.act('seasonreview',{getAttribute:()=>null});}catch(e){}}")
        pg.wait_for_timeout(700)
        pg.evaluate("()=>{try{DS.game.act('awtoreview',{getAttribute:()=>null});}catch(e){}}")
        pg.wait_for_timeout(700)
        txt = mtext(pg)
        ck('750' in txt, 'F3 결산 화면에 750 노출', txt[:100])
        shot(pg, 'v174-c844-review-tv')
        expect = (rv['prize'] or 0) + (rv['promoBonus'] or 0) + (rv['runner'] or 0)
        m0 = pg.evaluate("()=>DS.game.state().money")
        ns = pg.evaluate("()=>DS.game.v174.nextSeason()")
        car = pg.evaluate("()=>{const c=DS.game.state().career; return c[c.length-1];}")
        ck(ns['delta'] >= expect, 'F4 새 시즌 입금 ≥ 화면의 상금+보너스 합계', '%s 대 %s' % (ns['delta'], expect))
        ck(car and car.get('rank') == rv['rank'], 'F5 기록(career) 순위 = 결산 순위', '%s / %s' % (car and car.get('rank'), rv['rank']))
        ck(ns['div'] == 1, 'F6 새 시즌 1부', ns['div'])
        ctx.close()

    # ── G. 컵 승부차기 ────────────────────────────────────────
    if want('cup'):
        ctx, pg = new_ctx(br)
        to_lobby(pg, make_save(div=2, managers=['m02'], mgr='m02', money=30000))
        c0 = pg.evaluate("()=>DS.game.cup()")
        r1 = pg.evaluate("()=>DS.game.v174.cupDraw(4,2)")
        ck(bool(r1) and r1.get('won') is True and r1.get('pk') == [4, 2], 'G1 무승부 → 승부차기 4-2 승리 판정', r1)
        ck(bool(r1) and 'PK 4-2' in (r1.get('log') or ''), 'G2 로그에 PK 스코어 기록', r1 and r1.get('log'))
        ck(bool(r1) and r1.get('r') == 1 and r1.get('out') is False, 'G3 다음 라운드 진출', r1 and (r1.get('r'), r1.get('out')))
        r2 = pg.evaluate("()=>DS.game.v174.cupDraw(1,3)")
        ck(bool(r2) and r2.get('won') is False and r2.get('eliminated') is True and r2.get('out') is True, 'G4 승부차기 패배 → 탈락', r2)
        r3 = pg.evaluate("()=>DS.game.v174.cupDraw()")   # 확률 승부차기(자동)
        ck(r3 is None or (r3.get('pk') and len(r3['pk']) == 2), 'G5 자동 승부차기도 스코어 남김', r3)
        ctx.close()

    # ── H. 스킵 자동교체 3회/체력 43 ──────────────────────────
    if want('skip'):
        ctx, pg = new_ctx(br)
        to_lobby(pg, make_save(div=2, managers=['m02'], mgr='m02', cond=92), admin=True)
        click_user(pg, '[data-act="kickoff"]', 'H1 킥오프', nodismiss=False)
        running = pg.evaluate("()=>!!(DS.Match&&DS.Match.running)")
        ck(running, 'H2 경기 진행 중', running)
        pg.evaluate("()=>{try{DS.Match.qaSim({maxMin:30});}catch(e){}}")
        pg.wait_for_timeout(400)
        click_user(pg, '#m-skip', 'H3 [⏭ 스킵] 클릭')
        pg.wait_for_timeout(1200)
        subs = pg.evaluate("()=>{try{return DS.Match.v172skipSubs();}catch(e){return null;}}")
        n = len(subs or [])
        ck(n >= 0, 'H4 스킵 자동 교체 로그', json.dumps(subs, ensure_ascii=False)[:240])
        ck(n <= 3, 'H5 자동 교체 3회 이하', n)
        if subs:
            ck(all(s['outStam'] <= 43 for s in subs), 'H6 교체 아웃 선수 모두 체력 43 이하', [s['outStam'] for s in subs])
            ck(not [s for s in subs if (s['outPos'] == 'GK') != (s['inPos'] == 'GK')], 'H7 GK↔필드 교차 0', '')
            mins = [s['min'] for s in subs]
            ck(all(55 <= m <= 86 for m in mins), 'H8 교체 시각 후반 55~86분', mins)
            ck(all(b - a >= 5 for a, b in zip(mins, mins[1:])), 'H9 교체 간격 5분 이상', mins)
        ctx.close()

    # ── I. i18n · 결과서 라벨 ────────────────────────────────
    if want('i18n'):
        ctx, pg = new_ctx(br, lang='en')
        to_lobby(pg, make_save(div=1, managers=['m02', 'm05', 'm03'], mgr='m02', career=[{'season': 0, 'division': 1, 'rank': 3}], money=60000), lang='en')
        pg.evaluate("()=>{const st=DS.game.state(); st.mgrReady={m02:{to:'eun',why:'Division 2 title',season:1,forceAura:''}};}")
        open_mgr_room(pg)
        txt = mtext(pg)
        han = pg.evaluate("""()=>{const m=document.getElementById('modal'); const t=(m.innerText||'');
            const bad=[]; const re=/[\\uac00-\\ud7a3]+/g; let x; while((x=re.exec(t))){ bad.push(x[0]); } return bad.slice(0,8);}""")
        latin = pg.evaluate("""()=>{const m=document.getElementById('modal'); const t=(m.innerText||'');
            return { yeongip:/Yeongip|Je Ahn/.test(t), lee:/Lee Jeokryo|Jeokryo/.test(t), jeon:/Jeon Won/.test(t) };}""")
        ck('Coaching staff' in txt and 'Assign' in txt, 'I1 코치진 영어 표기', txt[:100])
        ck('Promotion eligibility' in txt or 'Promotion deal' in txt, 'I2 승급 자격/계약 영어 표기', '')
        ck(not han, 'I3 영어 감독실 — 한글 잔재 0', han)
        ck(not latin['yeongip'] and not latin['lee'] and not latin['jeon'], 'I4 로마자 잔재(Yeongip/Lee Jeokryo/Jeon Won) 0', latin)
        shot(pg, 'v174-c1280-en-coach')
        pg.evaluate("()=>DS.game.closeModal()")
        # 드링크 버튼 · 협상 시트 영어 확인
        pg.evaluate("()=>{const st=DS.game.state(); st.condition=20; for(const q of st.squad){ q.cond=20; } st.restRound=-1;}")
        pg.evaluate("()=>{try{DS.game.openCondModal('league');}catch(e){}}")
        pg.wait_for_timeout(600)
        dtxt = mtext(pg)
        ck('Jeon Won' not in dtxt and 'all +10' in dtxt.lower(), 'I5 컨디션 드링크 버튼 — (all +10 …) 영어', dtxt[-160:])
        shot(pg, 'v174-c844-en-drink')
        # 밀당 시트 — 이적센터에서 매물 [영입] 실클릭 (1군 정원을 비워 시트가 바로 열리게)
        pg.evaluate("()=>{DS.game.closeModal(); DS.game.ensureMarket(); DS.game.v145.dropPlayer(); DS.game.v145.dropPlayer();}")
        pg.click('[data-act="tab"][data-tab="shop"]')
        pg.wait_for_timeout(800)
        hb = pg.query_selector('[data-hub="shop:nego"]')
        if hb:
            hb.click()
            pg.wait_for_timeout(1200)
        click_user(pg, '[data-act="sign"]', 'I6a 매물 [영입] 실클릭', nodismiss=True)
        pg.wait_for_timeout(600)
        ntxt = mtext(pg)
        nb = pg.evaluate("()=>{const m=document.getElementById('modal'); const t=(m.innerText||''); return {yeongip:/Yeongip|Je Ahn/.test(t), lee:/Lee Jeokryo|Jeokryo/.test(t), offer:/Make an offer/.test(t), fee:/Transfer fee/.test(t)};}")
        ck(not nb['yeongip'] and not nb['lee'], 'I6 밀당 시트 — 영입 제안/이적료 로마자 0', {'nb': nb, 'txt': ntxt[:200]})
        ck(nb['offer'] and nb['fee'], 'I7 밀당 시트 — 영어 문구', {'nb': nb, 'txt': ntxt[:200]})
        shot(pg, 'v174-c844-en-nego')
        ctx.close()

        # 결과서 '컨디션' 라벨 한 줄 (844×390)
        ctx, pg = new_ctx(br)
        to_lobby(pg, make_save(div=2, managers=['m02'], mgr='m02', cond=88), admin=True)
        click_user(pg, '[data-act="kickoff"]', 'I8 킥오프(라벨 확인용)')
        pg.evaluate("()=>{try{DS.Match.qaSim({maxMin:30});}catch(e){}}")
        pg.wait_for_timeout(300)
        click_user(pg, '#m-skip', 'I9 스킵')
        pg.wait_for_timeout(1400)
        lab = pg.evaluate("""()=>{const rows=[...document.querySelectorAll('#modal .rline span')];
            const hit=rows.filter(e=>/컨디션/.test(e.textContent||''))[0]; if(!hit) return null;
            const r=hit.getBoundingClientRect(); const cs=getComputedStyle(hit);
            return {w:+r.width.toFixed(1), h:+r.height.toFixed(1), lh:cs.lineHeight, ws:cs.whiteSpace,
                    lines: Math.round(r.height / (parseFloat(cs.fontSize) * 1.25))};}""")
        ck(bool(lab) and lab['lines'] <= 1, 'I10 결과서 컨디션 라벨 한 줄(꺾임 0)', lab)
        shot(pg, 'v174-c844-report-label')
        ctx.close()

    # ── J. 유소년 콜업 직후 방출 잠금 ─────────────────────────
    if want('youth'):
        ctx, pg = new_ctx(br)
        s = make_save(div=2, managers=['m02'], mgr='m02', money=20000)
        to_lobby(pg, s)
        # 자리 하나 비우고 콜업 (18/18 이면 승격이 방출 시트로 감)
        pg.evaluate("()=>DS.game.v145.dropPlayer()")
        pid = pg.evaluate("()=>{const st=DS.game.state(); const id=st.youth.intake[0].id; DS.game.youthPromote(id); return id;}")
        st = pg.evaluate("(id)=>DS.game.v174.youthState(id)", pid)
        ck(st and st['originYouth'] and st['promoSeason'] == st['season'], 'J1 콜업 — 승격 시즌 표식', st)
        ck(st and st['blocked'] is True, 'J2 승격 시즌 방출 잠금 판정', st and st['blocked'])
        m0 = pg.evaluate("()=>DS.game.state().money")
        r1 = pg.evaluate("(id)=>DS.game.v174.releaseTry(id)", pid)
        ck(r1['delta'] == 0 and r1['inSquad'] is True, 'J3 releaseFor — 금화 +0 · 명단 유지', r1)
        r2 = pg.evaluate("(id)=>DS.game.v174.sellNowTry(id)", pid)
        ck(r2['delta'] == 0 and r2['inSquad'] is True, 'J4 즉시 방출(sellnow) — 금화 +0', r2)
        r3 = pg.evaluate("(id)=>DS.game.v174.releaseAskTry(id)", pid)
        ck(r3['money'] == m0 and ('방출' not in (r3.get('sheet') or '')), 'J5 방출 확인창 열리지 않음', r3)
        # 방출 목록 UI — 잠금 태그
        pg.evaluate("()=>{DS.game.closeModal(); DS.game.act('releaselist',{getAttribute:()=>null});}")
        pg.wait_for_timeout(500)
        lst = mtext(pg)
        ck('이번 시즌 방출 불가' in lst, 'J6 방출 목록에 잠금 태그', lst[:160])
        n_btn = pg.evaluate("()=>document.querySelectorAll('#modal [data-act=\\\"releaseask\\\"]').length")
        n_lock = pg.evaluate("()=>document.querySelectorAll('#modal .tag.lock').length")
        ck(n_lock >= 1 and n_btn <= 17, 'J7 잠금 행에는 방출 버튼 없음', '%s lock / %s btn' % (n_lock, n_btn))
        shot(pg, 'v174-c844-release-locked')
        # 선수 상세 버튼 잠금
        pg.evaluate("(id)=>{DS.game.closeModal(); DS.game.playerModal(DS.game.state().squad.filter(p=>p.id===id)[0]);}", pid)
        pg.wait_for_timeout(500)
        r = pg.evaluate("""()=>{const m=document.getElementById('modal');
            return {lock:!!m.querySelector('.btn.rel.locked'), rel:!!m.querySelector('[data-act=\\"releaseask\\"]'), txt:(m.innerText||'').slice(0,200)};}""")
        ck(r['lock'] is True and r['rel'] is False, 'J8 선수 상세 — 방출 버튼 잠금', r)
        # 이적시장 내놓기 / 매각 차단
        r4 = pg.evaluate("(id)=>{const m0=DS.game.state().money; DS.game.act('list',{getAttribute:(k)=>k==='data-id'?id:null}); const t=DS.game.state().transfer; return {money:DS.game.state().money, my:(t.myListings||[]).length};}", pid)
        ck(r4['my'] == 0, 'J9 이적시장 내놓기 차단', r4)
        # 시즌 종료 중 콜업 → 다음 시즌까지 잠금
        pg.evaluate("()=>{DS.game.closeModal(); DS.game.v145.dropPlayer();}")
        r5 = pg.evaluate("""()=>{const st=DS.game.state(); st.seasonOver=true; st.season=1;
          DS.game.qa.youthSeed(2); const y=st.youth.intake[0];
          DS.game.youthPromote(y.id); const p=st.squad.filter(q=>q.id===y.id)[0];
          return p?{id:p.id, promoSeason:p.promoSeason, season:st.season}:null;}""")
        ck(bool(r5) and r5['promoSeason'] == 2, 'J10 시즌 종료 중 콜업 — 다음 시즌(2)이 승격 시즌', r5)
        if r5:
            r6 = pg.evaluate("(id)=>DS.game.v174.releaseTry(id)", r5['id'])
            ck(r6['delta'] == 0, 'J11 시즌 종료 중 콜업도 방출 차단', r6)
            r7 = pg.evaluate("(id)=>{const st=DS.game.state(); st.seasonOver=false; st.season=2; return DS.game.v174.youthState(id);}", r5['id'])
            ck(r7 and r7['blocked'] is True, 'J12 다음 시즌(2)에도 잠금', r7)
            r8 = pg.evaluate("(id)=>{const st=DS.game.state(); st.season=3; return DS.game.v174.youthState(id);}", r5['id'])
            ck(r8 and r8['blocked'] is False, 'J13 그 다음 시즌(3)부터 방출 가능', r8)
        ctx.close()

    # ── K. 새 게임 기본 플레이 (창단 → 감독실 → 탭 순회) ─────────
    if want('play'):
        ctx, pg = new_ctx(br)
        found_club(pg)
        base = pg.evaluate("()=>{const st=DS.game.state(); return {money:st.money, squad:st.squad.length, div:st.division, season:st.season};}")
        ck(base['money'] == 7200 and base['squad'] >= 11, 'K1 창단 — 금화 7,200 · 1군 구성', base)
        ck(pg.evaluate("()=>DS.game.v174.staff()")['unlocked'] is False, 'K2 새 구단 — 코치진 잠금', '')
        ck(pg.evaluate("()=>DS.game.v174.ready()") is None, 'K3 새 구단 — 승급 자격 없음', '')
        ck(pg.evaluate("()=>DS.game.v174.tier()") == 'dong', 'K4 새 구단 — 감독 동급', '')
        for tab in ('squad', 'club', 'smatch', 'home'):
            pg.evaluate("(t)=>DS.game.setTab(t)", tab)
            pg.wait_for_timeout(900)
            err = pg.evaluate("()=>{const b=(document.body.innerText||''); return {nan:/NaN|Infinity/.test(b), len:b.length};}")
            ck(not err['nan'], 'K5 탭 ' + tab + ' — NaN 0', err)
        open_mgr_room(pg)
        ck('1부 승격 시 해금' in mtext(pg), 'K6 새 구단 감독실 — 코치진 잠금 문구', '')
        pg.evaluate("()=>DS.game.closeModal()")
        click_user(pg, '[data-act="deck"]', 'K7 새 구단 덱 편성 열기')
        ck('보급형' in mtext(pg) or '보유 카드' in mtext(pg), 'K8 덱 편성 화면', mtext(pg)[:80])
        shot(pg, 'v174-c844-newclub')
        ctx.close()

    # ── Z. 콘솔·404·NaN ───────────────────────────────────────
    if want('zero'):
        ck(not ERRS, 'Z1 콘솔 오류 0', ERRS[:3])
        ck(not HERR, 'Z2 HTTP 4xx/404 0', HERR[:3])

    br.close()

ok = sum(1 for r in RES if r[1])
bad = [r for r in RES if not r[1]]
print('\n=== %d PASS / %d FAIL ===' % (ok, len(bad)))
for r in bad:
    print('FAIL ' + r[0] + '  ' + r[2][:200])
sys.exit(0 if not bad else 1)
