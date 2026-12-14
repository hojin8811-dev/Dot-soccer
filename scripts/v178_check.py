#!/usr/bin/env python3
"""v178 검수 — 3사이클 QA(`downloads/qa-cycle3/QA-report-v177.md`) P1 2건 · P2 4건 · P3 2건.
844×390 실클릭(한국어 + en). 이동은 화면의 건물·탭을 손으로 누른다.

  A ver     — ?v=178&b=209 · sw CACHE · css/v178.css · 사전 v178
  B boot    — js 문법 0 · 부팅 콘솔/404 0
  C P1-1    — 방출 → 재접속 시 무료 보충 안 됨(17명 유지) · 위기(13명) 보충 선수는 매각 0원
  D P1-2    — 정원 18/18 영입: 방출 후보 선택만으로는 아무 일도 없고, 도장 한 번에 방출+영입 정산
  E P2-1    — 유소년 '포지션 목표' 줄이 첫 화면에서 클릭 가능
  F P2-2    — 감독실 [감독 스킬트리] 첫 화면(y<390) · 실클릭으로 스킬트리 열림
  G P2-3    — S매치 1경기 완주 → 통산 전적 1경기 · 전적관 표시
  H P2-4    — 영어: QA 6장의 로마자·오역 사라짐 · 화면에 한글 0
  I P3-1    — S1~S4 별점이 1/2/3/5 로 구분(빈 별 어두움)
  J P3-2    — PvP 5/5 소진 시 버튼 '친선전 시작 · 보상 없음'
  Z         — 콘솔 오류 0 · 404 0

  python3 scripts/v178_check.py
  DS_ONLY=C,D python3 scripts/v178_check.py
"""
import os, sys, re, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9650'))
ONLY = [s for s in os.environ.get('DS_ONLY', '').split(',') if s]
OUT = os.environ.get('OUT', '/workspace/downloads/v178')
os.makedirs(OUT, exist_ok=True)
BASE = 'http://127.0.0.1:%d/' % PORT
Q = '?v=178&b=209'
RES, ERRS, HERR = [], [], []
SAVE_KEY = 'dot-soccer-v3-save'

BOX_JS = '(sel) => { const e=document.querySelector(sel); if(!e) return null; const r=e.getBoundingClientRect(); return {x:r.left,y:r.top,w:r.width,h:r.height,b:r.bottom}; }'
HIT_JS = """(sel) => {
  const e = document.querySelector(sel);
  if (!e) return null;
  const r = e.getBoundingClientRect();
  const cx = r.left + Math.min(r.width - 2, Math.max(2, r.width / 2));
  const cy = Math.min(389, Math.max(2, r.top + r.height / 2));
  const hit = document.elementFromPoint(cx, cy);
  let node = hit, isBtn = false;
  while (node && node !== document) { if (node.tagName === 'BUTTON' || (node.getAttribute && node.getAttribute('data-act'))) { isBtn = true; break; } node = node.parentNode; }
  return { y: Math.round(r.top), b: Math.round(r.bottom), inside: r.top >= 0 && r.bottom <= 390.5 && r.width > 4, hitBtn: isBtn,
           hit: hit ? hit.tagName + '.' + String(hit.className || '').slice(0, 30) : null };
}"""


def want(s):
    return (not ONLY) or (s in ONLY)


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
    return pg.evaluate(BOX_JS, sel)


def hit(pg, sel):
    return pg.evaluate(HIT_JS, sel)


def tap(pg, sel, dy=20):
    bb = pg.evaluate(BOX_JS, sel)
    if not bb:
        return False
    y = min(388, bb['y'] + min(dy, max(6, bb['h'] / 2)))
    pg.mouse.click(bb['x'] + bb['w'] / 2, y)
    return True


def scroll_to(pg, sel):
    pg.evaluate("(s)=>{const e=document.querySelector(s); if(e) e.scrollIntoView({block:'center'});}", sel)
    pg.wait_for_timeout(320)


def title_up(pg):
    return pg.evaluate("()=>{const t=document.getElementById('title-splash'); return !!(t && !t.classList.contains('ts-gone') && getComputedStyle(t).display!=='none' && t.getBoundingClientRect().height>40);}")


def opening_up(pg):
    return pg.evaluate("()=>{const o=document.getElementById('opening'); return !!(o&&o.classList.contains('on'));}")


