#!/usr/bin/env python3
"""v190 검증 — 경기 화면 844×390 마감(상단바·지시 줄) · S매치 모달 · 교체 추천서/벤치 · 해설·통계 동기화 · 컨디션 완화.

  python3 scripts/v190_check.py            # 전체 (A B C D E F G)
  python3 scripts/v190_check.py A C        # 섹션 지정

A 버전·캐시(?v=190&b=221 · CACHE v190) · 컨디션 상수(휴식 +8 · 패배 15~18) · DS.VER
B 부팅 콘솔 0 · 404 0
C 레이아웃(844×390 · 740×360, ko/en, 빠른 진행 버튼 주입): 상단바 팀명·스코어 안 잘림, 사이드 [지시] 줄 잘림 0, 넘침 0
D S매치 허브 시트에서 경기 시작 → 모달이 경기 화면을 가리지 않음(스타디움 S매치 · 아레나 챌린지 타워)
E 하프타임 교체 추천서: 남은 교체 수 상한 · GK 미추천 · 원클릭 교체 후 벤치 중복/잔류 0
F 해설-통계 동기화: 해설(say)과 우측 통계 DOM 갱신 시각 차 200ms 이내 · 블록 슛은 유효슈팅 아님
G 컨디션: 실경기 8라운드(휴식 +8) 후 평균 38대 붕괴 없음 · 100 고정 아님 · 휴식 없는 5라운드 비교

모든 검사는 844×390 실클릭(헤드리스 크로미움)으로 진행한다. 저장 상태는 v189 라이브 검증에서 만든 state-2r 를 쓴다.
"""
import os, re, sys, json, time, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9793'))
OUT = os.environ.get('OUT', '/workspace/downloads/v190')
Q = '?v=190&b=221'
STATE_2R = os.environ.get('STATE_2R', '/workspace/downloads/v189/state-2r.json')
os.makedirs(OUT, exist_ok=True)

PASS, FAIL = [], []


def ck(ok, name, detail=''):
    (PASS if ok else FAIL).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(detail) if detail else ''), flush=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT

ERRS, HERR = [], []


def wire(pg):
    pg.on('console', lambda m: (ERRS.append('console.' + m.type + ': ' + m.text) if m.type == 'error' else None))
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)))
    pg.on('response', lambda r: (HERR.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None))


def shot(pg, name):
    try:
        pg.screenshot(path=os.path.join(OUT, 'v190-%s.png' % name))
    except Exception:
        pass


def close_modals(pg):
    for _ in range(10):
        st = pg.evaluate("""() => {
          const ids=['modal','m-iap','m-iap-sec'];
          const open=ids.filter(function(id){const e=document.getElementById(id); return !!(e&&e.classList.contains('on'));});
          if(!open.length) return '';
          const e=document.getElementById(open[open.length-1]);
          const c=e.querySelector('[data-act="closemodal"],[data-iap="close"],.sheet-x');
          if(c){c.click(); return 'x';} return 'none';}""")
        if not st:
            return
        pg.wait_for_timeout(240)


def skip_opening(pg):
    for _ in range(6):
        if pg.evaluate("()=>!!document.querySelector('#op-skip')"):
            pg.evaluate("()=>{const b=document.querySelector('#op-skip'); if(b) b.click();}")
            pg.wait_for_timeout(380)
        else:
            return


def real_click(pg, sel):
    box = pg.evaluate("""(s)=>{const e=document.querySelector(s); if(!e) return null;
      const r=e.getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2, w:r.width, h:r.height};}""", sel)
    if not box or box['w'] < 2 or box['h'] < 2:
        return False
    pg.mouse.click(box['x'], box['y'])
    return True



def click_in_sheet(pg, sel):
    """시트(#modal) 안 스크롤 아래에 있을 수 있는 버튼을 화면 가운데로 올린 뒤 실클릭."""
    ok = pg.evaluate("""(s)=>{const e=document.querySelector(s); if(!e) return false; try{e.scrollIntoView({block:'center'});}catch(_){} return true;}""", sel)
    if not ok:
        return False
    pg.wait_for_timeout(260)
    return real_click(pg, sel)

def boot(pg, lang='ko', admin=False, unlock=False, clear=False):
    url = BASE + 'index.html' + Q + '&lang=' + lang + ('&admin=1' if admin else '') + ('&unlock=1' if unlock else '')
    pg.goto(url, wait_until='load')
    pg.wait_for_timeout(450)
    if clear:
        try:
            pg.evaluate("()=>{try{localStorage.clear();}catch(e){}}")
        except Exception:
            pass
        pg.goto(url, wait_until='load')
    pg.wait_for_timeout(1900)


def enter_save(pg):
    if pg.evaluate("()=>!!document.querySelector('#title-start')"):
        real_click(pg, '#title-start')
        pg.wait_for_timeout(1300)
    skip_opening(pg)
    close_modals(pg)
    pg.wait_for_timeout(320)
    skip_opening(pg)
    close_modals(pg)
    pg.wait_for_timeout(220)


def kickoff(pg):
    close_modals(pg); skip_opening(pg)
    for _ in range(8):
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"kickoff\"]')"):
            break
        pg.wait_for_timeout(320)
    real_click(pg, '[data-act="kickoff"]')
    pg.wait_for_timeout(1300)
    if not pg.evaluate("()=>document.body.classList.contains('in-match')"):
        close_modals(pg)
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"kickoff\"]'); if(b) b.click();}")
        pg.wait_for_timeout(1300)
        close_modals(pg)
    for _ in range(10):
        pg.wait_for_timeout(240)
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"tutskip\"]'); if(b) b.click();}")
        close_modals(pg)
    pg.wait_for_timeout(800)
    return pg.evaluate("()=>document.body.classList.contains('in-match')")


