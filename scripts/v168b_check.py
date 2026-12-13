#!/usr/bin/env python3
"""v168b 핫픽스 검수 — 844×390 실제 클릭.

  A ver     — index ?v=168&b=197(222곳) · sw CACHE dot-soccer-v168b-20261213-1 · manifest · 옛 b=196 0
  B boot    — 로비 진입 + 콘솔 오류 0
  C pk      — ① 실클릭 승부차기 결판(≤15R, 무대 제거) · 강제 동점 → 상한 결판 · 나가기 → 무대 제거
  D youth   — ② 유소년 승격 → 1군 스쿼드·리스트 반영 · 승격 뒤 승격식 재요구 0(결산 승격식 null)
  E cap     — ③ 18/18 영입·승격 → 방출 시트 · 표기 '18/18 · 특별 1' · '벤치 7/7'
  F admin   — ④ 로고 title 툴팁 0 · 3연타 카운트 노출 0 · ?admin=1 은 그대로 동작
  G release — ⑤ 표시 회수액 == 실제 금액 증가
  H exp     — ⑥ 실경기 결과서: 선발 100% · 교체 75% · 벤치 40%
  I gk      — ⑦ 실경기 하프타임/종료 GK 체력 vs 필드 · 경기 후 컨디션 차이

  python3 scripts/v168b_check.py            # 로컬
  DS_LIVE=1 python3 scripts/v168b_check.py  # 라이브
"""
import os, sys, json, copy, functools, http.server, socketserver, threading, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/localdeb/root/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9551'))
LIVE = os.environ.get('DS_LIVE', '') == '1'
ONLY = [s for s in os.environ.get('DS_ONLY', '').split(',') if s]
OUT = os.environ.get('OUT', '/workspace/downloads/v168b')
os.makedirs(OUT, exist_ok=True)
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
PFX = 'live-' if LIVE else ''
Q = '?v=168&b=197'
RES, ERRS = [], []


def want(sec):
    return (not ONLY) or (sec in ONLY)


def ck(ok, name, detail=''):
    RES.append((name, bool(ok), str(detail)))
    print(('PASS ' if ok else 'FAIL ') + name + (('  [' + str(detail)[:300] + ']') if detail != '' else ''), flush=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


if not LIVE:
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()


def hook(pg):
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:200]))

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
    p = os.path.join(OUT, PFX + name + '.png')
    pg.screenshot(path=p)
    return p


def new_ctx(b, w=844, h=390, lang='ko'):
    ctx = b.new_context(viewport={'width': w, 'height': h}, locale='ko-KR' if lang == 'ko' else 'en-US')
    pg = ctx.new_page()
    hook(pg)
    return ctx, pg


BASE_SAVE = json.loads(json.load(open('/workspace/ds-v167-work/v167-save.json', encoding='utf-8'))['dot-soccer-v3-save'])


def make_save(squad_n=18, special=0, youth_n=2):
    s = copy.deepcopy(BASE_SAVE)
    s['division'] = 2
    s['startFix'] = 102
    s['totals']['matches'] = 1
    s['transfer'] = {'season': -1, 'round': -1, 'listings': [], 'myListings': [], 'sold': 0, 'bought': 0}
    for f in ('found', 'country', 'mgrPick', 'draft'):
        s.setdefault('secretary', {})[f] = True
    s['openLegend'] = {'seen': True, 'got': True, 'pic': 11, 'name': ''}
    sq = copy.deepcopy(s['squad'][:squad_n])
    if special:
        g = copy.deepcopy(sq[5])
        g['id'] = 'special-1'
        g['name'] = '오픈특별'
        g['openLegend'] = 1
        g['freeWage'] = 1
        sq = sq + [g]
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
    for i in range(youth_n):
        y['intake'].append({
            'id': 'youth-%d' % i, 'name': ('황성민' if i == 0 else '고강민'), 'pos': ('ST' if i == 0 else 'CM'),
            'age': 17, 'pot': 82, 'level': 0, 'exp': 0, 'apps': 0, 'g': 0, 'a': 0,
            'rarity': 'eun', 'pic': 300 + i, 'number': 40 + i, 'youth': True,
            'set': {'s': 5, 't': 5, 'p': 5, 'cap': 3, 'fk': 3, 'ck': 3, 'pk': 3},
            'apt': {k: 5 for k in ('GK', 'CB', 'LB', 'RB', 'DM', 'CM', 'AM', 'LW', 'RW', 'CF', 'ST')},
            'stats': {}, 'tenure': 0, 'trait': 'diligent', 'lock': 'fight', 'dev': 0
        })
    s['reserve'] = {'ids': [p['id'] for p in y['intake']], 'log': [], 'last': None, 'played': 0}
    return s


