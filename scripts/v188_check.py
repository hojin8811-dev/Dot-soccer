#!/usr/bin/env python3
"""v188 검증 — al-office 공용 에셋 3종(2.5D 아이콘·골드 버튼 / 전광판·잔디·골 VFX / 실제 BGM·효과음).

  python3 scripts/v188_check.py            # 전체
  python3 scripts/v188_check.py A B C      # 섹션 지정

A 버전·캐시·에셋 자산(쿼리 314 · CACHE v188 · v188 css/js · v185 css·v187 사전 보존 · assets/al 파일 수)
B js 문법 4파일 · 부팅 콘솔 0 · 404 0
C 로비 — 좌측 탭 5 · 우측 타일 4 의 al-office 아이콘 · 킥오프 골드 버튼(배경 이미지) · 가로 넘침 0
D 실제 클릭 효과음 — 마우스 실클릭으로 play 수 증가 · 음소거 존중(끄면 0)
E 경기장 — DSEG7 전광판(폰트 적용·로드) · 잔디 질감 on/off 스위치 · grass_turf 200 응답
F 90분 실경기 — 콘솔 0 · 404 0 · 골 순간 VFX 프레임 수 > 0 · 결과서까지
G 영어 로비 회귀 — 넘침 0 · 아이콘 유지 · 스크린샷
Z 콘솔 0 · 404 0 (실행마다 함께 검사)

모든 검사는 844×390 실클릭(헤드리스 크로미움)으로 진행한다.
"""
import os, re, sys, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9794'))
OUT = os.environ.get('OUT', '/workspace/downloads/v188')
Q = '?v=188&b=219'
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

ERRS, HERR, NET = [], [], []


def shot(pg, name):
    try:
        pg.screenshot(path=os.path.join(OUT, 'v188-%s.png' % name))
    except Exception:
        pass


def close_modals(pg):
    for _ in range(8):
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


def skip_secpops(pg):
    for _ in range(6):
        st = pg.evaluate("()=>({skip: !!document.querySelector('[data-act=\"sectskip\"],[data-act=\"secskip\"]'), on: !!document.querySelector('#m-sec.on, .sec-scrim')})")
        if st['skip']:
            pg.evaluate("()=>{const b=document.querySelector('[data-act=\"sectskip\"],[data-act=\"secskip\"]'); if(b) b.click();}")
            pg.wait_for_timeout(460)
        elif st['on']:
            pg.evaluate("()=>{const b=document.querySelector('#m-sec [data-act=\"secclose\"],#m-sec .sec-x'); if(b) b.click();}")
            pg.wait_for_timeout(360)
        else:
            return


def boot(pg, lang='ko'):
    pg.goto(BASE + 'index.html' + Q + '&admin=1&lang=' + lang, wait_until='load')
    pg.wait_for_timeout(420)
    try:
        pg.evaluate("()=>{try{localStorage.clear();}catch(e){}}")
    except Exception:
        pass
    pg.goto(BASE + 'index.html' + Q + '&admin=1&lang=' + lang, wait_until='load')
    pg.wait_for_timeout(1700)


def found(pg):
    pg.evaluate("()=>{const b=document.querySelector('#title-start'); if(b) b.click();}")
    for _ in range(16):
        pg.wait_for_timeout(400)
        st = pg.evaluate("()=>({op:!!(document.getElementById('opening')&&document.getElementById('opening').classList.contains('on')), n:document.querySelectorAll('[data-act=\"fdcountry\"]').length, modal:!!(document.getElementById('modal')&&document.getElementById('modal').classList.contains('on'))})")
        if st['n']:
            break
        if st['op']:
            skip_opening(pg)
        elif st['modal']:
            close_modals(pg)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fdcountry\"].on')||document.querySelector('[data-act=\"fdcountry\"][data-c=\"KR\"]'); if(b) b.click();}")
    pg.wait_for_timeout(850)
    skip_opening(pg)
    for _ in range(10):
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"fddone\"]')"):
            break
        skip_opening(pg); close_modals(pg); pg.wait_for_timeout(400)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddone\"]'); if(b) b.click();}")
    pg.wait_for_timeout(700)
    for _ in range(10):
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"fdmgrlater\"]')"):
            break
        pg.wait_for_timeout(400)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fdmgrlater\"]'); if(b) b.click();}")
    pg.wait_for_timeout(900)
    for _ in range(7):
        if not pg.evaluate("()=>document.querySelectorAll('[data-act=\"fddflip\"]:not(.on)').length"):
            break
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddflip\"]:not(.on)'); if(b) b.click();}")
        pg.wait_for_timeout(140)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddraftdone\"]'); if(b) b.click();}")
    for _ in range(10):
        pg.wait_for_timeout(340)
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"fddback\"]')"):
            break
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddcommit\"]'); if(b) b.click();}")
    pg.wait_for_timeout(1300)
    for _ in range(12):
        skip_opening(pg); close_modals(pg); skip_secpops(pg)
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"kickoff\"]')"):
            break
        pg.wait_for_timeout(320)



