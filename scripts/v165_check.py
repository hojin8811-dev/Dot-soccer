"""v165 로컬 검증 — 844×390 실클릭(사용자가 누르는 버튼/모달만) + 390×844 + 신규 자산 100장(전신·head 200장) 200 확인."""
import os, functools, http.server, socketserver, threading, json, sys
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/localdeb/root/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = '/workspace/ds-v165-work/repo'
PORT = 9585
OUT = '/workspace/ds-v165-work/shots'
os.makedirs(OUT, exist_ok=True)
ERRS = []
IDS = [int(l.strip()[1:]) for l in open('/workspace/downloads/v165/batch6_list.txt') if l.strip()]


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = 'http://127.0.0.1:%d/index.html?v=165&b=193' % PORT
ok_all = True

with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-sandbox'])
    pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2)
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:200]))
    pg.on('console', lambda m: ERRS.append('console.error: ' + m.text[:200]) if m.type == 'error' else None)
    pg.on('response', lambda r: ERRS.append('HTTP %d: %s' % (r.status, r.url)) if r.status >= 400 else None)
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(800)
    pg.evaluate("""(b)=>{localStorage.clear(); const o=JSON.parse(b); Object.keys(o).forEach(k=>localStorage.setItem(k,o[k]));}""",
                open('/workspace/ds-v151/v151d-save.json', encoding='utf-8').read())
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(2800)
    # 타이틀 [게임 시작] — 실제 마우스 클릭
    try:
        pg.click('#title-start', timeout=6000)
    except Exception as e:
        print('title-start click failed:', str(e)[:120])
    pg.wait_for_timeout(2000)
    pg.screenshot(path=OUT + '/v165-01-home.png')
    # 세이브 로드 → 창단 안내(m-sec) 오버레이: 카드 바깥(스크림)을 눌러 닫는다(사용자 동작)
    sec_on = pg.evaluate("""()=>{const e=document.getElementById('m-sec'); return !!e&&String(e.className).indexOf('on')>=0;}""")
    print('overlay shown:', sec_on)
    if sec_on:
        pg.screenshot(path=OUT + '/v165-01b-overlay.png')
        for pt in ((830, 10), (700, 380), (20, 380)):
            pg.mouse.click(*pt)
            pg.wait_for_timeout(700)
            if 'on' not in pg.evaluate("document.getElementById('m-sec')?.className || ''"):
                print('overlay closed by click', pt)
                break
        if 'on' in pg.evaluate("document.getElementById('m-sec')?.className || ''"):
            pg.keyboard.press('Escape')
            pg.wait_for_timeout(700)
        pg.screenshot(path=OUT + '/v165-01c-closed.png')
    print('lang now', pg.evaluate("document.getElementById('langbtn')?.textContent || document.querySelector('[data-act=\"lang\"]')?.textContent"))
    # 뜬 모달/안내 닫기(사용자가 누르는 닫기 버튼)
    for _ in range(6):
        st = pg.evaluate("""()=>['modal'].filter(id=>{const e=document.getElementById(id); return e&&String(e.className).indexOf('on')>=0;})""")
        if not st:
            break
        closed = False
        for sel in ('#modal [data-act="closemodal"]', '#modal [data-act="close"]', '#modal .close'):
            try:
                if pg.locator(sel).count():
                    pg.locator(sel).first.click(timeout=2500)
                    closed = True
                    break
            except Exception:
                pass
        if not closed:
            break
        pg.wait_for_timeout(600)
    # 마이팀 탭
    pg.locator('[data-act="tab"][data-tab="squad"]').first.click(timeout=6000)
    pg.wait_for_timeout(2400)
    pg.screenshot(path=OUT + '/v165-02-squad.png')
    info = pg.evaluate("""()=>{
      const out=[];
      document.querySelectorAll('img').forEach(im=>{ if(im.src.indexOf('portraits')>=0 && im.getBoundingClientRect().width>0)
        out.push({src:im.src.split('/portraits/')[1], w:Math.round(im.getBoundingClientRect().width), nat:im.naturalWidth+'x'+im.naturalHeight, ok:im.complete&&im.naturalWidth>0}); });
      return out;}""")
    loaded = [i for i in info if i['ok']]
    print('portrait imgs:', len(info), 'loaded:', len(loaded))
    print(json.dumps(info[:6], ensure_ascii=False))
    if len(loaded) < len(info):
        ok_all = False
        print('NOT LOADED', [i for i in info if not i['ok']])
    # 선수 상세 — 첫 선수 카드 클릭
    try:
        heads = pg.locator('img[src*="/portraits/head/"]')
        heads.first.click(timeout=4000)
    except Exception as e:
        print('head click failed:', str(e)[:120])
    pg.wait_for_timeout(1600)
    pg.screenshot(path=OUT + '/v165-03-pinfo.png')
    # 닫고 이적시장·클럽 탭 — 사용자가 누르는 [닫기 ×]
    for sel in ('#modal [data-act="closemodal"]', '#modal button:has-text("닫기")', '#modal [data-act="close"]', '[data-act="close"]'):
        try:
            if pg.locator(sel).count():
                pg.locator(sel).first.click(timeout=2000)
                break
        except Exception:
            pass
    pg.wait_for_timeout(700)
    for tab in ('club', 'smatch'):
        try:
            pg.locator('[data-act="tab"][data-tab="%s"]' % tab).first.click(timeout=5000)
            pg.wait_for_timeout(2300)
            pg.screenshot(path=OUT + '/v165-04-%s.png' % tab)
        except Exception as e:
            print(tab, 'tab click failed:', str(e)[:120])
    # 이적시장 화면(선수 카드 다수 = 새 초상화 확인용) — 홈 탭으로 돌아가 건물 클릭
    try:
        pg.locator('[data-act="tab"][data-tab="home"]').first.click(timeout=5000)
        pg.wait_for_timeout(1600)
        pg.locator('[data-act="lobbygo"]', has_text='이적시장').first.click(timeout=5000)
        pg.wait_for_timeout(2500)
        pg.screenshot(path=OUT + '/v165-04-transfer.png')
        ids = pg.evaluate("""()=>[...document.querySelectorAll('img')].filter(i=>i.src.includes('/portraits/')).map(i=>i.src.split('/portraits/')[1])""")
        print('transfer portraits:', json.dumps(ids[:12], ensure_ascii=False), 'count', len(ids))
    except Exception as e:
        print('transfer open failed:', str(e)[:120])
    imgs2 = pg.evaluate("""()=>{const o=[];document.querySelectorAll('img').forEach(im=>{const r=im.getBoundingClientRect(); if(im.src.indexOf('portraits')>=0&&r.width>0) o.push(im.src.split('/portraits/')[1]);});return o;}""")
    print('portraits now:', json.dumps(imgs2, ensure_ascii=False)[:600])
    print('ver', pg.evaluate("""document.querySelector('script[src*="data.js"]')?.getAttribute('src')"""))
    print('cache', pg.evaluate("""async()=>{const ks=await caches.keys(); return ks;}"""))
    # 신규 자산 102장(전신·head) HTTP 200
    bad = []
    for n in IDS:
        for sub in ('', 'head/'):
            r = pg.request.get('http://127.0.0.1:%d/assets/portraits/%sp%d.png' % (PORT, sub, n))
            if r.status != 200:
                bad.append((sub + 'p%d' % n, r.status))
    print('asset 404/err:', bad if bad else 'none (100×2=200 OK)')
    if bad:
        ok_all = False
    # 세로형 390×844
    pg2 = b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2)
    pg2.on('pageerror', lambda e: ERRS.append('pageerror2: ' + str(e)[:200]))
    pg2.on('response', lambda r: ERRS.append('HTTP2 %d: %s' % (r.status, r.url)) if r.status >= 400 else None)
    pg2.goto(URL, wait_until='load')
    pg2.wait_for_timeout(2500)
    pg2.screenshot(path=OUT + '/v165-05-tall.png')
    print('ERRS', json.dumps(ERRS[:12], ensure_ascii=False))
    b.close()
srv.shutdown()
print('RESULT', 'PASS' if ok_all and not ERRS else 'CHECK')