def dismiss(pg, w=844, h=390, rounds=10):
    for _ in range(rounds):
        if pg.evaluate("()=>{const s=document.getElementById('m-sec'); return !!(s&&s.classList.contains('on'));}"):
            done = False
            for sel in ('#m-sec [data-act="sectskip"]', '#m-sec [data-act="secclose"]'):
                try:
                    pg.click(sel, timeout=1200); done = True; break
                except Exception:
                    continue
            if not done:
                pg.mouse.click(w - 24, h - 15)
            pg.wait_for_timeout(550); continue
        if opening_up(pg):
            try:
                pg.click('#op-skip', timeout=1600)
            except Exception:
                pass
            pg.wait_for_timeout(600); continue
        if title_up(pg):
            pg.mouse.click(w // 2, int(h * 0.45)); pg.wait_for_timeout(900); continue
        if pg.evaluate("()=>{const m=document.getElementById('modal'); return !!(m&&m.classList.contains('on'));}"):
            if pg.is_visible('#modal [data-act="closemodal"]'):
                pg.click('#modal [data-act="closemodal"]')
            else:
                pg.keyboard.press('Escape')
            pg.wait_for_timeout(500); continue
        break


def found(pg, en=False):
    pg.goto(BASE + 'index.html?admin=1', wait_until='load')
    pg.wait_for_timeout(1700)
    # 언어는 타이틀의 🌐 버튼으로 직접 고른다(ko·en 모두)
    want_lang = 'en' if en else 'ko'
    try:
        pg.click('.ia-btn', timeout=5000); pg.wait_for_timeout(450)
        pg.click('[data-ialang="%s"]' % want_lang, timeout=3000); pg.wait_for_timeout(800)
    except Exception:
        pass
    pg.click('#title-start', timeout=6000); pg.wait_for_timeout(1200)
    pg.click('[data-act="fdcountry"][data-c="KR"]', timeout=9000); pg.wait_for_timeout(950)
    pg.click('[data-act="fddone"]', timeout=9000); pg.wait_for_timeout(950)
    pg.click('[data-act="fdmgrlater"]', timeout=9000); pg.wait_for_timeout(1150)
    for _ in range(6):
        if not pg.evaluate("()=>document.querySelectorAll('[data-act=\"fddflip\"]:not(.on)').length"):
            break
        pg.click('[data-act="fddflip"]:not(.on)', timeout=6000); pg.wait_for_timeout(240)
    pg.click('[data-act="fddraftdone"]', timeout=8000); pg.wait_for_timeout(800)
    try:
        pg.click('[data-act="fddcommit"]', timeout=5000)
    except Exception:
        pass
    pg.wait_for_timeout(1600)
    dismiss(pg)


def smoney(pg):
    return pg.evaluate("()=>Math.round(DS.game.state().money)")


def squad(pg):
    return pg.evaluate("()=>DS.game.state().squad.map(p=>({id:p.id,n:p.name,ovr:DS.ratingOf(p),pad:!!p.freePad}))")


def close_modal(pg, rounds=4):
    for _ in range(rounds):
        if not pg.evaluate("()=>{const m=document.getElementById('modal'); return !!(m&&m.classList.contains('on'));}"):
            return
        done = False
        for sel in ('#modal [data-act="closemodal"]', '#modal .sheet-x'):
            try:
                pg.click(sel, timeout=800); done = True; break
            except Exception:
                continue
        if not done:
            pg.keyboard.press('Escape')
        pg.wait_for_timeout(420)


def tab(pg, name):
    pg.evaluate("(t)=>{const b=document.querySelector('#tabbar [data-tab=\"'+t+'\"]'); if(b) b.click();}", name)
    pg.wait_for_timeout(800)


def open_hub(pg, zone, key, tabname=None):
    tab(pg, tabname or ('club' if zone == 'club' else ('smatch' if zone == 'smatch' else 'shop')))
    pg.wait_for_timeout(300)
    for _ in range(4):
        if box(pg, '[data-hub="%s:%s"]' % (zone, key)):
            break
        pg.wait_for_timeout(400)
    tap(pg, '[data-hub="%s:%s"]' % (zone, key), 18)
    pg.wait_for_timeout(1250)


def open_out(pg):
    open_hub(pg, 'shop', 'out')


def sell_one(pg):
    pg.evaluate("()=>{const b=document.querySelector('#modal .sheet-body'); if(b) b.scrollTop=9999;}")
    pg.wait_for_timeout(320)
    if not pg.evaluate("()=>!!document.querySelector('#modal [data-act=\"sellnow\"]')"):
        return None
    label = pg.evaluate("()=>document.querySelector('#modal [data-act=\"sellnow\"]').innerText.trim()")
    tap(pg, '#modal [data-act="sellnow"]', 10)
    pg.wait_for_timeout(850)
    for sel in ('#modal [data-act="releaseok"]', '#modal [data-act="sellok"]'):
        if pg.evaluate("(s)=>!!document.querySelector(s)", sel):
            tap(pg, sel, 10)
            pg.wait_for_timeout(800)
            break
    return label


def reload_resume(pg):
    pg.reload(wait_until='load')
    pg.wait_for_timeout(2100)
    dismiss(pg)
    pg.wait_for_timeout(200)


def read_save(pg):
    return pg.evaluate("(k)=>{const s=localStorage.getItem(k); return s?JSON.parse(s):null;}", SAVE_KEY)


def write_save(pg, obj):
    pg.evaluate("([k,o])=>{localStorage.setItem(k, JSON.stringify(o)); return true;}", [SAVE_KEY, obj])


def txt(pg):
    return pg.evaluate("()=>{const m=document.getElementById('modal'); return m?m.innerText.replace(/\\s+/g,' '):'';}")


# ══════════════════════════════════════════════════════════════
def sec_A(pg):
    html = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    n_new = len(re.findall(r'v=178&b=209', html))
    n_old = len(re.findall(r'v=177&b=208', html))
    ck(n_new >= 288 and n_old == 0, 'A1 버전 쿼리', '?v=178&b=209 %d곳 · 옛 쿼리 %d' % (n_new, n_old))
    ck('dot-soccer-v178-20261215-1' in sw, 'A2 sw CACHE', 'dot-soccer-v178-20261215-1')
    ck('css/v178.css' in html and 'css/v178.css' in sw, 'A3 v178 css', 'index+sw')
    ck('js/i18n/v178-en.js' in html and 'js/i18n/v178-en.js' in sw, 'A4 v178 사전', 'index+sw')
    pg.goto(BASE + 'index.html' + Q, wait_until='load'); pg.wait_for_timeout(1600)
    ck(pg.evaluate("()=>!!(window.DS&&DS.I18N&&DS.I18N.DICT.en&&DS.I18N.DICT.en['자동 슛']==='Auto shot')"), 'A5 사전 로드', '자동 슛 → Auto shot')
    ck(pg.evaluate("()=>{const s=[...document.styleSheets].map(x=>x.href||'').join(' '); return s.indexOf('v178.css')>=0;}"), 'A6 v178 css 적용', '')


def sec_B(pg):
    import subprocess
    bad = []
    for f in ('js/game.js', 'js/match.js', 'js/data.js', 'js/i18n.js', 'js/i18n/v178-en.js', 'sw.js', 'js/v114.js'):
        try:
            new = pg.evaluate("(src)=>{try{new Function(src); return '';}catch(e){return String(e.message);}}", open(os.path.join(REPO, f), encoding='utf-8').read())
        except Exception as e:
            new = str(e)
        if new:
            bad.append(f + ': ' + new)
    ck(not bad, 'B1 js 문법', '; '.join(bad)[:200] or '7파일 0')
    pg.goto(BASE + 'index.html' + Q, wait_until='load'); pg.wait_for_timeout(2200)
    ck(not ERRS, 'B2 부팅 콘솔 오류 0', '; '.join(ERRS)[:200] or '0')
    ck(not HERR, 'B3 HTTP 404 0', '; '.join(HERR)[:200] or '0')
    ck(pg.evaluate("()=>!!document.getElementById('title-start')"), 'B4 타이틀 표시', '')


def sec_C(pg):
    found(pg)
    n0 = len(squad(pg))
    ck(n0 == 18, 'C1 창단 선수단 18명', str(n0))
    open_out(pg)
    lab = sell_one(pg)
    n1 = len(squad(pg))
    ck(n1 == 17, 'C2 방출 직후 17명', '%s · %d명' % (lab, n1))
    shot(pg, 'v178-C1-after-release')
    close_modal(pg)
    reload_resume(pg)
    n2 = len(squad(pg))
    sq2 = squad(pg)
    ck(n2 == 17 and not [p for p in sq2 if p['pad']], 'C3 재접속해도 무료 보충 0 (무한 자금 차단)', '%d명 · 보충 %d명' % (n2, len([p for p in sq2 if p['pad']])))
    shot(pg, 'v178-C2-after-reload-17')
    # 위기(13명)까지 방출 → 재접속 → 보충 선수 매각 0원
    guard = 0
    while len(squad(pg)) > 13 and guard < 8:
        guard += 1
        open_out(pg)
        if not sell_one(pg):
            break
        close_modal(pg)
    n3 = len(squad(pg))
    reload_resume(pg)
    sq4 = squad(pg)
    pads = [p for p in sq4 if p['pad']]
    ck(len(sq4) == 18 and len(pads) == 5, 'C4 위기(13명) 보충은 그대로 동작', '%d→%d명 · 보충 %d명' % (n3, len(sq4), len(pads)))
    open_out(pg)
    pg.evaluate("()=>{const b=document.querySelector('#modal .sheet-body'); if(b) b.scrollTop=9999;}")
    pg.wait_for_timeout(400)
    labels = pg.evaluate("()=>[...document.querySelectorAll('#modal [data-act=\"sellnow\"]')].map(b=>b.innerText.trim())")
    zeros = [x for x in labels if re.search(r'(^|\s)0\s*$', x) or '0원' in x]
    ck(len(zeros) >= 5, 'C5 보충 선수 매각가 0원', '0원 %d개 / %d행 · %s' % (len(zeros), len(labels), labels[:4]))
    m_before = smoney(pg)
    # 보충 선수를 실제로 방출해도 자금이 늘지 않는지
    idx = pg.evaluate("()=>[...document.querySelectorAll('#modal [data-act=\"sellnow\"]')].findIndex(b=>/0원|\\b0$/.test(b.innerText.trim()))")
    if idx >= 0:
        pg.evaluate("(i)=>{const b=document.querySelectorAll('#modal [data-act=\"sellnow\"]')[i]; b.scrollIntoView({block:'center'});}", idx)
        pg.wait_for_timeout(300)
        pg.evaluate("(i)=>{const b=document.querySelectorAll('#modal [data-act=\"sellnow\"]')[i]; const r=b.getBoundingClientRect(); window.__T=[r.left+r.width/2, Math.min(388,r.top+r.height/2)];}", idx)
        xy = pg.evaluate("()=>window.__T")
        pg.mouse.click(xy[0], xy[1]); pg.wait_for_timeout(700)
        for sel in ('#modal [data-act="releaseok"]', '#modal [data-act="sellok"]'):
            if pg.evaluate("(s)=>!!document.querySelector(s)", sel):
                tap(pg, sel, 10); pg.wait_for_timeout(800); break
        m_after = smoney(pg)
        ck(m_after <= m_before, 'C6 보충 선수 방출해도 자금 증가 0', '%d → %d' % (m_before, m_after))
    shot(pg, 'v178-C3-pad-zero')


def sec_D(pg):
    found(pg)
    m0 = smoney(pg)
    sq0 = [p['id'] for p in squad(pg)]
    open_hub(pg, 'shop', 'nego')
    ck(pg.evaluate("()=>!!document.querySelector('#modal [data-act=\"sign\"]')"), 'D1 협상실 매물 표시', '')
    scroll_to(pg, '#modal [data-act="sign"]')
    tap(pg, '#modal [data-act="sign"]', 12)
    pg.wait_for_timeout(1300)
    full = pg.evaluate("()=>!!document.querySelector('#modal [data-act=\"releasefor\"]')")
    ck(full, 'D2 정원 18/18 → 방출 후보 시트', '')
    # 방출 후보 선택 → 아무 일도 없어야 한다
    tap(pg, '#modal [data-act="releasefor"]', 12)
    pg.wait_for_timeout(1500)
    stage = pg.evaluate("()=>{const n=document.querySelector('#modal .nego'); return n?n.getAttribute('data-stage'):null;}")
    m1, sq1 = smoney(pg), [p['id'] for p in squad(pg)]
    ck(stage == 'offer', 'D3 방출 선택 → 곧바로 협상 시트', str(stage))
    ck(m1 == m0 and sq1 == sq0, 'D4 선택만으로는 방출·입금 0 (선확정 버그 수정)', '자금 %d→%d · 선수 %d→%d' % (m0, m1, len(sq0), len(sq1)))
    swapTxt = pg.evaluate("()=>{const e=document.querySelector('#modal .nego-swap'); return e?e.innerText.replace(/\\s+/g,' '):'';}")
    ck(('방출 예정' in swapTxt) or ('Releasing' in swapTxt), 'D5 시트에 방출 예정 표시', swapTxt[:90])
    btn = hit(pg, '#modal [data-act="negooffer"]')
    ck(btn and btn['inside'] and btn['hitBtn'], 'D12 [영입 제안] 버튼이 첫 화면 안(방출 예정 줄이 밀어내지 않음)', str(btn))
    shot(pg, 'v178-D1-swap-picked')
    # 취소 → 그대로
    tap(pg, '#modal [data-act="negocancel"]', 12)
    pg.wait_for_timeout(900)
    m2, sq2 = smoney(pg), [p['id'] for p in squad(pg)]
    ck(m2 == m0 and sq2 == sq0, 'D6 취소하면 선수·자금 그대로', '자금 %d · 선수 %d' % (m2, len(sq2)))
    shot(pg, 'v178-D2-cancel-kept')
    # 재접속 뒤 다시 — 도장 한 번에 정산
    reload_resume(pg)
    m0b = smoney(pg)
    sq0b = [p['id'] for p in squad(pg)]
    open_hub(pg, 'shop', 'nego')
    scroll_to(pg, '#modal [data-act="sign"]')
    tap(pg, '#modal [data-act="sign"]', 12); pg.wait_for_timeout(1400)
    rel = pg.evaluate("""()=>{
      const b=document.querySelector('#modal [data-act="releasefor"]');
      if(!b) return null;
      const row=b.closest('.sf-row'); const v=row?row.querySelector('.val'):null;
      b.scrollIntoView({block:'center'});
      const r=b.getBoundingClientRect();
      return {id:b.getAttribute('data-id'), fee:v?parseInt(v.innerText.replace(/[^0-9]/g,''),10):null,
              x:r.left+r.width/2, y:Math.min(388, r.top+r.height/2)};
    }""")
    if rel:
        pg.mouse.click(rel['x'], rel['y'])
    pg.wait_for_timeout(1600)
    rel_id = rel['id'] if rel else None
    rel_fee = rel['fee'] if rel else None
    pg.click('#modal [data-act="negooffer"]', timeout=6000); pg.wait_for_timeout(1000)
    fee0 = None
    for _ in range(6):
        st = pg.evaluate("()=>{const n=document.querySelector('#modal .nego'); return n?n.getAttribute('data-stage'):null;}")
        if st != 'counter':
            break
        lbl = pg.evaluate("()=>{const b=document.querySelector('#modal [data-act=\"negocounter\"]'); return b?b.innerText.trim():null;}")
        if lbl and '밀기' not in lbl:
            fee0 = pg.evaluate("()=>{const e=document.querySelector('#modal .nego-kv b'); return e?parseInt(e.innerText.replace(/[^0-9]/g,''),10):null;}")
            pg.click('#modal [data-act="negocounter"]', timeout=6000)
            break
        pg.click('#modal [data-act="negocounter"]', timeout=6000); pg.wait_for_timeout(1100)
    pg.wait_for_timeout(1000)
    m3 = smoney(pg)
    sq3 = squad(pg)
    ids3 = [p['id'] for p in sq3]
    newids = [x for x in ids3 if x not in sq0b]
    ck(len(sq3) == 18, 'D7 도장 뒤에도 18명 유지', '%d명' % len(sq3))
    ck(bool(rel_id) and rel_id not in ids3, 'D8 방출한 선수는 명단에서 빠짐', '%s (후보 회수 %s)' % (rel_id, rel_fee))
    ck(len(newids) == 1, 'D9 영입한 선수 1명 합류', str(newids))
    ck(fee0 is not None and m3 == m0b + (rel_fee or 0) - fee0, 'D10 자금 = 보유 + 방출 회수 − 이적료 (한 번에 정산)',
       '%d + %s − %s = %s (실측 %d)' % (m0b, rel_fee, fee0, m0b + (rel_fee or 0) - (fee0 or 0), m3))
    shot(pg, 'v178-D3-stamped')
    log_txt = pg.evaluate("()=>DS.game.state().log.slice(-3).join(' | ')")
    ck('방출' in log_txt, 'D11 로그에 방출+영입 기록', log_txt[-160:])


def sec_E(pg):
    found(pg)
    open_hub(pg, 'club', 'youth')
    chip = hit(pg, '#modal [data-act="youthpos"]')
    bb = box(pg, '#modal .youth-coach')
    ck(chip and chip['inside'] and chip['hitBtn'], 'E1 포지션 목표 줄이 첫 화면에서 클릭 가능', str(chip))
    ck(bb and bb['y'] < 260, 'E2 포지션 줄 위치(카드 머리 아래)', str(bb))
    tap(pg, '#modal [data-act="youthpos"]', 10)
    pg.wait_for_timeout(600)
    on = pg.evaluate("()=>{const e=document.querySelector('#modal [data-act=\"youthpos\"].on'); return e?e.innerText.trim():null;}")
    ck(bool(on), 'E3 포지션 칩 실클릭 반영', str(on))
    shot(pg, 'v178-E1-youth-pos')


def sec_F(pg):
    found(pg)
    open_hub(pg, 'club', 'tactics')
    st = hit(pg, '#modal [data-act="skilltree"]')
    ck(st and st['inside'] and st['hitBtn'] and st['y'] < 200, 'F1 [감독 스킬트리] 첫 화면 안', str(st))
    shot(pg, 'v178-F1-mgrroom')
    tap(pg, '#modal [data-act="skilltree"]', 10)
    pg.wait_for_timeout(900)
    t = txt(pg)
    ck('스킬트리' in t, 'F2 실클릭으로 스킬트리 열림', t[:70])


def sec_G(pg):
    found(pg)
    before = pg.evaluate("()=>DS.game.smatch().games")
    tk0 = pg.evaluate("()=>DS.game.state().smatchTickets")
    open_hub(pg, 'smatch', 'stadium')
    scroll_to(pg, '#modal [data-act="smatch"]')
    tap(pg, '#modal [data-act="smatch"]', 12)
    pg.wait_for_timeout(2500)
    inm = pg.evaluate("()=>String(document.body.className||'').indexOf('in-match')>=0")
    ck(inm, 'G1 S매치 킥오프', '이용권 %d장' % tk0)
    shot(pg, 'v178-G1-smatch-inmatch')
    # 중단 안내에 '이용권은 이미 사용' 문구
    for _ in range(10):
        if pg.evaluate("()=>{const b=document.querySelector('[data-act=\"exitmatch\"]'); if(!b) return false; const r=b.getBoundingClientRect(); return r.width>4 && r.height>4 && getComputedStyle(b).visibility!=='hidden';}"):
            break
        pg.wait_for_timeout(500)
    for _ in range(3):
        if pg.evaluate("()=>!!document.querySelector('#modal.on .sheet-head')"):
            try:
                pg.click('#modal [data-act="closemodal"]', timeout=1500)
            except Exception:
                pg.keyboard.press('Escape')
            pg.wait_for_timeout(600)
        else:
            break
    try:
        tap(pg, '[data-act="exitmatch"]', 10); pg.wait_for_timeout(900)
        ext = pg.evaluate("()=>{const e=document.getElementById('m-exit'); return e?e.innerText.replace(/\\s+/g,' '):''}")
        ck('이용권' in ext, 'G1b 중단 안내에 이용권 소모 표시', ext[:90])
        pg.click('[data-act="mexitstay"]', timeout=4000); pg.wait_for_timeout(800)
    except Exception as e:
        ck(False, 'G1b 중단 안내에 이용권 소모 표시', str(e)[:80])
    try:
        pg.click('#m-skip', timeout=6000)
    except Exception:
        pg.evaluate("()=>{const b=document.getElementById('m-skip'); if(b) b.click();}")
    got = False
    for _ in range(45):
        pg.wait_for_timeout(700)
        if pg.evaluate("()=>{const m=document.getElementById('modal'); return !!(m&&m.classList.contains('on')) && /결과|득점|평점|오늘/.test(m.innerText)}"):
            got = True
            break
    ck(got, 'G2 S매치 결과서 도달', '')
    after = pg.evaluate("()=>DS.game.smatch().games")
    hist = pg.evaluate("()=>DS.game.smatch().history.length")
    tk1 = pg.evaluate("()=>DS.game.state().smatchTickets")
    ck(after == before + 1 and hist >= 1, 'G3 통산 전적 1경기 기록', '%d→%d경기 · history %d' % (before, after, hist))
    ck(tk1 == tk0 - 1, 'G4 이용권 1장 소모', '%d→%d' % (tk0, tk1))
    shot(pg, 'v178-G2-smatch-report')
    close_modal(pg)
    reload_resume(pg)
    open_hub(pg, 'smatch', 'hall')
    t = txt(pg)
    ck(('1경기' in t) or ('1 matches' in t), 'G5 재접속 뒤 전적관에 1경기 표시', t[:120])
    shot(pg, 'v178-G3-smatch-hall')


ROMAN = ['Gyeoul', 'Apbak', 'Jadong', 'Seungjeom', 'Gyeolsan', 'Sijeun', 'Beonjjae', 'stomach',
         'Expedition', 'see and see', 'Keuroseu', 'Meonjeo', 'Sonyeon']


def sec_H(pg):
    found(pg, en=True)
    ck(pg.evaluate("()=>DS.I18N.lang") == 'en', 'H0 영어 모드', '')
    cases = {
        '🔒 마감 · 겨울 이적시장 19R 개장': 'Winter window opens R19',
        '보고 보기': 'View report',
        '원정 · 20:00': 'Away · 20:00',
        '압박 99': 'Pressing 99',
        '자동 슛': 'Auto shot',
        '자동 막기': 'Auto dive',
        '시즌 1 종료': 'Season 1 final',
        '승점 37': '37 pts',
        '결산 보기': 'Season review',
        '유소년 MVP 승격식': 'Youth MVP ceremony',
        '리그 순위표': 'League table',
        '한국어': 'Korean',
        '중도 방출 (이적료 없음)': 'Early release (no fee)',
        '주력 포메이션': 'Main formation',
        '1번째 키커 · 김민재 — 드래그로 코스를 그어 차세요': '1 kicker ·',
        'FINAL · Div 2 · 20위': 'FINAL · Div 2 · #20'
    }
    out = pg.evaluate("(cs)=>cs.map(s=>DS.I18N.translate(s))", list(cases.keys()))
    bad = []
    for (k, exp), got in zip(cases.items(), out):
        if exp not in got:
            bad.append('%s → %s' % (k, got))
        elif k.startswith('1번째') and 'drag a line to place your shot' not in got:
            bad.append('%s → %s' % (k, got))
    ck(not bad, 'H1 QA 6장 로마자·오역 수정', '; '.join(bad)[:300] or '%d문장 PASS' % len(cases))

    seen = []

    def visit(tag, fn):
        fn()
        pg.wait_for_timeout(700)
        seen.append((tag, pg.evaluate("()=>DS.I18N.scanHangul().map(x=>x.t)")))
        vis = pg.evaluate("()=>document.body.innerText")
        hits = [w for w in ROMAN if w in vis]
        ck(not hits, 'H2-%s 화면에 로마자 잔존 0' % tag, str(hits))

    visit('home', lambda: tab(pg, 'home'))
    visit('club', lambda: tab(pg, 'club'))
    visit('youth', lambda: open_hub(pg, 'club', 'youth'))
    close_modal(pg)
    visit('mgr', lambda: open_hub(pg, 'club', 'tactics'))
    close_modal(pg)
    visit('shop', lambda: tab(pg, 'shop'))
    visit('nego', lambda: open_hub(pg, 'shop', 'nego'))
    close_modal(pg)
    visit('stadium', lambda: open_hub(pg, 'smatch', 'stadium'))
    close_modal(pg)
    visit('hall', lambda: open_hub(pg, 'smatch', 'hall'))
    close_modal(pg)
    visit('out', lambda: open_hub(pg, 'shop', 'out'))
    close_modal(pg)
    hang = [(t, v) for t, v in seen if v]
    ck(not hang, 'H3 영어 화면에 한글 0', str(hang)[:240] or '9화면 0줄')
    shot(pg, 'v178-H1-en-youth')

    # 경기 중계 · 결과서(수석코치 카드) — 영어로 실제 한 경기
    tab(pg, 'home')
    pg.wait_for_timeout(600)
    scroll_to(pg, '#screen-home [data-act="kickoff"]')
    tap(pg, '#screen-home [data-act="kickoff"]', 14)
    pg.wait_for_timeout(2400)
    inm = pg.evaluate("()=>String(document.body.className||'').indexOf('in-match')>=0")
    if inm:
        hmid = pg.evaluate("()=>document.body.innerText")
        ck(not [w for w in ROMAN if w in hmid], 'H4-경기 중계 로마자 잔존 0', str([w for w in ROMAN if w in hmid]))
        try:
            pg.click('#m-skip', timeout=6000)
        except Exception:
            pg.evaluate("()=>{const b=document.getElementById('m-skip'); if(b) b.click();}")
        for _ in range(40):
            pg.wait_for_timeout(700)
            if pg.evaluate("()=>{const m=document.getElementById('modal'); return !!(m&&m.classList.contains('on')) && /결과|득점|평점|Full|Report/.test(m.innerText)}"):
                break
        rep = pg.evaluate("()=>{const m=document.getElementById('modal'); return m?m.innerText.replace(/\\s+/g,' '):''}")
        hg = pg.evaluate("()=>DS.I18N.scanHangul().map(x=>x.t)")
        ck(not hg, 'H5 결과서에 한글 0', str(hg)[:200])
        ck(not [w for w in ROMAN if w in rep], 'H6 결과서 로마자 잔존 0', str([w for w in ROMAN if w in rep]))
        shot(pg, 'v178-H2-en-report')
    else:
        ck(False, 'H4-경기 중계 로마자 잔존 0', '경기 진입 실패')


def sec_I(pg):
    found(pg)
    open_hub(pg, 'smatch', 'stadium')
    cards = pg.evaluate("""()=>[...document.querySelectorAll('#modal .match-card')].map(c=>{
      const s=c.querySelector('.stars'); if(!s) return null;
      const filled=[...s.children].filter(x=>x.tagName==='SPAN'||x.tagName==='I');
      const empt=s.querySelectorAll('i').length;
      const col = s.querySelector('i')?getComputedStyle(s.querySelector('i')).color:null;
      return {name:(c.querySelector('.card-head b')||{}).innerText, empty:empt, emptyColor:col};
    })""")
    empties = [c['empty'] for c in cards if c]
    ck(empties == [4, 3, 2, 0], 'I1 S1~S4 별점 구분(빈 별 4/3/2/0)', str(empties))
    cols = set(c['emptyColor'] for c in cards if c and c['emptyColor'])
    ck(all(('255, 255, 255' in c) or ('rgba(0, 0, 0' in c) for c in cols) if cols else False, 'I2 빈 별은 어둡게(금색 아님)', str(cols))
    shot(pg, 'v178-I1-stars')


def sec_J(pg):
    found(pg)
    day = pg.evaluate("()=>{const d=new Date(); return d.getFullYear()+'-'+(d.getMonth()+1)+'-'+d.getDate();}")
    # 게임이 켜진 채로 localStorage 를 고치면 beforeunload 저장이 덮어쓴다 → 게임 밖 페이지에서 세이브를 고친다
    pg.goto(BASE + 'privacy.html', wait_until='load'); pg.wait_for_timeout(600)
    sv = read_save(pg)
    sv['pvpDay'] = {'day': day, 'n': 5}
    write_save(pg, sv)
    pg.goto(BASE + 'index.html?admin=1', wait_until='load'); pg.wait_for_timeout(2200)
    dismiss(pg)
    ck(pg.evaluate("()=>{const s=DS.game.state().pvpDay||{}; return s.n===5;}") is True, 'J0 PvP 5회 소진 상태 준비', 'day %s · n=5' % day)
    open_hub(pg, 'smatch', 'arena')
    if pg.evaluate("()=>!!document.querySelector('#modal [data-act=\"pvprival\"]')"):
        scroll_to(pg, '#modal [data-act="pvprival"]')
        tap(pg, '#modal [data-act="pvprival"]', 12)
        pg.wait_for_timeout(1300)
        lbl = pg.evaluate("()=>{const b=document.querySelector('#modal [data-act=\"pvpstart\"]'); return b?b.innerText.trim():null}")
        daily = pg.evaluate("()=>{const e=document.querySelector('#modal .pvp-daily'); return e?e.innerText.trim():null}")
        ck(lbl and ('친선전' in lbl), 'J1 PvP 5/5 소진 시 버튼 라벨', '%s · %s' % (lbl, (daily or '')[:44]))
        ck(daily and ('5/5' in daily), 'J2 일일 보상 5/5 표시', (daily or '')[:60])
        shot(pg, 'v178-J1-pvp-friendly')
    else:
        ck(False, 'J1 PvP 5/5 소진 시 버튼 라벨', '라이벌 카드 없음')


def sec_Z(pg):
    ck(not ERRS, 'Z1 콘솔 오류 0', '; '.join(ERRS)[:220] or '0')
    ck(not HERR, 'Z2 HTTP 404 0', '; '.join(HERR)[:220] or '0')


SECTIONS = [('A', sec_A), ('B', sec_B), ('C', sec_C), ('D', sec_D), ('E', sec_E),
            ('F', sec_F), ('G', sec_G), ('H', sec_H), ('I', sec_I), ('J', sec_J), ('Z', sec_Z)]


def main():
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for key, fn in SECTIONS:
            if not want(key):
                continue
            ctx = b.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2)
            pg = ctx.new_page()
            hook(pg)
            try:
                fn(pg)
            except Exception as e:
                ck(False, '%s 섹션 예외' % key, str(e)[:220])
            finally:
                ctx.close()
        b.close()
    n_pass = len([r for r in RES if r[1]])
    print('\n==== %d PASS / %d FAIL ====' % (n_pass, len(RES) - n_pass), flush=True)
    fails = [r for r in RES if not r[1]]
    for f in fails:
        print('FAIL', f[0], '|', f[2][:200])
    return 0 if not fails else 1


sys.exit(main())