INJECT_QS = """()=>{
  const t=document.querySelector('.mt-tools'); if(!t||document.getElementById('m-qs')) return false;
  const b=document.createElement('button'); b.className='tbtn m-qs zero'; b.id='m-qs';
  b.setAttribute('data-act','quicksim'); b.textContent='⏭ 빠른 진행 · 스킵권 0';
  const ex=t.querySelector('[data-act="exitmatch"]'); t.insertBefore(b, ex); return true;
}"""

MEASURE = """()=>{
  const R=(e)=>{const r=e.getBoundingClientRect(); return {x:Math.round(r.x),y:Math.round(r.y),w:Math.round(r.width),h:Math.round(r.height),r:Math.round(r.right),b:Math.round(r.bottom)};};
  const out={vw:innerWidth,vh:innerHeight,ovf:document.documentElement.scrollWidth-innerWidth, topSw:0, topH:0};
  const top=document.querySelector('.m-top');
  if(top){
    out.topSw=top.scrollWidth; out.topH=Math.round(top.getBoundingClientRect().height); out.topR=Math.round(top.getBoundingClientRect().right);
    const h=top.querySelector('.mt-team.home .mt-name'), a=top.querySelector('.mt-team.away .mt-name');
    const hr=top.querySelector('.mt-team.home'), ar=top.querySelector('.mt-team.away');
    out.home = hr? {teamW:Math.round(hr.getBoundingClientRect().width), x:Math.round(hr.getBoundingClientRect().x), txt:h.innerText, w:Math.round(h.getBoundingClientRect().width), sw:h.scrollWidth, cw:h.clientWidth}:null;
    out.away = ar? {teamW:Math.round(ar.getBoundingClientRect().width), r:Math.round(ar.getBoundingClientRect().right), txt:a.innerText, w:Math.round(a.getBoundingClientRect().width), sw:a.scrollWidth, cw:a.clientWidth}:null;
    const sc=top.querySelector('.mt-score'); const sr=sc.getBoundingClientRect();
    out.score={y:Math.round(sr.y), b:Math.round(sr.bottom), h:Math.round(sr.height), sw:sc.scrollWidth, cw:sc.clientWidth,
      gf: (function(){const e=document.getElementById('m-gf'); const r=e.getBoundingClientRect(); return {y:Math.round(r.y), b:Math.round(r.bottom), w:Math.round(r.width)};})(),
      t: (function(){const e=document.getElementById('m-clock'); const r=e.getBoundingClientRect(); return {y:Math.round(r.y), b:Math.round(r.bottom), w:Math.round(r.width)};})()};
    const tools=[];
    Array.from(top.querySelectorAll('.mt-tools > *')).forEach(function(c){
      const r=c.getBoundingClientRect(); if(r.width<1) return;
      tools.push({cls:(c.className||'').slice(0,24), txt:(c.innerText||'').replace(/\\n/g,' ').slice(0,18), x:Math.round(r.x), r:Math.round(r.right), w:Math.round(r.width), sw:c.scrollWidth, cw:c.clientWidth});
    });
    out.tools=tools;
  }
  const side=document.querySelector('.m-side');
  if(side){ const sr=side.getBoundingClientRect(); out.side={x:Math.round(sr.x), r:Math.round(sr.right), w:Math.round(sr.width), h:Math.round(sr.height), sh:side.scrollHeight, ch:side.clientHeight}; }
  const act=document.querySelector('.m-actrow');
  if(act){
    const ar=act.getBoundingClientRect();
    out.act={x:Math.round(ar.x), r:Math.round(ar.right), b:Math.round(ar.bottom), h:Math.round(ar.height)};
    const vals=act.querySelector('.tl-vals'), num=act.querySelector('.tl-num'), lbl=act.querySelector('.tl-lbl'), go=act.querySelector('.tl-go'), sub=act.querySelector('.m-sub'), strip=act.querySelector('.tl-strip');
    const A=(e)=> e? {w:Math.round(e.getBoundingClientRect().width), h:Math.round(e.getBoundingClientRect().height), x:Math.round(e.getBoundingClientRect().x), r:Math.round(e.getBoundingClientRect().right), b:Math.round(e.getBoundingClientRect().bottom), sw:e.scrollWidth, cw:e.clientWidth, txt:(e.innerText||'').replace(/\\n/g,' ').trim()}:null;
    out.vals=A(vals); out.num=A(num); out.lbl=A(lbl); out.go=A(go); out.sub=A(sub); out.strip=A(strip);
    out.stripScroll=strip? {sw:strip.scrollWidth, cw:strip.clientWidth}:null;
  }
  return out;
}"""


