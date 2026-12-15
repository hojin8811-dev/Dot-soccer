#!/usr/bin/env python3
"""v179 검수 — 4사이클 QA(`downloads/qa-cycle4/QA-report-v178.md`) P1 1건 · P2 3건 · P3 2건.
844×390 실클릭(한국어 + en). 이동은 화면의 건물·탭을 손으로 누른다.

  A ver     — ?v=179&b=210 · sw CACHE · css/v179.css · 사전 v179 로드
  B boot    — js 문법 0 · 부팅 콘솔/404 0
  C P1      — 정원 18/18 스왑 협상: [이 가격으로 도장]이 첫 화면 안에서 눌리고, 한 번에 정산
  D P2-1    — 영어 시즌 결산 시트: 로마자 0 · 한글 0 · 문장 실측
  E P2-2    — 유소년 졸업 안내 문구 = 실제 동작(이적료 없음)
  F P3-관찰 — 20세 유망주가 21세가 된 시즌 시작에 졸업 결정 시트
  G P2-3    — [벤치 로테이션] 반복해도 비적성 선수가 생기지 않는다
  H P3      — 유소년 카드 잠재값·특성 줄이 하단 액션 바에 가리지 않는다
  Z         — 콘솔 오류 0 · 404 0

  python3 scripts/v179_check.py
  DS_ONLY=C,E python3 scripts/v179_check.py
"""
import os, sys, re, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9655'))
ONLY = [s for s in os.environ.get('DS_ONLY', '').split(',') if s]
OUT = os.environ.get('OUT', '/workspace/downloads/v179')
os.makedirs(OUT, exist_ok=True)
BASE = 'http://127.0.0.1:%d/' % PORT
Q = '?v=179&b=210'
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

ROMAN = ['Gyeol', 'Sijeun', 'Boo', 'Sunwi', 'Bosang', 'Boneoseu', 'Gwanwang', 'Teuropi', 'Jaejeong',
         'Hwamyeon', 'Janaek', 'Sunsuik', 'Raundeu', 'Joo Geup', 'Rigeu', 'Sanggeum', 'Junggyegwon',
         'Kyung', 'Pyeongjeom', 'Gyoche', 'Myung', 'Dalseong', 'Seunggyeok', 'Danpan', 'Jin Chul',
         'Choi Jong', 'Kang Deung', 'Hyun Jae', 'Koo Dan', 'Susang', 'Sisangsik', 'Huwon',
         'residual', 'attainment', 'not enough', 'Si Jak', 'Wi ', 'p ome', 'Gye ', 'Jong ',
         'Pomeisyeon', 'Jadong', 'Apbak', 'Seungjeom', 'stomach', 'Expedition']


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


def click_vis(pg, sel):
    xy = pg.evaluate("""(s)=>{
      const list=[...document.querySelectorAll(s)];
      for(const e of list){const r=e.getBoundingClientRect();
        if(r.width>4&&r.height>4&&r.top>=0&&r.bottom<=390){return {x:r.left+r.width/2,y:r.top+r.height/2,scrolled:false};}}
      const e=list[0]; if(!e) return null;
      e.scrollIntoView({block:'center'});
      return {x:0,y:0,scrolled:true};
    }""", sel)
    if not xy:
        return False
    pg.wait_for_timeout(260)
    if xy['scrolled']:
        xy = pg.evaluate("(s)=>{const e=document.querySelector(s); if(!e) return null; const r=e.getBoundingClientRect(); return {x:r.left+r.width/2,y:Math.min(388,Math.max(4,r.top+r.height/2))};}", sel)
        if not xy:
            return False
    pg.mouse.click(xy['x'], xy['y'])
    return True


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
    want_lang = 'en' if en else 'ko'
    try:
        pg.click('.ia-btn', timeout=5000); pg.wait_for_timeout(450)
        pg.click('[data-ialang="%s"]' % want_lang, timeout=3000); pg.wait_for_timeout(800)
    except Exception:
        pass
    pg.click('#title-start', timeout=6000); pg.wait_for_timeout(1200)
    pg.click('[data-act="fdcountry"].on, [data-act="fdcountry"][data-c="KR"]', timeout=9000); pg.wait_for_timeout(950)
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


def txt(pg):
    return pg.evaluate("()=>{const m=document.getElementById('modal'); return m?m.innerText.replace(/\\s+/g,' '):'';}")


def money(pg):
    return pg.evaluate("()=>Math.round(DS.game.state().money)")