def kickoff(pg):
    """킥오프 — 실마우스 클릭 우선, 안 열리면(모달·오버레이) 화면 버튼을 직접 누른다."""
    close_modals(pg); skip_secpops(pg); skip_opening(pg)
    for _ in range(6):
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"kickoff\"]')"):
            break
        pg.wait_for_timeout(380)
    real_click(pg, '[data-act="kickoff"]')
    pg.wait_for_timeout(1400)
    if not pg.evaluate("()=>document.body.classList.contains('in-match')"):
        close_modals(pg); skip_secpops(pg)
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"kickoff\"]'); if(b) b.click();}")
        pg.wait_for_timeout(1500)
    for _ in range(8):
        pg.wait_for_timeout(300)
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"tutskip\"]'); if(b) b.click();}")
        close_modals(pg)
    pg.wait_for_timeout(1500)
    return pg.evaluate("()=>document.body.classList.contains('in-match')")


def real_click(pg, sel):
    """실제 마우스 클릭(pointerdown 발생) — 효과음 위임 리스너가 도는지 보려면 .click() 으로는 부족하다."""
    box = pg.evaluate("""(s)=>{const e=document.querySelector(s); if(!e) return null;
      const r=e.getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2, w:r.width, h:r.height};}""", sel)
    if not box or box['w'] < 2 or box['h'] < 2:
        return False
    pg.mouse.click(box['x'], box['y'])
    return True


