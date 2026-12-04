#!/usr/bin/env python3
"""v82 라이브 스모크 — 배포된 페이지에서 ① 90분 완주 ② 수비 블록 수치 ③ 스크린샷."""
import os, sys, json, time
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu'
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(REPO, 'preview/v82')
src = open(os.path.join(REPO, 'scripts/v82_check.py'), encoding='utf-8').read()
BUILD = src.split('BUILD = r"""')[1].split('"""')[0]
SEED = src.split('SEED = r"""')[1].split('"""')[0]

with sync_playwright() as p:
    br = p.chromium.launch()
    pg = br.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=1, is_mobile=True, has_touch=True)
    errs = []
    pg.on('console', lambda m: errs.append(m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append(str(e)[:240]))
    pg.goto('https://hojin8811-dev.github.io/Dot-soccer/?v=82&b=85&notitle=1', wait_until='load')
    pg.wait_for_timeout(3000)
    pg.evaluate("""() => { localStorage.clear(); DS.game.defaultState();
        const S = DS.game.state(); S.tut = {done:true,step:0,runs:1}; DS.game.save(); DS.game.renderAll(); DS.game.closeModal(); }""")
    pg.wait_for_timeout(400)
    pg.evaluate("() => document.querySelector('#screen-home [data-act=\"kickoff\"]').click()")
    pg.wait_for_timeout(3000)
    pg.evaluate(SEED, 4242)
    pg.evaluate(BUILD, {'hform': '4-4-2', 'htac': 'balanced', 'aform': '4-3-3', 'atac': 'balanced', 'hovr': 62, 'aovr': 62})
    r = pg.evaluate("""() => { const M = DS.Match; if (M.running) { M.stop(); }
        M.start(Object.assign({}, window.__B)); M.speed = 1; M.qaPause(true); M.qaV82Fix(true); M.qaV81(true); M.qaV82(true);
        for (let f = 0; f < 420; f++) { M.qaHoldBall('away', 52, 92); M.qaStep(1); }
        const v = M.v81(); const o = M.qaV82Out(); const mouth = M.v63().pts.ownMouth;
        return { df: v.home.df.map(d => [d.pos, d.d, d.x]), gk: v.home.gk, mouth: mouth, tempo: o.cfg }; }""")
    pg.wait_for_timeout(800)
    pg.screenshot(path=os.path.join(OUT, 'v82-live-block.png'))
    print('live block DF', r['df'], 'GK', r['gk'])
    # 90분 완주
    r2 = pg.evaluate("""() => { const M = DS.Match; if (M.running) { M.stop(); }
        M.start(Object.assign({}, window.__B)); M.speed = 3;
        const r = M.qaSim({ maxMin: 100 });
        return r ? { clock: r.clock, phase: r.phase, h: r.home, a: r.away, shots: r.shots } : null; }""")
    print('live sim', r2)
    print('errs', errs[:5])
    br.close()