def seed(pg, s):
    d = {'dot-soccer-v3-save': json.dumps(s, ensure_ascii=False), 'dot-soccer-lang': 'ko',
         'dot-soccer-v135-legend-got': '1'}
    pg.goto(BASE + 'manifest.webmanifest', wait_until='domcontentloaded')
    pg.evaluate("(js)=>{ localStorage.clear(); eval(js); }",
                ''.join('localStorage.setItem(%s,%s);' % (json.dumps(k), json.dumps(v)) for k, v in d.items()))


def to_lobby(pg, wait=2400):
    pg.goto(BASE + 'index.html?lang=ko&v=168&b=197', wait_until='load')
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
    for sel in ['#modal [data-act="wktalkskip"]', '#modal [data-act="closemodal"]', '#modal .x', '#modal .sf-x', '#modal .sheet-x']:
        el = pg.query_selector(sel)
        if el and el.is_visible():
            try:
                el.click()
            except Exception:
                pass
            pg.wait_for_timeout(500)
            if not pg.evaluate("()=>{const m=document.getElementById('modal'); return !!(m&&m.className.indexOf('on')>=0);}"):
                return sel
    # 남아 있으면 스크립트로 닫는다(시트 닫기 API)
    try:
        pg.evaluate("()=>{try{DS.game.closeModal();}catch(e){}}")
    except Exception:
        pass
    pg.wait_for_timeout(400)
    return 'js'


def dismiss(pg):
    pg.wait_for_timeout(200)
    if pg.evaluate("()=>{const m=document.getElementById('modal'); return !!(m&&m.className.indexOf('on')>=0);}"):
        return close_modal(pg)
    return ''


def modal_text(pg):
    return pg.evaluate("()=>{const m=document.getElementById('modal'); return (m&&m.className.indexOf('on')>=0)?m.innerText.replace(/\\s+/g,' ').slice(0,300):''}")


