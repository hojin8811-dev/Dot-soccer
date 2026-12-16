#!/usr/bin/env python3
"""v189 검증 — 140초 · 배속 기억 / 창단 뽑기 연출 / 1컷 브리핑 + 해금 1컷 / 1R→2R→3R 단계 해금.

  python3 scripts/v189_check.py            # 전체 (A B C D1 D2 E)
  python3 scripts/v189_check.py A C        # 섹션 지정

A 버전·캐시·문구(쿼리 ?v=189&b=220 · CACHE v189 · v185/v187/v188 보존 · DS.VER · v189 사전 6개 언어)
B 문법 3파일 · 부팅 콘솔 0 · 404 0
C 창단 뽑기 연출(에이스 배지·글로우·효과음·확정 버튼 즉시 활성) → 1컷 첫 브리핑 → 1R 로비 잠금/토스트/넘침 0
D1 1R 실경기 — ×2 기본 시작 · 140초 · ×1 로 바꿔 저장 · ×1 90분 완주 → 결과서 닫고 2R 해금 1컷 → 2R 로비
D2 2경기 — ×1 기억되어 시작 · ×2 로 바꿔 저장 · 완주 → 3R 해금 1컷 → 3R 전체 개방 로비
E 관리자(?admin=1) 전체 개방 · ?unlock=1 · [모두 열기] · 기존 세이브 호환 · 영어 로비 잠금 문구

모든 검사는 844×390 실클릭(헤드리스 크로미움)으로 진행한다. D1·D2 는 저장 상태를 파일로 이어 받는다.
"""
import os, re, sys, json, time, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9793'))
OUT = os.environ.get('OUT', '/workspace/downloads/v189')
Q = '?v=189&b=220'
os.makedirs(OUT, exist_ok=True)
STATE_1R = os.path.join(OUT, 'state-1r.json')
STATE_2R = os.path.join(OUT, 'state-2r.json')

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
        pg.screenshot(path=os.path.join(OUT, 'v189-%s.png' % name))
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


def boot(pg, lang='ko', admin=False, clear=True, unlock=False, extra=''):
    url = BASE + 'index.html' + Q + '&lang=' + lang + ('&admin=1' if admin else '') + ('&unlock=1' if unlock else '') + extra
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
    """저장된 구단으로 타이틀 통과 → 로비(자동 오프닝·모달 정리)."""
    if pg.evaluate("()=>!!document.querySelector('#title-start')"):
        real_click(pg, '#title-start')
        pg.wait_for_timeout(1300)
    skip_opening(pg)
    close_modals(pg)
    pg.wait_for_timeout(350)
    skip_opening(pg)
    close_modals(pg)
    pg.wait_for_timeout(250)


def found_to_draft(pg):
    """타이틀 → 국가 → 구단명 → 감독 → 창단 뽑기 화면까지."""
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
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fdcountry\"][data-c=\"KR\"]')||document.querySelector('[data-act=\"fdcountry\"].on')||document.querySelector('[data-act=\"fdcountry\"]'); if(b) b.click();}")
    pg.wait_for_timeout(850)
    skip_opening(pg)
    for _ in range(12):
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"fddone\"]')"):
            break
        skip_opening(pg); close_modals(pg); pg.wait_for_timeout(380)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddone\"]'); if(b) b.click();}")
    pg.wait_for_timeout(700)
    for _ in range(10):
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"fdmgrlater\"]')"):
            break
        pg.wait_for_timeout(380)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fdmgrlater\"]'); if(b) b.click();}")
    for _ in range(14):
        pg.wait_for_timeout(350)
        if pg.evaluate("()=>document.querySelectorAll('.fdd-card').length >= 5"):
            break
    pg.wait_for_timeout(450)


def draft_and_finish(pg, tag='C'):
    """뽑기 카드 5장 실클릭 → 에이스 확인 → 끝내기/확정 → 첫 브리핑 1컷까지."""
    out = {}
    out['preAce'] = pg.evaluate("()=>document.querySelectorAll('.fdd-card.ace, .fdd-ace').length")
    out['preSound'] = pg.evaluate("()=>(DS.Sfx188 ? DS.Sfx188.stats().played : -1)")
    shot(pg, tag + '1-draft-back')
    aceShot = False
    for i in range(5):
        real_click(pg, '.fdd-card[data-i="%d"]' % i)
        pg.wait_for_timeout(420)
        if not aceShot and pg.evaluate("()=>!!document.querySelector('.fdd-card.ace.on')"):
            shot(pg, tag + '2-draft-ace')
            aceShot = True
        if i == 4:
            pg.wait_for_timeout(650)
    shot(pg, tag + '3-draft-all')
    out.update(pg.evaluate("""()=>({ace:document.querySelectorAll('.fdd-card.ace').length, badge:document.querySelectorAll('.fdd-ace').length,
      badgeTxt:(document.querySelector('.fdd-ace')||{}).textContent||'', doneDisabled: document.querySelector('#fdd-done').disabled,
      sound:(DS.Sfx188 ? DS.Sfx188.stats() : null), cards:document.querySelectorAll('.fdd-card.on').length})"""))
    out['aceShot'] = aceShot
    # 끝내기 → (확인 화면) → 이대로 시작하기
    real_click(pg, '[data-act="fddraftdone"]')
    for _ in range(12):
        pg.wait_for_timeout(320)
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"fddback\"]') || !!document.querySelector('[data-act=\"fdbrief\"]')"):
            break
    out['confirm'] = pg.evaluate("()=>!!document.querySelector('[data-act=\"fddback\"]')")
    if out['confirm']:
        shot(pg, tag + '4-confirm')
        real_click(pg, '[data-act="fddcommit"]')
        pg.wait_for_timeout(1000)
    # 오프닝 → 첫 브리핑 1컷
    firstCut = False
    for _ in range(22):
        pg.wait_for_timeout(400)
        st = pg.evaluate("""()=>({op:!!(document.getElementById('opening')&&document.getElementById('opening').classList.contains('on')),
          modal:!!(document.getElementById('modal')&&document.getElementById('modal').classList.contains('on')),
          secOn:!!(document.getElementById('m-sec')&&document.getElementById('m-sec').classList.contains('on')),
          cutBtn:!!document.querySelector('#m-sec [data-act="sectnext"],#m-sec [data-act="sectskip"]'),
          cutTxt:(((document.querySelector('#m-sec .sec-panel'))||{}).innerText||'')})""")
        if st['op']:
            skip_opening(pg); continue
        if st['modal'] and not st['cutBtn']:
            close_modals(pg); continue
        # 완료 화면이면 [비서 브리핑 듣기]를 눌러 1컷으로
        if st['secOn'] and pg.evaluate("()=>!!document.querySelector('[data-act=\"fdbrief\"]')"):
            real_click(pg, '[data-act="fdbrief"]')
            pg.wait_for_timeout(450)
            continue
        if st['secOn'] and st['cutBtn'] and ('취임' in st['cutTxt'] or '마이팀' in st['cutTxt']):
            firstCut = True
            out['cutTxt'] = st['cutTxt']
            break
    out['firstCut'] = firstCut
    out['cutSteps'] = pg.evaluate("()=>document.querySelectorAll('#m-sec .st-step i').length")
    shot(pg, tag + '5-tut1')
    return out


