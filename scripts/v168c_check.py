#!/usr/bin/env python3
"""v168c 핫픽스 검수 — 844×390 실제 클릭(콘솔·HTTP 오류 수집).

  A ver     — index ?v=168&b=198(222곳) · sw CACHE dot-soccer-v168c-20261213-1 · manifest · 옛 b=197 0
  B youth   — ① 승격 시즌 유망주: 정원 시트·선수 방출 목록 잠금 + 핸들러(releasefor/sellnow) 차단·금화 불변
  C draft   — ② 창단 뽑기: 뒤집기 전 DOM 이름·OVR·잠재 0 · 카드 앞면 '○○ 자리' 표시 ·
              [뽑기 끝내기] → 명단 정리 확인 화면(누가 빠지는지) → 이대로 시작하기 → 완료 화면 기록
  D result  — ③ 결과서 닫기 → 비서 보고 모달 자동 2중 0 · 로비 배너로 안내
  E half    — ③ 하프타임: 추천서 먼저 · 팀 토크가 추천서를 덮지 않음 · [원클릭 교체] 바로 클릭 가능
  F skip    — ④ 관리자 모드에서 스킵 버튼 중복 0 · 스킵권 0 상태 표시 · 간격

  python3 scripts/v168c_check.py
  DS_ONLY=ver,youth,draft python3 scripts/v168c_check.py
"""
import os, sys, json, copy, functools, http.server, socketserver, threading, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/localdeb/root/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9561'))
ONLY = [s for s in os.environ.get('DS_ONLY', '').split(',') if s]
OUT = os.environ.get('OUT', '/workspace/downloads/v168c')
os.makedirs(OUT, exist_ok=True)
BASE = 'http://127.0.0.1:%d/' % PORT
Q = '?v=168&b=198'
RES, ERRS, HERR = [], [], []


def want(sec):
    return (not ONLY) or (sec in ONLY)


def ck(ok, name, detail=''):
    RES.append((name, bool(ok), str(detail)))
    print(('PASS ' if ok else 'FAIL ') + name + (('  [' + str(detail)[:300] + ']') if detail != '' else ''), flush=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()


def hook(pg):
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:200]))

    def _resp(r):
        try:
            if r.status >= 400:
                HERR.append('%s %s' % (r.status, r.url))
        except Exception:
            pass
    pg.on('response', _resp)

    def _con(m):
        if m.type != 'error':
            return
        t = m.text[:180]
        if 'Failed to load resource' in t or 'favicon' in t:
            return
        ERRS.append('console: ' + t)
    pg.on('console', _con)


def hud(pg):
    return pg.evaluate("() => (document.body.innerText || '').replace(/\\s+/g, ' ')")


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


def make_save(squad_n=18, youth_n=2):
    s = copy.deepcopy(BASE_SAVE)
    s['division'] = 2
    s['startFix'] = 102
    s['totals']['matches'] = 1
    s['transfer'] = {'season': -1, 'round': -1, 'listings': [], 'myListings': [], 'sold': 0, 'bought': 0}
    for f in ('found', 'country', 'mgrPick', 'draft'):
        s.setdefault('secretary', {})[f] = True
    s['openLegend'] = {'seen': True, 'got': True, 'pic': 11, 'name': ''}
    sq = copy.deepcopy(s['squad'][:squad_n])
    s['squad'] = sq
    s['lineup'] = [p['id'] for p in sq[:11]]
    s['bench'] = [p['id'] for p in sq[11:18]]
    y = s['youth']
    y['intake'] = []
    y['promoN'] = 0
    y['promoSeason'] = 0
    y['gradAsk'] = []
    s['v44'] = {'ceremony': None}
    s['condition'] = 100
    s['money'] = 20000
    return s


def seed(pg, s, extra=None):
    d = {'dot-soccer-v3-save': json.dumps(s, ensure_ascii=False), 'dot-soccer-lang': 'ko',
         'dot-soccer-v135-legend-got': '1'}
    if extra:
        d.update(extra)
    pg.goto(BASE + 'manifest.webmanifest', wait_until='domcontentloaded')
    pg.evaluate("(js)=>{ localStorage.clear(); eval(js); }",
                ''.join('localStorage.setItem(%s,%s);' % (json.dumps(k), json.dumps(v)) for k, v in d.items()))