def save_read(pg):
    pg.goto(BASE + 'privacy.html', wait_until='load'); pg.wait_for_timeout(350)
    return pg.evaluate("(k)=>{const s=localStorage.getItem(k); return s?JSON.parse(s):null;}", SAVE_KEY)


def save_write(pg, sv):
    pg.evaluate("([k,o])=>{localStorage.setItem(k, JSON.stringify(o));}", [SAVE_KEY, sv])


def reload_game(pg):
    pg.goto(BASE + 'index.html?admin=1', wait_until='load'); pg.wait_for_timeout(2100)
    dismiss(pg)


def end_season(pg):
    pg.evaluate("()=>{for(let i=0;i<45;i++){ if(!DS.game.state()||DS.game.state().seasonOver) break; DS.game.simRound(); }}")
    pg.wait_for_timeout(900)


def open_review(pg):
    tab(pg, 'home')
    pg.wait_for_timeout(700)
    if not pg.evaluate("()=>!!document.querySelector('#screen-home [data-act=\"seasonreview\"]')"):
        return False
    pg.evaluate("()=>{document.querySelector('#screen-home [data-act=\"seasonreview\"]').click();}")
    pg.wait_for_timeout(1500)
    if pg.evaluate("()=>!!document.querySelector('#modal [data-act=\"awtoreview\"]')"):
        pg.evaluate("()=>{document.querySelector('#modal [data-act=\"awtoreview\"]').click();}")
        pg.wait_for_timeout(1500)
    return True


# ══════════════════════════════════════════ A
def sec_A(pg):
    html = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    n_new = len(re.findall(r'v=179&b=210', html))
    n_old = len(re.findall(r'v=178&b=209', html))
    ck(n_new >= 290 and n_old == 0, 'A1 버전 쿼리', '?v=179&b=210 %d곳 · 옛 쿼리 %d' % (n_new, n_old))
    ck('dot-soccer-v179-20261215-1' in sw, 'A2 sw CACHE', 'dot-soccer-v179-20261215-1')
    ck('css/v179.css' in html and 'css/v179.css' in sw, 'A3 v179 css', 'index+sw')
    ck('js/i18n/v179-en.js' in html and 'js/i18n/v179-en.js' in sw, 'A4 v179 사전', 'index+sw')
    pg.goto(BASE + 'index.html' + Q, wait_until='load'); pg.wait_for_timeout(1600)
    ck(pg.evaluate("()=>!!(window.DS&&DS.I18N&&DS.I18N.DICT.en&&DS.I18N.DICT.en['재정 결산']==='Finances')"),
       'A5 사전 로드', '재정 결산 → Finances')
    ck(pg.evaluate("()=>{const s=[...document.styleSheets].map(x=>x.href||'').join(' '); return s.indexOf('v179.css')>=0;}"),
       'A6 v179 css 적용', '')


# ══════════════════════════════════════════ B
def sec_B(pg):
    bad = []
    for f in ('js/game.js', 'js/i18n/v179-en.js', 'js/i18n.js', 'sw.js', 'js/match.js', 'js/data.js'):
        try:
            msg = pg.evaluate("(src)=>{try{new Function(src); return '';}catch(e){return String(e.message);}}",
                              open(os.path.join(REPO, f), encoding='utf-8').read())
        except Exception as e:
            msg = str(e)
        if msg:
            bad.append(f + ': ' + msg)
    ck(not bad, 'B1 js 문법', '; '.join(bad)[:200] or '6파일 0')
    pg.goto(BASE + 'index.html' + Q, wait_until='load'); pg.wait_for_timeout(2200)
    ck(not ERRS, 'B2 부팅 콘솔 오류 0', '; '.join(ERRS)[:200] or '0')
    ck(not HERR, 'B3 HTTP 404 0', '; '.join(HERR)[:200] or '0')
    ck(pg.evaluate("()=>!!document.getElementById('title-start')"), 'B4 타이틀 표시', '')