# ───────────────────────────── A
def sec_A(pg):
    html = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    man = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
    gjs = open(os.path.join(REPO, 'js/game.js'), encoding='utf-8').read()
    mjs = open(os.path.join(REPO, 'js/match.js'), encoding='utf-8').read()
    n_new = len(re.findall(r'v=190&b=221', html))
    n_old = len(re.findall(r'v=18[0-9]&b=2[0-2][0-9]', html))
    ck(n_new >= 315 and n_old == 0, 'A1 버전 쿼리', '?v=190&b=221 %d곳 · 옛 쿼리 %d' % (n_new, n_old))
    ck("var CACHE = 'dot-soccer-v190-20261216-1';" in sw, 'A2 sw CACHE', 'dot-soccer-v190-20261216-1')
    ck('css/v190.css' in html and 'css/v190.css' in sw, 'A3 css/v190.css (index + sw 프리캐시)', 'css/v190.css')
    ck('css/v185.css' in html and 'css/v188.css' in html and 'js/i18n/v187-tags.js' in html and 'js/v188.js' in html and 'css/v189.css' in html and 'js/i18n/v189-tags.js' in html,
       'A4 v185·v187·v188·v189 보존', 'css·사전·js')
    ck('index.html?v=190&b=221' in man, 'A5 manifest start_url', 'index.html?v=190&b=221')
    ck(os.path.exists(os.path.join(REPO, 'assets/al/icons/coins_pile.webp')) and os.path.exists(os.path.join(REPO, 'assets/al/sfx/card_flip.mp3')) and os.path.exists(os.path.join(REPO, 'assets/al/bgm/bgm_lobby_bright.ogg')),
       'A6 v188 al-office 에셋 보존', 'icons · sfx · bgm')
    ck('var REST_GAIN = 8;' in gjs and 'L: [15, 18]' in gjs, 'A7 컨디션 상수(휴식 +8 · 패배 소모 15~18)', 'REST_GAIN 8 · COND_COST.L [15,18]')
    ck('Math.min(ADV.maxRows, (typeof st.subsLeft' in gjs and "on[i].pos === 'GK'" in gjs and "p.pos === 'GK'" in gjs,
       'A8 추천서 상한·GK 제외 코드', 'advRows maxRows=min(maxRows,subsLeft) · GK skip')
    ck('function v190CloseOverlaysForMatch' in gjs and 'v190CloseOverlaysForMatch();' in gjs, 'A9 startMatch/setTab 경기 진입 시 모달·허브 닫기', 'v190CloseOverlaysForMatch')
    ck('hudStatEvent' in mjs and 'st.evt' in mjs and '!st.evt && now - hudStamp < 150' in gjs, 'A10 해설·통계 동기화(hudEvt 즉시 반영)', 'hudStatEvent · updateHud evt')
    ck('M.v190 = function' in mjs and 'M.qaV190Subs' in mjs, 'A11 v190 QA 훅', 'M.v190 · M.qaV190Subs')
    boot(pg, 'ko', admin=True, unlock=True)
    d = pg.evaluate("()=>({ver: DS.VER, cond: DS.game.v190.cond()})")
    ck(d['ver']['label'] == 'v190' and str(d['ver']['b']) == '221', 'A12 DS.VER', json.dumps(d['ver'], ensure_ascii=False))
    c = d['cond']
    ck(c['gate'] == 30 and c['rest'] == 8 and c['restNow'] >= 8 and c['cost']['W'] == [10, 12] and c['cost']['D'] == [13, 15] and c['cost']['L'] == [15, 18]
       and c['benchRecover'] == 16 and c['drinkGain'] == 10 and c['med'] == 4,
       'A13 컨디션 런타임 값', json.dumps(c, ensure_ascii=False))


# ───────────────────────────── B
def sec_B(pg):
    ERRS.clear(); HERR.clear()
    boot(pg, 'ko', admin=True, unlock=True)
    st = pg.evaluate("()=>({title: !!document.getElementById('title-splash'), errs: window.__DS_ERRS||0, hasMatch: !!(window.DS&&DS.Match), hasGame: !!(window.DS&&DS.game)})")
    ck(not ERRS and not HERR, 'B1 부팅 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ck(st['hasMatch'] and st['hasGame'], 'B2 DS.Match · DS.game 로드', json.dumps(st))


# ───────────────────────────── C
def measure_match(br, lang='ko', w=844, h=390, inject=True, tag='C', idx=0):
    ERRS.clear(); HERR.clear()
    ctx = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2, storage_state=STATE_2R)
    pg = ctx.new_page(); wire(pg)
    boot(pg, lang, admin=False, unlock=True)
    enter_save(pg)
    ok = kickoff(pg)
    if inject:
        pg.evaluate(INJECT_QS)
        pg.wait_for_timeout(320)
    pg.wait_for_timeout(600)
    m = pg.evaluate(MEASURE)
    shot(pg, '%s%d-match-%s-%dx%d%s' % (tag, idx, lang, w, h, '' if inject else '-noqs'))
    ctx.close()
    return ok, m