def finish_first_cut(pg):
    real_click(pg, '[data-act="sectnext"]')
    pg.wait_for_timeout(1000)
    close_modals(pg)
    pg.wait_for_timeout(300)
    skip_opening(pg)


def kickoff(pg):
    close_modals(pg); skip_opening(pg)
    for _ in range(8):
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"kickoff\"]')"):
            break
        pg.wait_for_timeout(350)
    real_click(pg, '[data-act="kickoff"]')
    pg.wait_for_timeout(1400)
    if not pg.evaluate("()=>document.body.classList.contains('in-match')"):
        # 컨디션/라인업 등 중간 모달이 있으면 닫고 다시 시도
        close_modals(pg)
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"kickoff\"]'); if(b) b.click();}")
        pg.wait_for_timeout(1400)
        close_modals(pg)
    for _ in range(10):
        pg.wait_for_timeout(280)
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"tutskip\"]'); if(b) b.click();}")
        close_modals(pg)
    pg.wait_for_timeout(900)
    return pg.evaluate("()=>document.body.classList.contains('in-match')")


def play_to_result(pg, max_loops=420, poll=500):
    """경기 진행 중 뜨는 오버레이(하프타임·교체·튜토리얼·컨디션)를 눌러 결과서까지. 경과 초를 돌려준다."""
    t0 = time.time()
    for _ in range(max_loops):
        pg.wait_for_timeout(poll)
        pg.evaluate("""()=>{
          const a=document.querySelector('#m-overlay.on [data-act="advstart"]'); if(a){a.click(); return;}
          const h=document.querySelector('[data-act="halftime2"]'); if(h){h.click(); return;}
          const sc=document.querySelector('#m-overlay.on [data-act="subclose"]'); if(sc){sc.click(); return;}
          const t=document.querySelector('[data-act="tutskip"]'); if(t){t.click(); return;}
          const c=document.querySelector('[data-act="tutnext"]'); if(c){c.click();}
        }""")
        if pg.evaluate("()=>!!document.querySelector('#modal.on[data-report=\"1\"]')"):
            return time.time() - t0
        if pg.evaluate("()=>!document.body.classList.contains('in-match') && !!document.querySelector('[data-act=\"report\"]')"):
            real_click(pg, '[data-act="report"]')
            pg.wait_for_timeout(900)
            if pg.evaluate("()=>!!document.querySelector('#modal.on[data-report=\"1\"]')"):
                return time.time() - t0
    return -1


def close_report(pg):
    """결과서 닫기 → 2R/3R 해금 1컷이 뜨면 그 텍스트를 돌려준다."""
    real_click(pg, '#modal.on [data-act="closemodal"]')
    cut = ''
    for _ in range(16):
        pg.wait_for_timeout(300)
        st = pg.evaluate("""()=>({secOn:!!(document.getElementById('m-sec')&&document.getElementById('m-sec').classList.contains('on')),
          cutBtn:!!document.querySelector('#m-sec [data-act="onboardcutok"]'),
          txt:(((document.querySelector('#m-sec .sec-panel'))||{}).innerText||''),
          modalOn:!!(document.getElementById('modal')&&document.getElementById('modal').classList.contains('on'))})""")
        if st['secOn'] and st['cutBtn']:
            cut = st['txt']; shot(pg, 'D-cut-' + ('3R' if '3R' in cut else '2R'))
            break
        if st['modalOn']:
            # 다른 모달(오픈 선물 등)은 닫고 계속
            close_modals(pg)
    return cut


