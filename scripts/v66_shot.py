#!/usr/bin/env python3
"""v66 — 경기 화면 캡처(킥오프·52분·전체뷰·844×360) · 경기장/토큰 크기 계측."""
import json, os, subprocess, sys, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                      '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = '/workspace/ds-v66'
PORT = 9912
OUT = os.path.join(ROOT, 'preview/v66')
os.makedirs(OUT, exist_ok=True)
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.2)
errs = []


def shot_pitch(pg, name):
    pg.evaluate("""() => { try { DS.game.closeModal(); } catch (e) {}
      const o = document.getElementById('m-overlay'); if (o) { o.style.display = 'none'; }
      const c = document.getElementById('m-cutin'); if (c) { c.style.display = 'none'; }
      const w = document.getElementById('m-wcut'); if (w) { w.style.display = 'none'; }
      DS.Match.qaPause(true); }""")
    time.sleep(0.7)
    pg.screenshot(path=f'{OUT}/{name}.png')
    pg.evaluate("() => DS.Match.qaPause(false)")


try:
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, has_touch=True)
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)))
        pg.on('console', lambda m: errs.append('console:' + m.text) if m.type == 'error' else None)
        pg.goto(f'http://127.0.0.1:{PORT}/index.html?v=66&b=69', wait_until='networkidle')
        pg.evaluate("() => { try { DS.Match.setCutin(false); } catch (e) {} }")
        time.sleep(0.9)
        pg.evaluate("""() => { localStorage.clear(); DS.game.closeModal(); DS.game.defaultState();
           const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 }; S.condition = 92; S.morale = 70;
           DS.game.save(); DS.game.renderAll(); DS.game.closeModal(); }""")
        pg.evaluate("""() => { const b = document.querySelector('#screen-home [data-act="kickoff"]'); if (b) { b.click(); } }""")
        time.sleep(2.2)
        shot_pitch(pg, 'v66-kickoff-844x390')
        pg.evaluate("() => DS.Match.qaSim({ maxMin: 52 })")
        shot_pitch(pg, 'v66-play-52min-844x390')
        print('mid', json.dumps(pg.evaluate("""() => { const v = DS.Match.v66();
            return { size: v.size, cam: v.cam, zone: v.zoneDec, cut: v.cut, cross: v.cross, cutin: v.cutin,
                     crossShot: v.crossShot, foot: v.foot, minW: v.minShotWide, logN: v.logN }; }"""),
            ensure_ascii=False))
        pg.evaluate("() => { const b = document.getElementById('m-view'); if (b) { b.click(); } }")
        time.sleep(0.8)
        shot_pitch(pg, 'v66-fullview-844x390')
        print('full', pg.evaluate("() => DS.Match.v66().size"))
        pg.evaluate("() => { const b = document.getElementById('m-view'); if (b) { b.click(); } }")
        pg.set_viewport_size({'width': 844, 'height': 360})
        time.sleep(0.7)
        shot_pitch(pg, 'v66-844x360')
        print('360', pg.evaluate("() => DS.Match.v66().size"))
        print('errs', errs[:5])
        br.close()
finally:
    srv.terminate()