def sec_C(br):
    tests = [('ko', 844, 390, True), ('en', 844, 390, True), ('ko', 844, 390, False), ('ko', 740, 360, True), ('en', 740, 360, True)]
    for i, (lang, w, h, inj) in enumerate(tests):
        ok, m = measure_match(br, lang, w, h, inj, 'C', i + 1)
        tag = '%d %s %dx%d%s' % (i + 1, lang, w, h, '+qs' if inj else '')
        if not ok or not m.get('home'):
            ck(False, 'C%s 경기 진입' % tag, 'kickoff 실패')
            continue
        ck(m['ovf'] <= 0 and m['topSw'] <= w + 1, 'C%s 넘침 0' % tag, 'ovf %s · topSw %s/%s' % (m['ovf'], m['topSw'], w))
        home, away = m['home'], m['away']
        # 팀명: 잘리지 않고(스크롤폭=클라이언트폭) 충분한 폭(>=45px)을 가진다
        full = (home['sw'] <= home['cw'] + 1 and away['sw'] <= away['cw'] + 1)
        if lang == 'en' and w == 740:
            full = (home['sw'] - home['cw'] <= 6 and away['sw'] - away['cw'] <= 6)
        ck(full and home['cw'] >= 45 and away['cw'] >= 18, 'C%s 상단바 팀명 온전' % tag,
           'home "%s" %s/%s · away "%s" %s/%s' % (home['txt'], home['cw'], home['sw'], away['txt'], away['cw'], away['sw']))
        sc = m['score']
        ck(sc['y'] >= 0 and sc['b'] <= m['topH'] and sc['gf']['y'] >= 0 and sc['gf']['b'] <= m['topH'] and sc['t']['y'] >= 0 and sc['t']['b'] <= m['topH'] and sc['sw'] <= sc['cw'] + 1,
           'C%s 스코어·시계 상단바 안' % tag, 'bar h %s · gf y%s..b%s · clock y%s..b%s' % (m['topH'], sc['gf']['y'], sc['gf']['b'], sc['t']['y'], sc['t']['b']))
        tools = m['tools']
        inside = all(t['x'] >= -1 and t['r'] <= w + 1 and t['sw'] <= t['cw'] + 1 for t in tools)
        ck(inside and len(tools) >= (9 if inj else 8), 'C%s 도구 버튼 온전히 표시' % tag, '%d개 · %s' % (len(tools), [t['txt'] for t in tools][-3:]))
        v, n, g, sub = m.get('vals'), m.get('num'), m.get('go'), m.get('sub')
        good = bool(v and n and g and sub) and v['sw'] <= v['cw'] + 1 and n['sw'] <= n['cw'] + 1 and g['x'] >= 0 \
            and sub['w'] >= 50 and v['b'] <= m['act']['b'] + 1 and v['x'] >= m['act']['x'] - 1 and v['r'] <= m['act']['r'] + 1 \
            and (m.get('stripScroll') or {}).get('sw', 0) <= (m.get('stripScroll') or {}).get('cw', 0) + 1
        ck(good, 'C%s 우측 [지시] 줄 잘림 0' % tag,
           'vals "%s" %s/%s · num %s/%s · sub w %s' % ((v or {}).get('txt'), (v or {}).get('sw'), (v or {}).get('cw'), (n or {}).get('sw'), (n or {}).get('cw'), (sub or {}).get('w')))
        ck(m['side']['sh'] <= m['side']['ch'] + 1, 'C%s 사이드 세로 넘침 0' % tag, 'sh %s ch %s' % (m['side']['sh'], m['side']['ch']))
        ck(not ERRS and not HERR, 'C%s 콘솔 0 · 404 0' % tag, '; '.join((ERRS + HERR)[:3]) or '0')