def lobby_state(pg):
    return pg.evaluate("""()=>({
      stage: DS.V189.stage(), saved: DS.V189.saved(), cutPending: DS.V189.cutPending(),
      locks: {shop:DS.V189.locked('shop'), club:DS.V189.locked('club'), smatch:DS.V189.locked('smatch'),
              youth:DS.V189.locked('youth'), record:DS.V189.locked('record'), scout:DS.V189.locked('scout'), deck:DS.V189.locked('deck')},
      tabs: Array.from(document.querySelectorAll('#tabbar button')).map(function(b){return {tab:b.getAttribute('data-tab'), locked:b.classList.contains('locked'), badge:(b.querySelector('.tb-lock')||{}).textContent||''};}),
      tiles: Array.from(document.querySelectorAll('#screen-home .lb-tile')).map(function(t){return {cls:t.className, badge:(t.querySelector('.lb-lock')||{}).textContent||''};}),
      mini: Array.from(document.querySelectorAll('#screen-home .lb-mini button.obn-mini')).map(function(t){return {cls:t.className, badge:(t.querySelector('.lb-mlock')||{}).textContent||'', txt:t.innerText.trim()};}),
      banner: (function(){var b=document.querySelector('.obn-banner'); return b?b.innerText.trim():'';})(),
      cur: (document.querySelector('.tabbar button.on')||{}).getAttribute ? document.querySelector('.tabbar button.on').getAttribute('data-tab') : '',
      toast: (document.querySelector('#toast')||{}).innerText || '', toastOn: (document.getElementById('toast')||{className:''}).className.indexOf('on')>=0,
      ovf: document.documentElement.scrollWidth - window.innerWidth
    })""")


# ───────────────────────────── A
def sec_A(pg):
    html = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    man = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
    n_new = len(re.findall(r'v=189&b=220', html))
    n_old = len(re.findall(r'v=18[0-8]&b=21[0-9]', html))
    ck(n_new >= 310 and n_old == 0, 'A1 버전 쿼리', '?v=189&b=220 %d곳 · 옛 쿼리 %d' % (n_new, n_old))
    ck('dot-soccer-v189-20261216-1' in sw, 'A2 sw CACHE', 'dot-soccer-v189-20261216-1')
    ck('css/v189.css' in html and 'js/i18n/v189-tags.js' in html and 'css/v189.css' in sw and 'js/i18n/v189-tags.js' in sw,
       'A3 v189 css·사전 (index+sw 프리캐시)', 'css/v189.css · js/i18n/v189-tags.js')
    ck('css/v185.css' in html and 'css/v188.css' in html and 'js/i18n/v187-tags.js' in html and 'js/v188.js' in html,
       'A4 v185 css · v187 사전 · v188 보존', 'v185.css · v187-tags.js · v188.css/js')
    ck('index.html?v=189&b=220' in man, 'A5 manifest start_url', 'index.html?v=189&b=220')
    ck(os.path.exists(os.path.join(REPO, 'assets/al/icons/coins_pile.webp')) and os.path.exists(os.path.join(REPO, 'assets/al/sfx/card_flip.mp3')) and os.path.exists(os.path.join(REPO, 'assets/al/bgm/bgm_lobby_bright.ogg')),
       'A6 v188 al-office 에셋 보존', 'icons · sfx(card_flip) · bgm')
    boot(pg, 'en')
    d = pg.evaluate("()=>({ver: DS.VER, lang: DS.I18N.lang})")
    ck(d['ver']['label'] == 'v189' and str(d['ver']['b']) == '220', 'A7 DS.VER', json.dumps(d['ver'], ensure_ascii=False))
    keys = ['{round} 개방', '첫 경기를 마치면 개방', '두 경기를 마치면 개방', '🎉 2R 해금 — 이적시장 · 스카우팅 · 전술 덱',
            '감독님, 이적시장과 전술 덱이 열렸어요! 선수를 영입하거나 전술 카드를 세팅해 보세요.',
            '감독님, 클럽·유소년·S매치까지 모든 구단 기능이 열렸어요!', '✨ 에이스 발탁!',
            '비서 브리핑 완료 · 자세한 규칙은 [? 가이드]에서 볼 수 있어요']
    i18n = pg.evaluate("""(keys)=>{
      const langs=['en','ja','zh-TW','vi','es','pt'], miss=[];
      for (const L of langs){ const D=DS.I18N.DICT[L]||{}; for (const k of keys){ const v=D[k]; if(!v || /[가-힣]/.test(v)) miss.push(L+':'+k.slice(0,18)); } }
      return miss;
    }""", keys)
    ck(not i18n, 'A8 v189 사전 6개 언어', '누락·한글잔존 %s' % (i18n[:4] or '0'))
    ck(pg.evaluate("()=>DS.I18N.translate('지금은 [마이팀]에서 선수만 확인하고, 바로 [공식전] → [킬오프]만 누르시면 됩니다!') !== ''") , 'A9 번역 엔진 로드', 'en translate 응답')
    ms = pg.evaluate("()=>({m: DS.Match.qaMatchSeconds, v: DS.Match.v189 ? DS.Match.v189() : null})")
    ck(ms['m'] == 140 and ms['v'] and ms['v']['seconds'] == 140, 'A10 MATCH_SECONDS = 140', json.dumps(ms))
    # A11 — HTML 본문(1컷 브리핑·2R/3R 컷·백과사전 140초 줄)이 영어 DOM 번역에서 한글 0
    dom = pg.evaluate("""()=>{
      const bodies = [
        '지금은 <b>[마이팀]</b>에서 선수만 확인하고, 바로 <b>[공식전] → [킥오프]</b>만 누르시면 됩니다! 더 자세한 규칙은 상단 <b>[? 가이드]</b>에 있어요.',
        '좌측 <b>이적시장</b> 탭과 로비의 <b>스카우팅 · 전술 덱</b> 버튼이 열렸어요. 첫 경기에서 아쉬웠던 자리를 채워 보세요!',
        '좌측 <b>클럽 · S매치</b> 탭과 로비의 <b>유소년 아카데미 · 명예의 전당</b>까지 모두 열렸어요. 이제 구단을 마음껏 키워 보세요!',
        '[자동]을 켜 두면 다음 경기도 켜진 채 시작합니다. 배속 <b>×1/×2/×4</b> — ×1·×2 는 무료, ×4 는 30일 감독 패스에서 열립니다(×1에서 90분 = 140초). 직전 경기에서 고른 배속은 다음 경기에 기억됩니다(최초 ×2).'
      ];
      const wrap = document.createElement('div'); document.body.appendChild(wrap);
      const out = [];
      for (const b of bodies) { const d = document.createElement('div'); d.innerHTML = b; wrap.appendChild(d); }
      DS.I18N.apply(wrap);
      for (const d of wrap.children) { out.push({txt:d.innerText, hangul:/[가-힣]/.test(d.innerText)}); }
      wrap.remove(); return out;
    }""")
    ck(len(dom) == 4 and not any(x['hangul'] for x in dom), 'A11 HTML 본문 영어 DOM 번역 한글 0', ' / '.join(x['txt'][:34] for x in dom))