# ══════════════════════════════════════════ C — P1 협상 도장
def sec_C(pg):
    found(pg)
    m0 = money(pg)
    sq0 = [p['id'] for p in pg.evaluate("()=>DS.game.state().squad.map(p=>({id:p.id}))")]
    open_hub(pg, 'shop', 'nego')
    ck(click_vis(pg, '#modal [data-act="sign"]'), 'C1 매물 [영입] 실클릭', '')
    pg.wait_for_timeout(1500)
    full = pg.evaluate("()=>!!document.querySelector('#modal [data-act=\"releasefor\"]')")
    ck(full, 'C2 정원 18/18 → 방출 후보 시트', '선수단 %d명' % len(sq0))
    if full:
        click_vis(pg, '#modal [data-act="releasefor"]')
        pg.wait_for_timeout(1600)
    g_offer = hit(pg, '#modal [data-act="negooffer"]')
    ck(g_offer and g_offer['inside'] and g_offer['hitBtn'], 'C3 [영입 제안] 첫 화면에서 클릭 가능', str(g_offer))
    # 제안 → 밀당 끝까지 (모두 실클릭)
    click_vis(pg, '#modal [data-act="negooffer"]')
    pg.wait_for_timeout(1200)
    stamp_geo, fee = None, None
    for _ in range(8):
        st = pg.evaluate("()=>{const n=document.querySelector('#modal .nego'); return n?n.getAttribute('data-stage'):null;}")
        if st != 'counter':
            break
        lbl = pg.evaluate("()=>{const b=document.querySelector('#modal [data-act=\"negocounter\"]'); return b?b.innerText.trim():null;}")
        g = hit(pg, '#modal [data-act="negocounter"]')
        if lbl and '도장' in lbl:
            stamp_geo = g
            break
        if not (g and g['inside'] and g['hitBtn']):
            ck(False, 'C4 밀당 버튼도 첫 화면에서 클릭 가능', str(g))
            break
        click_vis(pg, '#modal [data-act="negocounter"]')
        pg.wait_for_timeout(1100)
    ck(stamp_geo is not None and stamp_geo['inside'] and stamp_geo['hitBtn'],
       'C4 [이 가격으로 도장] 이 첫 화면 안(스왑 경로)에서 눌린다', str(stamp_geo))
    shot(pg, 'v179-C1-stamp-first-screen')
    foot = pg.evaluate("""()=>{const f=document.querySelector('#modal .nego-sheet .sheet-foot');
      if(!f) return null; const cs=getComputedStyle(f); const r=f.getBoundingClientRect();
      return {y:Math.round(r.top), b:Math.round(r.bottom), bg:cs.backgroundImage.slice(0,60), bgc:cs.backgroundColor};}""")
    opaque = bool(foot) and (foot['bgc'] not in (None, 'rgba(0, 0, 0, 0)', 'transparent')
                             or ('gradient' in (foot['bg'] or '') and 'rgba' not in (foot['bg'] or '')))
    ck(foot is not None and foot['b'] <= 390.5 and opaque,
       'C5 CTA 고정 바가 화면 안·불투명 바탕', str(foot))
    # 도장 실클릭 → 한 번에 정산
    fee = pg.evaluate("()=>{const e=document.querySelector('#modal .nego-kv b'); return e?parseInt(e.innerText.replace(/[^0-9]/g,''),10):null;}")
    rel = pg.evaluate("""()=>{const e=document.querySelector('#modal .nego-swap em'); if(!e) return null;
      const m=e.innerText.match(/\\+\\s*([\\d,]+)/); return m?parseInt(m[1].replace(/[^0-9]/g,''),10):null;}""")
    ok_click = click_vis(pg, '#modal [data-act="negocounter"]')
    pg.wait_for_timeout(1800)
    ck(ok_click, 'C7a 도장 버튼 실클릭', str(stamp_geo))
    m1 = money(pg)
    ck(m1 != m0 or not pg.evaluate("()=>!!document.querySelector('#modal.on')"), 'C7b 도장 뒤 시트 닫힘/자금 변동',
       '시트 %s · 자금 %d' % (pg.evaluate("()=>!!document.querySelector('#modal.on')"), m1))
    sq1 = [p['id'] for p in pg.evaluate("()=>DS.game.state().squad.map(p=>({id:p.id}))")]
    exp = m0 + (rel or 0) - (fee or 0)
    ck(len(sq1) == 18, 'C6 도장 뒤 선수단 18명 유지', '%d명' % len(sq1))
    ck(fee is not None and m1 == exp, 'C8 도장 한 번에 정산(보유+방출−이적료)',
       '%d + %s − %s = %s (실측 %d)' % (m0, rel, fee, exp, m1))
    shot(pg, 'v179-C2-stamped')


# ══════════════════════════════════════════ D — P2-1 영어 결산
def roman_hits(text):
    return [w for w in ROMAN if w in text]