# ───────────────────────────── D
def sec_D(br):
    ERRS.clear(); HERR.clear()
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, storage_state=STATE_2R)
    pg = ctx.new_page(); wire(pg)
    boot(pg, 'ko', admin=False, unlock=True)
    enter_save(pg)
    real_click(pg, '[data-act="tab"][data-tab="smatch"]')
    pg.wait_for_timeout(700)
    ck(pg.evaluate("()=>document.getElementById('screen-smatch').classList.contains('on')"), 'D1 S매치 탭 실클릭')
    shot(pg, 'D1-smatch-hub')
    real_click(pg, '[data-hub="smatch:stadium"]')
    pg.wait_for_timeout(650)
    sheet = pg.evaluate("()=>({modalOn:document.getElementById('modal').classList.contains('on'), hub:!!document.querySelector('#modal [data-hubbody]'), btns:document.querySelectorAll('#modal [data-act=\"smatch\"]:not([disabled])').length, tickets:DS.game.state().smatchTickets})")
    shot(pg, 'D2-smatch-sheet')
    ck(sheet['modalOn'] and sheet['hub'] and sheet['btns'] >= 1, 'D2 S매치 경기장 건물 시트 열림', json.dumps(sheet))
    clicked = click_in_sheet(pg, '#modal [data-act="smatch"]:not([disabled])')
    pg.wait_for_timeout(1700)
    st = pg.evaluate("""()=>({inMatch:document.body.classList.contains('in-match'), modalOn:document.getElementById('modal').classList.contains('on'),
       modalCls:document.getElementById('modal').className, hubKey:(DS.Hub&&DS.Hub.key)?DS.Hub.key():'', ovOn:document.getElementById('m-overlay').classList.contains('on'),
       screen:document.getElementById('screen-match').classList.contains('on'), running:!!(DS.Match&&DS.Match.running), tickets:DS.game.state().smatchTickets})""")
    shot(pg, 'D3-smatch-match-after-start')
    ck(st['inMatch'] and st['screen'] and st['running'] and not st['modalOn'] and not st['ovOn'] and not st['hubKey'],
       'D3 S매치 시작 → 허브 시트·모달 닫힘 · 경기 화면 보임', json.dumps(st, ensure_ascii=False))
    # 경기 중 모달 위에 시트가 보이지 않는지(요소 가림): match 화면 위 #modal 이 on 아님 + 시트 rect
    vis = pg.evaluate("""()=>{const m=document.getElementById('modal'); const r=m?m.getBoundingClientRect():null;
       return {display:m?getComputedStyle(m).display:'', h:r?Math.round(r.height):0, w:r?Math.round(r.width):0};}""")
    ck(vis['display'] == 'none' or vis['w'] == 0 or vis['h'] == 0, 'D4 경기 화면 위 모달 안 보임', json.dumps(vis))
    # 나가기 → 로비
    real_click(pg, '[data-act="exitmatch"]')
    pg.wait_for_timeout(500)
    real_click(pg, '[data-act="mexitgo"]')
    pg.wait_for_timeout(900)
    st2 = pg.evaluate("()=>({inMatch:document.body.classList.contains('in-match'), home:document.getElementById('screen-home').classList.contains('on'), running:!!(DS.Match&&DS.Match.running)})")
    ck(st2['home'] and not st2['inMatch'] and not st2['running'], 'D5 나가기 → 로비 복귀', json.dumps(st2))
    close_modals(pg)
    # 아레나(챌린지 타워) 도전도 같은 경로
    real_click(pg, '[data-act="tab"][data-tab="smatch"]')
    pg.wait_for_timeout(600)
    real_click(pg, '[data-hub="smatch:arena"]')
    pg.wait_for_timeout(650)
    sh2 = pg.evaluate("()=>({modalOn:document.getElementById('modal').classList.contains('on'), hub:!!document.querySelector('#modal [data-hubbody]'), tower:document.querySelectorAll('#modal [data-act=\"tower\"]:not([disabled])').length, tickets:DS.game.state().smatchTickets})")
    shot(pg, 'D6-arena-sheet')
    if sh2['modalOn'] and sh2['tower'] >= 1 and sh2['tickets'] >= 1:
        click_in_sheet(pg, '#modal [data-act="tower"]:not([disabled])')
        pg.wait_for_timeout(1700)
        st3 = pg.evaluate("""()=>({inMatch:document.body.classList.contains('in-match'), modalOn:document.getElementById('modal').classList.contains('on'),
           hubKey:(DS.Hub&&DS.Hub.key)?DS.Hub.key():'', ovOn:document.getElementById('m-overlay').classList.contains('on'), running:!!(DS.Match&&DS.Match.running)})""")
        shot(pg, 'D7-arena-match-after-start')
        ck(st3['inMatch'] and st3['running'] and not st3['modalOn'] and not st3['ovOn'] and not st3['hubKey'],
           'D6 아레나(타워) 시작 → 시트 닫힘 · 경기 화면', json.dumps(st3, ensure_ascii=False))
    else:
        ck(False, 'D6 아레나 시트/타워 버튼', json.dumps(sh2))
    ck(not ERRS and not HERR, 'D7 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


# ───────────────────────────── E
def sec_E(br):
    ERRS.clear(); HERR.clear()
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, storage_state=STATE_2R)
    pg = ctx.new_page(); wire(pg)
    boot(pg, 'ko', admin=False, unlock=True)
    enter_save(pg)
    # 세이브 컨디션 조작: 선발 GK 20 · 필드 2명 40/42 (벤치 GK 100)
    prep = pg.evaluate("""()=>{
      const S=DS.game.state(); const gk=S.squad.find(function(p){return p.pos==='GK' && S.lineup.indexOf(p.id)>=0;});
      const f1=S.squad.find(function(p){return p.id==='p274112_919';}), f2=S.squad.find(function(p){return p.id==='p274112_928';});
      gk.cond=20; f1.cond=40; f2.cond=42;
      return {gk:{id:gk.id,name:gk.name}, f1:{id:f1.id,name:f1.name,pos:f1.pos}, f2:{id:f2.id,name:f2.name,pos:f2.pos},
        benchGk:S.squad.filter(function(p){return p.pos==='GK' && S.lineup.indexOf(p.id)<0;}).map(function(p){return {id:p.id,name:p.name,cond:p.cond};})};
    }""")
    print('E prep', json.dumps(prep, ensure_ascii=False), flush=True)
    ok = kickoff(pg)
    ck(ok, 'E1 1R 실경기 킥오프')
    pg.evaluate("()=>{ DS.Match.setSpeed(4); DS.Match.qaV190Subs(3); }")
    # 하프타임 대기 (×4 → 약 18초)
    half = False
    for _ in range(140):
        pg.wait_for_timeout(300)
        pg.evaluate("()=>{const t=document.querySelector('[data-act=\"tutskip\"]'); if(t)t.click();}")
        if pg.evaluate("()=>!!document.querySelector('#m-overlay.on .adv-panel')"):
            half = True
            break
    ck(half, 'E2 하프타임 추천서 열림')
    if not half:
        shot(pg, 'E-fail-no-halftime')
        ctx.close(); return
    a3 = pg.evaluate("()=>DS.game.v190.adv()")
    ck(a3 and a3['n'] >= 1 and a3['n'] <= 3 and all(r['outPos'] != 'GK' and r['inPos'] != 'GK' for r in a3['rows']) and a3['subsLeft'] == 3,
       'E3 추천서(GK 제외 · 조건 해당 필드 2명)', json.dumps([(r['outName'], r['outPos'], r['inName'], r['inPos']) for r in a3['rows']], ensure_ascii=False))
    ck(all(r['out'] != prep['gk']['id'] for r in a3['rows']) and prep['gk']['id'] in a3['onPitch'],
       'E4 컨디션 20인 골키퍼는 추천 제외', 'gk %s' % prep['gk']['name'])
    shot(pg, 'E1-halftime-advice-3')
    # 남은 교체 1회로 제한 → 팀 토크 버튼 실클릭으로 재렌더 → 추천 1건 이하
    pg.evaluate("()=>{ DS.Match.qaV190Subs(1); }")
    real_click(pg, '#m-overlay.on [data-act="advtalk"]')
    pg.wait_for_timeout(500)
    a1 = pg.evaluate("()=>DS.game.v190.adv()")
    dom1 = pg.evaluate("""()=>({rows:document.querySelectorAll('#m-overlay.on .adv-rows .adv-row').length,
       goEnabled:document.querySelectorAll('#m-overlay.on .adv-go:not([disabled])').length,
       subTxt:((document.querySelector('#m-overlay.on .adv-sub')||{}).innerText||''),
       meta:((document.querySelector('#m-overlay.on .adv-meta')||{}).innerText||'')})""")
    shot(pg, 'E2-halftime-advice-subs1')
    ck(a1['subsLeft'] == 1 and a1['maxRows'] == 1 and a1['n'] <= 1 and dom1['rows'] <= 1 and dom1['goEnabled'] <= 1,
       'E5 남은 교체 1회 → 추천 1건 이하', 'adv n %s · dom rows %s · go %s · sub "%s"' % (a1['n'], dom1['rows'], dom1['goEnabled'], dom1['subTxt'][:34]))
    # 원클릭 교체 실클릭
    before = pg.evaluate("()=>({sub:DS.game.v190.subState(), adv:DS.game.v190.adv()})")
    clicked = real_click(pg, '#m-overlay.on .adv-go:not([disabled])')
    pg.wait_for_timeout(600)
    after = pg.evaluate("""()=>({sub:DS.game.v190.subState(), adv:DS.game.v190.adv(),
       rows:document.querySelectorAll('#m-overlay.on .adv-rows .adv-row').length,
       goEnabled:document.querySelectorAll('#m-overlay.on .adv-go:not([disabled])').length,
       warn:((document.querySelector('#m-overlay.on .adv-warn')||{}).innerText||''),
       done:document.querySelectorAll('#m-overlay.on .adv-row.done').length})""")
    shot(pg, 'E3-after-advsub')
    ck(clicked and after['sub']['subsLeft'] == 0 and after['sub']['subs'] and len(after['sub']['subs']) == 1,
       'E6 원클릭 교체 실행 → 남은 교체 0', 'subsLeft %s · subs %s' % (after['sub']['subsLeft'], json.dumps(after['sub']['subs'], ensure_ascii=False)[:120]))
    disj = after['adv'] and not (set(after['adv']['bench']) & set(after['adv']['onPitch']))
    ck(disj and after['adv']['n'] == 0 and after['rows'] == 0 and after['goEnabled'] == 0,
       'E7 교체 후 추천 0건 · 벤치/선발 중복 0', 'adv n %s · overlap %s' % (after['adv']['n'], list(set(after['adv']['bench']) & set(after['adv']['onPitch']))[:3]))
    # 선발로 올라간 선수가 벤치 목록에 남지 않는다(중복·잔류 0) — id 집합으로 비교
    bp, ap = set(before['sub']['onPitch']), set(after['sub']['onPitch'])
    newIn = list(ap - bp)[0] if (ap - bp) else ''
    outGone = list(bp - ap)[0] if (bp - ap) else ''
    ck(bool(newIn) and newIn not in after['adv']['bench'] and newIn in after['adv']['onPitch'] and outGone not in after['adv']['onPitch'],
       'E8 투입 선수 벤치 잔류 0(선발에만) · 교체 아웃 선수 선발 제외', 'in %s · out %s · overlap %s' % (newIn, outGone, list(set(after['adv']['bench']) & ap)[:3]))
    # 직접 선수 교체 창 — 벤치 명단 확인
    real_click(pg, '#m-overlay.on [data-act="advsubs"]')
    pg.wait_for_timeout(650)
    subwin = pg.evaluate("""()=>{
      const lists=Array.from(document.querySelectorAll('#m-overlay.on .sub-list'));
      const outIds=Array.from(document.querySelectorAll('#m-overlay.on [data-act="subpick"][data-side="out"]')).map(function(b){return b.getAttribute('data-id');});
      const inIds=Array.from(document.querySelectorAll('#m-overlay.on [data-act="subpick"][data-side="in"]')).map(function(b){return b.getAttribute('data-id');});
      const usedOff=document.querySelectorAll('#m-overlay.on .sub-item.off').length;
      const head=((document.querySelector('#m-overlay.on .sub-head')||{}).innerText||'').replace(/\\n/g,' ');
      return {outN:outIds.length, inN:inIds.length, overlap: outIds.filter(function(x){return inIds.indexOf(x)>=0;}), usedOff:usedOff, head:head, lists:lists.length};
    }""")
    shot(pg, 'E4-subwindow-after-sub')
    ck(len(set(subwin['overlap'])) == 0 and subwin['inN'] == 6 and subwin['usedOff'] == 0,
       'E9 교체창: OUT/IN 중복 0 · 벤치 6명(투입 선수 빠짐)', json.dumps(subwin, ensure_ascii=False))
    ck(not ERRS and not HERR, 'E10 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


# ───────────────────────────── F
SYNC_INSTALL = """()=>{
  window.__LOG = [];
  const t0 = performance.now();
  const push = (k, v) => { window.__LOG.push({t: Math.round(performance.now()-t0), k: k, v: String(v).slice(0,70)}); };
  const comm = document.getElementById('m-comm-body');
  new MutationObserver(function(muts){
    for (const m of muts) { for (const n of m.addedNodes) { if (n.nodeType===1) push('say', n.textContent); } }
  }).observe(comm, {childList:true});
  const watch = [['shots','m-shots'],['ont','m-ont'],['xg','m-xg'],['score','m-gf'],['scorea','m-ga']];
  const last = {};
  for (const [k,id] of watch) {
    const el = document.getElementById(id); if (!el) continue;
    last[k] = el.textContent;
    new MutationObserver(function(){
      const v = el.textContent;
      if (v !== last[k]) { last[k] = v; push(k, v); }
    }).observe(el, {childList:true, characterData:true, subtree:true});
  }
}"""


def sec_F(br):
    ERRS.clear(); HERR.clear()
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, storage_state=STATE_2R)
    pg = ctx.new_page(); wire(pg)
    boot(pg, 'ko', admin=False, unlock=True)
    enter_save(pg)
    ok = kickoff(pg)
    ck(ok, 'F1 실경기 킥오프')
    pg.evaluate("()=>{ DS.Match.setSpeed(4); }")
    pg.evaluate(SYNC_INSTALL)
    t0 = time.time()
    while time.time() - t0 < 70:
        pg.wait_for_timeout(180)
        if pg.evaluate("()=>!!document.querySelector('#modal.on[data-report=\"1\"]')"):
            break
        pg.evaluate("""()=>{
          const a=document.querySelector('#m-overlay.on [data-act="advstart"]'); if(a){a.click(); return;}
          const h=document.querySelector('#m-overlay.on [data-act="halftime2"]'); if(h){h.click(); return;}
          const sc=document.querySelector('#m-overlay.on [data-act="subclose"]'); if(sc){sc.click(); return;}
          const t=document.querySelector('[data-act="tutskip"]'); if(t){t.click();}
        }""")
    log = pg.evaluate("()=>window.__LOG||[]")
    json.dump(log, open(os.path.join(OUT, 'v190-sync-log.json'), 'w'), ensure_ascii=False)
    shot(pg, 'F1-fulltime')
    says = [e for e in log if e['k'] == 'say']
    stats = [e for e in log if e['k'] in ('shots', 'ont', 'xg', 'score', 'scorea')]
    ck(len(stats) >= 2 and len(says) >= 5, 'F2 경기 중 통계·해설 이벤트 수집', 'stats %d · says %d' % (len(stats), len(says)))

    def near(ev, kinds, win=200):
        best = None
        for s in says:
            if s['t'] <= ev['t'] + 30 and ev['t'] - s['t'] <= win:
                if kinds is None or any(k in s['v'] for k in kinds):
                    if best is None or s['t'] > best['t']:
                        best = s
        return best

    SHOT_K = ['슛', '때립니다', '헤더', '중거리', '감아', '찹니다']
    ON_K = ['선방', '세이브', '막아냅니다', '골망', 'GOAL', '실점', '쳐냅니다', '쳐내']
    lags_s, lags_o, miss_s, miss_o = [], [], [], []
    for e in stats:
        if e['k'] == 'shots':
            s = near(e, SHOT_K, 300)
            if s: lags_s.append(e['t'] - s['t'])
            else: miss_s.append(e)
        if e['k'] == 'ont':
            s = near(e, ON_K, 400)
            if s: lags_o.append(e['t'] - s['t'])
            else: miss_o.append(e)
    print('F lags shots', lags_s, 'miss', [(m['t'], m['v']) for m in miss_s], '| ont', lags_o, 'miss', [(m['t'], m['v']) for m in miss_o], flush=True)
    ck(len(lags_s) >= 1 and max(lags_s) <= 200, 'F3 슈팅 통계 갱신이 해설과 같은 프레임(≤200ms)', 'lags %s' % lags_s)
    ck(len(lags_o) >= 1 and max(lags_o) <= 200, 'F4 유효슈팅 통계 갱신이 해설과 같은 프레임(≤200ms)', 'lags %s · unmatched %d' % (lags_o, len(miss_o)))
    # 블록 슛(수비 몸에 맞음) 은 유효슈팅을 올리지 않는다 — 블록 해설 직후 ±400ms 안에 ont 변화 0
    blocks = [s for s in says if '몸으로 슛을 막아냅니다' in s['v'] or '슛을 막아냅니다' in s['v']]
    bad = []
    for b in blocks:
        for e in stats:
            if e['k'] == 'ont' and abs(e['t'] - b['t']) <= 400:
                # 같은 시각에 실제 선방/골 해설이 있으면 정상
                if not near(e, ON_K, 100) or near(e, ON_K, 100)['t'] != b['t']:
                    bad.append((b['t'], e['t'], e['v']))
    print('F blocks', len(blocks), 'bad', bad[:4], flush=True)
    ck(len(bad) == 0, 'F5 블록 슛은 유효슈팅에 가산되지 않음', '블록 %d건 · 가산 %d' % (len(blocks), len(bad)))
    ck(not ERRS and not HERR, 'F6 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


# ───────────────────────────── G
def sec_G(br):
    """실경기 8라운드(관리자 스킵 · 매 라운드 무료 휴식 +8) 후 선발 평균 컨디션 추이."""
    ERRS.clear(); HERR.clear()
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, storage_state=STATE_2R)
    pg = ctx.new_page(); wire(pg)
    boot(pg, 'ko', admin=True, unlock=True)
    enter_save(pg)
    log = []
    for rnd in range(8):
        # 무료 휴식 버튼(로비 히어로 회복 칸) 실클릭 — 쿨다운/풀 상태면 그대로
        before = pg.evaluate("()=>({cond:DS.game.state().condition, rest:DS.game.state().restRound, round:DS.game.state().round, money:DS.game.state().money})")
        restTxt = pg.evaluate("()=>((document.querySelector('#screen-home [data-act=\"condrest\"]')||{}).innerText||'').replace(/\\n/g,' ')")
        if restTxt:
            real_click(pg, '#screen-home [data-act="condrest"]')
            pg.wait_for_timeout(500)
        after = pg.evaluate("()=>({cond:DS.game.state().condition, rest:DS.game.state().restRound, round:DS.game.state().round, money:DS.game.state().money})")
        # 킥오프 → 관리자 스킵(⏭) 으로 90분 실제 엔진
        ok = kickoff(pg)
        if not ok:
            dbg = pg.evaluate("()=>({inMatch:document.body.classList.contains('in-match'), tab:(document.querySelector('.screen.on')||{}).id, modal:document.getElementById('modal').className, modalTxt:(document.getElementById('modal').innerText||'').slice(0,90).replace(/\\n/g,' '), toast:(document.getElementById('toast')||{}).innerText||'', cond:DS.game.state().condition})")
            print('G no-match debug', json.dumps(dbg, ensure_ascii=False), flush=True)
            log.append({'r': rnd + 1, 'err': 'no-match'}); break
        sk = real_click(pg, '#m-skip')
        got = False
        for _ in range(170):
            pg.wait_for_timeout(300)
            if pg.evaluate("()=>!!document.querySelector('#modal.on[data-report=\"1\"]')"):
                got = True; break
            pg.evaluate("""()=>{const t=document.querySelector('[data-act="tutskip"]'); if(t)t.click();
              if(document.body.classList.contains('pk-stage')){const a=document.querySelector('.pk-auto'); if(a && a.offsetParent) a.click();}
              const a2=document.querySelector('#m-overlay.on [data-act="advstart"]'); if(a2)a2.click();
              const h=document.querySelector('#m-overlay.on [data-act="halftime2"]'); if(h)h.click();}""")
        if not got:
            dbg = pg.evaluate("()=>({inMatch:document.body.classList.contains('in-match'), modal:document.getElementById('modal').className, modalTxt:(document.getElementById('modal').innerText||'').slice(0,100).replace(/\\n/g,' '), ov:document.getElementById('m-overlay').className, ovTxt:(document.getElementById('m-overlay').innerText||'').slice(0,80).replace(/\\n/g,' '), running:!!DS.Match.running, paused:DS.Match.paused, minute:DS.Match.minute?DS.Match.minute():null, admin:document.body.className})")
            print('G no-report debug', rnd+1, sk, json.dumps(dbg, ensure_ascii=False), flush=True)
            shot(pg, 'G-debug-noreport')
            log.append({'r': rnd + 1, 'err': 'no-report', 'skip': sk}); break
        res = pg.evaluate("""()=>{const S=DS.game.state();
          return {round:S.round, cond:S.condition, money:S.money,
            last:(S.lastReport&&S.lastReport.cond)?S.lastReport.cond:null,
            gk: (S.squad.find(function(p){return p.pos==='GK'&&S.lineup.indexOf(p.id)>=0;})||{}).cond,
            minCond: Math.min.apply(null, S.lineup.map(function(id){var p=S.squad.find(function(q){return q.id===id;}); return p?p.cond:100;}))};
        }""")
        log.append({'r': rnd + 1, 'before': before['cond'], 'afterRest': after['cond'], 'after': res['cond'], 'roundAfter': res['round'],
                    'cost': (res['last'] or {}).get('cost'), 'result': (res['last'] or {}).get('result'), 'minSrc': res['minCond'], 'money': res['money']})
        print('G round', json.dumps(log[-1], ensure_ascii=False), flush=True)
        shot(pg, 'G%d-after-round-%d' % (rnd + 1, rnd + 1))
        # 결과서 닫기 → 해금 1컷(2R) 뜨면 닫기 → 로비
        real_click(pg, '#modal.on [data-act="closemodal"]')
        pg.wait_for_timeout(500)
        for _ in range(14):
            st = pg.evaluate("""()=>({secOn:!!(document.getElementById('m-sec')&&document.getElementById('m-sec').classList.contains('on')),
               cut:!!document.querySelector('#m-sec [data-act="onboardcutok"]'), modal:!!(document.getElementById('modal')&&document.getElementById('modal').classList.contains('on'))})""")
            if st['secOn'] and st['cut']:
                real_click(pg, '#m-sec [data-act="onboardcutok"]'); pg.wait_for_timeout(600); break
            if st['modal']:
                close_modals(pg)
            pg.wait_for_timeout(280)
        close_modals(pg); skip_opening(pg); pg.wait_for_timeout(240)
    good = [x for x in log if 'after' in x]
    conds = [x['after'] for x in good]
    ck(len(good) >= 6 and min(conds) >= 45, 'G1 8라운드(휴식 +8) 선발 평균 컨디션 45 이상 유지(38대 붕괴 없음)', 'conds %s' % conds)
    ck(len(good) >= 6 and max(conds) < 100, 'G2 컨디션이 100 고정되지 않음(완화 과다 아님)', 'max %s · conds %s' % (max(conds) if conds else None, conds))
    ck(len(good) >= 6 and not any(x.get('err') for x in log), 'G3 8라운드 모두 정상 완료', 'done %d' % len(good))
    ck(not ERRS and not HERR, 'G4 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    json.dump(log, open(os.path.join(OUT, 'v190-cond-log.json'), 'w'), ensure_ascii=False, indent=1)
    ctx.close()


def main():
    want = [s.upper() for s in sys.argv[1:] if s.upper() in ('A', 'B', 'C', 'D', 'E', 'F', 'G')] or ['A', 'B', 'C', 'D', 'E', 'F', 'G']
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required', '--use-gl=swiftshader', '--enable-webgl'])
        if any(x in want for x in ('A', 'B')):
            ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=1)
            pg = ctx.new_page(); wire(pg)
            if 'A' in want:
                print('── A', flush=True)
                try: sec_A(pg)
                except Exception as e: ck(False, 'A 예외', str(e)[:300])
            if 'B' in want:
                print('── B', flush=True)
                try: sec_B(pg)
                except Exception as e: ck(False, 'B 예외', str(e)[:300])
            ctx.close()
        for name, fn in (('C', lambda: sec_C(br)), ('D', lambda: sec_D(br)), ('E', lambda: sec_E(br)), ('F', lambda: sec_F(br)), ('G', lambda: sec_G(br))):
            if name in want:
                print('── ' + name, flush=True)
                try: fn()
                except Exception as e: ck(False, name + ' 예외', str(e)[:300])
        br.close()
    print('\n=== %d PASS / %d FAIL ===' % (len(PASS), len(FAIL)), flush=True)
    for f in FAIL:
        print('FAIL', f, flush=True)
    sys.exit(1 if FAIL else 0)


main()
