#!/usr/bin/env python3
"""v111 검수 — ① 감독 성향 배지 4곳(창단식 감독 카드 · 감독실 히어로/보유/영입 후보)
                    ② 새 구단 창단 완료 후 4컷 오프닝이 (localStorage 에 '봤음'이 남아 있어도) 뜨는지

  python3 scripts/v111_check.py          # 로컬 844×390
  python3 scripts/v111_check.py live     # 라이브 https://hojin8811-dev.github.io/Dot-soccer/?v=111&b=126
"""
import os, sys, json, threading, functools, http.server, socketserver

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/pwbrowsers')
os.environ['LD_LIBRARY_PATH'] = '/workspace/work/.syslibs/root/usr/lib/x86_64-linux-gnu:/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu' + (
    ':' + os.environ['LD_LIBRARY_PATH'] if os.environ.get('LD_LIBRARY_PATH') else '')
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CHROME = os.environ.get('CHROME', '/workspace/work/bin/chrome.sh')
PORT = int(os.environ.get('PORT', '8997'))
LIVE = (len(sys.argv) > 1 and sys.argv[1] == 'live')
BASE = 'https://hojin8811-dev.github.io/Dot-soccer' if LIVE else 'http://127.0.0.1:%d' % PORT
Q = '?v=111&b=126' if LIVE else ''
SHOT = os.path.join(ROOT, 'browser', 'v111')
os.makedirs(SHOT, exist_ok=True)
PASS, FAIL = [], []


def ok(name, cond, detail=''):
    (PASS if cond else FAIL).append(name)
    print(('  PASS ' if cond else '  FAIL ') + name + ((' — ' + str(detail)) if detail != '' else ''))
    return cond


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