def sec_D(pg):
    found(pg, en=True)
    ck(pg.evaluate("()=>DS.I18N.lang") == 'en', 'D0 영어 모드', '')
    pg.evaluate("()=>{window.DS.I18N.misses={};}")
    end_season(pg)
    pg.wait_for_timeout(2200)
    dismiss(pg)
    ok = open_review(pg)
    ck(ok, 'D1 시즌 결산 시트 열림', '')
    t = txt(pg)
    hits = roman_hits(t)
    ck(not hits, 'D2 결산 시트 로마자 0', str(hits) or t[:120])
    hang = pg.evaluate("()=>DS.I18N.scanHangul().map(x=>x.t)")
    ck(not hang, 'D3 결산 시트 한글 0', str(hang)[:200] or '0줄')
    wants = ['Season 1 Review', 'Div 2 final · #', 'pts', 'Promotion playoff', 'SF → Final',
             'Promoted to Div 1', 'Relegated to Div 2', 'Season awards', 'FA Cup', 'U-18 Academy League',
             'Board goals', 'Season rewards', 'Finances', 'Balance at season end', 'Last round net',
             'TV rights', 'per match', 'Start new season']
    miss = [w for w in wants if w not in t]
    ck(not miss, 'D4 결산 문장 실측', str(miss)[:200] or '%d문장' % len(wants))
    ck(('Stayed up' in t) or ('Promoted' in t) or ('Relegated' in t), 'D5 잔류/승격/강등 표기', t[:60])
    shot(pg, 'v179-D1-review-en')
    # 시상식 1단계도 같은 기준 — 결산 시트 하단 고정 바의 [시즌 시상식 다시 보기]
    if pg.evaluate("()=>!!document.querySelector('#modal [data-act=\"awopen\"]')"):
        click_vis(pg, '#modal [data-act="awopen"]')
        pg.wait_for_timeout(1800)
        ta = txt(pg)
        ck(not roman_hits(ta), 'D6 시상식 화면 로마자 0', str(roman_hits(ta)) or ta[:100])
        ck(not pg.evaluate("()=>DS.I18N.scanHangul().map(x=>x.t)"), 'D7 시상식 화면 한글 0', '')
        shot(pg, 'v179-D2-awards-en')


# ══════════════════════════════════════════ E — P2-2 유소년 문구
def sec_E(pg):
    found(pg)
    open_hub(pg, 'club', 'youth')
    pg.evaluate("()=>{const b=document.querySelector('#modal .sheet-body'); if(b) b.scrollTop=9999;}")
    pg.wait_for_timeout(400)
    t = txt(pg)
    ck('비례한 이적료' not in t, 'E1 유소년 화면에 "이적료를 받는다" 없음', t[-160:])
    ck('이적료 없이' in t, 'E2 유소년 화면 안내 = 방출은 이적료 없음', '')
    shot(pg, 'v179-E1-youth-text')
    # 졸업 결정 시트(게임이 만드는 상태 그대로: intake 에서 21세 2명이 gradAsk 로 올라간 상태)
    sv = save_read(pg)
    y = sv['youth']
    y['gradAsk'] = y.get('gradAsk') or []
    moved = 0
    keep = []
    for pl in y['intake']:
        if moved < 2:
            pl['age'] = 21
            y['gradAsk'].append(pl)
            moved += 1
        else:
            keep.append(pl)
    y['intake'] = keep + [q for q in y['intake'] if q not in keep and q not in y['gradAsk']]
    save_write(pg, sv)
    reload_game(pg)
    open_hub(pg, 'club', 'youth')
    if pg.evaluate("()=>!!document.querySelector('#modal [data-act=\"ygradopen\"]')"):
        click_vis(pg, '#modal [data-act="ygradopen"]')
        pg.wait_for_timeout(1200)
    tg = txt(pg)
    ck('졸업 결정' in tg and '이적료 없음' in tg, 'E3 졸업 시트 문구(이적료 없음)', tg[:160])
    ck('매각해도 돈이 되지 않습니다' in tg, 'E4 졸업 시트가 0원을 명시', '')
    m0 = money(pg)
    if pg.evaluate("()=>!!document.querySelector('#modal [data-act=\"ygrad\"]')"):
        click_vis(pg, '#modal [data-act="ygrad"][data-k="sell"]')
        pg.wait_for_timeout(1500)
        m1 = money(pg)
        ck(m1 == m0, 'E5 방출 실행 시 자금 증감 0 (문구 = 동작)', '%d → %d' % (m0, m1))
        shot(pg, 'v179-E2-grad-sold')


