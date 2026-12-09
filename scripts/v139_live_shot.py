#!/usr/bin/env python3
"""v139 라이브 스모크 — 라이브 페이지에서 오픈 선물 시트·버전 확인 + 캡처."""
import os, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs-chromium')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(REPO, 'preview', 'v139')
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/'
Q = '?v=139&b=154&notitle=1&noopening=1'

with sync_playwright() as p:
    br = p.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu'])
    pg = br.new_page(viewport={'width': 844, 'height': 390})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
    pg.goto(BASE + Q, wait_until='load')
    pg.wait_for_timeout(3000)
    pg.evaluate("""() => { localStorage.clear(); localStorage.setItem('dot-soccer-lang', 'ko');
        try { DS.I18N.setLang('ko'); } catch (e) {}
        DS.game.defaultState(); const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 };
        try { S.secretary.state().found = true; } catch (e) {}
        S.money = 90000; DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
        ['title-splash', 'opening', 'm-sec'].forEach(id => { const e = document.getElementById(id); if (e) { e.className = ''; e.style.display = 'none'; } }); }""")
    pg.wait_for_timeout(400)
    info = pg.evaluate("""() => ({ ver: (DS.VERSION || DS.game.version || ''), cands: DS.V135.cands,
        spec: DS.V135.spec, boost: DS.V106.div2Boost, title: document.title.slice(0, 60) })""")
    print('live info:', info, flush=True)
    pg.evaluate("() => DS.V135.open(true)")
    pg.wait_for_timeout(600)
    d = pg.evaluate("""() => { const m = document.getElementById('modal');
        return { on: m.className.indexOf('on') >= 0, title: m.querySelector('.sheet-head b').innerText,
          pos: Array.from(document.querySelectorAll('.v135-pos')).map(x => x.textContent),
          imgs: Array.from(document.querySelectorAll('.v135-ph img')).map(i => i.naturalWidth),
          spec: m.querySelector('#v135-spec').innerText.replace(/\\n/g, ' · ') }; }""")
    print('live sheet:', d, flush=True)
    pg.screenshot(path=os.path.join(OUT, 'live-v139-gift-844x390.png'))
    print('ERRS', errs[:3])
    br.close()