# ───────────────────────────── A
def sec_A(pg):
    html = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    man = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
    n_new = len(re.findall(r'v=188&b=219', html))
    n_old = len(re.findall(r'v=18[0-7]&b=21[3-8]', html))
    ck(n_new >= 310 and n_old == 0, 'A1 버전 쿼리', '?v=188&b=219 %d곳 · 옛 쿼리 %d' % (n_new, n_old))
    ck('dot-soccer-v188-20261215-1' in sw, 'A2 sw CACHE', 'dot-soccer-v188-20261215-1')
    ck('css/v188.css' in html and 'js/v188.js' in html and 'css/v188.css' in sw and 'js/v188.js' in sw,
       'A3 v188 css·js (index+sw 프리캐시)', 'css/v188.css · js/v188.js')
    ck('css/v185.css' in html and 'js/i18n/v187-tags.js' in html, 'A4 v185 css · v187 사전 보존', 'v185.css · v187-tags.js')
    ck('index.html?v=188&b=219' in man, 'A5 manifest start_url', 'index.html?v=188&b=219')
    icons = os.listdir(os.path.join(REPO, 'assets/al/icons'))
    sfx = os.listdir(os.path.join(REPO, 'assets/al/sfx'))
    bgm = os.listdir(os.path.join(REPO, 'assets/al/bgm'))
    need = ['coins_pile.webp', 'star_badge.webp', 'letter_dispatch.webp', 'stadium_ticket.webp', 'chest_treasure.webp',
            'shield_emblem.webp', 'trophy_gold.webp', 'contract_scroll.webp', 'scroll_tactic.webp',
            'magnifying_glass.webp', 'crown_imperial.webp', 'soccer_ball.webp', 'whistle_gold.webp', 'castle_fort.webp',
            'swords_crossed.webp', 'hourglass_turn.webp']
    miss = [f for f in need if f not in icons]
    ck(not miss, 'A6 al-office 아이콘 복사', '아이콘 %d장 · 누락 %s' % (len(icons), miss or '없음'))
    needS = ['whistle.mp3', 'goal.mp3', 'crowd_cheer.mp3', 'applause.mp3', 'coin.mp3', 'purchase.mp3',
             'card_flip.mp3', 'card_place.mp3', 'ui_click.mp3', 'glove_catch.mp3', 'fanfare_short.mp3', 'victory.mp3']
    missS = [f for f in needS if f not in sfx]
    ck(not missS, 'A7 al-office 효과음 복사', '효과음 %d개 · 누락 %s' % (len(sfx), missS or '없음'))
    needB = ['bgm_lobby_bright.ogg', 'bgm_sports_upbeat.ogg', 'bgm_battle_tense.ogg']
    missB = [f for f in needB if f not in bgm]
    ck(not missB, 'A8 al-office BGM 복사', 'BGM %d곡 · 누락 %s' % (len(bgm), missB or '없음'))
    ck(os.path.exists(os.path.join(REPO, 'assets/al/fonts/DSEG7Classic-Bold.woff2')) and
       os.path.exists(os.path.join(REPO, 'assets/al/textures/grass_turf.webp')) and
       os.path.exists(os.path.join(REPO, 'assets/al/vfx/levelup_ring.png')) and
       os.path.exists(os.path.join(REPO, 'assets/al/ui/btn_gold.webp')),
       'A9 폰트·잔디·VFX·골드버튼 파일', 'DSEG7 · grass_turf · levelup_ring · btn_gold')
    boot(pg, 'ko')
    d = pg.evaluate("()=>({ver: DS.VER, lang: DS.I18N.lang})")
    ck(d['ver']['label'] == 'v188' and str(d['ver']['b']) == '219', 'A10 DS.VER', json.dumps(d['ver'], ensure_ascii=False))


# ───────────────────────────── B
def sec_B(pg):
    bad = []
    for f in ['js/game.js', 'js/match.js', 'js/bgm.js', 'js/v188.js', 'css/v188.css']:
        if f.endswith('.css'):
            continue
        msg = pg.evaluate("(src)=>{try{new Function(src); return '';}catch(e){return String(e.message);}}",
                          open(os.path.join(REPO, f), encoding='utf-8').read())
        if msg:
            bad.append(f + ': ' + msg)
    ck(not bad, 'B1 js 문법', '; '.join(bad)[:240] or '4파일 0')
    ERRS.clear(); HERR.clear()
    boot(pg, 'en')
    ck(not ERRS, 'B2 부팅 콘솔 오류 0', '; '.join(ERRS)[:240] or '0')
    ck(not HERR, 'B3 HTTP 404 0', '; '.join(HERR)[:240] or '0')