def to_lobby(pg, wait=2400):
    pg.goto(BASE + 'index.html?lang=ko&admin=1&' + Q[1:], wait_until='load')
    pg.wait_for_timeout(wait)
    if pg.query_selector('#title-start'):
        pg.click('#title-start')
        pg.wait_for_timeout(2000)
    for sel in ['#modal [data-act="wktalkskip"]', '#modal [data-act="closemodal"]', '#m-sec [data-act="sectskip"]', '#m-sec .sc-x']:
        for _ in range(3):
            el = pg.query_selector(sel)
            if el and el.is_visible():
                try:
                    el.click()
                except Exception:
                    pass
                pg.wait_for_timeout(400)
    return hud(pg)


def close_modal(pg):
    for sel in ['#modal [data-act="wktalkskip"]', '#modal [data-act="closemodal"]', '#modal .x']:
        el = pg.query_selector(sel)
        if el and el.is_visible():
            try:
                el.click()
            except Exception:
                pass
            pg.wait_for_timeout(450)
            if not pg.evaluate("()=>{const m=document.getElementById('modal'); return !!(m&&m.className.indexOf('on')>=0);}"):
                return sel
    try:
        pg.evaluate("()=>{try{DS.game.closeModal();}catch(e){}}")
    except Exception:
        pass
    pg.wait_for_timeout(300)
    return 'js'


def dismiss(pg):
    pg.wait_for_timeout(200)
    if pg.evaluate("()=>{const m=document.getElementById('modal'); return !!(m&&m.className.indexOf('on')>=0);}"):
        return close_modal(pg)
    return ''


def sec_text(pg):
    return pg.evaluate("()=>{const e=document.getElementById('m-sec'); return e?e.innerText.replace(/\\s+/g,' '):''}")