# ───────────────────────────── B
def sec_B(pg):
    bad = []
    for f in ['js/game.js', 'js/match.js', 'js/v188.js', 'js/i18n/v189-tags.js']:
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
    ERRS.clear(); HERR.clear()
    boot(pg, 'ko', admin=False)
    found_to_draft(pg)
    out = draft_and_finish(pg, 'C')
    print('C draft', json.dumps({k: v for k, v in out.items() if k != 'cutTxt'}, ensure_ascii=False)[:600], flush=True)
    ck(out['preAce'] == 0, 'C1 뒤집기 전 에이스 표시 0(미리 노출 없음)', 'ace %s' % out['preAce'])
    ck(out['cards'] == 5 and out['ace'] == 1 and out['badge'] == 1 and '에이스 발탁' in out.get('badgeTxt', ''),
       'C2 에이스 1장 · ✨ 에이스 발탁! 배지', 'on %s · ace %s · badge %s' % (out['cards'], out['ace'], out.get('badgeTxt')))
    snd = out.get('sound') or {}
    ck(bool(snd) and snd.get('played', 0) > out['preSound'] and 'card_flip' in (snd.get('ready') or []),
       'C3 뽑기 효과음 재생(card_flip·victory 디코드)', 'played %s → %s · ready %s' % (out['preSound'], snd.get('played'), snd.get('ready')))
    ck(out['doneDisabled'] is False, 'C4 다섯 장 뒤집으면 [뽑기 끝내기] 즉시 활성', 'disabled %s' % out['doneDisabled'])
    ck(out['firstCut'] and out['cutSteps'] == 1, 'C5 첫 브리핑 = 1컷', 'steps %s · %s' % (out['cutSteps'], (out.get('cutTxt') or '')[:90].replace('\n', ' | ')))
    ck('마이팀' in (out.get('cutTxt') or '') and '킥오프' in (out.get('cutTxt') or ''), 'C5b 1컷 핵심 문구', '마이팀·킥오프')
    finish_first_cut(pg)
    # 재시작해도 1컷이 다시 안 뜨고 로비
    st = lobby_state(pg)
    shot(pg, 'C6-lobby-1R')
    ck(st['stage'] == 1 and all(st['locks'].values()), 'C6 1R 잠금 7종', json.dumps(st['locks']))
    tb = {t['tab']: t for t in st['tabs']}
    ck(not tb['home']['locked'] and not tb['squad']['locked'] and tb['club']['locked'] and tb['shop']['locked'] and tb['smatch']['locked'],
       'C7 좌측 탭 잠금(홈·마이팀 개방 / 클럽·이적시장·S매치 잠금)', ','.join('%s:%s' % (t['tab'], 'L' if t['locked'] else 'O') for t in st['tabs']))
    ck('2R 개방' in tb['shop']['badge'] and '3R 개방' in tb['club']['badge'] and '3R 개방' in tb['smatch']['badge'],
       'C8 탭 배지 2R/3R 개방', '%s / %s / %s' % (tb['shop']['badge'], tb['club']['badge'], tb['smatch']['badge']))
    tiles = st['tiles']
    tl = [t for t in tiles if 'locked' in t['cls']]
    ck(len(tiles) == 4 and len(tl) == 3 and any('2R 개방' in t['badge'] for t in tl) and sum('3R 개방' in t['badge'] for t in tl) == 2,
       'C9 로비 타일 잠금 3장 + 배지', ' / '.join('%s=%s' % (('squad' if 't-squad' in t['cls'] else 'youth' if 't-youth' in t['cls'] else 'record' if 't-record' in t['cls'] else 'market'), t['badge'] or '열림') for t in tiles))
    ck(len(st['mini']) == 2 and all('locked' in m['cls'] and '2R 개방' in m['badge'] for m in st['mini']),
       'C10 스카우팅·전술 덱 잠금(2R 개방)', ' / '.join(m['txt'] for m in st['mini']))
    ck(st['ovf'] <= 0, 'C11 1R 로비 가로 넘침 0', 'overflow %dpx' % st['ovf'])
    # 잠긴 탭 클릭 → 토스트, 화면 유지
    real_click(pg, '[data-act="tab"][data-tab="shop"]')
    pg.wait_for_timeout(260)
    st2 = lobby_state(pg)
    shot(pg, 'C12-lock-tab-toast')
    ck(st2['cur'] == 'home' and st2['toastOn'] and '2R' in st2['toast'] and '이적시장' in st2['toast'],
       'C12 잠긴 이적시장 탭 클릭 → 안내 토스트 · 이동 안 함', 'cur %s · toast %s' % (st2['cur'], st2['toast']))
    # 잠긴 타일 클릭
    real_click(pg, '#screen-home .lb-tile.t-youth')
    pg.wait_for_timeout(260)
    st3 = lobby_state(pg)
    ck(st3['cur'] == 'home' and st3['toastOn'] and '3R' in st3['toast'] and '유소년' in st3['toast'],
       'C13 잠긴 유소년 타일 클릭 → 3R 안내 토스트 · 이동 안 함', 'toast %s' % st3['toast'])
    # 잠긴 스카우팅 미니 버튼
    real_click(pg, '#screen-home .lb-mini button[data-to="home-scout"]')
    pg.wait_for_timeout(260)
    st4 = lobby_state(pg)
    ck(st4['toastOn'] and '2R' in st4['toast'] and '스카우팅' in st4['toast'],
       'C14 잠긴 스카우팅 버튼 → 안내 토스트', st4['toast'])
    # 열린 마이팀 탭은 정상 이동
    real_click(pg, '[data-act="tab"][data-tab="squad"]')
    pg.wait_for_timeout(700)
    ck(pg.evaluate("()=>document.getElementById('screen-squad').classList.contains('on')"), 'C15 마이팀 탭 실클릭 이동', 'screen-squad.on')
    real_click(pg, '[data-act="sqpane"][data-k="deck"]')
    pg.wait_for_timeout(600)
    shot(pg, 'C16-squad-locked-deck')
    deckLocked = pg.evaluate("()=>{const b=document.querySelector('#screen-squad [data-act=\"deck\"]'); return b ? {cls:b.className, lock:!!b.querySelector('.in-lock'), lockTxt:(b.querySelector('.in-lock')||{}).textContent||''} : null;}")
    if deckLocked:
        real_click(pg, '#screen-squad [data-act="deck"]')
        pg.wait_for_timeout(260)
        dt = pg.evaluate("()=>({toast:(document.querySelector('#toast')||{}).innerText||'', modal:!!document.querySelector('#modal.on')})")
        deckLocked['toast'] = dt['toast']; deckLocked['modal'] = dt['modal']
    ck(bool(deckLocked) and 'locked' in deckLocked['cls'] and '2R 개방' in deckLocked.get('lockTxt', '') and '2R' in deckLocked.get('toast', '') and not deckLocked.get('modal'),
       'C16 마이팀 전술 덱 잠금 표시 · 클릭 시 2R 안내', json.dumps(deckLocked, ensure_ascii=False))
    real_click(pg, '[data-act="tab"][data-tab="home"]')
    pg.wait_for_timeout(600)
    # 가이드 시트 — [? 가이드] 유지 + 모두 열기 옵션 존재
    real_click(pg, '[data-act="guidesheet"]')
    pg.wait_for_timeout(400)
    gd = pg.evaluate("()=>({open:!!document.querySelector('#modal.on'), btn:!!document.querySelector('[data-act=\"onboardall\"]'), book:!!document.querySelector('[data-act=\"guidebook\"]')})")
    shot(pg, 'C17-guide')
    close_modals(pg); pg.wait_for_timeout(200)
    ck(gd['open'] and gd['btn'] and gd['book'], 'C17 [? 가이드] 유지 · 📖 백과 · [모두 열기] 옵션', json.dumps(gd))
    # 1R 상태 저장 (E 섹션용)
    pg.context.storage_state(path=STATE_1R)
    ck(not ERRS and not HERR, 'C18 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')