if not LIVE:
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(("127.0.0.1", PORT), functools.partial(H, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=CHROME)
    ctx = b.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
    # ★ 예전 버전에서 오프닝을 본 브라우저를 재현 — localStorage 에 '1' 이 이미 있다
    ctx.add_init_script("try{localStorage.setItem('dot-soccer-opening-v1','1');}catch(e){}")
    pg = ctx.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.on('console', lambda m: errs.append('console:' + m.text[:200])
          if (m.type == 'error' and 'Failed to load resource' not in m.text) else None)
    pg.goto(BASE + '/index.html' + Q + ('&' if Q else '?') + 'notitle=1', wait_until='domcontentloaded')
    pg.wait_for_timeout(2600)

    print('\n=== 0. 부팅 ===')
    ok('localStorage[dot-soccer-opening-v1] = 1 (사용자 브라우저 재현)',
       pg.evaluate("()=>localStorage.getItem('dot-soccer-opening-v1')") == '1')
    ok('콘솔 오류 0 (부팅)', len(errs) == 0, errs[:3])

    print('\n=== 1. 창단식 2단계 — 감독 선택 카드 성향 칩 ===')
    pg.evaluate("()=>{try{DS.game.secretary.found.open();}catch(e){}}")
    pg.wait_for_timeout(400)
    if pg.locator('[data-act="fdcountry"]').count() > 0:
        pg.locator('[data-act="fdcountry"]').first.click()
        pg.wait_for_timeout(500)
    pg.click('[data-act="fddone"]')
    pg.wait_for_timeout(700)
    cards = pg.evaluate("()=>document.querySelectorAll('#m-sec .fdm-card').length")
    chips = pg.evaluate("()=>Array.from(document.querySelectorAll('#m-sec .fdm-card .fdm-style .lockchip'))"
                        ".map(e=>e.textContent.trim())")
    ok('감독 카드 3장', cards == 3, cards)
    ok('감독 카드마다 성향 칩', len(chips) == 3, chips)
    ok('칩 색(--lc) 지정', pg.evaluate(
        "()=>Array.from(document.querySelectorAll('#m-sec .fdm-card .lockchip')).every(e=>e.style.getPropertyValue('--lc'))"))
    ok('칩이 카드 밖으로 넘치지 않음', pg.evaluate(
        "()=>Array.from(document.querySelectorAll('#m-sec .fdm-card')).every(c=>{"
        "var ch=c.querySelector('.lockchip'); if(!ch) return false;"
        "var a=c.getBoundingClientRect(), r=ch.getBoundingClientRect();"
        "return r.right<=a.right+0.6 && r.left>=a.left-0.6 && r.width>10;})"))
    pg.screenshot(path=os.path.join(SHOT, 'v111-founding-mgr-cards.png'))

    print('\n=== 2. 창단 완료 → 4컷 오프닝(force) ===')
    pg.click('#m-sec .fdm-card')
    pg.wait_for_timeout(600)
    pg.evaluate("()=>{document.querySelectorAll('[data-act=\"fddflip\"]').forEach(function(e){e.click();});}")
    pg.wait_for_timeout(400)
    pg.click('#fdd-done')
    pg.wait_for_timeout(1500)
    state = pg.evaluate("()=>window.__DS_OPENING_STATE")
    ok('창단 완료 직후 오프닝이 떴다', str(state).startswith('shown'), state)
    ok('#opening.on 클래스', pg.evaluate("()=>!!document.querySelector('#opening.on')"))
    ok('4장 중 1장 표시', pg.evaluate("()=>document.getElementById('op-step').textContent") == '1 / 4',
       pg.evaluate("()=>document.getElementById('op-step')&&document.getElementById('op-step').textContent"))
    ok('이미지 로드됨', pg.evaluate(
        "()=>{var a=document.getElementById('op-art'); return !!a && a.complete && a.naturalWidth>0;}"))
    pg.screenshot(path=os.path.join(SHOT, 'v111-opening-after-founding.png'))
    for i in range(3):
        pg.click('#op-next')
        pg.wait_for_timeout(320)
    ok('마지막 장 버튼 = 시작하기', pg.evaluate("()=>document.getElementById('op-next').textContent") == '시작하기')
    pg.screenshot(path=os.path.join(SHOT, 'v111-opening-cut4.png'))
    pg.click('#op-next')
    pg.wait_for_timeout(400)
    ok('닫힘', pg.evaluate("()=>window.__DS_OPENING_STATE") == 'hidden')
    ok('opClose 후 세이브 openingSeen = true', pg.evaluate("()=>!!DS.game.state().openingSeen"))

    print('\n=== 3. 감독실 성향 칩 (히어로 · 보유 · 영입 후보) ===')
    pg.evaluate("()=>{try{closeModal();}catch(e){}"
                "; var b=document.querySelector('#m-sec [data-act=\"fdbrief\"]'); if(b) b.click();}")
    pg.wait_for_timeout(700)
    pg.evaluate("()=>{var s=document.querySelector('#m-sec [data-act=\"sectskip\"]'); if(s) s.click();}")
    pg.wait_for_timeout(600)
    pg.evaluate("()=>{var m=document.getElementById('m-sec'); if(m){m.classList.remove('on'); m.innerHTML='';}}")
    pg.wait_for_timeout(200)
    pg.evaluate("()=>{try{closeModal();}catch(e){}; var t=document.querySelector('[data-act=\"tab\"][data-tab=\"club\"]'); if(t) t.click();}")
    pg.wait_for_timeout(800)
    ok('클럽 탭에 감독실 입구', pg.evaluate("()=>document.querySelectorAll('[data-act=\"mgrmodal\"]').length") >= 1)
    pg.evaluate("()=>{var e=document.querySelector('[data-act=\"mgrmodal\"]'); if(e) e.click();}")
    pg.wait_for_timeout(900)
    hero = pg.evaluate("()=>{var e=document.querySelector('.mhero .lockchip'); return e?e.textContent.trim():'';}")
    own = pg.evaluate("()=>Array.from(document.querySelectorAll('.mlist .mrow .lockchip')).map(e=>e.textContent.trim())")
    cand = pg.evaluate("()=>Array.from(document.querySelectorAll('.mcard .lockchip')).map(e=>e.textContent.trim())")
    ok('감독실 히어로 칩', bool(hero), hero)
    ok('보유 감독 목록 칩', len(own) >= 1, own)
    ok('영입 후보 칩', len(cand) >= 1, cand)
    ok('세 칩 모두 --lc 색', pg.evaluate(
        "()=>Array.from(document.querySelectorAll('.mhero .lockchip,.mlist .mrow .lockchip,.mcard .lockchip'))"
        ".every(e=>e.style.getPropertyValue('--lc'))"))
    pg.screenshot(path=os.path.join(SHOT, 'v111-manager-room.png'))
    pg.evaluate("()=>{var s=document.querySelector('#modal .sheet'); if(s) s.scrollTop=260;}")
    pg.wait_for_timeout(300)
    pg.screenshot(path=os.path.join(SHOT, 'v111-manager-room-full.png'))

    print('\n=== 4. 기존 세이브로 재입장 — 오프닝은 다시 뜨지 않는다 ===')
    pg.evaluate("()=>{try{closeModal();}catch(e){}}")
    pg.reload(wait_until='domcontentloaded')
    pg.wait_for_timeout(3000)
    ok('재입장 시 오프닝 안 뜸(자동)', pg.evaluate("()=>window.__DS_OPENING_STATE") in ('hidden', None),
       pg.evaluate("()=>window.__DS_OPENING_STATE"))
    ok('가이드 [오프닝 다시 보기] 수동 재생', pg.evaluate("()=>{try{return DS.game.v92Opening.show();}catch(e){return 'ERR '+e;}}") is True)
    pg.wait_for_timeout(300)
    ok('다시 보기 실제 표시', str(pg.evaluate("()=>window.__DS_OPENING_STATE")).startswith('shown'))
    pg.evaluate("()=>{try{window.__DS_OPENING_HIDE();}catch(e){}}")
    pg.wait_for_timeout(200)

    print('\n=== 5. ?noopening=1 자동화 차단 (force 에서도) ===')
    pg2 = ctx.new_page()
    pg2.goto(BASE + '/index.html' + Q + ('&' if Q else '?') + 'notitle=1&noopening=1', wait_until='domcontentloaded')
    pg2.wait_for_timeout(2400)
    pg2.evaluate("()=>{try{DS.game.secretary.found.open();}catch(e){}}")
    pg2.wait_for_timeout(300)
    pg2.evaluate("()=>{try{DS.game.secretary.found.skip();}catch(e){}}")
    pg2.wait_for_timeout(1600)
    ok('noopening=1 이면 force 도 막힘', str(pg2.evaluate("()=>window.__DS_OPENING_STATE")) in ('hidden', 'None'),
       pg2.evaluate("()=>window.__DS_OPENING_STATE"))

    print('\n=== 6. 오류 ===')
    ok('콘솔/page 오류 0', len(errs) == 0, errs[:3])
    b.close()

print('\n결과: PASS %d / FAIL %d' % (len(PASS), len(FAIL)))
if FAIL:
    print('실패:', FAIL)
    sys.exit(1)
