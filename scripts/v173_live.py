#!/usr/bin/env python3
"""v170 라이브 검수 — 실제 GitHub Pages 에서 새 구단(보급형 3장) · 해금 · 드링크 버프 · 콘솔 오류 0."""
import os, json
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/localdeb/root/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

LIVE = 'https://hojin8811-dev.github.io/Dot-soccer/'
OUT = '/workspace/downloads/v173'
os.makedirs(OUT, exist_ok=True)
ERRS, HERR = [], []


def dismiss(pg, n=10):
    for _ in range(n):
        acted = False
        for sel in ['[data-act="fdbrief"]', '[data-act="sectskip"]', '[data-act="advstart"]', '#m-sec .sc-x',
                    '#modal [data-act="wktalkskip"]', '#modal [data-act="closemodal"]', '#modal .x', '#op-skip']:
            el = pg.query_selector(sel)
            if el and el.is_visible():
                try:
                    el.click(timeout=1500)
                    acted = True
                    pg.wait_for_timeout(350)
                except Exception:
                    pass
        if not acted:
            break


with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:200]))
    pg.on('console', lambda m: ERRS.append('console: ' + m.text[:160]) if m.type == 'error' else None)
    pg.on('response', lambda r: HERR.append('%s %s' % (r.status, r.url)) if r.status >= 400 else None)
    pg.goto(LIVE + 'index.html?v=173&b=204&noopening=1', wait_until='load')
    pg.wait_for_timeout(4000)
    print('LIVE title', pg.evaluate("()=>window.__DS_TITLE_STATE"))
    pg.screenshot(path=OUT + '/v173-19-live-title.png')
    if pg.query_selector('#title-start'):
        pg.click('#title-start')
        pg.wait_for_timeout(2400)
    dismiss(pg)
    # 창단식 — 유저가 누르는 버튼만으로(국가 → 구단명 → 감독 → 신인 5장 → 확정)
    if pg.query_selector('[data-act="fdcountry"][data-c="KR"]'):
        pg.click('[data-act="fdcountry"][data-c="KR"]', timeout=5000)
        pg.wait_for_timeout(1200)
        dismiss(pg)
    if pg.query_selector('#fdw-name'):
        pg.fill('#fdw-name', '라이브 FC')
        pg.click('[data-act="fddone"]', timeout=5000)
        pg.wait_for_timeout(1200)
        dismiss(pg)
    if pg.query_selector('.fdm-card'):
        pg.click('.fdm-card', timeout=5000)
        pg.wait_for_timeout(1400)
        dismiss(pg)
    for i in range(5):
        el = pg.query_selector('[data-act="fddflip"][data-i="%d"]' % i)
        if el:
            el.click(timeout=3000)
            pg.wait_for_timeout(240)
    if pg.query_selector('#fdd-done'):
        pg.click('#fdd-done', timeout=5000)
        pg.wait_for_timeout(1200)
        dismiss(pg)
    if pg.query_selector('[data-act="fddcommit"]'):
        pg.click('[data-act="fddcommit"]', timeout=5000)
        pg.wait_for_timeout(1600)
    dismiss(pg)
    st = pg.evaluate("()=>{const s=DS.game.state(); return {money:s.money, deck:s.deck, owned:DS.game.cards.owned(), total:DS.game.cards.total(), price:DS.game.cards.price(), locked:DS.game.cards.locked().length};}")
    print('LIVE newclub', json.dumps(st, ensure_ascii=False))
    pg.screenshot(path=OUT + '/v173-20-live-lobby.png')
    for el in pg.query_selector_all('[data-act="deck"]'):
        if el.is_visible():
            el.click()
            break
    pg.wait_for_timeout(900)
    t = pg.evaluate("()=>{const m=document.getElementById('modal'); return (m&&m.className.indexOf('on')>=0)?m.innerText.replace(/\\s+/g,' '):'';}")
    print('LIVE deck', t[:260])
    print('LIVE lockrows', pg.evaluate("()=>document.querySelectorAll('#modal .deckrow.lock').length"))
    pg.screenshot(path=OUT + '/v173-21-live-deck.png')
    # 첫 해금 6,000 (금화 7,200 → 1,200)
    for el in pg.query_selector_all('#modal .deckrow.lock .dunlock[data-k="gegen"]'):
        el.click()
        break
    pg.wait_for_timeout(900)
    st2 = pg.evaluate("()=>({money:DS.game.state().money, owned:DS.game.cards.owned(), price:DS.game.cards.price(), cards:DS.game.state().cards})")
    print('LIVE unlock', json.dumps(st2, ensure_ascii=False))
    pg.screenshot(path=OUT + '/v173-22-live-unlock.png')
    print('ERRS', ERRS[:6])
    print('HERR', [x for x in HERR if 'favicon' not in x][:6])
    ctx.close()
    b.close()