# ───────────────────────────── D1 (1R 경기 → 2R)
def sec_D1(pg):
    ERRS.clear(); HERR.clear()
    boot(pg, 'ko', admin=False)
    found_to_draft(pg)
    out = draft_and_finish(pg, 'D')
    finish_first_cut(pg)
    st = lobby_state(pg)
    ck(st['stage'] == 1, 'D0 새 구단 1R 출발', 'stage %s' % st['stage'])
    shot(pg, 'D0-lobby-1R')
    inmatch = kickoff(pg)
    print('D1 kickoff', inmatch, flush=True)
    ck(inmatch, 'D1-1 1R 공식전 킥오프(실클릭)', 'body.in-match')
    d0 = pg.evaluate("()=>({m: DS.Match.v189(), sel: window.__DS_SPEED_UI, btn: Array.from(document.querySelectorAll('#m-speeds button')).map(function(b){return b.getAttribute('data-v')+':'+b.className;}), saved: localStorage.getItem('dot-soccer-match-speed-v1')})")
    print('D1 start', json.dumps(d0, ensure_ascii=False), flush=True)
    shot(pg, 'D1-match-x2-default')
    ck(d0['m']['seconds'] == 140, 'D1-2 경기 시간 140초', json.dumps(d0['m']))
    ck(d0['m']['speed'] == 2 and d0['sel'] == 2 and '×2' not in '' and any(b.startswith('2:') and 'on' in b for b in d0['btn']),
       'D1-3 최초 시작 배속 = ×2(버튼·엔진·표시)', 'speed %s · ui %s · %s' % (d0['m']['speed'], d0['sel'], d0['btn']))
    # ×1 로 변경 → 저장 확인
    real_click(pg, '#m-speeds [data-act="speed"][data-v="1"]')
    pg.wait_for_timeout(350)
    d1 = pg.evaluate("()=>({m: DS.Match.v189(), sel: window.__DS_SPEED_UI, saved: localStorage.getItem('dot-soccer-match-speed-v1'), btn: Array.from(document.querySelectorAll('#m-speeds button')).map(function(b){return b.getAttribute('data-v')+':'+b.className;})})")
    shot(pg, 'D2-match-x1')
    ck(d1['m']['speed'] == 1 and d1['sel'] == 1 and d1['saved'] == '1' and any(b.startswith('1:') and 'on' in b for b in d1['btn']),
       'D1-4 ×1 클릭 → 엔진 ×1 · 저장 "1"', json.dumps(d1, ensure_ascii=False))
    # 90분 완주 (×1 = 약 140초 + 추가시간·하프타임)
    el = play_to_result(pg, max_loops=420, poll=500)
    print('D1 elapsed at x1', round(el, 1), flush=True)
    shot(pg, 'D3-fulltime')
    ck(el > 118 and el < 205, 'D1-5 ×1 실경기 90분 완주 시간(140초 기준)', '실측 %.1f초' % el)
    after = pg.evaluate("()=>({earned: DS.V189.earned(), stage: DS.V189.saved().stage, cut: DS.V189.cutPending(), report:!!document.querySelector('#modal.on[data-report=\"1\"]')})")
    print('D1 after', json.dumps(after, ensure_ascii=False), flush=True)
    ck(after['earned'] == 2 and after['stage'] == 2 and after['cut'] == 2 and after['report'], 'D1-6 첫 경기 종료 → 2R 해금 대기', json.dumps(after))
    cut = close_report(pg)
    print('D1 cut2', cut.replace('\n', ' | ')[:240], flush=True)
    ck('2R 해금' in cut and '이적시장과 전술 덱이 열렸어요' in cut and '선수를 영입하거나 전술 카드를 세팅' in cut,
       'D1-7 결과서 닫기 → 2R 해금 비서 1컷', cut.replace('\n', ' | ')[:120])
    shot(pg, 'D4-cut-2R')
    real_click(pg, '[data-act="onboardcutok"]')
    pg.wait_for_timeout(900)
    close_modals(pg); pg.wait_for_timeout(300)
    st2 = lobby_state(pg)
    shot(pg, 'D5-lobby-2R')
    ck(st2['stage'] == 2 and not st2['locks']['shop'] and not st2['locks']['scout'] and not st2['locks']['deck']
       and st2['locks']['club'] and st2['locks']['smatch'] and st2['locks']['youth'] and st2['locks']['record'],
       'D1-8 2R 해금 — 이적시장·스카우팅·전술 덱 열림 / 클럽·S매치·유소년 잠김', json.dumps(st2['locks']))
    tb = {t['tab']: t for t in st2['tabs']}
    ck(not tb['shop']['locked'] and tb['club']['locked'] and tb['smatch']['locked'] and '2R 개방' not in tb['shop']['badge'],
       'D1-9 2R 탭 표시(이적시장 열림 · 클럽/S매치 3R 잠금)', 'shop %s club %s smatch %s' % (tb['shop']['badge'] or '열림', tb['club']['badge'], tb['smatch']['badge']))
    ck(st2['ovf'] <= 0 and not st2['banner'], 'D1-10 2R 로비 넘침 0 · 축하 배너 정리', 'ovf %d · banner "%s"' % (st2['ovf'], st2['banner']))
    # 2R 에서 이적시장 탭 실클릭 이동 확인
    real_click(pg, '[data-act="tab"][data-tab="shop"]')
    pg.wait_for_timeout(800)
    shopOn = pg.evaluate("()=>({on:document.getElementById('screen-shop').classList.contains('on'), cur:(document.querySelector('.tabbar button.on')||{}).getAttribute('data-tab')})")
    shot(pg, 'D6-shop-2R')
    ck(shopOn['on'], 'D1-11 2R 이적시장 탭 실클릭 이동', json.dumps(shopOn))
    real_click(pg, '[data-act="tab"][data-tab="home"]')
    pg.wait_for_timeout(500)
    pg.context.storage_state(path=STATE_2R)
    ck(not ERRS and not HERR, 'D1-12 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')