# ══════════════════════════════════════════ F — P3 졸업 시점
def sec_F(pg):
    found(pg)
    open_hub(pg, 'club', 'youth')
    close_modal(pg)
    sv = save_read(pg)
    n = 0
    for p in sv['youth']['intake']:
        if n < 2:
            p['age'] = 20
            n += 1
    s0 = sv['season']
    save_write(pg, sv)
    reload_game(pg)
    ck(pg.evaluate("()=>DS.game.state().youth.intake.filter(p=>p.age===20).length") == 2,
       'F1 20세 유망주 2명 준비', '')
    end_season(pg)
    pg.wait_for_timeout(2000)
    dismiss(pg)
    ck(open_review(pg), 'F2 결산 열림', '')
    for _ in range(3):
        if pg.evaluate("()=>!!document.querySelector('#modal.on [data-act=\"newseason\"]')"):
            click_vis(pg, '#modal [data-act="newseason"]')
            pg.wait_for_timeout(1800)
        else:
            break
    pg.wait_for_timeout(2400)
    s1 = pg.evaluate("()=>DS.game.state().season")
    pend = pg.evaluate("()=>(DS.game.state().youth.gradAsk||[]).map(p=>({n:p.name,a:p.age}))")
    sheet = pg.evaluate("()=>{const m=document.getElementById('modal'); return m&&m.classList.contains('on')?m.innerText.replace(/\\s+/g,' ').slice(0,80):'';}")
    ck(s1 == s0 + 1, 'F3 시즌 넘어감', 'S%d → S%d' % (s0, s1))
    ck(len(pend) == 2, 'F4 21세가 된 그 시즌 시작에 졸업 대상 2명', str(pend))
    ck('졸업 결정' in sheet, 'F5 졸업 결정 시트가 그 시즌 시작에 뜬다', sheet)
    shot(pg, 'v179-F1-grad-sheet')


# ══════════════════════════════════════════ G — P2-3 로테이션 적성
def apt_now(pg):
    return pg.evaluate("""()=>{
      const S=DS.game.state(), f=DS.FORMATIONS[S.formation], out=[];
      for(let i=0;i<f.slots.length;i++){
        const p=S.squad.find(x=>x.id===S.lineup[i]); if(!p) continue;
        const ap=DS.aptPenalty(p, f.slots[i].pos);
        out.push({slot:f.slots[i].pos, pos:p.pos, apt:ap.apt, tier:ap.tier});
      }
      return {bad:out.filter(o=>o.tier>=3).length, near:out.filter(o=>o.tier===2).length,
              power:Math.round(DS.game.teamPower?DS.game.teamPower():0), rows:out};
    }""")


def sec_G(pg):
    found(pg)
    open_hub(pg, 'club', 'youth')
    close_modal(pg)
    before = apt_now(pg)
    worst = before['bad']
    detail = []
    for r in range(3):
        sv = save_read(pg)
        ids = sv.get('lineup') or []
        for p in sv['squad']:
            if p['id'] in ids:
                p['cond'] = 12
        save_write(pg, sv)
        reload_game(pg)
        tab(pg, 'home')
        pg.wait_for_timeout(500)
        pg.evaluate("()=>{const b=document.querySelector('#screen-home [data-act=\"kickoff\"]'); if(b) b.scrollIntoView({block:'center'});}")
        pg.wait_for_timeout(300)
        tap(pg, '#screen-home [data-act="kickoff"]', 14)
        pg.wait_for_timeout(1300)
        if not pg.evaluate("()=>!!document.querySelector('#modal [data-act=\"condrotate\"]')"):
            detail.append('r%d 게이트 없음' % r)
            break
        lu0 = pg.evaluate("()=>DS.game.state().lineup.join(',')")
        toast = ''
        for k in range(2):
            click_vis(pg, '#modal [data-act="condrotate"]')
            pg.wait_for_timeout(900)
            if k == 0:
                toast = pg.evaluate("()=>{const t=document.getElementById('toast'); return t?t.innerText.replace(/\\s+/g,' ').slice(0,60):'';}")
        lu1 = pg.evaluate("()=>DS.game.state().lineup.join(',')")
        if r == 0:
            nch = len([1 for x, y in zip(lu0.split(','), lu1.split(',')) if x != y])
            ck(lu0 != lu1 and ('로테이션' in toast or '교체' in toast), 'G0 [벤치 로테이션] 실제로 선발을 바꾼다',
               '%s · %d명 교체' % (toast, nch))
        a = apt_now(pg)
        worst = max(worst, a['bad'])
        detail.append('r%d 비적성 %d · 인접 %d · 전력 %d' % (r, a['bad'], a['near'], a['power']))
        if r == 0:
            shot(pg, 'v179-G1-rotation')
    ck(worst == 0, 'G1 [벤치 로테이션] 반복해도 비적성 0명', '; '.join(detail))
    after = apt_now(pg)
    ck(after['bad'] <= before['bad'], 'G2 로테이션 뒤 비적성이 늘지 않는다',
       '전 %d → 후 %d (전력 %d → %d)' % (before['bad'], after['bad'], before['power'], after['power']))