with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--no-sandbox'])

    # ── A. 버전 ──────────────────────────────────────────────
    if want('ver'):
        if LIVE:
            import urllib.request
            idx = urllib.request.urlopen(BASE + 'index.html?x=1', timeout=20).read().decode('utf-8', 'replace')
            sw = urllib.request.urlopen(BASE + 'sw.js?x=1', timeout=20).read().decode('utf-8', 'replace')
            man = urllib.request.urlopen(BASE + 'manifest.webmanifest?x=1', timeout=20).read().decode('utf-8', 'replace')
            ck(idx.count('v=168&b=197') >= 200, 'A1 라이브 index b=197', idx.count('v=168&b=197'))
            ck('v=168&b=196' not in idx, 'A2 라이브 옛 b=196 0', idx.count('v=168&b=196'))
            ck('dot-soccer-v168b-20261213-1' in sw, 'A3 라이브 sw CACHE v168b', '')
            ck('v=168&b=197' in man, 'A4 라이브 manifest', '')
        else:
            idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
            sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
            man = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
            ck(idx.count('v=168&b=197') >= 215, 'A1 index ?v=168&b=197 (215+)', idx.count('v=168&b=197'))
            ck('v=168&b=196' not in idx, 'A2 옛 b=196 잔재 0', idx.count('v=168&b=196'))
            ck("var CACHE = 'dot-soccer-v168b-20261213-1';" in sw, 'A3 sw CACHE v168b', '')
            ck('v=168&b=197' in man, 'A4 manifest start_url', '')

    # ── B. 부팅 ──────────────────────────────────────────────
    if want('boot'):
        ctx, pg = new_ctx(br)
        seed(pg, make_save())
        h = to_lobby(pg)
        ck('킥오프' in h, 'B1 로비 진입', h[:80])
        shot(pg, 'v168b-01-lobby')
        ctx.close()

    # ── C. 승부차기 ───────────────────────────────────────────
    if want('pk'):
        ctx, pg = new_ctx(br)
        seed(pg, make_save())
        to_lobby(pg)
        pg.click('[data-act="kickoff"]')
        pg.wait_for_timeout(2500)
        pg.evaluate("()=>{DS.Match.pkFast(8);}")
        # ① 실클릭 승부차기 — 우리 키커는 골대를 탭, 상대 키커는 키퍼 방향 버튼
        res = pg.evaluate("""()=>{ window.__so=null;
          DS.Match.pkShootout({ourShort:'우리',oppShort:'상대',oppRate:0.72,
            kickers:[{name:'A',pk:6},{name:'B',pk:7},{name:'C',pk:6},{name:'D',pk:8},{name:'E',pk:6}],
            onDone:(o)=>{window.__so=o;}});
          return !!DS.Match.pkState().so; }""")
        ck(res is True, 'C0 승부차기 무대 열림', '')
        pg.wait_for_timeout(600)
        shot(pg, 'v168b-02-pk-aim')
        t0 = time.time()
        taps = 0
        while time.time() - t0 < 60:
            st = pg.evaluate("()=>({ph:DS.Match.pkState().phase, done:window.__so})")
            if st['done']:
                break
            if st['ph'] == 'aim':
                # 골대 오른쪽 위 구석을 실제로 탭한다
                box = pg.evaluate("()=>{const c=document.querySelector('.pk-cv'); const r=c.getBoundingClientRect(); return {x:r.left,y:r.top,w:r.width,h:r.height};}")
                pg.mouse.click(box['x'] + box['w'] * 0.72, box['y'] + box['h'] * 0.52)
                taps += 1
                pg.wait_for_timeout(220)
            elif st['ph'] == 'keep':
                el = pg.query_selector('[data-pk="kdir"][data-d="0"]')
                if el:
                    el.click()
                pg.wait_for_timeout(220)
            else:
                pg.wait_for_timeout(120)
        so = pg.evaluate("()=>window.__so")
        ck(bool(so) and so.get('rounds', 99) <= 15, 'C1 실클릭 승부차기 결판(≤15라운드)',
           so and (so.get('rounds'), so.get('ours'), so.get('theirs'), taps))
        pg.wait_for_timeout(700)
        ck(pg.evaluate("()=>!document.querySelector('.m-pk')"), 'C2 결판 뒤 무대 제거', '')
        # ② 강제 동점 → 상한(15라운드) 결판
        pg.evaluate("()=>{DS.Match.pkSoTie(true); DS.Match.pkQaAuto(true); window.__so2=null;}")
        pg.evaluate("""()=>{ DS.Match.pkShootout({ourShort:'우리',oppShort:'상대',oppRate:0.72,
            kickers:[{name:'A',pk:6},{name:'B',pk:6},{name:'C',pk:6},{name:'D',pk:6},{name:'E',pk:6}],
            onDone:(o)=>{window.__so2=o;}}); }""")
        t0 = time.time()
        while time.time() - t0 < 60:
            st = pg.evaluate("()=>({ph:DS.Match.pkState().phase, done:window.__so2})")
            if st['done']:
                break
            if st['ph'] == 'aim':
                pg.evaluate("()=>DS.Match.pkAim(0.55,0.30,0.80)")
            pg.wait_for_timeout(120)
        so2 = pg.evaluate("()=>window.__so2")
        ck(bool(so2) and so2.get('rounds', 99) <= 16, 'C3 계속 동점이어도 상한(15R+결판 1킥) 안에 끝난다', so2)
        ck(bool(so2) and so2.get('ours') != so2.get('theirs'), 'C4 상한 결판은 반드시 승자를 만든다', so2)
        shot(pg, 'v168b-03-pk-cap')
        # ③ 나가기 → 무대 제거
        pg.evaluate("()=>{DS.Match.pkSoTie(false); DS.Match.pkQaAuto(false);}")
        pg.evaluate("""()=>{ DS.Match.pkShootout({ourShort:'우리',oppShort:'상대',oppRate:0.72,
            kickers:[{name:'A',pk:6}], onDone:function(){} }); }""")
        pg.wait_for_timeout(900)
        ck(pg.evaluate("()=>!!document.querySelector('.m-pk')"), 'C5 승부차기 무대 표시', '')
        pg.click('[data-act="exitmatch"]')
        pg.wait_for_timeout(500)
        pg.click('[data-act="mexitgo"]')
        pg.wait_for_timeout(900)
        ck(pg.evaluate("()=>!document.querySelector('.m-pk')"), 'C6 나가기 → 승부차기 무대 100% 제거', '')
        ck(pg.evaluate("()=>!document.querySelector('#m-exit.on')"), 'C7 나가기 확인창도 제거', '')
        shot(pg, 'v168b-04-pk-quit')
        ctx.close()

    # ── D. 유소년 승격 ────────────────────────────────────────
    if want('youth'):
        ctx, pg = new_ctx(br)
        seed(pg, make_save(17))
        to_lobby(pg)
        print('   DBG modal:', modal_text(pg)[:200])
        before = pg.evaluate("()=>{const S=DS.game.state(); return {sq:S.squad.length, y:S.youth.intake.length};}")
        print('   DBG modal2:', modal_text(pg)[:200])
        dismiss(pg)
        pg.click('[data-act="tab"][data-tab="club"]')
        pg.wait_for_timeout(900)
        hb = pg.query_selector('[data-hub="club:youth"]')
        if hb:
            hb.click()
            pg.wait_for_timeout(1100)
        btn = pg.query_selector('[data-act="youthpromote"]')
        ck(bool(btn), 'D1 유소년 승격 버튼', modal_text(pg)[:60])
        if btn:
            btn.click()
            pg.wait_for_timeout(1100)
            for _ in range(4):
                a = pg.query_selector('[data-act="storygo"][data-c="yes"]') or pg.query_selector('[data-act="releasefor"]')
                if not a:
                    break
                a.click()
                pg.wait_for_timeout(1100)
        after = pg.evaluate("""()=>{const S=DS.game.state(); const y0=S.youth.intake.filter(p=>p.name==='황성민');
            const inSq=S.squad.filter(p=>p.name==='황성민');
            return {sq:S.squad.length, y:S.youth.intake.length, yStill:y0.length, inSquad:inSq.length,
              inLineup:S.lineup.indexOf((inSq[0]||{}).id)>=0, inBench:S.bench.indexOf((inSq[0]||{}).id)>=0,
              reserve:S.reserve.ids.length, promoN:S.youth.promoN};}""")
        ck(after['inSquad'] == 1, 'D2 승격 즉시 1군 스쿼드에 편입', after)
        ck(after['yStill'] == 0, 'D3 승격 선수는 아카데미에서 빠진다', after)
        # 승격 뒤: 결산 승격식이 다시 열리면 안 된다(예전에는 U-18 득점 기록 때문에 재요구)
        cer = pg.evaluate("()=>{ const c=DS.game.v44&&DS.game.v44.youthCeremony?DS.game.v44.youthCeremony():null; return c?{id:c.mvpId,name:c.name}:null; }")
        ck(cer is None, 'D4 승격한 선수로 승격식을 다시 요구하지 않는다', cer)
        pg.reload(wait_until='load')
        pg.wait_for_timeout(2600)
        if pg.query_selector('#title-start'):
            pg.click('#title-start')
            pg.wait_for_timeout(2200)
        after2 = pg.evaluate("()=>{const S=DS.game.state(); return {sq:S.squad.length, inSquad:S.squad.filter(p=>p.name==='황성민').length, promoN:S.youth.promoN};}")
        ck(after2['inSquad'] == 1, 'D5 새로고침 뒤에도 1군 유지(세이브 반영)', after2)
        shot(pg, 'v168b-05-youth')
        ctx.close()

    # ── E. 정원 ──────────────────────────────────────────────
    if want('cap'):
        ctx, pg = new_ctx(br)
        seed(pg, make_save(18, special=1))
        to_lobby(pg)
        chip_txt = pg.evaluate("()=>{const c=document.querySelectorAll('.cp-chip'); let t=''; c.forEach(x=>{ if(x.innerText.indexOf('선수단')>=0) t=x.innerText; }); return t;}")
        pg.click('[data-act="tab"][data-tab="shop"]')
        pg.wait_for_timeout(900)
        hb = pg.query_selector('[data-hub="shop:nego"]')
        if hb:
            hb.click()
            pg.wait_for_timeout(1300)
        if not chip_txt:
            chip_txt = pg.evaluate("()=>{const c=document.querySelectorAll('.cp-chip'); let t=''; c.forEach(x=>{ if(x.innerText.indexOf('선수단')>=0) t=x.innerText; }); return t;}")
        ck('특별' in chip_txt and '18/18' in chip_txt, 'E1 선수단 표기 18/18 · 특별 1 (18+1/18 아님)', chip_txt)
        sign = pg.query_selector('.mkt [data-act="sign"]')
        if sign:
            sign.click()
            pg.wait_for_timeout(1300)
        mt = modal_text(pg)
        ck('정원 18/18' in mt and '방출' in mt, 'E2 18+1/18 에서 영입 → 방출 시트', mt[:110])
        shot(pg, 'v168b-06-cap-sign')
        close_modal(pg)
        # 승격도 같은 관문
        dismiss(pg)
        pg.click('[data-act="tab"][data-tab="club"]')
        pg.wait_for_timeout(900)
        hb = pg.query_selector('[data-hub="club:youth"]')
        if hb:
            hb.click()
            pg.wait_for_timeout(1100)
        b2 = pg.query_selector('[data-act="youthpromote"]')
        if b2:
            b2.click()
            pg.wait_for_timeout(1200)
        mt2 = modal_text(pg)
        ck('정원 18/18' in mt2, 'E3 18/18 에서 유소년 승격 → 방출 시트', mt2[:110])
        close_modal(pg)
        dismiss(pg)
        pg.click('[data-act="tab"][data-tab="squad"]')
        pg.wait_for_timeout(1000)
        bench = pg.evaluate("()=>{const e=document.querySelector('.sqb-lbl'); return e?e.innerText.replace(/\\s+/g,' '):'';}")
        ck(bench.startswith('벤치 7/7'), 'E4 벤치 표기 7/7 (8/7 아님)', bench)
        shot(pg, 'v168b-07-cap-bench')
        ctx.close()

    # ── F. 관리자 툴팁 ───────────────────────────────────────
    if want('admin'):
        ctx, pg = new_ctx(br)
        seed(pg, make_save())
        to_lobby(pg)
        title = pg.evaluate("()=>{const e=document.querySelector('.tb-club'); return e?e.getAttribute('title'):null;}")
        ck(not title or '5' not in str(title), 'F1 로고 툴팁에 5연타 안내 없음', title)
        for i in range(3):
            pg.click('.tb-club')
            pg.wait_for_timeout(160)
        tt = pg.evaluate("()=>{const e=document.getElementById('toast'); return e?e.innerText.replace(/\\s+/g,' '):'';}")
        ck('관리자 모드까지' not in tt, 'F2 3연타 진행 카운트 노출 0', tt[:80])
        shot(pg, 'v168b-08-admin-hint')
        ctx.close()
        # ?admin=1 은 그대로 동작(테스트용)
        ctx, pg = new_ctx(br)
        seed(pg, make_save())
        pg.goto(BASE + 'index.html?lang=ko&admin=1&v=168&b=197', wait_until='load')
        pg.wait_for_timeout(2400)
        if pg.query_selector('#title-start'):
            pg.click('#title-start')
            pg.wait_for_timeout(2000)
        for sel in ['#modal [data-act="wklaimskip"]', '#modal [data-act="wktalkskip"]', '#modal [data-act="closemodal"]']:
            el = pg.query_selector(sel)
            if el and el.is_visible():
                el.click()
                pg.wait_for_timeout(400)
        ck(pg.evaluate("()=>!!document.body.classList.contains('admin-on')"), 'F3 ?admin=1 관리자 모드 유지', '')
        ctx.close()

    # ── G. 방출 금액 일치 + H/I. 실경기 ───────────────────────
    if want('release') or want('exp') or want('gk'):
        ctx, pg = new_ctx(br)
        seed(pg, make_save())
        to_lobby(pg)
        if want('release'):
            dismiss(pg)
            pg.click('[data-act="tab"][data-tab="shop"]')
            pg.wait_for_timeout(900)
            hb = pg.query_selector('[data-hub="shop:out"]')
            if hb:
                hb.click()
                pg.wait_for_timeout(1300)
            row = pg.evaluate("""()=>{const b=document.querySelector('[data-act="sellnow"]'); return b?{id:b.getAttribute('data-id'), label:b.innerText.replace(/\\s+/g,' ')}:null;}""")
            money0 = pg.evaluate("()=>DS.game.state().money")
            if row:
                pg.click('[data-act="sellnow"][data-id="%s"]' % row['id'])
                pg.wait_for_timeout(1200)
                money1 = pg.evaluate("()=>DS.game.state().money")
                shown = int(''.join(ch for ch in row['label'] if ch.isdigit()))
                ck(money1 - money0 == shown, 'G1 표시 금액 == 실제 증가액', '%s vs %s (%s)' % (shown, money1 - money0, row['label']))
                toast = pg.evaluate("()=>{const e=document.getElementById('toast'); return e?e.innerText.replace(/\\s+/g,' '):'';}")
                ck(str(shown) in toast.replace(',', ''), 'G2 결과 토스트도 같은 금액', toast[:80])
                shot(pg, 'v168b-09-release')
        if want('exp') or want('gk'):
            dismiss(pg)
            pg.click('[data-act="tab"][data-tab="home"]')
            pg.wait_for_timeout(800)
            close_modal(pg)
            dismiss(pg)
            pg.click('[data-act="kickoff"]')
            pg.wait_for_timeout(2500)
            sp = pg.query_selector('[data-act="speed"][data-v="2"]')
            if sp:
                sp.click()
                pg.wait_for_timeout(400)
            # ── 실제 교체 1건(일시정지 → 선수 교체 → 투입 → 재개): 교체 투입 75% 확인용 ──
            sub_done = False
            try:
                pg.wait_for_timeout(1500)
                pg.click('[data-act="pause"]', timeout=3000)
                pg.wait_for_timeout(500)
                pg.click('[data-act="subs"]', timeout=3000)
                pg.wait_for_timeout(900)
                outs = pg.locator('[data-act="subpick"][data-side="out"]')
                ins = pg.locator('[data-act="subpick"][data-side="in"]')
                no, ni = outs.count(), ins.count()
                print('   sub pickers out=%d in=%d' % (no, ni))
                if no and ni:
                    outs.nth(no - 1).click(timeout=2500)
                    pg.wait_for_timeout(350)
                    ins.nth(0).click(timeout=2500)
                    pg.wait_for_timeout(350)
                    pg.click('[data-act="subconfirm"]', timeout=2500)
                    pg.wait_for_timeout(900)
                    sub_done = True
                    shot(pg, 'v168b-10-sub')
                for sel in ['[data-act="subclose"]', '#modal [data-act="closemodal"]']:
                    el = pg.query_selector(sel)
                    if el and el.is_visible():
                        el.click(timeout=2000)
                        break
                pg.wait_for_timeout(400)
                pb = pg.query_selector('[data-act="pause"]')
                if pb and pg.evaluate("()=>!!(DS.Match&&DS.Match.paused)"):
                    pb.click(timeout=2000)
                    pg.wait_for_timeout(400)
            except Exception as e_sub:
                print('   (교체 실패)', str(e_sub)[:100])
            print('   sub_done =', sub_done)
            t0 = time.time()
            half = None
            done = False
            last_clock = None
            stall = 0
            while time.time() - t0 < 260:
                st = pg.evaluate("()=>{try{const s=DS.Match.probe(); return {phase:s.phase, clock:s.clock, paused:!!s.paused, half:!!s.halftime};}catch(e){return {err:String(e).slice(0,60)}}}")
                # 진행이 멈춘 채 오래 지나면(하프타임 정지) 강제로 후반을 시작한다
                if st.get('clock') == last_clock:
                    stall += 1
                    if stall >= 20 and not done:
                        pg.evaluate("()=>{try{DS.game.closeModal();}catch(e){} try{DS.Match.resume(true);}catch(e){} }")
                        stall = 0
                else:
                    last_clock = st.get('clock'); stall = 0
                if st.get('phase') == 'ended':
                    done = True
                    break
                mt = modal_text(pg)
                if '경기 결과' in mt:
                    done = True
                    break
                ov = pg.evaluate("()=>{const m=document.getElementById('m-overlay'); return (m&&m.className.indexOf('on')>=0)?m.innerText.replace(/\\s+/g,' ').slice(0,120):''}")
                # ── 하프타임: 체력 계측 + 실제 교체 1건(교체 투입 75% 확인) ──
                if half is None and (st.get('half') or '하프타임' in ov or '팀 토크' in mt or '후반' in ov):
                    half = pg.evaluate("()=>{const q=DS.Match.v130(); return q.players.filter(p=>p.side==='home').map(p=>({pos:p.pos,stam:p.stam,stam0:p.stam0}));}")
                    try:
                        shot(pg, 'v168b-10b-halftime')
                    except Exception:
                        pass
                if mt:
                    close_modal(pg)
                    pg.wait_for_timeout(300)
                if ov:
                    for sel in ['#m-overlay [data-act="advstart"]', '#m-overlay [data-act="subclose"]', '#m-overlay [data-act="halftime2"]']:
                        el = pg.query_selector(sel)
                        if el and el.is_visible():
                            el.click()
                            pg.wait_for_timeout(900)
                            break
                    close_modal(pg)
                pg.wait_for_timeout(700)
            ck(done, 'H0 90분 실경기 완주', st.get('clock'))
            pg.wait_for_timeout(1200)
            shot(pg, 'v168b-11-result')
            if want('exp'):
                rows = pg.evaluate("()=>{const r=DS.game.state().lastReport||{}; return (r.expGain||[]).map(x=>({name:x.name,exp:x.exp,pct:x.pct,bench:!!x.bench,subIn:!!x.subIn,rating:x.rating}));}")
                starters = [r for r in rows if (r['pct'] or 0) == 100]
                bench = [r for r in rows if r['bench']]
                subs = [r for r in rows if r['subIn']]
                ck(len(starters) >= 10, 'H1 선발 출전 EXP 100%', len(starters))
                ck(len(bench) >= 1 and all(r['pct'] == 40 for r in bench), 'H2 벤치 대기 EXP 40%', [(r['name'], r['exp']) for r in bench][:4])
                if subs:
                    ck(all(r['pct'] == 75 for r in subs), 'H3 교체 투입 EXP 75%', [(r['name'], r['exp'], r['pct']) for r in subs])
                    before_after = pg.evaluate("""()=>{const r=DS.game.state().lastReport||{}; return (r.expGain||[]).filter(x=>x.subIn).map(x=>({name:x.name,pct:x.pct,exp:x.exp}));}""")
                    print('   subs:', before_after)
                else:
                    ck(False, 'H3 교체 투입 EXP 75% (교체 미발생 — 확인 못함)', '교체 버튼 미동작')
                print('   EXP rows:', [(r['name'], r['pct'], r['exp']) for r in rows][:20])
                # 같은 선수가 선발로 뛰었을 때(100%)보다 확실히 적은지 — 40% 배율이 실제로 걸렸는지
                ratio = pg.evaluate("""()=>{const S=DS.game.state(); const r=S.lastReport||{};
                    const rows=(r.expGain||[]).filter(x=>x.bench).slice(0,3); const out=[];
                    for(const x of rows){ const p=S.squad.filter(q=>q.id===x.id)[0]; if(!p) continue;
                      const base=DS.matchExpGain(p,{rating:6.0,goals:0,assists:0,kindMult:1,base:DS.EXP_BASE,mgr:(DS.MANAGERS.filter(m=>m.id===S.manager)[0]||DS.MANAGERS[0])}).exp;
                      out.push({name:x.name, exp:x.exp, at100:Math.round(base), pct:x.pct}); }
                    return out; }""")
                ck(all(r['exp'] < r['at100'] for r in ratio) and len(ratio) > 0,
                   'H4 같은 선수의 100% 기준값보다 적다(40% 적용)', ratio)
            if want('gk'):
                cond = pg.evaluate("""()=>{const S=DS.game.state();
                    const L=S.lineup.map(id=>S.squad.filter(p=>p.id===id)[0]).filter(Boolean);
                    const gk=L.filter(p=>p.pos==='GK')[0], fld=L.filter(p=>p.pos!=='GK');
                    const avg=fld.length?fld.reduce((a,b)=>a+(b.cond||0),0)/fld.length:null;
                    return {gk:gk?{name:gk.name,cond:gk.cond}:null, fldAvg:avg?Math.round(avg*10)/10:null,
                      fld:fld.map(p=>p.cond), team:S.condition};}""")
                gk_loss = 100 - cond['gk']['cond'] if cond['gk'] else None
                fld_loss = 100 - cond['fldAvg'] if cond['fldAvg'] is not None else None
                ck(bool(gk_loss) and bool(fld_loss) and gk_loss <= fld_loss * 0.5 and gk_loss >= 1,
                   'I1 경기 후 컨디션 소모: GK ≤ 필드의 50%', 'GK -%s vs 필드 -%s' % (gk_loss, fld_loss))
                if half:
                    gks = [p for p in half if p['pos'] == 'GK']
                    fld = [p for p in half if p['pos'] != 'GK']
                    if gks and fld:
                        gm = sum(p['stam'] for p in gks) / len(gks)
                        fm = sum(p['stam'] for p in fld) / len(fld)
                        ck(gm - fm >= 12, 'I2 하프타임 체력: GK 가 필드보다 높다', 'GK %.0f vs 필드 %.0f' % (gm, fm))
                    else:
                        ck(False, 'I2 하프타임 체력 비교(표본 없음)', half[:3])
                print('   cond:', json.dumps(cond, ensure_ascii=False)[:400])
            close_modal(pg)
            shot(pg, 'v168b-12-after')
        ctx.close()

    br.close()

print('')
bad = [r for r in RES if not r[1]]
print('RESULT: %d PASS / %d FAIL' % (len(RES) - len(bad), len(bad)))
if ERRS:
    print('ERRORS(%d): %s' % (len(ERRS), ERRS[:8]))
else:
    print('ERRORS: 0 (콘솔 오류 0)')
for n, ok, d in bad:
    print('  FAIL', n, d[:200])