# ───────────────────────────── D2 (2경기 → 3R)
def sec_D2(ctx_is_new, pg, br):
    ERRS.clear(); HERR.clear()
    boot(pg, 'ko', admin=False, clear=False)
    close_modals(pg); pg.wait_for_timeout(200)
    st0 = lobby_state(pg)
    ck(st0['stage'] == 2, 'D2-1 저장된 2R 상태 복원', 'stage %s · saved %s' % (st0['stage'], st0['saved']))
    inmatch = kickoff(pg)
    ck(inmatch, 'D2-2 2경기 킥오프', 'body.in-match')
    d0 = pg.evaluate("()=>({m: DS.Match.v189(), sel: window.__DS_SPEED_UI, saved: localStorage.getItem('dot-soccer-match-speed-v1'), btn: Array.from(document.querySelectorAll('#m-speeds button')).map(function(b){return b.getAttribute('data-v')+':'+b.className;})})")
    print('D2 start', json.dumps(d0, ensure_ascii=False), flush=True)
    shot(pg, 'E1-match2-x1-remembered')
    ck(d0['m']['speed'] == 1 and d0['sel'] == 1 and any(b.startswith('1:') and 'on' in b for b in d0['btn']),
       'D2-3 직전 경기에서 고른 ×1 을 기억해 시작', json.dumps(d0))
    # ×2 로 변경 → 저장 2
    real_click(pg, '#m-speeds [data-act="speed"][data-v="2"]')
    pg.wait_for_timeout(350)
    d1 = pg.evaluate("()=>({m: DS.Match.v189(), sel: window.__DS_SPEED_UI, saved: localStorage.getItem('dot-soccer-match-speed-v1')})")
    ck(d1['m']['speed'] == 2 and d1['sel'] == 2 and d1['saved'] == '2', 'D2-4 ×2 클릭 → 저장 "2"', json.dumps(d1))
    el = play_to_result(pg, max_loops=300, poll=450)
    print('D2 elapsed at x2', round(el, 1), flush=True)
    shot(pg, 'E2-fulltime2')
    ck(el > 56 and el < 115, 'D2-5 ×2 실경기 완주 시간(70초 기준)', '실측 %.1f초' % el)
    after = pg.evaluate("()=>({earned: DS.V189.earned(), stage: DS.V189.saved().stage, cut: DS.V189.cutPending()})")
    ck(after['earned'] == 3 and after['stage'] == 3 and after['cut'] == 3, 'D2-6 두 경기 종료 → 3R 해금 대기', json.dumps(after))
    cut = close_report(pg)
    print('D2 cut3', cut.replace('\n', ' | ')[:240], flush=True)
    ck('3R 해금' in cut and '클럽·유소년·S매치까지 모든 구단 기능이 열렸어요' in cut,
       'D2-7 결과서 닫기 → 3R 해금 비서 1컷', cut.replace('\n', ' | ')[:120])
    shot(pg, 'E3-cut-3R')
    real_click(pg, '[data-act="onboardcutok"]')
    pg.wait_for_timeout(900)
    close_modals(pg); pg.wait_for_timeout(300)
    st3 = lobby_state(pg)
    shot(pg, 'E4-lobby-3R')
    ck(st3['stage'] == 3 and not any(st3['locks'].values()), 'D2-8 3R 전체 개방(잠금 0)', json.dumps(st3['locks']))
    ck(all(not t['locked'] and not t['badge'] for t in st3['tabs']) and all('locked' not in t['cls'] for t in st3['tiles'])
       and all('locked' not in m['cls'] for m in st3['mini']) and not st3['banner'],
       'D2-9 3R 로비 잠금 배지 0 · 배너 정리', 'tabs %s · tiles %s · mini %s' % (sum(t['locked'] for t in st3['tabs']), sum('locked' in t['cls'] for t in st3['tiles']), sum('locked' in m['cls'] for m in st3['mini'])))
    ck(st3['ovf'] <= 0, 'D2-10 3R 로비 가로 넘침 0', 'overflow %dpx' % st3['ovf'])
    # 3R 에서 클럽·S매치 실클릭 이동 확인
    ok = True
    for tab in ['club', 'smatch']:
        real_click(pg, '[data-act="tab"][data-tab="%s"]' % tab)
        pg.wait_for_timeout(600)
        ok = ok and pg.evaluate("()=>document.getElementById('screen-%s').classList.contains('on')" % tab)
    ck(ok, 'D2-11 3R 클럽·S매치 탭 실클릭 이동', 'club · smatch')
    shot(pg, 'E5-club-3R')
    ck(not ERRS and not HERR, 'D2-12 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')


