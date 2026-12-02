#!/usr/bin/env python3
"""v66 — 게임 경로 밸런스 대조(홈 화면 킥오프 → qaSim). v65/v66 같은 조건.

  python3 scripts/v66_gamepath.py [경기수] [root] [ver] [bust]
"""
import json, os, subprocess, sys, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                      '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

N = int(sys.argv[1]) if len(sys.argv) > 1 else 20
ROOT = sys.argv[2] if len(sys.argv) > 2 else '/workspace/ds-v66'
VER = sys.argv[3] if len(sys.argv) > 3 else '66'
BUST = sys.argv[4] if len(sys.argv) > 4 else '69'
PORT = int(os.environ.get('PORT') or 9955)
SBASE = int(os.environ.get('SEED0') or 3000)

srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.1)

SEED = """(seed) => {
  try { localStorage.clear(); } catch (e) {}
  DS.game.closeModal();
  if (DS.Match && DS.Match.running) { DS.Match.stop(); }
  let a = seed;
  Math.random = function () { a |= 0; a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  DS.game.defaultState();
  const S = DS.game.state();
  S.tut = { done: true, step: 0, runs: 1 };
  S.condition = 92; S.morale = 70;
  DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
  try { DS.Match.setCutin(false); } catch (e) {}
  return true; }"""

try:
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=1, has_touch=True)
        pg = ctx.new_page()
        pg.goto(f'http://127.0.0.1:{PORT}/index.html?v={VER}&b={BUST}', wait_until='networkidle')
        time.sleep(0.9)
        games = []
        for i in range(N):
            pg.evaluate(SEED, SBASE + i)
            pg.evaluate("() => { const b = document.querySelector('#screen-home [data-act=\"kickoff\"]'); if (b) { b.click(); } }")
            time.sleep(1.4)
            r = pg.evaluate("(m) => { const q = DS.Match.qaSim({ maxMin: m }); return q; }", 120)
            pg.evaluate("() => { try { DS.Match.stop(); } catch (e) {} DS.game.closeModal(); }")
            time.sleep(0.08)
            games.append(r)
        gs = [g for g in games if g]
        goals = [g['home'] + g['away'] for g in gs]
        shots = [g['shots']['home'] + g['shots']['away'] for g in gs]
        xg = [g['xg']['home'] + g['xg']['away'] for g in gs]
        zz = sum(1 for g in gs if g['home'] == 0 and g['away'] == 0)
        print(f'v{VER} · {len(gs)}경기: 평균 {sum(goals)/len(gs):.2f}골 · 0:0 {zz}/{len(gs)} · '
              f'슛 {sum(shots)/len(gs):.1f} · xG {sum(xg)/len(gs):.2f} · scores {goals}')
        br.close()
finally:
    srv.terminate()