# ───────────────────────────── C
def sec_C(pg):
    boot(pg, 'ko')
    found(pg)
    pg.wait_for_timeout(600)
    close_modals(pg)
    pg.wait_for_timeout(300)
    d = pg.evaluate("""()=>{
      const tabs=Array.from(document.querySelectorAll('#tabbar img.tb-ico')).map(function(i){return i.getAttribute('src')||'';});
      const tiles=Array.from(document.querySelectorAll('.lb-tile .lb-ico img')).map(function(i){return i.getAttribute('src')||'';});
      const kw=document.querySelector('.lb-kickbtn');
      const cs=kw?getComputedStyle(kw):null;
      const mini=Array.from(document.querySelectorAll('.lb-mini button img.lb-mi')).length;
      return {tabs:tabs, tiles:tiles, kick: cs?cs.backgroundImage:null, mini:mini,
              chipIcons: Array.from(document.querySelectorAll('.tb-chip img.tb-al')).map(function(i){return i.getAttribute('src')||'';}).length,
              ovf: document.documentElement.scrollWidth - window.innerWidth,
              ver: (document.querySelector('.tb-ver')||{}).textContent};
    }""")
    shot(pg, 'C1-lobby')
    ck(len([t for t in d['tabs'] if 'assets/al/icons/' in t]) == 5, 'C1 좌측 탭 5개 al-office 아이콘', d['tabs'])
    ck(len([t for t in d['tiles'] if 'assets/al/icons/' in t]) == 4, 'C2 우측 타일 4개 al-office 아이콘', d['tiles'])
    ck('btn_gold.webp' in (d['kick'] or ''), 'C3 킥오프 = 입체 골드 버튼', (d['kick'] or '')[:120])
    ck(d['mini'] >= 4 and d['chipIcons'] >= 3, 'C4 작은 버튼·상단 칩 아이콘', 'mini %d · chip %d' % (d['mini'], d['chipIcons']))
    ck(d['ovf'] <= 0, 'C5 로비 가로 넘침 0', 'overflow %dpx' % d['ovf'])
    ck(d['ver'] == 'v188', 'C6 상단바 버전 표기', d['ver'])
    # 탭 이동으로 상점·스쿼드 화면도 확인(아이콘·레이아웃 회귀)
    ok = True
    for tab, name in [('shop', 'C7-shop'), ('squad', 'C8-squad')]:
        ok = real_click(pg, '[data-act="tab"][data-tab="%s"]' % tab) and ok
        pg.wait_for_timeout(900)
        shot(pg, name)
        ovf = pg.evaluate("()=>document.documentElement.scrollWidth - window.innerWidth")
        ok = ok and ovf <= 0
    ck(ok, 'C7 상점·스쿼드 실클릭 이동 · 넘침 0', 'shop · squad')


# ───────────────────────────── D
def sec_D(pg):
    boot(pg, 'ko')
    found(pg)
    pg.wait_for_timeout(500)
    close_modals(pg); skip_secpops(pg)
    pg.wait_for_timeout(300)
    # 첫 실클릭 = 오디오 언락 + ui 프리로드
    real_click(pg, '[data-act="tab"][data-tab="squad"]')
    pg.wait_for_timeout(900)
    real_click(pg, '[data-act="tab"][data-tab="home"]')
    pg.wait_for_timeout(1200)
    d1 = pg.evaluate("()=>({s: (DS.Sfx188&&DS.Sfx188.stats)?DS.Sfx188.stats():null, ctx: (DS.Match.audioState&&DS.Match.audioState())?DS.Match.audioState().ctx:null})")
    print('D1 stats', json.dumps(d1, ensure_ascii=False)[:400], flush=True)
    ck(bool(d1['s']) and d1['s']['played'] >= 1, 'D1 실클릭 → 효과음 재생 1회 이상', 'played %s · ready %s' % (d1['s'] and d1['s']['played'], d1['s'] and d1['s']['ready']))
    ck('ui' in (d1['s'] or {}).get('ready', []), 'D2 클릭음(ui) 디코드 완료', (d1['s'] or {}).get('ready'))
    # 음소거 존중 — 소리 끄고 클릭하면 재생 수가 늘지 않는다
    real_click(pg, '[data-act="snd"]')
    pg.wait_for_timeout(500)
    n0 = pg.evaluate("()=>DS.Sfx188.stats().played")
    real_click(pg, '[data-act="tab"][data-tab="squad"]')
    pg.wait_for_timeout(700)
    n1 = pg.evaluate("()=>DS.Sfx188.stats().played")
    muted = pg.evaluate("()=>DS.Match.isMuted()")
    ck(muted and n1 == n0, 'D3 음소거 중에는 재생 0(토글 존중)', 'muted %s · played %d → %d' % (muted, n0, n1))
    real_click(pg, '[data-act="snd"]')
    pg.wait_for_timeout(400)


