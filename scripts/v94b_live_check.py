#!/usr/bin/env python3
"""라이브 실기 확인 — 844×390 · 740×360 에서 ① 로비 겹침 0 ② 컨디션 회복 줄 ③ 비서 보고 하단 버튼 ④ 튜토리얼 9단계"""
import os, sys, time
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu'
from playwright.sync_api import sync_playwright

BASE = 'https://hojin8811-dev.github.io/Dot-soccer/'
Q = '?v=94&b=98'
OUT = '/workspace/ds-v94b/preview/v94b'
os.makedirs(OUT, exist_ok=True)

for (w, h) in [(844, 390), (740, 360)]:
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(viewport={'width': w, 'height': h})
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
        pg.goto(BASE + Q + '&notitle=1&noopening=1', wait_until='load')
        pg.wait_for_timeout(3000)
        pg.evaluate("""() => { const S = DS.game.state(); S.totals.matches = Math.max(3, S.totals.matches||0);
            S.tut = { done: true, step: 0, runs: 1 }; S.secretary.tut.done = true; S.secretary.found = true;
            S.guide = { done: {}, open: false, hidden: true }; S.condition = 58; S.restRound = -1; DS.game.save();
            DS.game.setTab('home'); }""")
        pg.wait_for_timeout(900)
        pg.evaluate("() => { try { if (DS.game.secretary.found.need()) { DS.game.secretary.found.skip(); } } catch (e) {} }")
        pg.evaluate("() => { const m = document.getElementById('m-sec'); if (m) { m.classList.remove('on'); m.innerHTML = ''; } document.body.classList.remove('sec-open'); const md = document.getElementById('modal'); if (md) { md.classList.remove('on'); md.innerHTML = ''; } }")
        pg.wait_for_timeout(500)
        m = pg.evaluate("""() => { const g = s => { const e = document.querySelector(s); if (!e) return null;
            const b = e.getBoundingClientRect(); return { y: Math.round(b.top), bottom: Math.round(b.bottom), h: Math.round(b.height) }; };
            const t = g('.lb-tiles'), mo = g('.lobby-more'), bar = g('.lb-cond');
            return { tiles: t, more: mo, ov: (t && mo) ? Math.round(t.bottom - mo.y) : null, bar: bar,
                     barTxt: bar ? document.querySelector('.lb-cond').textContent.replace(/\\s+/g,' ').trim() : null }; }""")
        print('LIVE %dx%d  tiles=%s more=%s ov=%s cond=%s' % (w, h, m['tiles'], m['more'], m['ov'], m['barTxt']))
        pg.screenshot(path=os.path.join(OUT, 'v94b-live-lobby-%dx%d.png' % (w, h)))
        # 비서 보고(5줄) 하단 버튼
        pg.evaluate("""() => { const S = DS.game.state(); S.condition = 42; S.events = S.events || {}; S.events.pending = 'slump';
            S.v78 = S.v78 || {}; S.v78.story = S.v78.story || {}; S.v78.story.pending = { type: 'offer', club: 'c1', name: '테스트', fee: 12000000 };
            (S.squad||[]).slice(0,2).forEach(p => p.age = 35);
            S.lastReport = S.lastReport || { roundLabel: '1R', awayName: 'X', homeScore: 2, awayScore: 1, goals: [] }; DS.game.save(); }""")
        pg.evaluate("() => DS.game.secretary.brief()")
        pg.wait_for_timeout(700)
        foot = pg.evaluate("""() => { const p = document.querySelector('#m-sec .sec-panel'), f = document.querySelector('#m-sec .sc-foot');
            if (!p || !f) return null; const pb = p.getBoundingClientRect(), fb = f.getBoundingClientRect();
            return { gap: Math.round(pb.bottom - fb.bottom), overView: Math.round(fb.bottom - innerHeight), rows: document.querySelectorAll('#m-sec .sc-row').length,
                     btns: [...document.querySelectorAll('#m-sec .sc-btn')].map(x => x.textContent) }; }""")
        print('   brief %dx%d %s' % (w, h, foot))
        pg.screenshot(path=os.path.join(OUT, 'v94b-live-brief-%dx%d.png' % (w, h)))
        # 튜토리얼 9단계
        pg.evaluate("() => { const m = document.getElementById('m-sec'); if (m) { m.classList.remove('on'); m.innerHTML = ''; } document.body.classList.remove('sec-open'); }")
        pg.evaluate("() => DS.game.secretary.tut(0)")
        pg.wait_for_timeout(600)
        tut = pg.evaluate("""() => { const e = document.querySelector('#m-sec .st-step em'), f = document.querySelector('#m-sec .st-foot'), p = document.querySelector('#m-sec .sec-panel');
            return { step: e ? e.textContent : null, dots: document.querySelectorAll('#m-sec .st-step i').length,
                     gap: (p && f) ? Math.round(p.getBoundingClientRect().bottom - f.getBoundingClientRect().bottom) : null,
                     title: (document.querySelector('#m-sec .st-title')||{}).textContent }; }""")
        print('   tut %dx%d %s' % (w, h, tut))
        pg.screenshot(path=os.path.join(OUT, 'v94b-live-tut-%dx%d.png' % (w, h)))
        print('   pageerrors:', errs)
        b.close()
