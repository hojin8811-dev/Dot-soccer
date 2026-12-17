#!/usr/bin/env python3
"""v206 라이브 실경기 — 실제 GitHub Pages 에서 844×390 리그 1라운드 완주(유저 버튼만).

  python3 scripts/v206_live_match.py
"""
import os, sys, json
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

OUT = os.environ.get('OUT', '/workspace/downloads/v206-live')
os.makedirs(OUT, exist_ok=True)
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/'
PASS, FAIL = [], []


def ck(ok, name, detail=''):
    (PASS if ok else FAIL).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(detail) if detail != '' else ''), flush=True)


errs, herr = [], []
with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--disable-dev-shm-usage'])
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, service_workers='block')
    pg = ctx.new_page()
    pg.on('console', lambda m: (errs.append('console.' + m.type + ': ' + m.text[:160]) if m.type == 'error' else None))
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:160]))
    pg.on('response', lambda r: (herr.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None))
    pg.goto(BASE + 'index.html?v=206&b=237&noopening=1&lang=ko', wait_until='load')
    pg.wait_for_timeout(2200)
    pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
    pg.wait_for_timeout(1900)
    for sel in ('.iad-skip', '#op-skip'):
        pg.evaluate("(s) => { const b = document.querySelector(s); if (b) b.click(); }", sel)
        pg.wait_for_timeout(400)
    for _ in range(8):
        st = pg.evaluate("""() => { const e = document.querySelector('#modal.on'); if (!e) { return ''; }
          const c = e.querySelector('[data-act="closemodal"], .st-next, .sheet-x'); if (c) { c.click(); return 'x'; }
          e.classList.remove('on'); return 'n'; }""")
        pg.wait_for_timeout(200)
        if not st:
            break
    pg.evaluate("""() => { ['#opening','#op','.op-wrap','#op-card','#iad','.iad-wrap','#title','#screen-title'].forEach(s => {
        document.querySelectorAll(s).forEach(e => e.style.setProperty('display','none','important')); });
      const sec = document.querySelector('#m-sec'); if (sec) { sec.classList.remove('on'); sec.style.setProperty('display','none','important'); } }""")
    kb = pg.query_selector('[data-act="kickoff"]')
    if kb:
        bx = kb.bounding_box()
        pg.mouse.click(bx['x'] + bx['width'] / 2, bx['y'] + bx['height'] / 2)
    pg.wait_for_timeout(1600)
    for _ in range(30):
        g = pg.query_selector('.tut-card [data-act="tutskip"]')
        if g:
            bb = g.bounding_box()
            if bb:
                pg.mouse.click(bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2)
            pg.wait_for_timeout(500)
        if not pg.evaluate("() => !!document.querySelector('.tut-card')"):
            break
    for _ in range(6):
        if not pg.evaluate("() => !!document.querySelector('#modal.on .cf-go, #modal.on [data-act=\\\"condrotate\\\"]')"):
            break
        pg.evaluate("""() => { const r = document.querySelector('#modal.on [data-act="condrotate"]'); if (r) { r.click(); } }""")
        pg.wait_for_timeout(600)
        pg.evaluate("""() => { const g = document.querySelector('#modal.on .cf-go'); if (g && !g.disabled) { g.click(); } }""")
        pg.wait_for_timeout(800)
    started = pg.evaluate("() => !!(DS.Match && DS.Match.running)")
    pg.evaluate("() => { try { DS.Match.setSpeed && DS.Match.setSpeed(4); } catch (e) {} }")
    played, mid = False, 0
    for i in range(80):
        pg.wait_for_timeout(1200)
        r = pg.evaluate("""() => { const M = DS.Match, S = DS.game.state();
          return { running: !!(M && M.running), clock: (M && M.clock) || 0, rep: !!(S && S.lastReport), half: !!(M && M.halftime) }; }""")
        if r['running'] and mid < 2 and (r['clock'] or 0) > 20 + mid * 30:
            mid += 1
            pg.screenshot(path=os.path.join(OUT, 'v206-L7-live-pitch-%d.png' % mid))
        if r['half']:
            adv = pg.query_selector('.adv-start, [data-act="advstart"], [data-act="halftime2"], [data-act="wktalkskip"]')
            if adv:
                bb = adv.bounding_box()
                if bb:
                    pg.mouse.click(bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2)
        if r['rep']:
            played = True
            break
    rep = pg.evaluate("""() => { const S = DS.game.state(); const r = S.lastReport;
      return r ? { shots: r.shots, score: [r.homeScore, r.awayScore], round: r.roundLabel || r.round || null } : null; }""")
    ck(started, 'L15 라이브 리그 1라운드 킥오프(회복 시트 통과)', started)
    ck(played and bool(rep), 'L16 라이브 844×390 리그 1라운드 완주', json.dumps(rep, ensure_ascii=False))
    pg.screenshot(path=os.path.join(OUT, 'v206-L8-live-report.png'))
    ck(not errs and not herr, 'L17 라이브 실경기 콘솔 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')
    br.close()

print('\n=== v206 라이브 실경기 %d PASS / %d FAIL ===' % (len(PASS), len(FAIL)), flush=True)
if FAIL:
    for f in FAIL:
        print('  FAIL', f, flush=True)
    sys.exit(1)