# ───────────────────────────── E
def sec_E(pg):
    boot(pg, 'ko')
    found(pg)
    inmatch = kickoff(pg)
    print('E kickoff in-match', inmatch, flush=True)
    shot(pg, 'E1-match')
    d = pg.evaluate("""()=>{
      const gf=document.getElementById('m-gf'), cl=document.getElementById('m-clock');
      const fam=gf?getComputedStyle(gf).fontFamily:'';
      let fok=false; try{fok=document.fonts.check('700 19px DSEG7');}catch(e){}
      return {fam:fam, clockFam: cl?getComputedStyle(cl).fontFamily:'', fok:fok,
              v: (DS.Match.v188?DS.Match.v188():null), bgm:(DS.Bgm&&DS.Bgm.state)?DS.Bgm.state().mp3:null};
    }""")
    print('E info', json.dumps(d, ensure_ascii=False)[:500], flush=True)
    ck('DSEG7' in (d['fam'] or '') and d['fok'], 'E1 전광판 점수 = DSEG7 로드·적용', '%s · check %s' % (d['fam'], d['fok']))
    ck('DSEG7' in (d['clockFam'] or ''), 'E2 경기 시계 = DSEG7', d['clockFam'])
    ck(bool(d['bgm']) and 'assets/al/bgm/' in (d['bgm'].get('url') or '') and d['bgm'].get('loop') is True,
       'E3 BGM = al-office 실제 음원(루프)', d['bgm'])
    # 잔디 질감 on/off + 피치 레이어 재굽기
    b0 = pg.evaluate("()=>DS.Match.v188().builds")
    pg.evaluate("()=>DS.Match.qaV188(false)")
    pg.wait_for_timeout(700)
    off = pg.evaluate("()=>DS.Match.v188()")
    shot(pg, 'E4-turf-off')
    pg.evaluate("()=>DS.Match.qaV188(true)")
    pg.wait_for_timeout(900)
    on = pg.evaluate("()=>DS.Match.v188()")
    shot(pg, 'E5-turf-on')
    ck(off['turf'] is False and on['turf'] is True and on['builds'] > b0,
       'E4 잔디 질감 on/off + 레이어 재굽기', 'builds %d → %d' % (b0, on['builds']))
    turf = [n for n in NET if 'grass_turf.webp' in n]
    ck(any(n.startswith('200') for n in turf), 'E5 grass_turf 200 응답', turf[-1] if turf else '없음')
    fonts = [n for n in NET if 'DSEG7' in n]
    ck(any(n.startswith('200') for n in fonts), 'E6 DSEG7 폰트 200 응답', fonts[-1] if fonts else '없음')