with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--no-sandbox'])

    # ── A. 버전 ────────────────────────────────────────────────
    if want('ver'):
        idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
        sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
        man = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
        ck(idx.count('v=168&b=198') >= 222, 'A1 index ?v=168&b=198 (222)', idx.count('v=168&b=198'))
        ck('v=168&b=197' not in idx, 'A2 옛 b=197 잔재 0', idx.count('v=168&b=197'))
        ck("var CACHE = 'dot-soccer-v168c-20261213-1';" in sw, 'A3 sw CACHE v168c', '')
        ck('v=168&b=198' in man, 'A4 manifest start_url', '')

    # ── B. 승격 시즌 유망주 방출 차단 ─────────────────────────
    if want('youth'):
        ctx, pg = new_ctx(br)
        s = make_save()
        # 승격 시즌 유망주 1명을 1군에 심는다(실제 승격식과 같은 표식: originYouth + promoSeason)
        y = s['squad'][5]
        y['originYouth'] = True
        y['promoSeason'] = s['season']
        y['youth'] = False
        y['s'] = 2; y['t'] = 2; y['p'] = 2; y['level'] = 0
        yid, yname = y['id'], y['name']
        seed(pg, s)
        h = to_lobby(pg)
        ck('킥오프' in h or '다음 경기' in h, 'B0 로비 진입', h[:70])
        # 1) 정원 18/18 시트 — 잠금 행
        pg.evaluate("()=>{try{DS.game.squadFullSheet(null);}catch(e){}}")
        pg.wait_for_timeout(700)
        rows = pg.evaluate("""(id)=>{const r=document.querySelector('#modal .sf-row[data-x], #modal .sf-row');
              const list=[...document.querySelectorAll('#modal .sf-row')].map(x=>({t:x.innerText.replace(/\\s+/g,' '),
                 lock:x.className.indexOf('y-lock')>=0, btn:!!x.querySelector('[data-act="releasefor"]'),
                 id:(x.querySelector('[data-act="releasefor"]')||{}).getAttribute?x.querySelector('[data-act="releasefor"]').getAttribute('data-id'):null}));
              return {n:list.length, row:list.filter(x=>x.t.indexOf('%s')>=0)[0]||null, any:list.slice(0,3)};}""" % yname)
        print('   sf rows:', json.dumps(rows, ensure_ascii=False)[:400])
        ck(rows.get('row') and rows['row']['lock'] and not rows['row']['btn'], 'B1 정원 시트: 유망주 줄 잠금(방출 버튼 없음)',
           json.dumps(rows.get('row'), ensure_ascii=False))
        ck('이번 시즌 방출 불가' in pg.evaluate("()=>{const m=document.getElementById('modal'); return m?m.innerText.replace(/\\s+/g,' '):''}"),
           'B2 정원 시트 문구 "이번 시즌 방출 불가"', '')
        shot(pg, 'v168c-01-squadfull-lock')
        close_modal(pg)
        # 2) 핸들러 차단(releasefor) — 버튼을 몰래 눌러도 막히는지
        money0 = pg.evaluate("()=>DS.game.state().money")
        n0 = pg.evaluate("()=>DS.game.state().squad.length")
        pg.evaluate("""(id)=>{const b=document.createElement('button'); b.setAttribute('data-act','releasefor');
              b.setAttribute('data-id',id); b.setAttribute('data-pending',''); b.id='evil-rel';
              document.body.appendChild(b);}""", yid)
        pg.click('#evil-rel')
        pg.wait_for_timeout(700)
        money1 = pg.evaluate("()=>DS.game.state().money")
        n1 = pg.evaluate("()=>DS.game.state().squad.length")
        still = pg.evaluate("(id)=>DS.game.state().squad.some(p=>p.id===id)", yid)
        toast = pg.evaluate("()=>{const e=document.getElementById('toast'); return e?e.innerText.replace(/\\s+/g,' '):'';}")
        ck(money1 == money0 and n1 == n0 and still, 'B3 releasefor 핸들러 차단(금화·명단 불변)', 'money %s→%s squad %s→%s' % (money0, money1, n0, n1))
        ck('방출할 수 없습니다' in toast, 'B4 차단 토스트', toast[:90])
        # 3) 즉시 매각(sellnow) 차단
        pg.evaluate("""(id)=>{const b=document.createElement('button'); b.setAttribute('data-act','sellnow');
              b.setAttribute('data-id',id); b.id='evil-sell'; document.body.appendChild(b);}""", yid)
        pg.click('#evil-sell')
        pg.wait_for_timeout(600)
        money2 = pg.evaluate("()=>DS.game.state().money")
        still2 = pg.evaluate("(id)=>DS.game.state().squad.some(p=>p.id===id)", yid)
        ck(money2 == money0 and still2, 'B5 즉시 매각 핸들러 차단(금화 불변)', '%s → %s' % (money0, money2))
        # 4) 마이팀 선수 방출 목록 — 잠금 줄(핸들러를 그대로 불러 목록을 그린다)
        dismiss(pg)
        pg.evaluate("""()=>{const b=document.createElement('button'); b.setAttribute('data-act','releaselist');
              b.id='evil-list'; document.body.appendChild(b);}""")
        pg.click('#evil-list')
        pg.wait_for_timeout(900)
        mtxt = pg.evaluate("()=>{const m=document.getElementById('modal'); return m?m.innerText.replace(/\\s+/g,' '):''}")
        rl = pg.evaluate("""(nm)=>{const rows=[...document.querySelectorAll('#modal .sf-row')].map(x=>({t:x.innerText.replace(/\\s+/g,' '),
              lock:x.className.indexOf('y-lock')>=0, btn:!!x.querySelector('[data-act="releaseask"]')}));
              return {n:rows.length, row:rows.filter(x=>x.t.indexOf(nm)>=0)[0]||null};}""", yname)
        print('   release rows:', json.dumps(rl, ensure_ascii=False)[:300])
        ck(bool(rl.get('row')) and rl['row']['lock'] and not rl['row']['btn'], 'B6 선수 방출 목록: 유망주 잠금(방출 버튼 없음)',
           json.dumps(rl.get('row'), ensure_ascii=False))
        ck('이번 시즌 방출 불가' in mtxt, 'B6b 선수 방출 목록 문구', '')
        shot(pg, 'v168c-02-releaselist-lock')
        # 4b) 선수 상세 — 방출 버튼 잠금
        close_modal(pg)
        pg.evaluate("""(id)=>{const b=document.createElement('button'); b.setAttribute('data-act','player');
              b.setAttribute('data-id',id); b.id='evil-pd'; document.body.appendChild(b);}""", yid)
        pg.click('#evil-pd')
        pg.wait_for_timeout(800)
        pdt = pg.evaluate("()=>{const m=document.getElementById('modal'); return m?m.innerText.replace(/\\s+/g,' '):''}")
        pdb = pg.evaluate("()=>{const m=document.getElementById('modal'); return !!(m&&m.querySelector('[data-act=\"releaseask\"]'));}")
        ck(('이번 시즌 방출 불가' in pdt) and not pdb, 'B6c 선수 상세: 방출 버튼 잠금(눌러지지 않음)', pdt[-90:])
        shot(pg, 'v168c-02b-player-lock')
        close_modal(pg)
        # 5) 이적시장 방출·계약 창구 — '이번 시즌 이적 불가' 태그 유지
        close_modal(pg)
        pg.click('[data-act="tab"][data-tab="shop"]')
        pg.wait_for_timeout(900)
        hb = pg.query_selector('[data-hub="shop:out"]')
        if hb:
            hb.click()
            pg.wait_for_timeout(1200)
        mk = pg.evaluate("()=>{const b=document.body.innerText.replace(/\\s+/g,' '); return {tag:b.indexOf('이번 시즌 이적 불가')>=0};}")
        ck(mk['tag'], 'B7 이적시장 내놓기 경로: "이번 시즌 이적 불가" 태그', '')
        shot(pg, 'v168c-03-market-lock')
        ck(not ERRS, 'B8 콘솔 오류 0', ' | '.join(ERRS[:3]))
        ck(not HERR, 'B9 HTTP 4xx/404 0', ' | '.join(HERR[:3]))
        ctx.close()

    # ── C. 창단 드래프트 ──────────────────────────────────────
    if want('draft'):
        ERRS.clear()
        ctx, pg = new_ctx(br)
        pg.goto(BASE + 'index.html?lang=ko&' + Q[1:], wait_until='load')
        pg.wait_for_timeout(2300)
        pg.click('#title-start')
        pg.wait_for_timeout(2000)
        pg.click('[data-act="fdcountry"][data-c="KR"]')
        pg.wait_for_timeout(1400)
        pg.fill('#fdw-name', '태백 FC')
        pg.wait_for_timeout(200)
        pg.click('[data-act="fddone"]')
        pg.wait_for_timeout(1400)
        pg.click('.fdm-card')
        pg.wait_for_timeout(1500)
        t3 = sec_text(pg)
        ck('창단 선수 뽑기' in t3, 'C1 뽑기 화면', t3[:60])
        cards = pg.evaluate("()=>DS.game.v102.draftCards()")
        squad0 = pg.evaluate("()=>DS.game.state().squad.map(p=>({id:p.id,name:p.name,pos:p.pos,ovr:0}))")
        names = [c['name'] for c in cards]
        # 1) 뒤집기 전 DOM 노출 0
        leak = pg.evaluate("""(names)=>{const out=[];
              const cards=[...document.querySelectorAll('#m-sec .fdd-card')];
              cards.forEach((el,i)=>{const html=el.innerHTML; const txt=el.textContent||'';
                const hit=names.filter(n=>html.indexOf(n)>=0||txt.indexOf(n)>=0);
                if(el.querySelector('.fdd-front')) out.push('front:'+i);
                if(hit.length) out.push('name'+i+':'+hit[0]);
                if(/fdd-ov/.test(html)) out.push('ovr'+i);
                if(/background-image/.test(html)) out.push('art'+i);});
              return out;}""", names)
        ck(len(leak) == 0, 'C2 뒤집기 전 카드 DOM 에 이름·OVR·잠재·초상화 0', leak[:6])
        shot(pg, 'v168c-04-draft-back')
        # 2) 다섯 장 뒤집기 → 앞면에 '합류 자리' 표시
        for i in range(5):
            pg.click('[data-act="fddflip"][data-i="%d"]' % i)
            pg.wait_for_timeout(320)
        swaps = pg.evaluate("()=>[...document.querySelectorAll('#m-sec .fdd-swap')].map(x=>x.innerText.replace(/\\s+/g,' '))")
        fronts = pg.evaluate("()=>document.querySelectorAll('#m-sec .fdd-front').length")
        ck(fronts == 5, 'C3 앞면 5장 렌더(뒤집은 뒤에만)', fronts)
        ck(len(swaps) == 5 and all(s.strip() for s in swaps), 'C4 카드마다 "○○ 자리" 교체 안내', swaps)
        shot(pg, 'v168c-05-draft-front')
        # 3) 끝내기 → 확인 화면
        n_before = pg.evaluate("()=>DS.game.state().squad.length")
        pg.click('#fdd-done')
        pg.wait_for_timeout(1200)
        conf = sec_text(pg)
        ck('뽑기 결과' in conf and '명단에서' in conf, 'C5 [뽑기 끝내기] → 명단 정리 확인 화면', conf[:80])
        outnames = [x['name'] for x in squad0 if x['name'] in conf]
        print('   suggested out names:', outnames)
        ck(len(outnames) >= 4, 'C6 확인 화면에 기존 선수 이름(누가 빠지는지)', outnames)
        ck('합류' in conf and '제외' in conf, 'C7 합류/제외 1:1 표기', '')
        n_mid = pg.evaluate("()=>DS.game.state().squad.length")
        ck(n_mid == n_before, 'C8 확인 화면 단계에서 명단 변화 0(아직 확정 전)', '%s → %s' % (n_before, n_mid))
        shot(pg, 'v168c-06-draft-confirm')
        # 4) 카드 다시 보기 → 되돌아감
        pg.click('[data-act="fddback"]')
        pg.wait_for_timeout(900)
        ck('창단 선수 뽑기' in sec_text(pg), 'C9 [카드 다시 보기] → 뽑기 화면 복귀', '')
        pg.click('#fdd-done')
        pg.wait_for_timeout(900)
        # 5) 이대로 시작하기 → 완료 화면 + 기록
        pg.click('[data-act="fddcommit"]')
        pg.wait_for_timeout(450)
        shot(pg, 'v168c-07-draft-done')
        pg.wait_for_timeout(900)
        done = sec_text(pg)
        ck('환영합니다' in done, 'C10 확인 → 완료 화면', done[:60])
        ck('명단에서 빠진 선수' in done, 'C11 완료 화면에 "명단에서 빠진 선수" 기록', done[-160:])
        n_after = pg.evaluate("()=>DS.game.state().squad.length")
        left = pg.evaluate("(nm)=>DS.game.state().squad.filter(p=>nm.indexOf(p.name)>=0).map(p=>p.name)", outnames)
        ck(n_after == 18, 'C12 확정 뒤 선수단 18명 유지', n_after)
        ck(len(left) == 0, 'C13 빠진 선수는 명단에 없음', left)
        ck(not ERRS, 'C14 콘솔 오류 0', ' | '.join(ERRS[:3]))
        ck(not HERR, 'C15 HTTP 4xx/404 0', ' | '.join(HERR[:3]))
        ctx.close()

    # ── D. 결과서 → 비서 보고 2중 동선 ────────────────────────
    if want('result'):
        ERRS.clear()
        ctx, pg = new_ctx(br)
        seed(pg, make_save())
        to_lobby(pg)
        dismiss(pg)
        money = pg.evaluate("()=>DS.game.state().round")
        pg.click('[data-act="kickoff"]')
        pg.wait_for_timeout(2500)
        sk = pg.query_selector('#m-skip')
        ck(bool(sk), 'D1 관리자 스킵 버튼 존재(관리자 모드)', '')
        if sk:
            sk.click()
        # 결과서 대기
        t0 = time.time()
        rtxt = ''
        while time.time() - t0 < 40:
            rtxt = pg.evaluate("()=>{const m=document.getElementById('modal'); return (m&&m.className.indexOf('on')>=0)?m.innerText.replace(/\\s+/g,' '):''}")
            if '경기 결과' in rtxt or '결과' in rtxt:
                break
            pg.wait_for_timeout(600)
        ck('경기 결과' in rtxt, 'D2 스킵 → 결과서 표시', rtxt[:80])
        shot(pg, 'v168c-08-result')
        close_modal(pg)                 # 결과서 닫기
        pg.wait_for_timeout(900)
        m_on = pg.evaluate("()=>{const m=document.getElementById('modal'); return !!(m&&m.className.indexOf('on')>=0);}")
        ck(not m_on, 'D3 결과서 닫은 뒤 비서 보고 모달 자동 2중 0', pg.evaluate("()=>{const m=document.getElementById('modal'); return m?m.innerText.slice(0,60):''}"))
        h = hud(pg)
        ck('킥오프' in h or '다음 경기' in h, 'D4 바로 로비(킥오프 누를 수 있음)', h[:90])
        ck('보고' in h, 'D5 비서 보고 배너로 안내', [x for x in h.split(' ') if '보고' in x][:3])
        shot(pg, 'v168c-09-lobby-banner')
        click = pg.evaluate("()=>{const b=document.querySelector('[data-act=\"secbanner\"]'); return b?b.innerText.replace(/\\s+/g,' '):'';}")
        ck('보고 보기' in click, 'D6 배너 "보고 보기" 눌러 열 수 있음', click[:80])
        if click:
            pg.click('[data-act="secbanner"]')
            pg.wait_for_timeout(900)
            mt = pg.evaluate("()=>{const m=document.getElementById('modal'), s=document.getElementById('m-sec'); return ((m&&m.className.indexOf('on')>=0)?m.innerText:(s?s.innerText:'')) .replace(/\\s+/g,' ').slice(0,120);}")
            ck(('보고' in mt) and ('비서' in mt or '보고드립니다' in mt), 'D7 배너 → 비서 보고 열림(내용 보존)', mt)
            shot(pg, 'v168c-10-brief')
        ck(not ERRS, 'D8 콘솔 오류 0', ' | '.join(ERRS[:3]))
        ck(not HERR, 'D9 HTTP 4xx/404 0', ' | '.join(HERR[:3]))
        ctx.close()

    # ── E. 하프타임 추천서 + 팀 토크 ───────────────────────────
    if want('half'):
        ERRS.clear()
        ctx, pg = new_ctx(br)
        seed(pg, make_save())
        to_lobby(pg)
        dismiss(pg)
        pg.click('[data-act="kickoff"]')
        pg.wait_for_timeout(2200)
        sp = pg.query_selector('[data-act="speed"][data-v="2"]')
        if sp:
            sp.click()
        t0 = time.time()
        half = None
        while time.time() - t0 < 150:
            st = pg.evaluate("()=>{try{const s=DS.Match.probe(); return {clock:s.clock, half:!!s.halftime, phase:s.phase};}catch(e){return {};}}")
            if st.get('half'):
                half = st
                break
            pg.wait_for_timeout(500)
        pg.wait_for_timeout(1200)
        ov = pg.evaluate("()=>{const m=document.getElementById('m-overlay'); return (m&&m.className.indexOf('on')>=0)?m.innerText.replace(/\\s+/g,' '):''}")
        m_on = pg.evaluate("()=>{const m=document.getElementById('modal'); return !!(m&&m.className.indexOf('on')>=0);}")
        ck(bool(half), 'E1 하프타임 도달', half)
        ck('수석코치 하프타임 교체 추천서' in ov or '선수 교체' in ov, 'E2 하프타임 패널이 먼저 열림(추천서/교체창)', ov[:80])
        ck(not m_on, 'E3 팀 토크 모달이 추천서를 덮지 않음(모달 0)', pg.evaluate("()=>{const m=document.getElementById('modal'); return m?m.innerText.slice(0,50):''}"))
        ins = pg.evaluate("()=>[...document.querySelectorAll('#m-overlay .tt-in')].map(x=>x.innerText.replace(/\\s+/g,' '))")
        ck(len(ins) == 3, 'E4 추천서 안에 팀 토크 선택지 3개(별도 시트 없이)', ins)
        advgo = pg.evaluate("""()=>{const b=[...document.querySelectorAll('#m-overlay [data-act="advsub"]')].filter(x=>!x.disabled);
              return b.length?{n:b.length, vis:b[0].offsetParent!==null, t:b[0].innerText.replace(/\\s+/g,' ')}:null;}""")
        ck(bool(advgo) and advgo['vis'], 'E5 [원클릭 교체]가 바로 보이고 눌릴 수 있음', advgo)
        shot(pg, 'v168c-11-halftime')
        if ins:
            pg.click('#m-overlay .tt-in')
            pg.wait_for_timeout(900)
            state = pg.evaluate("()=>{try{return DS.Match.talkState();}catch(e){return null;}}")
            ov2 = pg.evaluate("()=>{const m=document.getElementById('m-overlay'); return (m&&m.className.indexOf('on')>=0)?m.innerText.replace(/\\s+/g,' '):''}")
            ck(bool(state and state.get('key')), 'E6 팀 토크 선택 → 후반에 적용 키', state)
            ck('후반 시작에 적용' in ov2, 'E7 추천서에 선택 칩 표시(패널 유지)', ov2[:120])
            shot(pg, 'v168c-12-talk-picked')
        if advgo:
            pg.click('#m-overlay [data-act="advsub"]')
            pg.wait_for_timeout(900)
            after = pg.evaluate("()=>{const m=document.getElementById('m-overlay'); return (m&&m.className.indexOf('on')>=0)?m.innerText.replace(/\\s+/g,' '):''}")
            ck(('교체 완료' in after) or ('남은 교체 4/5' in after), 'E8 [원클릭 교체] 클릭 → 교체 처리', after[:60] + ' ... ' + after[-90:])
            shot(pg, 'v168c-13-advsub')
        # 직접 교체창에서도 팀 토크가 같은 자리에 있는지(패널을 덮지 않는지)
        el2 = pg.query_selector('#m-overlay [data-act="advsubs"]')
        if el2 and el2.is_visible():
            el2.click()
            pg.wait_for_timeout(900)
            sub = pg.evaluate("()=>{const m=document.getElementById('m-overlay'); return (m&&m.className.indexOf('on')>=0)?m.innerText.replace(/\\s+/g,' '):''}")
            ck(('선수 교체' in sub) and ('하프타임 팀 토크' in sub), 'E8b 직접 교체창에도 팀 토크가 함께 보임', sub[:110])
            shot(pg, 'v168c-13b-subs')
        # 후반 시작 → 경기 종료까지
        for sel in ['#m-overlay [data-act="advstart"]', '#m-overlay [data-act="halftime2"]', '#m-overlay [data-act="subclose"]']:
            el = pg.query_selector(sel)
            if el and el.is_visible():
                el.click()
                pg.wait_for_timeout(700)
                break
        ck(not ERRS, 'E9 콘솔 오류 0', ' | '.join(ERRS[:3]))
        ck(not HERR, 'E10 HTTP 4xx/404 0', ' | '.join(HERR[:3]))
        ctx.close()

    # ── F. 스킵 버튼 ─────────────────────────────────────────
    if want('skip'):
        ERRS.clear()
        # ① 관리자 모드 → [⏭ 스킵]만, 빠른 진행 버튼 없음
        ctx, pg = new_ctx(br)
        s = make_save()
        s['skip'] = {'n': 0}
        s['admin'] = {'on': True, 'taps': 0, 'at': 0}
        seed(pg, copy.deepcopy(s))
        pg.goto(BASE + 'index.html?lang=ko&' + Q[1:], wait_until='load')
        pg.wait_for_timeout(2400)
        if pg.query_selector('#title-start'):
            pg.click('#title-start')
            pg.wait_for_timeout(1800)
        for _ in range(3):
            dismiss(pg)
        pg.click('[data-act="kickoff"]')
        pg.wait_for_timeout(2500)
        box = pg.evaluate("""()=>{const q=document.getElementById('m-qs'), s=document.getElementById('m-skip');
              const r=(el)=>{if(!el) return null; const b=el.getBoundingClientRect(); return {x:Math.round(b.x),w:Math.round(b.width),v:el.offsetParent!==null,cls:el.className,t:el.innerText.replace(/\\s+/g,' ')};};
              return {qs:r(q), skip:r(s), admin:document.body.className.indexOf('admin-on')>=0};}""")
        print('   topbar(admin):', json.dumps(box, ensure_ascii=False))
        ck(box['admin'], 'F0 관리자 모드 켜짐', box['admin'])
        ck(bool(box['skip']) and box['skip']['v'], 'F1 관리자 [⏭ 스킵] 표시', box['skip'])
        ck(box['qs'] is None, 'F2 관리자 모드에서는 빠른 진행 버튼을 그리지 않음(중복 0)', box['qs'])
        shot(pg, 'v168c-14-skip-admin')
        ck(not ERRS, 'F3 콘솔 오류 0', ' | '.join(ERRS[:3]))
        ck(not HERR, 'F3b HTTP 4xx/404 0', ' | '.join(HERR[:3]))
        ctx.close()
        # ② 일반 모드 + 스킵권 0 → 빠른 진행 버튼이 회색 zero 상태, 이웃과 간격
        ERRS.clear()
        ctx, pg = new_ctx(br)
        s2 = make_save()
        s2['skip'] = {'n': 0}
        s2['admin'] = {'on': False, 'taps': 0, 'at': 0}
        seed(pg, copy.deepcopy(s2))
        pg.goto(BASE + 'index.html?lang=ko&' + Q[1:], wait_until='load')
        pg.wait_for_timeout(2400)
        if pg.query_selector('#title-start'):
            pg.click('#title-start')
            pg.wait_for_timeout(1800)
        for _ in range(3):
            dismiss(pg)
        # 우리 전력이 상대보다 6 이상 앞서면 리그에서도 빠른 진행 버튼이 그려진다 — 선수를 세게 만든다
        pg.evaluate("()=>{const S=DS.game.state(); S.squad.forEach(p=>{p.s=10;p.t=10;p.p=10;p.level=5;}); try{DS.game.save();}catch(e){}}")
        pg.reload(wait_until='load')
        pg.wait_for_timeout(2400)
        if pg.query_selector('#title-start'):
            pg.click('#title-start')
            pg.wait_for_timeout(1800)
        for _ in range(3):
            dismiss(pg)
        lbq = pg.evaluate("()=>{const e=document.querySelector('.lb-qs'); return e?e.innerText.replace(/\\s+/g,' '):'';}")
        print('   lobby qs:', lbq, pg.evaluate("()=>{const e=document.querySelector('.lb-qs'); return e?e.className:'';}"))
        ck('빠른 진행' in lbq and '스킵권 0' in lbq, 'F4a 로비 다음 경기 카드도 같은 문구/상태', lbq)
        ck('zero' in pg.evaluate("()=>{const e=document.querySelector('.lb-qs'); return e?e.className:'';}"), 'F4b 로비 카드 zero 상태 표시', '')
        pg.click('[data-act="kickoff"]')
        pg.wait_for_timeout(2800)
        box2 = pg.evaluate("""()=>{const q=document.getElementById('m-qs'), s=document.getElementById('m-skip');
              const r=(el)=>{if(!el) return null; const b=el.getBoundingClientRect(); return {x:Math.round(b.x),w:Math.round(b.width),v:el.offsetParent!==null,cls:el.className,t:el.innerText.replace(/\\s+/g,' ')};};
              return {qs:r(q), skip:r(s), admin:document.body.className.indexOf('admin-on')>=0};}""")
        print('   topbar(user):', json.dumps(box2, ensure_ascii=False))
        ck(box2['qs'] is not None and box2['qs']['v'], 'F4 일반 모드 빠른 진행 버튼 표시', box2['qs'])
        if box2['qs']:
            ck('zero' in (box2['qs']['cls'] or ''), 'F5 스킵권 0 → 회색 zero 상태', box2['qs']['cls'])
            ck('스킵권 0' in box2['qs']['t'], 'F6 버튼 문구에 스킵권 0', box2['qs']['t'])
            gap = pg.evaluate("""()=>{const q=document.getElementById('m-qs'); if(!q) return null;
                  const b=q.getBoundingClientRect(); let best=null;
                  [...document.querySelectorAll('.m-top .tbtn, .m-top .seg button')].forEach(o=>{if(o===q) return;
                    const r=o.getBoundingClientRect(); const d=Math.min(Math.abs(b.left-r.right), Math.abs(r.left-b.right));
                    const sameRow=Math.abs(b.top-r.top)<20; if(sameRow&&(best===null||d<best)) best=Math.round(d);});
                  return best;}""")
            ck(gap is not None and gap >= 6, 'F7 이웃 버튼과 간격 6px 이상', gap)
        ck(box2['skip'] is None or not box2['skip']['v'], 'F8 일반 모드에서는 관리자 스킵 숨김', box2['skip'])
        shot(pg, 'v168c-15-skip-user')
        ck(not ERRS, 'F9 콘솔 오류 0', ' | '.join(ERRS[:3]))
        ck(not HERR, 'F10 HTTP 4xx/404 0', ' | '.join(HERR[:3]))
        ctx.close()

    br.close()

print('\n===== v168c RESULT: %d PASS / %d FAIL =====' % (sum(1 for r in RES if r[1]), sum(1 for r in RES if not r[1])))
for n, ok, d in RES:
    if not ok:
        print('FAIL', n, '|', d[:200])
