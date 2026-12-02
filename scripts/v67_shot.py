#!/usr/bin/env python3
"""v67 — 경기 화면 캡처: 일반 중계뷰 · 수비라인 A/B(상한 on/off, 전체뷰) · 844×360."""
import json, os, subprocess, sys, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                      '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = '/workspace/ds-v67'
PORT = int(os.environ.get('PORT', '8710'))
OUT = os.path.join(ROOT, 'preview/v67')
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
      const bn = document.getElementById('m-banner'); if (bn) { bn.style.display = 'none'; }
      const tip = document.getElementById('m-tip'); if (tip) { tip.style.display = 'none'; }
      const tc = document.querySelectorAll('.tac-call, .m-hint, .callout'); tc.forEach((e) => { e.style.display = 'none'; });
      DS.Match.qaPause(true); }""")
    time.sleep(0.7)
    pg.screenshot(path=f'{OUT}/{name}.png')
    pg.evaluate("() => DS.Match.qaPause(false)")


def fresh(pg):
    pg.evaluate("""() => { localStorage.clear(); DS.game.closeModal(); if (DS.Match.running) { DS.Match.stop(); }
       DS.game.defaultState(); const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 };
       S.condition = 92; S.morale = 70; DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
       try { DS.Match.setCutin(false); } catch (e) {} }""")


def kickoff(pg):
    pg.evaluate("() => { const b = document.querySelector('#screen-home [data-act=\"kickoff\"]'); if (b) { b.click(); } }")
    time.sleep(2.2)


try:
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, has_touch=True)
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)))
        pg.on('console', lambda m: errs.append('console:' + m.text) if m.type == 'error' else None)
        pg.goto(f'http://127.0.0.1:{PORT}/index.html?v=67&b=70', wait_until='networkidle')
        time.sleep(0.9)
        fresh(pg)
        kickoff(pg)
        shot_pitch(pg, 'v67-kickoff-844x390')
        pg.evaluate("() => DS.Match.qaSim({ maxMin: 30 })")
        shot_pitch(pg, 'v67-play-30min-844x390')
        pg.evaluate("() => DS.Match.qaSim({ maxMin: 55 })")
        shot_pitch(pg, 'v67-play-55min-844x390')
        print('mid', json.dumps(pg.evaluate("""() => { const v = DS.Match.v67(); const s = DS.Match.v52();
            return { blk: v.blkMax, lineY: v.lineYMax, p90: v.lineYP90, sepK: v.sepK, crowd: s.crowdPct,
                     ballNear: s.ballNear, nn: s.nnPx }; }"""), ensure_ascii=False))
        pg.evaluate("() => { const b = document.getElementById('m-view'); if (b) { b.click(); } }")
        time.sleep(0.9)
        shot_pitch(pg, 'v67-fullview-844x390')
        pg.evaluate("() => { const b = document.getElementById('m-view'); if (b) { b.click(); } }")
        time.sleep(0.6)

        # A/B — 상대 총공세 강제: 상한 on(현재) vs off(v66). 같은 시드·같은 분.
        for tag, cap in (('on', 0), ('off', 60)):
            fresh(pg)
            pg.evaluate("(c) => { Math.random = (function(){ let a = 777; return function(){ a |= 0; a = a + 0x6D2B79F5 | 0;"
                        " let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;"
                        " return ((t ^ t >>> 14) >>> 0) / 4294967296; }; })(); }", cap)
            kickoff(pg)
            pg.evaluate("([c]) => { DS.Match.qaPosture('allout'); if (c) { DS.Match.qaLineCap(c); } }", [cap])
            pg.evaluate("() => DS.Match.qaSim({ maxMin: 72 })")
            pg.evaluate("() => { const b = document.getElementById('m-view'); if (b) { b.click(); } }")
            time.sleep(0.9)
            shot_pitch(pg, f'v67-line-{tag}-fullview-844x390')
            print('line-' + tag, json.dumps(pg.evaluate("""() => { const v = DS.Match.v67();
                return { blk: v.blkMax, lineY: v.lineYMax, p90: v.blkP90, allout: v.blkMax }; }"""), ensure_ascii=False))
            pg.evaluate("() => { const b = document.getElementById('m-view'); if (b) { b.click(); } }")
            time.sleep(0.3)

        # 스쿼드 화면(전술 지시) — 844×390
        pg.evaluate("() => { const b = document.querySelector('[data-tab=\"squad\"]'); if (b) { b.click(); } }")
        time.sleep(0.9)
        pg.screenshot(path=f'{OUT}/v67-squad-844x390.png')
        pg.set_viewport_size({'width': 844, 'height': 360})
        time.sleep(0.7)
        pg.evaluate("() => { const b = document.querySelector('[data-tab=\"home\"]'); if (b) { b.click(); } }")
        time.sleep(0.6)
        pg.screenshot(path=f'{OUT}/v67-home-844x360.png')
        br.close()
finally:
    srv.terminate()

print('errs', errs[:5])
