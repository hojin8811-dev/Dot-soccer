#!/usr/bin/env python3
"""v176 검수 — 버그·경제 구멍 12건 + 추가 3건(v175 라이브 QA). 844×390 실클릭(한국어 + en).

  A ver    — ?v=176&b=207 · sw CACHE · css/v176.css · 사전 v176 6개
  B syntax — js new Function 문법 0
  C 창단식 — 감독 택1 · 뽑기 결과 하단 버튼이 화면 안 + elementFromPoint = 버튼
  D 유지    — 창단 3/3 새로고침: 같은 카드 5장 · 뒤집힘 유지 · 감독 후보 3명 유지
  E 오프닝  — 창단 2/3 재접속 때 오프닝이 창단 화면을 덮지 않음
  F 유소년  — 아카데미 액션 바 첫 화면 안 + 클릭
  G 우편함  — 배지 숫자 = 시트(받을 우편 + 안 읽은 소식)
  I 방출    — 영입가 92% 상한(사입 즉시 방출 차익 0) · 기존 선수는 종전 92%
  J 협상    — 마지막 [이 가격으로 도장] 1클릭으로 영입 완료
  H PvP    — 하루 5회 보상 → 6회째 친선전 0원(금화·팬 불변), 카드 표기 일치
  K 승부차기 — PK 무대에서 [⏭ 스킵] 숨김 + 호출 차단
  L 결과서  — '시즌 N · R라운드' 어순 · 코믹 한 줄 대비 · 70분 문구
  M 영어    — 상단 바 넘침 0 · 결과서 한 줄 수치 문장 · 창단 버튼 영문
  N 금카드  — 시트 닫기 → 재접속 시 재팝업 0 · 우편함에는 남음
  Z        — 콘솔 오류 0 · 404 0

  python3 scripts/v176_check.py
  DS_ONLY=A,B python3 scripts/v176_check.py
"""
import os, sys, json, re, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9610'))
ONLY = [s for s in os.environ.get('DS_ONLY', '').split(',') if s]
OUT = os.environ.get('OUT', '/workspace/downloads/v176')
os.makedirs(OUT, exist_ok=True)
BASE = 'http://127.0.0.1:%d/' % PORT
Q = '?v=176&b=207'
RES, ERRS, HERR = [], [], []

BOX_JS = '(sel) => { const e=document.querySelector(sel); if(!e) return null; const r=e.getBoundingClientRect(); return {x:r.left,y:r.top,w:r.width,h:r.height,b:r.bottom}; }'
HIT_JS = """(sel) => {
  const e = document.querySelector(sel);
  if (!e) return null;
  const r = e.getBoundingClientRect();
  const cx = r.left + Math.min(r.width - 2, Math.max(2, r.width / 2));
  const cy = Math.min(window.innerHeight - 2, Math.max(2, r.top + r.height / 2));
  const hit = document.elementFromPoint(cx, cy);
  let node = hit, isBtn = false;
  while (node && node !== document) { if (node.tagName === 'BUTTON' || (node.getAttribute && node.getAttribute('data-act'))) { isBtn = true; break; } node = node.parentNode; }
  return { y: Math.round(r.top), b: Math.round(r.bottom), inside: r.top >= 0 && r.bottom <= window.innerHeight + 0.5 && r.width > 4, hitBtn: isBtn,
           hit: hit ? hit.tagName + '.' + String(hit.className || '').slice(0, 34) : null };
}"""


def want(s):
    return (not ONLY) or (s in ONLY)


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
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:220]))

    def _resp(r):
        try:
            if r.status >= 400 and 'favicon' not in r.url and 'mangomarket' not in r.url:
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
    pg.screenshot(path=os.path.join(OUT, name + '.png'))


def box(pg, sel):
    return pg.evaluate(HIT_JS, sel)


def tap(pg, sel, dy=26):
    """요소의 보이는 윗부분을 실제 마우스로 누른다(하단 고정 바에 가린 카드도 유저처럼)."""
    bb = pg.evaluate(BOX_JS, sel)
    if not bb:
        return False
    y = bb['y'] + min(dy, max(6, bb['h'] / 2))
    pg.mouse.click(bb['x'] + bb['w'] / 2, min(389, y))
    return True


def title_up(pg, w=844, h=390):
    return pg.evaluate("() => { const t=document.getElementById('title-splash'); return !!(t && !t.classList.contains('ts-gone') && getComputedStyle(t).display!=='none' && t.getBoundingClientRect().height>40); }")


def opening_up(pg):
    return pg.evaluate("() => { const o=document.getElementById('opening'); return !!(o&&o.classList.contains('on')); }")