# ══════════════════════════════════════════ H — P3 유소년 카드 가림
def sec_H(pg):
    found(pg)
    open_hub(pg, 'club', 'youth')
    geo = pg.evaluate("""()=>{
      const bar=document.querySelector('#modal .youth-acts');
      const pots=[...document.querySelectorAll('#modal .yth .pot')].map(e=>{const r=e.getBoundingClientRect(); return {y:Math.round(r.top),b:Math.round(r.bottom)};});
      const mats=[...document.querySelectorAll('#modal .yth .yth-mat')].map(e=>{const r=e.getBoundingClientRect(); return {y:Math.round(r.top),b:Math.round(r.bottom)};});
      return {bar: bar?{y:Math.round(bar.getBoundingClientRect().top),b:Math.round(bar.getBoundingClientRect().bottom)}:null, pots:pots, mats:mats};
    }""")
    bar, pots, mats = geo['bar'], geo['pots'], geo['mats']
    pot_ok = bool(bar) and pots and all(p['b'] <= bar['y'] for p in pots)
    mat_ok = bool(bar) and mats and all(m['b'] <= bar['y'] for m in mats)
    ck(pot_ok, 'H1 첫 화면에서 잠재값(★)이 액션 바 위', 'bar %s · pot %s' % (bar, pots[:2]))
    ck(mat_ok, 'H2 첫 화면에서 특성 줄(완숙)도 액션 바 위', str(mats[:2]))
    shot(pg, 'v179-H1-youth-first')
    # 스크롤 끝에서도 바가 내용을 덮지 않는다(카드 하단 패딩)
    pg.evaluate("()=>{const g=document.querySelector('#modal .yth-grad'); if(g) g.scrollIntoView({block:'center'});}")
    pg.wait_for_timeout(500)
    end = pg.evaluate("""()=>{
      const body=document.querySelector('#modal .sheet-body');
      const grad=document.querySelector('#modal .yth-grad');
      const bar=document.querySelector('#modal .youth-acts');
      return {scroll: body?Math.round(body.scrollTop):0,
              grad: grad?{y:Math.round(grad.getBoundingClientRect().top),b:Math.round(grad.getBoundingClientRect().bottom)}:null,
              bar: bar?{y:Math.round(bar.getBoundingClientRect().top),b:Math.round(bar.getBoundingClientRect().bottom)}:null,
              padBot: getComputedStyle(document.querySelector('#modal .youth-card')).paddingBottom};
    }""")
    g, br = end['grad'], end['bar']
    overlap = bool(g and br) and not (g['b'] <= br['y'] + 1 or g['y'] >= br['b'] - 1)
    ck(bool(g) and g['y'] >= 0 and not overlap, 'H3 졸업 기록으로 스크롤하면 바가 그 줄을 덮지 않는다', str(end))
    ck(end['padBot'] and float(end['padBot'].replace('px', '')) >= 40, 'H4 유소년 카드 하단 패딩', str(end['padBot']))
    shot(pg, 'v179-H2-youth-scrolled')


# ══════════════════════════════════════════ Z
def sec_Z(pg):
    ck(not ERRS, 'Z1 콘솔 오류 0', '; '.join(ERRS)[:220] or '0')
    ck(not HERR, 'Z2 HTTP 404 0', '; '.join(HERR)[:220] or '0')


SECTIONS = [('A', sec_A), ('B', sec_B), ('C', sec_C), ('D', sec_D), ('E', sec_E),
            ('F', sec_F), ('G', sec_G), ('H', sec_H), ('Z', sec_Z)]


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
    for f in [r for r in RES if not r[1]]:
        print('FAIL', f[0], '|', f[2][:220])
    return 0 if n_pass == len(RES) else 1


sys.exit(main())