# ───────────────────────────── E
def sec_E(br):
    # ① 관리자 ?admin=1 — 1R 저장 상태에서도 전체 개방
    ERRS.clear(); HERR.clear()
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, storage_state=STATE_1R)
    pg = ctx.new_page()
    pg.on('console', lambda m: (ERRS.append('console.' + m.type + ': ' + m.text) if m.type == 'error' else None))
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)))
    pg.on('response', lambda r: ERRS.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None)
    boot(pg, 'ko', admin=True, clear=False)
    enter_save(pg)
    st = lobby_state(pg)
    shot(pg, 'F1-admin-all')
    ck(st['stage'] == 3 and not any(st['locks'].values()) and all(not t['locked'] for t in st['tabs'])
       and all('locked' not in t['cls'] for t in st['tiles']) and not st['banner'],
       'E1 ?admin=1 전체 개방(1R 세이브에서도)', 'stage %s · locks %s' % (st['stage'], sum(st['locks'].values())))
    ok = True
    for tab in ['shop', 'club', 'smatch']:
        real_click(pg, '[data-act="tab"][data-tab="%s"]' % tab)
        pg.wait_for_timeout(600)
        ok = ok and pg.evaluate("()=>document.getElementById('screen-%s').classList.contains('on')" % tab)
    ck(ok, 'E2 관리자 모드 잠긴 탭 3종 실클릭 이동', 'shop·club·smatch')
    ck(not ERRS, 'E3 관리자 모드 콘솔 0 · 404 0', '; '.join(ERRS[:3]) or '0')
    ctx.close()

    # ② ?unlock=1 (단계 건너뛰기 URL) — 1R 세이브에서 전체 개방
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, storage_state=STATE_1R)
    pg = ctx.new_page()
    boot(pg, 'ko', admin=False, clear=False, unlock=True)
    enter_save(pg)
    st = lobby_state(pg)
    ck(st['stage'] == 3 and not any(st['locks'].values()) and all(not t['locked'] for t in st['tabs']),
       'E4 ?unlock=1 단계 건너뛰기 → 전체 개방', 'stage %s · locks %s' % (st['stage'], sum(st['locks'].values())))
    ctx.close()

    # ③ [? 가이드] [모두 열기] 버튼 — 1R 세이브
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, storage_state=STATE_1R)
    pg = ctx.new_page()
    boot(pg, 'ko', admin=False, clear=False)
    enter_save(pg)
    real_click(pg, '[data-act="guidesheet"]')
    pg.wait_for_timeout(400)
    real_click(pg, '[data-act="onboardall"]')
    pg.wait_for_timeout(600)
    close_modals(pg); pg.wait_for_timeout(300)
    st = lobby_state(pg)
    shot(pg, 'F2-unlock-all-btn')
    ck(st['stage'] == 3 and st['saved']['skip'] is True and not any(st['locks'].values()),
       'E5 [? 가이드] [모두 열기] → 전체 개방', 'stage %s · skip %s' % (st['stage'], st['saved']['skip']))
    ctx.close()

    # ④ 기존 세이브 호환 — onboard 필드 없는 진행 세이브 → 3R 전체 개방·컷 없음
    stj = json.load(open(STATE_1R, encoding='utf-8'))
    for og in stj.get('origins', []):
        for kv in og.get('localStorage', []):
            if kv['name'] == 'dot-soccer-v3-save':
                sv = json.loads(kv['value'])
                sv.pop('onboard', None); sv['round'] = 12; sv['season'] = 1; sv['seasonOver'] = False
                sv.setdefault('totals', {})['matches'] = 12
                kv['value'] = json.dumps(sv, ensure_ascii=False)
    old_state = os.path.join(OUT, 'state-old.json')
    json.dump(stj, open(old_state, 'w', encoding='utf-8'), ensure_ascii=False)
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, storage_state=old_state)
    pg = ctx.new_page()
    boot(pg, 'ko', admin=False, clear=False)
    enter_save(pg)
    st = lobby_state(pg)
    ck(st['stage'] == 3 and not any(st['locks'].values()) and st['cutPending'] == 0 and st['saved'].get('cut') == 3,
       'E6 기존 세이브(onboard 없음·12R) → 전체 개방 · 해금 컷 없음', 'stage %s · cutPending %s · saved %s' % (st['stage'], st['cutPending'], st['saved']))
    ctx.close()

    # ⑤ 영어 로비 잠금 문구 (1R 세이브 + lang=en)
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, storage_state=STATE_1R)
    pg = ctx.new_page()
    boot(pg, 'en', admin=False, clear=False)
    enter_save(pg)
    en = pg.evaluate("""()=>({
      tb:Array.from(document.querySelectorAll('#tabbar button .tb-lock')).map(function(e){return e.textContent;}),
      tiles:Array.from(document.querySelectorAll('#screen-home .lb-lock')).map(function(e){return e.textContent;}),
      mini:Array.from(document.querySelectorAll('#screen-home .lb-mlock')).map(function(e){return e.textContent;}),
      ovf: document.documentElement.scrollWidth - window.innerWidth
    })""")
    shot(pg, 'F3-lobby-en-1R')
    alltxt = ' '.join(en['tb'] + en['tiles'] + en['mini'])
    ck(len(en['tb']) >= 3 and not re.search(r'[가-힣]', alltxt) and en['ovf'] <= 0,
       'E7 영어 로비 잠금 배지 한글 0 · 넘침 0', '%s | %s' % (en['tb'][:3], en['tiles'][:3]))
    real_click(pg, '[data-act="tab"][data-tab="shop"]')
    pg.wait_for_timeout(280)
    toast = pg.evaluate("()=>(document.querySelector('#toast')||{}).innerText||''")
    shot(pg, 'F4-lobby-en-toast')
    ck(bool(toast) and not re.search(r'[가-힣]', toast), 'E8 영어 잠금 토스트 한글 0', toast)
    ctx.close()


