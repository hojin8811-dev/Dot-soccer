#!/usr/bin/env python3
"""v183 라이브 스모크 — 실제 GitHub Pages(hojin8811-dev.github.io/Dot-soccer)에서
844×390 실클릭으로 창단 → 킥오프 → ×2 관전까지 돌리고, v183 엔진·버전·콘솔을 확인한다."""
import os, sys, json
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

BASE = 'https://hojin8811-dev.github.io/Dot-soccer/'
Q = '?v=183&b=214'
OUT = '/workspace/downloads/v183'
os.makedirs(OUT, exist_ok=True)

ERRS, HERR = [], []
with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--disable-dev-shm-usage'])
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: ERRS.append(str(e)[:160]))
    pg.on('console', lambda m: ERRS.append('console:' + m.text[:120]) if m.type == 'error' else None)
    pg.on('response', lambda r: HERR.append('%s %s' % (r.status, r.url)) if r.status >= 400 else None)

    def skip_opening():
        for _ in range(5):
            if pg.evaluate("()=>!!document.querySelector('#op-skip')"):
                pg.evaluate("()=>{const b=document.querySelector('#op-skip'); if(b) b.click();}")
                pg.wait_for_timeout(400)
            else:
                return

    def close_modals():
        for _ in range(6):
            st = pg.evaluate("""()=>{const ids=['modal','m-iap','m-iap-sec'];
              const open=ids.filter(function(id){const e=document.getElementById(id); return !!(e&&e.classList.contains('on'));});
              if(!open.length) return '';const e=document.getElementById(open[open.length-1]);
              const c=e.querySelector('[data-act="closemodal"],[data-iap="close"],.sheet-x'); if(c){c.click(); return 'x';} return 'none';}""")
            if not st:
                return
            pg.wait_for_timeout(250)

    pg.goto(BASE + 'index.html' + Q, wait_until='load')
    pg.wait_for_timeout(2500)
    ver = pg.evaluate("()=>({ver: DS.VER, v183: typeof DS.Match.v183})")
    print('live ver', json.dumps(ver, ensure_ascii=False))
    pg.screenshot(path=os.path.join(OUT, 'live-title.png'))
    # 창단
    try:
        pg.click('#title-start', timeout=8000)
    except Exception:
        pg.evaluate("()=>{const b=document.querySelector('#title-start'); if(b) b.click();}")
    for _ in range(16):
        pg.wait_for_timeout(400)
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"fdcountry\"]')"):
            break
        skip_opening()
        close_modals()
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fdcountry\"].on')||document.querySelector('[data-act=\"fdcountry\"][data-c=\"KR\"]'); if(b) b.click();}")
    pg.wait_for_timeout(900)
    skip_opening()
    for _ in range(10):
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"fddone\"]')"):
            break
        pg.wait_for_timeout(400)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddone\"]'); if(b) b.click();}")
    pg.wait_for_timeout(800)
    for _ in range(10):
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"fdmgrlater\"]')"):
            break
        pg.wait_for_timeout(400)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fdmgrlater\"]'); if(b) b.click();}")
    pg.wait_for_timeout(900)
    for _ in range(8):
        if not pg.evaluate("()=>document.querySelectorAll('[data-act=\"fddflip\"]:not(.on)').length"):
            break
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddflip\"]:not(.on)'); if(b) b.click();}")
        pg.wait_for_timeout(140)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddraftdone\"]'); if(b) b.click();}")
    pg.wait_for_timeout(700)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddcommit\"]'); if(b) b.click();}")
    pg.wait_for_timeout(1800)
    for _ in range(6):
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"sectskip\"],[data-act=\"secskip\"]')"):
            pg.evaluate("()=>{const b=document.querySelector('[data-act=\"sectskip\"],[data-act=\"secskip\"]'); if(b) b.click();}")
            pg.wait_for_timeout(450)
        else:
            break
    close_modals(); skip_opening(); close_modals()
    pg.screenshot(path=os.path.join(OUT, 'live-lobby.png'))
    # 킥오프
    for _ in range(6):
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"kickoff\"]')"):
            break
        pg.wait_for_timeout(400)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"kickoff\"]'); if(b) b.click();}")
    pg.wait_for_timeout(1500)
    for _ in range(6):
        pg.wait_for_timeout(350)
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"tutskip\"]'); if(b) b.click();}")
    pg.evaluate("()=>{const b=document.querySelector('#m-speeds [data-v=\"2\"]'); if(b) b.click();}")
    pg.wait_for_timeout(24000)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"tutskip\"]'); if(b) b.click();}")
    pg.screenshot(path=os.path.join(OUT, 'live-match-x2.png'))
    d = pg.evaluate("()=>{const M=DS.Match; const v=M.v183?M.v183():null; return {ver:DS.VER, clock:M.clock, phase:M.phase, running:!!M.running, v:v};}")
    print('live match', json.dumps({k: (d[k] if k != 'v' else {kk: d['v'][kk] for kk in ('frames', 'rest', 'ov', 'box', 'meet', 'hold', 'lag', 'shot', 'gk', 'say')}) for k in d}, ensure_ascii=False)[:1200])
    print('console errors', len(ERRS), ERRS[:3])
    print('http>=400', len(HERR), HERR[:3])
    br.close()