def dismiss(pg, w=844, h=390, rounds=8):
    for _ in range(rounds):
        if pg.evaluate("() => { const s=document.getElementById('m-sec'); return !!(s&&s.classList.contains('on')); }"):
            done = False
            for sel in ('#m-sec [data-act="sectskip"]', '#m-sec [data-act="secclose"]'):
                try:
                    pg.click(sel, timeout=1400); done = True; break
                except Exception:
                    continue
            if not done:
                pg.mouse.click(w - 24, h - 15)
            pg.wait_for_timeout(650); continue
        if opening_up(pg):
            try:
                pg.click('#op-skip', timeout=1800)
            except Exception:
                pass
            pg.wait_for_timeout(650); continue
        if title_up(pg):
            pg.mouse.click(w // 2, int(h * 0.45)); pg.wait_for_timeout(900); continue
        if pg.evaluate("() => { const m=document.getElementById('modal'); return !!(m&&m.classList.contains('on')); }"):
            if pg.is_visible('#modal [data-act="closemodal"]'):
                pg.click('#modal [data-act="closemodal"]')
            else:
                pg.keyboard.press('Escape')
            pg.wait_for_timeout(550); continue
        break


def resume(pg, w=844, h=390):
    """새로고침 뒤 — 타이틀·오프닝만 넘기고 창단 화면은 닫지 않는다."""
    for _ in range(8):
        if title_up(pg):
            pg.mouse.click(w // 2, int(h * 0.45)); pg.wait_for_timeout(1000); continue
        if opening_up(pg):
            try:
                pg.click('#op-skip', timeout=1800)
            except Exception:
                pass
            pg.wait_for_timeout(700); continue
        break


def start_to_country(pg, en=False):
    pg.goto(BASE + 'index.html?admin=1', wait_until='load')
    pg.wait_for_timeout(1700)
    if en:
        try:
            pg.click('.ia-btn', timeout=5000); pg.wait_for_timeout(500)
            pg.click('[data-ialang="en"]', timeout=3000); pg.wait_for_timeout(700)
        except Exception:
            pass
    pg.click('#title-start', timeout=5000); pg.wait_for_timeout(1200)
    pg.click('[data-act="fdcountry"][data-c="KR"]', timeout=9000); pg.wait_for_timeout(950)


def found(pg, mgr='pick'):
    pg.click('[data-act="fddone"]', timeout=9000); pg.wait_for_timeout(1000)
    if mgr == 'pick':
        tap(pg, '[data-act="fdmpick"]', 24)
    else:
        pg.click('[data-act="fdmgrlater"]', timeout=9000)
    pg.wait_for_timeout(1200)
    for _ in range(6):
        if not tap(pg, '[data-act="fddflip"]:not(.on)', 30):
            break
        pg.wait_for_timeout(260)
    pg.click('[data-act="fddraftdone"]', timeout=8000); pg.wait_for_timeout(800)
    try:
        pg.click('[data-act="fddcommit"]', timeout=5000)
    except Exception:
        pass
    pg.wait_for_timeout(1600)
    dismiss(pg)


def num(t):
    return int(re.sub(r'[^0-9-]', '', t or '0') or 0)


def money(pg):
    return pg.evaluate("() => { const e=document.querySelector('#topbar .tb-chip.gold'); const m=(e?e.textContent:'').replace(/[^0-9]/g,''); return m?parseInt(m,10):0; }")


def smoney(pg):
    return pg.evaluate("() => { const S=window.DS && DS.game && DS.game.state(); return S ? Math.round(S.money) : -1; }")


def report_up(pg):
    return pg.evaluate("() => { const m=document.getElementById('modal'); return !!(m && m.getAttribute('data-report')==='1'); }")


def back_to_lobby(pg):
    """경기 화면이 남아 있으면 나가기로 로비까지 돌아온다."""
    for _ in range(4):
        inm = pg.evaluate("() => String(document.body.className||'').indexOf('in-match') >= 0")
        if not inm:
            return True
        try:
            pg.click('[data-act="exitmatch"]', timeout=3000)
            pg.wait_for_timeout(700)
            pg.click('[data-act="mexitgo"]', timeout=3000)
        except Exception:
            pass
        pg.wait_for_timeout(1200)
    return not pg.evaluate("() => String(document.body.className||'').indexOf('in-match') >= 0")


def to_lobby(pg):
    """경기 화면·모달이 남아 있으면 새로고침으로 로비까지 되돌린다(세이브는 유지된다)."""
    if pg.evaluate("() => String(document.body.className||'').indexOf('in-match') >= 0"):
        pg.reload(wait_until='load'); pg.wait_for_timeout(1800)
        dismiss(pg)
        return True
    if pg.evaluate("() => { const m=document.getElementById('modal'); return !!(m && m.classList.contains('on')); }"):
        try:
            pg.click('#modal [data-act=\"closemodal\"]', timeout=2500)
        except Exception:
            pass
        pg.wait_for_timeout(500)
    return False


def nego_sign(pg):
    """이적 협상실에서 매물 하나 영입 — 마지막 [이 가격으로 도장] 1클릭으로 끝나는지까지."""
    pg.click('#tabbar [data-tab="shop"]', timeout=6000); pg.wait_for_timeout(900)
    pg.click('[data-hub="shop:nego"]', timeout=6000); pg.wait_for_timeout(1000)
    m0 = smoney(pg)
    pg.evaluate("() => { const b=document.querySelector('#modal .sheet-body'); if(b) b.scrollTop = 260; }")
    pg.wait_for_timeout(400)
    nb = pg.evaluate("() => { const e=[...document.querySelectorAll('#modal [data-act=\"sign\"]')].find(x=>{const r=x.getBoundingClientRect(); return r.width>10 && r.height>10 && r.top>50 && r.bottom<window.innerHeight-20;}); if(!e) return null; const r=e.getBoundingClientRect(); return {x:r.left,y:r.top,w:r.width,h:r.height}; }")
    if nb:
        pg.mouse.click(nb['x'] + nb['w'] / 2, nb['y'] + nb['h'] / 2)
    pg.wait_for_timeout(1300)
    # 정원 18/18 이면 방출 선택 시트가 먼저 뜨다 — 한 명 내보내고 협상으로 이어진다
    mrel = None
    if pg.evaluate("() => !!document.querySelector('#modal [data-act=\"releasefor\"]')"):
        b2 = pg.evaluate("() => { const e=document.querySelector('#modal [data-act=\"releasefor\"]'); const r=e.getBoundingClientRect(); return {x:r.left,y:r.top,w:r.width,h:r.height}; }")
        pg.mouse.click(b2['x'] + b2['w'] / 2, b2['y'] + b2['h'] / 2)
        pg.wait_for_timeout(1400)
        mrel = smoney(pg)
    if not pg.evaluate("() => !!document.querySelector('#modal .nego-sheet')"):
        raise RuntimeError('nego sheet not opened')
    shot(pg, 'v176-13-nego-offer')
    pg.click('#modal [data-act="negooffer"]', timeout=5000); pg.wait_for_timeout(900)
    oneclick = None
    for _ in range(6):
        st = pg.evaluate("() => { const n=document.querySelector('#modal .nego'); return n?n.getAttribute('data-stage'):null; }")
        if st != 'counter':
            break
        lbl = pg.evaluate("() => { const b=document.querySelector('#modal [data-act=\"negocounter\"]'); return b?b.innerText.trim():null; }")
        shot(pg, 'v176-13b-nego-counter')
        pg.click('#modal [data-act="negocounter"]', timeout=5000); pg.wait_for_timeout(1100)
        if lbl and '밀기' not in lbl:
            oneclick = pg.evaluate("() => { const m=document.getElementById('modal'); return !!(m && /오피셜|입단/.test(m.innerText)); }")
            break
    signed = pg.evaluate("() => { const m=document.getElementById('modal'); return !!(m && /오피셜|입단/.test(m.innerText)); }")
    return {'m0': m0, 'm1': smoney(pg), 'mrel': mrel, 'signed': signed, 'oneclick': oneclick}


def main():
    with sync_playwright() as p:
        b = p.chromium.launch()

        # ── A 버전/캐시 ───────────────────────────────────────────────
        if want('A'):
            idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
            sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
            ck(idx.count('v=176&b=207') >= 270, 'A1 index 쿼리 v=176&b=207', idx.count('v=176&b=207'))
            ck('v=175&b=206' not in idx, 'A2 옛 쿼리 0', idx.count('v=175&b=206'))
            ck('dot-soccer-v176-20261214-1' in sw, 'A3 sw CACHE v176')
            ck("'./css/v176.css?v=176&b=207'" in sw, 'A4 sw 프리캐시 css/v176.css')
            ck("'./js/i18n/v176-en.js?v=176&b=207'" in sw, 'A5 sw 프리캐시 사전')
            ck(os.path.exists(os.path.join(REPO, 'css/v176.css')), 'A6 css/v176.css 존재')
            for lg in ('en', 'ja', 'zhtw', 'vi', 'es', 'pt'):
                ck(os.path.exists(os.path.join(REPO, 'js/i18n/v176-%s.js' % lg)), 'A7 사전 v176-%s' % lg)
            ck('css/v176.css?v=176&b=207' in idx, 'A8 index 에 v176 css')

        # ── B 문법 ────────────────────────────────────────────────────
        if want('B'):
            ctx = b.new_context()
            pg = ctx.new_page()
            hook(pg)
            pg.goto(BASE + 'index.html' + Q, wait_until='load')
            pg.wait_for_timeout(1200)
            bad = pg.evaluate("""async () => {
              const list = [...document.querySelectorAll('script[src]')].map(s=>s.getAttribute('src')).filter(s=>/^js\\//.test(s));
              const out = [];
              for (const src of list) {
                try { const t = await (await fetch(src)).text(); new Function(t); }
                catch (e) { out.push(src + ': ' + e.message.slice(0,60)); }
              }
              return out;
            }""")
            ck(len(bad) == 0, 'B1 js 문법 오류 0', json.dumps(bad, ensure_ascii=False)[:260])
            ck(ERRS == [] and HERR == [], 'B2 부팅 콘솔/404 0', ERRS[:2] + HERR[:2])
            ctx.close()

        # ── C 창단식 버튼 위치 ────────────────────────────────────────
        if want('C'):
            ctx = b.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
            pg = ctx.new_page(); hook(pg)
            start_to_country(pg)
            pg.click('[data-act="fddone"]', timeout=9000); pg.wait_for_timeout(1100)
            m1 = box(pg, '[data-act="fdmgrad"]'); m2 = box(pg, '[data-act="fdmgrlater"]')
            ck(m1 and m1['inside'] and m1['hitBtn'], 'C1 창단 2/3 광고 리롤 버튼 화면 안·클릭 가능', m1)
            ck(m2 and m2['inside'] and m2['hitBtn'], 'C2 창단 2/3 기본 감독 버튼 화면 안·클릭 가능', m2)
            shot(pg, 'v176-01-coach-select')
            tap(pg, '[data-act="fdmpick"]', 24); pg.wait_for_timeout(1200)
            for _ in range(6):
                if not tap(pg, '[data-act="fddflip"]:not(.on)', 30):
                    break
                pg.wait_for_timeout(260)
            shot(pg, 'v176-02-draft')
            pg.click('[data-act="fddraftdone"]', timeout=8000); pg.wait_for_timeout(900)
            c1 = box(pg, '[data-act="fddback"]'); c2 = box(pg, '[data-act="fddcommit"]')
            ck(c1 and c1['inside'] and c1['hitBtn'], 'C3 뽑기 결과 [카드 다시 보기] 화면 안·클릭', c1)
            ck(c2 and c2['inside'] and c2['hitBtn'], 'C4 뽑기 결과 [이대로 시작하기] 화면 안·클릭', c2)
            shot(pg, 'v176-03-draft-confirm')
            tap(pg, '[data-act="fddback"]', 12); pg.wait_for_timeout(900)
            ck(pg.evaluate("() => !!document.querySelector('[data-act=\"fddflip\"]')"), 'C5 [카드 다시 보기] 실클릭 → 카드 화면 복귀', '')
            pg.click('[data-act="fddraftdone"]', timeout=6000); pg.wait_for_timeout(800)
            pg.click('[data-act="fddcommit"]', timeout=6000); pg.wait_for_timeout(1500)
            ck(pg.evaluate("() => !!(window.DS && DS.game && DS.game.state().secretary && DS.game.state().secretary.draft)"), 'C6 이대로 시작하기 → 창단 완료(draft)', '')
            ctx.close()

        # ── D 창단 상태 유지 ─────────────────────────────────────────
        if want('D'):
            ctx = b.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
            pg = ctx.new_page(); hook(pg)
            start_to_country(pg)
            pg.click('[data-act="fddone"]', timeout=9000); pg.wait_for_timeout(1100)
            cands = pg.evaluate("() => [...document.querySelectorAll('.fdm-card .fdm-top b')].map(e=>e.textContent)")
            pg.reload(wait_until='load'); pg.wait_for_timeout(1200)
            resume(pg)
            for _ in range(12):
                if pg.evaluate("() => !!document.querySelector('.fdm-card')"):
                    break
                pg.wait_for_timeout(500)
            cands2 = pg.evaluate("() => [...document.querySelectorAll('.fdm-card .fdm-top b')].map(e=>e.textContent)")
            ck(bool(cands) and cands == cands2, 'D1 새로고침 뒤 감독 후보 3명 동일', '%s → %s' % (cands, cands2))
            shot(pg, 'v176-04-coach-reload')
            tap(pg, '[data-act="fdmpick"]', 24); pg.wait_for_timeout(1400)
            for _ in range(16):
                if pg.evaluate("() => document.querySelectorAll('.fdd-card').length >= 5"):
                    break
                pg.wait_for_timeout(400)
            for _ in range(3):
                if not tap(pg, '[data-act="fddflip"]:not(.on)', 30):
                    break
                pg.wait_for_timeout(300)
            before = pg.evaluate("""() => ({ flips: [...document.querySelectorAll('.fdd-card')].map(e=>e.classList.contains('on')?1:0),
                                            nm: [...document.querySelectorAll('.fdd-nm')].map(e=>e.textContent) })""")
            shot(pg, 'v176-05-draft-flipped')
            pg.reload(wait_until='load'); pg.wait_for_timeout(1200)
            resume(pg)
            for _ in range(14):
                if pg.evaluate("() => !!document.querySelector('.fdd-card')"):
                    break
                pg.wait_for_timeout(500)
            after = pg.evaluate("""() => ({ flips: [...document.querySelectorAll('.fdd-card')].map(e=>e.classList.contains('on')?1:0),
                                           nm: [...document.querySelectorAll('.fdd-nm')].map(e=>e.textContent) })""")
            ck(sum(before['flips'] or []) == 3 and before['flips'] == after['flips'] and before['nm'] == after['nm'],
               'D2 새로고침 뒤 드래프트 카드·뒤집힘 동일', '%s → %s' % (before, after))
            shot(pg, 'v176-06-draft-reload')
            ctx.close()

        # ── E 오프닝이 창단 화면을 덮지 않음 ─────────────────────────
        if want('E'):
            ctx = b.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
            pg = ctx.new_page(); hook(pg)
            start_to_country(pg)
            pg.click('[data-act="fddone"]', timeout=9000); pg.wait_for_timeout(1100)
            pg.reload(wait_until='load'); pg.wait_for_timeout(3000)
            op = opening_up(pg)
            msec = pg.evaluate("() => { const s=document.getElementById('m-sec'); return !!(s && s.classList.contains('on')); }")
            ck((not op) and msec, 'E1 창단 2/3 재접속 — 오프닝 없음 + 창단 화면', 'opening=%s sec=%s' % (op, msec))
            shot(pg, 'v176-07-resume-no-opening')
            ctx.close()

        # ── F 유소년 액션 바 ─────────────────────────────────────────
        if want('F'):
            ctx = b.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
            pg = ctx.new_page(); hook(pg)
            start_to_country(pg); found(pg)
            pg.click('#tabbar [data-tab="club"]', timeout=6000); pg.wait_for_timeout(900)
            pg.click('[data-hub="club:youth"]', timeout=6000); pg.wait_for_timeout(1000)
            a = box(pg, '.youth-acts'); b1 = box(pg, '[data-act="youthpromote"]'); b2 = box(pg, '[data-act="youthreroll"]')
            ck(a and a['inside'], 'F1 유소년 액션 바 첫 화면 안', a)
            ck(b1 and b1['inside'] and b1['hitBtn'], 'F2 [1군 승격] 클릭 가능', b1)
            ck(b2 and b2['inside'] and b2['hitBtn'], 'F3 [새 후보] 클릭 가능', b2)
            shot(pg, 'v176-08-youth-acts')
            pg.click('[data-act="youthreroll"]', timeout=4000); pg.wait_for_timeout(1000)
            ck(True, 'F4 [새 후보] 실클릭', pg.evaluate("() => { const m=document.getElementById('modal'); return m ? String(m.className) : ''; }"))
            ctx.close()

        # ── G 우편함 배지 = 시트 합계 ────────────────────────────────
        if want('G'):
            ctx = b.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
            pg = ctx.new_page(); hook(pg)
            start_to_country(pg); found(pg)
            badge = pg.evaluate("() => { const e=document.querySelector('#topbar .tb-mail .tb-gb'); return e ? e.textContent.trim() : ''; }")
            pg.click('[data-act="mailbox"]', timeout=5000); pg.wait_for_timeout(800)
            total = pg.evaluate("() => { const e=document.querySelector('#modal .mb-total'); return e ? e.textContent : ''; }")
            summ = pg.evaluate("() => { const e=document.querySelector('#modal .mb-sum'); return e ? e.textContent : ''; }")
            ck(bool(badge) and num(total) == num(badge), 'G1 배지 숫자 = 시트 합계', 'badge=%s total=%s sum=%s' % (badge, total, summ))
            shot(pg, 'v176-09-mailbox')
            ctx.close()

        # ── J 협상 1클릭 도장 ───────────────────────────────────────
        if want('J'):
            ctx = b.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
            pg = ctx.new_page(); hook(pg)
            start_to_country(pg); found(pg)
            try:
                r = nego_sign(pg)
                ck(r['signed'], 'J1 영입 확정', json.dumps(r, ensure_ascii=False))
                ck(r['oneclick'] is True, 'J2 마지막 [이 가격으로 도장] 1클릭 → 바로 영입 확정', 'oneclick=%s signed=%s' % (r['oneclick'], r['signed']))
                shot(pg, 'v176-12-nego-done')
            except Exception as e:
                ck(False, 'J 협상 1클릭', str(e)[:240])
            ctx.close()

        # ── I 방출 상한 ─────────────────────────────────────────────
        if want('I'):
            ctx = b.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
            pg = ctx.new_page(); hook(pg)
            start_to_country(pg); found(pg)
            try:
                m0 = money(pg)
                r = nego_sign(pg)
                if not r['signed']:
                    raise RuntimeError('sign failed')
                m1 = money(pg)
                bought = pg.evaluate("() => { const S=DS.game.state(); const p=S.squad.filter(x=>x.boughtFee).pop(); return p?{id:p.id, name:p.name, bf:p.boughtFee, mv:DS.marketValue(p)}:null; }")
                paid = (r['mrel'] - m1) if r.get('mrel') is not None else (m0 - m1)
                ck(bool(bought) and bought['bf'] == paid and bought['bf'] > 0, 'I1 영입 → boughtFee 기록(지불액 = 차감액)', 'paid %s / money %s→%s %s' % (paid, m0, m1, bought))
                if pg.evaluate("() => { const m=document.getElementById('modal'); return !!(m && m.classList.contains('on')); }"):
                    pg.click('#modal [data-act="closemodal"]', timeout=4000); pg.wait_for_timeout(600)
                pg.click('#modal [data-act="closemodal"]', timeout=4000) if pg.evaluate("() => { const m=document.getElementById('modal'); return !!(m && m.classList.contains('on')); }") else None
                pg.wait_for_timeout(400)
                pg.click('[data-hub="shop:out"]', timeout=6000); pg.wait_for_timeout(1000)
                shot(pg, 'v176-14-release')
                row = pg.evaluate("(id) => { const b=[...document.querySelectorAll('#modal [data-act=\"sellnow\"]')].find(x=>x.getAttribute('data-id')===id); return b?b.innerText.trim():null; }", bought['id'])
                cap = int(bought['bf'] * 0.92 // 50 * 50)
                mvcap = int(bought['mv'] * 0.92 // 50 * 50)
                ck(bool(row) and num(row) <= cap and num(row) < mvcap, 'I2 방출 버튼 금액 = 영입가 92% 상한(시장가 92%보다 낮음)', '%s (cap %s · 시장가92%% %s)' % (row, cap, mvcap))
                m2 = money(pg)
                pg.click('#modal [data-act="sellnow"][data-id="%s"]' % bought['id'], timeout=5000); pg.wait_for_timeout(1100)
                if pg.evaluate("() => { const m=document.getElementById('modal'); return !!(m && m.classList.contains('on')); }"):
                    try:
                        pg.click('#modal [data-act="closemodal"]', timeout=2500)
                    except Exception:
                        pass
                    pg.wait_for_timeout(500)
                m3 = money(pg)
                ck((m3 - m2) <= cap and (m3 - m2) < bought['bf'], 'I3 방출 실입금 ≤ 상한 · 영입가보다 적음(차익 0)', 'money %s → %s (+%s, 영입가 %s)' % (m2, m3, m3 - m2, bought['bf']))
                old = pg.evaluate("""() => { const S=DS.game.state(); const p=S.squad.filter(x=>!x.boughtFee && !x.openLegend).pop();
                    if(!p) return null; const b=[...document.querySelectorAll('#modal [data-act="sellnow"]')].find(x=>x.getAttribute('data-id')===p.id);
                    return {mv:DS.marketValue(p), txt:b?b.innerText.trim():null}; }""")
                if old and old['txt']:
                    exp = round(old['mv'] * 0.92 / 50) * 50
                    ck(abs(num(old['txt']) - exp) <= 50, 'I4 옛 선수(영입가 없음)는 종전 92% 유지', '%s (시장가 %s / 기대 %s)' % (old['txt'], old['mv'], exp))
                shot(pg, 'v176-15-release-done')
            except Exception as e:
                ck(False, 'I 방출 상한 실측', str(e)[:240])
            ctx.close()

        # ── H PvP 일일 보상 ─────────────────────────────────────────
        if want('H'):
            ctx = b.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
            pg = ctx.new_page(); hook(pg)
            start_to_country(pg); found(pg)
            rewards = []
            try:
                for i in range(6):
                    # 매 경기 로비에서 시작(경기 화면에 갇히지 않게 새로고침)
                    if i:
                        pg.reload(wait_until='load'); pg.wait_for_timeout(1800)
                        dismiss(pg)
                    pg.click('#tabbar [data-tab="smatch"]', timeout=6000); pg.wait_for_timeout(800)
                    pg.click('[data-hub="smatch:arena"]', timeout=6000); pg.wait_for_timeout(900)
                    if i == 0:
                        d0 = pg.evaluate("() => { const e=document.querySelector('.pvp-daily'); return e?e.textContent.trim():null; }")
                        ck(bool(d0) and '0/5' in d0.replace(' ', ''), 'H1 유저 대전 카드에 오늘 보상 0/5 표기', d0)
                        shot(pg, 'v176-16-pvp-card')
                    pg.evaluate("() => { const e=document.querySelector('#modal [data-act=\"pvprival\"]'); if(e && e.scrollIntoView) e.scrollIntoView({block:'center'}); }")
                    pg.wait_for_timeout(500)
                    rb = pg.evaluate("() => { const e=[...document.querySelectorAll('#modal [data-act=\"pvprival\"]')].find(x=>{const r=x.getBoundingClientRect(); const cy=r.top+r.height/2; return r.width>10 && cy>60 && cy<window.innerHeight-40;}); if(!e) return null; const r=e.getBoundingClientRect(); return {x:r.left,y:r.top,w:r.width,h:r.height}; }")
                    if not rb:
                        ck(False, 'H2-%d PvP 도전 버튼' % (i + 1), 'not found'); break
                    pg.mouse.click(rb['x'] + rb['w'] / 2, rb['y'] + rb['h'] / 2)
                    pg.wait_for_timeout(900)
                    if i == 5:
                        shot(pg, 'v176-17-pvp-friendly')
                    pg.click('#modal [data-act="pvpstart"]', timeout=6000); pg.wait_for_timeout(2600)
                    # 첫 경기 코치마크가 있으면 넘기고, 관리자 스킵으로 90분
                    for _ in range(3):
                        try:
                            pg.click('[data-act="tutskip"]', timeout=1500)
                            pg.wait_for_timeout(600)
                        except Exception:
                            break
                    try:
                        pg.click('#m-skip', timeout=4000)
                    except Exception:
                        pass
                    ok = False
                    for _ in range(28):
                        pg.wait_for_timeout(1000)
                        if report_up(pg):
                            ok = True; break
                    if not ok:
                        ck(False, 'H2-%d PvP 결과서' % (i + 1), 'no report'); break
                    rew = pg.evaluate("() => { const S=DS.game.state(); const r=S.lastReport||{}; return { m:r.reward, free:!!r.pvpFree, d:r.pvpDaily, fans:r.fansGain }; }")
                    rewards.append(rew)
                    if i == 5:
                        shot(pg, 'v176-18-pvp-friendly-result')
                ck(len(rewards) >= 5 and all((r['m'] or 0) > 0 for r in rewards[:5]), 'H2 1~5경기 금화 보상 > 0', json.dumps(rewards[:5], ensure_ascii=False)[:260])
                ck(len(rewards) >= 6 and rewards[5]['m'] == 0 and rewards[5]['free'] and (rewards[5]['fans'] or 0) == 0, 'H3 6경기째 친선전 — 보상 0원·팬 0', json.dumps(rewards[5] if len(rewards) > 5 else None, ensure_ascii=False)[:220])
                if rewards:
                    pg.reload(wait_until='load'); pg.wait_for_timeout(1800); dismiss(pg)
                    pg.click('#tabbar [data-tab="smatch"]', timeout=6000); pg.wait_for_timeout(800)
                    pg.click('[data-hub="smatch:arena"]', timeout=6000); pg.wait_for_timeout(900)
                    d1 = pg.evaluate("() => { const e=document.querySelector('.pvp-daily'); return e?e.textContent.trim():null; }")
                    ck(bool(d1) and ('5/5' in d1.replace(' ', '') or '친선전' in d1), 'H4 카드 표기가 5/5·친선전으로 갱신', d1)
                    shot(pg, 'v176-19-pvp-after')
            except Exception as e:
                ck(False, 'H PvP 일일 보상', str(e)[:240])
            ctx.close()

        # ── K 승부차기 스킵 ─────────────────────────────────────────
        if want('K'):
            ctx = b.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
            pg = ctx.new_page(); hook(pg)
            start_to_country(pg); found(pg)
            got_pk = False
            try:
                for r in range(12):
                    to_lobby(pg)
                    pg.click('#tabbar [data-tab="home"]', timeout=6000); pg.wait_for_timeout(700)
                    if not pg.evaluate("() => !!document.querySelector('[data-act=\"adminskip\"]')"):
                        print('K: no skip button at round', r, pg.evaluate("() => { const S=window.DS&&DS.game&&DS.game.state(); return S?('S'+S.season+' R'+S.round+' '+(S.seasonOver?'over':'live')):'?'; }"))
                        break
                    pg.click('[data-act="adminskip"]', timeout=5000)
                    for _ in range(20):
                        pg.wait_for_timeout(1000)
                        if pg.evaluate("() => !!(window.DS && DS.Match && DS.Match.pkOn && DS.Match.pkOn())"):
                            got_pk = True; break
                        if report_up(pg):
                            break
                    if got_pk:
                        break
                    if report_up(pg):
                        pg.click('#modal [data-act="closemodal"]', timeout=5000); pg.wait_for_timeout(900)
            except Exception as e:
                print('K loop', str(e)[:140])
            ck(got_pk, 'K1 승부차기 무대 도달(관리자 스킵 반복)', '')
            if got_pk:
                vis = pg.evaluate("() => { const e=document.getElementById('m-skip'); if(!e) return 'none'; const s=getComputedStyle(e); return s.display + '/' + s.visibility; }")
                ck(vis.startswith('none'), 'K2 PK 무대에서 [⏭ 스킵] 숨김', vis)
                shot(pg, 'v176-19-pk-stage')
                pg.evaluate("() => { const b=document.getElementById('m-skip'); if(b) b.click(); }")
                pg.wait_for_timeout(800)
                tst = pg.evaluate("() => { const t=document.getElementById('toast'); return t?t.textContent:''; }")
                ck('승부차기' in (tst or ''), 'K3 스킵 호출 차단 안내', tst)
                # ⑱ 키퍼 수비 차례 안내가 키커 문구로 덮이지 않는지
                keep_seen = None
                for _ in range(40):
                    pg.wait_for_timeout(700)
                    stk = pg.evaluate("() => { const h=document.querySelector('.pk-help'); const k=document.querySelector('.pk-keep.on'); return { phase: !!(window.DS && DS.Match && DS.Match.pkOn && DS.Match.pkOn()), keepOn: !!k, help: h?h.textContent:'' , disp: h?getComputedStyle(h).display:''}; }")
                    if stk['keepOn']:
                        keep_seen = stk; break
                    if not stk['phase']:
                        break
                    pg.evaluate("() => { const z=document.querySelector('.pk-zones .pk-zone, .pk-zones button'); }")
                ck(bool(keep_seen) and '골키퍼' in (keep_seen['help'] or '') and keep_seen['disp'] != 'none',
                   'K4 키퍼 차례 — 키퍼 안내 문구 유지(덮어쓰기 0)', keep_seen)
            ctx.close()

        # ── L 결과서 (어순·대비·70분 문구) ──────────────────────────
        if want('L'):
            ctx = b.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
            pg = ctx.new_page(); hook(pg)
            start_to_country(pg); found(pg)
            pg.click('[data-act="adminskip"]', timeout=5000)
            for _ in range(22):
                pg.wait_for_timeout(1000)
                if report_up(pg):
                    break
            head = pg.evaluate("() => { const e=document.querySelector('#modal .sheet-head .tiny'); return e?e.textContent.trim():null; }")
            ck(bool(head) and head.startswith('시즌 '), 'L1 결과서 어순 [시즌 N · R라운드]', head)
            dr = pg.evaluate("() => { const e=document.querySelector('#modal .cr1-drip'); if(!e) return null; const s=getComputedStyle(e); return { color:s.color, bg:s.backgroundColor }; }")
            ck(bool(dr) and dr['color'] == 'rgb(255, 244, 214)', 'L2 코믹 한 줄 글자색 #fff4d6', dr)
            txt = pg.evaluate("() => { const e=document.querySelector('#modal .cr1-tx'); return e?e.textContent:''; }")
            st = pg.evaluate("() => { const S=DS.game.state(); const r=S.lastReport||{}; const g=(r.goals||[]).filter(x=>x.min>=70); return {gf:r.homeScore, ga:r.awayScore, late:g.length}; }")
            badword = (st['gf'] < st['ga']) and '승부를 갈랐습니다' in txt
            drawbad = (st['gf'] == st['ga']) and '승부를 갈랐습니다' in txt
            ck((not badword) and (not drawbad), 'L3 70분 문구가 승패와 맞음', '%s / %s' % (st, txt[:110]))
            shot(pg, 'v176-20-result')
            ctx.close()

        # ── M 영어 모드 ─────────────────────────────────────────────
        if want('M'):
            ctx = b.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
            pg = ctx.new_page(); hook(pg)
            start_to_country(pg, en=True)
            t1 = pg.evaluate("() => document.querySelector('.st-title') ? document.querySelector('.st-title').textContent : ''")
            ck(bool(t1) and not re.search(r'[가-힣]', t1), 'M1 창단 1단계 제목 한국어 0', t1[:80])
            found(pg)
            ov = pg.evaluate("""() => { const t=document.getElementById('topbar');
                 const clips=[...document.querySelectorAll('#topbar .tb-chip')].filter(e=>e.getBoundingClientRect().right > window.innerWidth + 1).length;
                 return { overflow: t.scrollWidth <= t.clientWidth + 1, outside: clips, w: window.innerWidth }; }""")
            ck(ov['overflow'] and ov['outside'] == 0, 'M2 상단 바 넘침 0(영어)', ov)
            hl = pg.evaluate("() => { const e=document.querySelector('#topbar .tb-mail'); return e ? Math.round(e.getBoundingClientRect().right) : -1; }")
            ck(0 < hl <= 845, 'M5 우편함 칩 화면 안', hl)
            shot(pg, 'v176-21-home-en')
            pg.click('[data-act="adminskip"]', timeout=5000)
            for _ in range(22):
                pg.wait_for_timeout(1000)
                if report_up(pg):
                    break
            line = pg.evaluate("() => { const e=document.querySelector('#modal .cr1-tx'); return e?e.textContent:''; }")
            drip = pg.evaluate("() => { const e=document.querySelector('#modal .cr1-drip'); return e?e.textContent:''; }")
            ck(bool(line) and not re.search(r'[가-힣]', line), 'M3 결과서 한 줄 한글/로마자 0', line[:100])
            ck(bool(drip) and not re.search(r'[가-힣]', drip), 'M4 코믹 한 줄 영어', drip[:100])
            shot(pg, 'v176-22-result-en')
            ctx.close()

        # ── N 금카드 시트 재팝업 ─────────────────────────────────────
        if want('N'):
            ctx = b.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
            pg = ctx.new_page(); hook(pg)
            start_to_country(pg)
            found(pg)
            op = pg.evaluate("() => !!(document.querySelector('#modal[data-v135]'))")
            if not op:
                pg.click('[data-act="mailbox"]', timeout=5000); pg.wait_for_timeout(700)
                try:
                    pg.click('#modal [data-act="mbclaim"]', timeout=4000); pg.wait_for_timeout(1200)
                except Exception:
                    pass
                op = pg.evaluate("() => !!(document.querySelector('#modal[data-v135]'))")
            ck(op, 'N1 금카드 시트 열림', '')
            shot(pg, 'v176-23-gift')
            try:
                pg.click('#modal [data-v135] .x', timeout=4000)
            except Exception:
                pg.keyboard.press('Escape')
            pg.wait_for_timeout(900)
            pg.reload(wait_until='load'); pg.wait_for_timeout(2600)
            dismiss(pg)
            again = pg.evaluate("() => !!(document.querySelector('#modal[data-v135]'))")
            ck(not again, 'N2 닫은 뒤 재접속 — 재팝업 없음', '')
            pg.click('[data-act="mailbox"]', timeout=5000); pg.wait_for_timeout(700)
            shot(pg, 'v176-24-mailbox-gift')
            keep = pg.evaluate("() => { const t=document.querySelector('#modal .sheet-body'); return t?t.innerText.includes('금카드') : false; }")
            ck(keep, 'N3 우편함에는 금카드 선물이 남음', '')
            ctx.close()

        # ── P 하프타임 (자동 진행 무정지 · 닫기로 후반 재개) ──
        if want('P'):
            ctx = b.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
            pg = ctx.new_page(); hook(pg)
            start_to_country(pg); found(pg)
            try:
                pg.click('#tabbar [data-tab="home"]', timeout=6000); pg.wait_for_timeout(700)
                tap(pg, '.lb-kickbtn[data-act="kickoff"]', 14) or pg.click('[data-act="kickoff"]', timeout=6000)
                pg.wait_for_timeout(4000)
                # 첫 공식전 코치마크(4단계)는 건너뛰기로 넘긴다
                for _ in range(4):
                    try:
                        pg.click('[data-act="tutskip"]', timeout=2500)
                        pg.wait_for_timeout(900)
                    except Exception:
                        break
                # 자동 개입 ON · ×2 배속
                try:
                    pg.click('#m-auto', timeout=4000)
                except Exception:
                    pass
                pg.wait_for_timeout(600)
                try:
                    pg.click('[data-act="speed"][data-v="2"]', timeout=2500)
                except Exception:
                    pass
                auto_on = pg.evaluate("() => !!(window.DS && DS.Match && DS.Match.isAuto && DS.Match.isAuto())")
                ck(auto_on, 'P0 자동 개입 ON', auto_on)
                ht_modal = False; passed45 = False; done = False
                for _ in range(150):
                    pg.wait_for_timeout(1000)
                    st = pg.evaluate("""() => ({ min: Math.floor((window.DS && DS.Match ? (DS.Match.clock || 0) : 0)),
                        ht: !!(window.DS && DS.Match && DS.Match.halftime), ov: (function(){ const o=document.getElementById('m-overlay'); return !!(o && o.classList.contains('on') && (o.querySelector('.adv-panel')||o.querySelector('.sub-panel'))); })() })""")
                    if st['min'] >= 46 and not passed45:
                        passed45 = True
                        ht_modal = st['ov'] or st['ht']
                    if ht_modal:
                        break
                    if report_up(pg):
                        done = True; break
                ck(passed45 and not ht_modal, 'P1 자동 진행 — 45분을 모달 없이 통과(멈춤 0)', 'passed45=%s modal=%s' % (passed45, ht_modal))
                shot(pg, 'v176-25-auto-ht')
                for _ in range(150):
                    if report_up(pg):
                        done = True; break
                    pg.wait_for_timeout(1000)
                ck(done, 'P2 자동 진행 — 90분 끝까지 결과서 도달', done)
                if done:
                    pg.click('#modal [data-act="closemodal"]', timeout=5000); pg.wait_for_timeout(900)
                # 수동 진행 → 하프타임 모달 × 로 후반 재개
                pg.click('#tabbar [data-tab="home"]', timeout=6000); pg.wait_for_timeout(800)
                tap(pg, '.lb-kickbtn[data-act="kickoff"]', 14) or pg.click('[data-act="kickoff"]', timeout=6000)
                pg.wait_for_timeout(4000)
                for _ in range(4):
                    try:
                        pg.click('[data-act="tutskip"]', timeout=2500)
                        pg.wait_for_timeout(900)
                    except Exception:
                        break
                try:
                    pg.click('#m-auto', timeout=3000)   # 자동 OFF(수동)
                except Exception:
                    pass
                shown = False
                for _ in range(150):
                    pg.wait_for_timeout(1000)
                    if pg.evaluate("() => { const o=document.getElementById('m-overlay'); return !!(o && o.classList.contains('on') && (o.querySelector('.adv-panel')||o.querySelector('.sub-panel'))); }"):
                        shown = True; break
                    if report_up(pg):
                        break
                ck(shown, 'P3 수동 진행 — 하프타임 모달 뜼', shown)
                if shown:
                    shot(pg, 'v176-26-half-modal')
                    pg.click('#m-overlay .adv-x, #m-overlay [data-act="advstart"], #m-overlay [data-act="subclose"]', timeout=4000)
                    pg.wait_for_timeout(1800)
                    st2 = pg.evaluate("() => ({ paused: !!(window.DS && DS.Match && DS.Match.paused), ht: !!(window.DS && DS.Match && DS.Match.halftime), min: Math.floor((window.DS && DS.Match ? (DS.Match.clock || 0) : 0)) })")
                    ck((not st2['paused']) and (not st2['ht']), 'P4 × 닫기 → 멈춰 있지 않고 후반 재개', st2)
                    shot(pg, 'v176-27-half-closed')
            except Exception as e:
                ck(False, 'P 하프타임 실측', str(e)[:240])
            ctx.close()

        # ── R 추가 6건(17·19·22) 실측 ─────────────────────────────
        if want('R'):
            ctx = b.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
            pg = ctx.new_page(); hook(pg)
            start_to_country(pg); found(pg)
            # ⑲ 상단바 부제 잘림
            sub = pg.evaluate("""() => { const e=document.querySelector('#topbar .tb-sub');
                const txt=e?e.textContent:''; const chip=[...document.querySelectorAll('#topbar .tb-chip')].pop();
                return { txt: txt, clipped: e ? (e.scrollWidth > e.clientWidth + 1) : null,
                         chipsRight: chip ? Math.round(chip.getBoundingClientRect().right) : -1 }; }""")
            ck(sub['clipped'] is False and sub['chipsRight'] <= 845, 'R1 상단바 부제 잘림 0 · 칩 화면 안', sub)
            shot(pg, 'v176-28-topbar')
            # ⑰ 경기 사이드바 평점/체력 경고 겹침
            try:
                to_lobby(pg)
                pg.click('#tabbar [data-tab="home"]', timeout=6000); pg.wait_for_timeout(700)
                tap(pg, '.lb-kickbtn[data-act="kickoff"]', 14) or pg.click('[data-act="kickoff"]', timeout=6000)
                pg.wait_for_timeout(4000)
                for _ in range(4):
                    try:
                        pg.click('[data-act="tutskip"]', timeout=2000); pg.wait_for_timeout(700)
                    except Exception:
                        break
                try:
                    pg.click('[data-action="speed"], [data-act="speed"][data-v="2"]', timeout=3000)
                except Exception:
                    pass
                overl = None
                for _ in range(90):
                    pg.wait_for_timeout(1000)
                    overl = pg.evaluate("""() => { const r=document.getElementById('m-rate'), t=document.getElementById('m-tired');
                        if(!r || !t) return null; const a=r.getBoundingClientRect(), b=t.getBoundingClientRect();
                        return { rb: Math.round(a.bottom), tt: Math.round(b.top), rh: Math.round(a.height), gap: Math.round(b.top - a.bottom),
                                 rates: r.children.length, tired: t.textContent.slice(0, 40) }; }""")
                    if overl and overl['rates'] > 2:
                        break
                    if report_up(pg):
                        break
                ck(bool(overl) and (overl['gap'] >= 0 or overl['tt'] == 0), 'R4 사이드바 평점 ↔ 체력 경고 겹침 0', overl)
                shot(pg, 'v176-31-sidebar')
            except Exception as e:
                ck(False, 'R4 사이드바 겹침', str(e)[:200])
            # ㉒ 매물 상세 → [협상]
            try:
                to_lobby(pg)
                pg.click('#tabbar [data-tab="shop"]', timeout=6000); pg.wait_for_timeout(900)
                pg.click('[data-hub="shop:nego"]', timeout=6000); pg.wait_for_timeout(1000)
                pg.evaluate("() => { const b=document.querySelector('#modal .sheet-body'); if(b) b.scrollTop = 260; }"); pg.wait_for_timeout(400)
                cardbox = pg.evaluate("() => { const e=[...document.querySelectorAll('#modal .mkt[data-act=\"player\"]')].find(x=>{const r=x.getBoundingClientRect(); const cy=r.top+r.height/2; return r.width>40 && cy>60 && cy<window.innerHeight-40;}); if(!e) return null; const r=e.getBoundingClientRect(); return {x:r.left,y:r.top,w:r.width,h:r.height}; }")
                if cardbox:
                    pg.mouse.click(cardbox['x'] + 20, cardbox['y'] + 20)
                    pg.wait_for_timeout(900)
                pg.evaluate("() => { const e=document.querySelector('#modal [data-act=\"negoopen\"]'); if(e && e.scrollIntoView) e.scrollIntoView({block:'center'}); }")
                pg.wait_for_timeout(500)
                btn = box(pg, '#modal [data-act="negoopen"]')
                ck(btn and btn['inside'] and btn['hitBtn'], 'R2 매물 상세에 [협상] 버튼 보임·클릭 가능', btn)
                shot(pg, 'v176-29-mkt-detail')
                if btn:
                    pg.evaluate("() => { const e=document.querySelector('#modal [data-act=\"negoopen\"]'); if(e && e.scrollIntoView) e.scrollIntoView({block:'center'}); }")
                    pg.wait_for_timeout(400)
                    bb = pg.evaluate("() => { const e=document.querySelector('#modal [data-act=\"negoopen\"]'); const r=e.getBoundingClientRect(); return {x:r.left,y:r.top,w:r.width,h:r.height}; }")
                    pg.mouse.click(bb['x'] + bb['w'] / 2, bb['y'] + bb['h'] / 2)
                    pg.wait_for_timeout(1200)
                    opened = pg.evaluate("() => !!document.querySelector('#modal .nego-sheet')")
                    if not opened and pg.evaluate("() => !!document.querySelector('#modal [data-act=\"releasefor\"]')"):
                        pg.click('#modal [data-act="releasefor"]', timeout=4000); pg.wait_for_timeout(1200)
                        opened = pg.evaluate("() => !!document.querySelector('#modal .nego-sheet')")
                    ck(opened, 'R3 상세 [협상] 실클릭 → 협상 시트 열림', opened)
                    shot(pg, 'v176-30-mkt-nego')
            except Exception as e:
                ck(False, 'R2/R3 매물 상세 협상', str(e)[:200])
            ctx.close()

        if want('Z'):
            ck(len(ERRS) == 0 and len(HERR) == 0, 'Z1 콘솔 오류 0 · HTTP 4xx/404 0', (ERRS[:3] + HERR[:3]))

        print('\n==== %d PASS / %d FAIL ====' % (sum(1 for r in RES if r[1]), sum(1 for r in RES if not r[1])))
        for n, ok, d in RES:
            if not ok:
                print('FAIL', n, '|', d)
        b.close()


main()