def wire(pg):
    pg.on('console', lambda m: (ERRS.append('console.' + m.type + ': ' + m.text) if m.type == 'error' else None))
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)))
    pg.on('response', lambda r: (HERR.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None))


def main():
    want = [s.upper() for s in sys.argv[1:] if s.upper() in ('A', 'B', 'C', 'D1', 'D2', 'E')] or ['A', 'B', 'C', 'D1', 'D2', 'E']
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
        if any(x in want for x in ('A', 'B', 'C', 'D1')):
            ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2)
            pg = ctx.new_page(); wire(pg)
            if 'A' in want:
                print('── A', flush=True)
                try: sec_A(pg)
                except Exception as e: ck(False, 'A 예외', str(e)[:240])
            if 'B' in want:
                print('── B', flush=True)
                try: sec_B(pg)
                except Exception as e: ck(False, 'B 예외', str(e)[:240])
            if 'C' in want:
                print('── C', flush=True)
                try: sec_C(pg)
                except Exception as e: ck(False, 'C 예외', str(e)[:240])
            if 'D1' in want:
                print('── D1', flush=True)
                try: sec_D1(pg)
                except Exception as e: ck(False, 'D1 예외', str(e)[:240])
            ctx.close()
        if 'D2' in want:
            print('── D2', flush=True)
            ctx2 = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, storage_state=STATE_2R)
            pg2 = ctx2.new_page(); wire(pg2)
            try: sec_D2(ctx2, pg2, br)
            except Exception as e: ck(False, 'D2 예외', str(e)[:240])
            ctx2.close()
        if 'E' in want:
            print('── E', flush=True)
            try: sec_E(br)
            except Exception as e: ck(False, 'E 예외', str(e)[:240])
        br.close()
    print('\n=== %d PASS / %d FAIL ===' % (len(PASS), len(FAIL)), flush=True)
    for f in FAIL:
        print('FAIL', f, flush=True)
    sys.exit(1 if FAIL else 0)


main()