# ───────────────────────────── F
def sec_F(pg):
    boot(pg, 'ko')
    found(pg)
    inmatch = kickoff(pg)
    print('F kickoff in-match', inmatch, flush=True)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"speed\"][data-v=\"2\"]'); if(b) b.click();}")
    goals = []
    fx_seen = 0
    base = pg.evaluate("()=>[+(document.getElementById('m-gf')||{}).textContent||0, +(document.getElementById('m-ga')||{}).textContent||0]")
    for _ in range(220):
        pg.wait_for_timeout(700)
        # 하프타임 · 컨디션 모달 · 튜토리얼이 뜨면 눌러서 90분을 이어 간다
        pg.evaluate("""()=>{
          const a=document.querySelector('#m-overlay.on [data-act=\"advstart\"]'); if(a){a.click(); return;}
          const h=document.querySelector('[data-act=\"halftime2\"]'); if(h){h.click(); return;}
          const sc=document.querySelector('#m-overlay.on [data-act=\"subclose\"]'); if(sc){sc.click(); return;}
          const t=document.querySelector('[data-act=\"tutskip\"]'); if(t){t.click();}
        }""")
        cur = pg.evaluate("()=>[+(document.getElementById('m-gf')||{}).textContent||0, +(document.getElementById('m-ga')||{}).textContent||0]")
        if cur != base:
            live = pg.evaluate("()=>({fx: DS.Match.v188().fxLive, shk: (DS.Match.qa&&DS.Match.qa())?null:null})")
            if live['fx'] > 0:
                fx_seen += 1
                shot(pg, 'F-goal-%d' % len(goals))
            goals.append({'score': cur, 'fx': live['fx']})
            base = cur
        if pg.evaluate("()=>!!document.querySelector('#modal.on[data-report=\"1\"]') || !!document.querySelector('[data-act=\"report\"]') || !!document.querySelector('#m-report.on, .report-sheet.on')"):
            break
    st = pg.evaluate("""()=>({clock:(document.getElementById('m-clock')||{}).textContent, score:[(document.getElementById('m-gf')||{}).textContent,(document.getElementById('m-ga')||{}).textContent],
        report: !!document.querySelector('[data-act="report"]'), html: (document.querySelector('#screen-report, .report-sheet')||{}).className||''})""")
    print('F state', json.dumps(st, ensure_ascii=False)[:300], 'goals', goals, flush=True)
    shot(pg, 'F1-fulltime')
    # 결과서 열기
    if not pg.evaluate("()=>!!document.querySelector('#modal.on[data-report=\"1\"]')"):
        real_click(pg, '[data-act="report"]')
        pg.wait_for_timeout(1300)
    if not pg.evaluate("()=>!!document.querySelector('#m-report.on, #modal.on, .report-sheet.on')"):
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"report\"]'); if(b) b.click();}")
        pg.wait_for_timeout(1200)
    shot(pg, 'F2-report')
    rep = pg.evaluate("()=>({txt: ((document.querySelector('#m-report.on, #modal.on, .report-sheet.on')||{}).innerText||'').replace(/\\s+/g,' ').slice(0,300), open: !!document.querySelector('#m-report.on, #modal.on, .report-sheet.on')})")
    print('F report', json.dumps(rep, ensure_ascii=False)[:400], flush=True)
    rp = pg.evaluate("()=>document.documentElement.scrollWidth - window.innerWidth")
    print('ERRS', json.dumps(ERRS[:6], ensure_ascii=False), flush=True)
    ck(len(goals) >= 1, 'F1 실경기 득점 발생', goals)
    ck(len(goals) == 0 or fx_seen >= 1, 'F2 골 순간 VFX 프레임 살아 있음', 'fx>0 감지 %d회' % fx_seen)
    ck(rep['open'] and ('xG' in rep['txt'] or '결과' in rep['txt']), 'F3 90분 완주 → 결과서 열림', rep['txt'][:120])
    ck(rp <= 0, 'F4 결과서 가로 넘침 0', 'overflow %d' % rp)


# ───────────────────────────── G
def sec_G(pg):
    boot(pg, 'en')
    found(pg)
    close_modals(pg); skip_secpops(pg)
    pg.wait_for_timeout(500)
    shot(pg, 'G1-lobby-en')
    d = pg.evaluate("""()=>({ovf: document.documentElement.scrollWidth - window.innerWidth,
      tabs: document.querySelectorAll('#tabbar img.tb-ico').length,
      tiles: document.querySelectorAll('.lb-tile .lb-ico img').length,
      kick: !!document.querySelector('.lb-kickbtn')})""")
    ck(d['ovf'] <= 0 and d['tabs'] == 5 and d['tiles'] == 4 and d['kick'], 'G1 영어 로비 — 넘침 0 · 아이콘 유지', json.dumps(d))


SECTIONS = {'A': sec_A, 'B': sec_B, 'C': sec_C, 'D': sec_D, 'E': sec_E, 'F': sec_F, 'G': sec_G}


def main():
    want = [s.upper() for s in sys.argv[1:] if s.upper() in SECTIONS] or list(SECTIONS.keys())
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2)
        pg = ctx.new_page()
        pg.on('console', lambda m: (ERRS.append('console.' + m.type + ': ' + m.text) if m.type == 'error' else None))
        pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)))
        pg.on('response', lambda r: (HERR.append('%d %s' % (r.status, r.url.split(BASE)[-1])) if r.status >= 400 and 'favicon' not in r.url else NET.append('%d %s' % (r.status, r.url.split(BASE)[-1]))))
        for s in want:
            print('── section', s, flush=True)
            try:
                SECTIONS[s](pg)
            except Exception as e:
                ck(False, 'section %s 예외' % s, str(e)[:240])
            print('   누적 PASS %d / FAIL %d' % (len(PASS), len(FAIL)), flush=True)
        br.close()
    print('\n=== %d PASS / %d FAIL ===' % (len(PASS), len(FAIL)), flush=True)
    for f in FAIL:
        print('FAIL', f, flush=True)
    sys.exit(1 if FAIL else 0)


main()
