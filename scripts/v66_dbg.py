#!/usr/bin/env python3
"""v66 — 크로스 존 판단 흐름 디버그: 존 진입 → 컷백/크로스/컷인/쿨다운 분해."""
import json, os, subprocess, sys, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                      '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = '/workspace/ds-v66'
PORT = 9961
N = int(sys.argv[1]) if len(sys.argv) > 1 else 3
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
  S.tut = { done: true, step: 0, runs: 1 }; S.condition = 92; S.morale = 70;
  DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
  try { DS.Match.setCutin(false); } catch (e) {}
  return true; }"""
try:
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=1, has_touch=True)
        pg = ctx.new_page()
        pg.goto(f'http://127.0.0.1:{PORT}/index.html?v=66&b=69', wait_until='networkidle')
        time.sleep(0.9)
        for i in range(N):
            pg.evaluate(SEED, 3000 + i)
            pg.evaluate("() => { const b = document.querySelector('#screen-home [data-act=\"kickoff\"]'); if (b) { b.click(); } }")
            time.sleep(1.4)
            q = pg.evaluate("(m) => DS.Match.qaSim({ maxMin: m })", 120)
            v = pg.evaluate("() => DS.Match.v66()")
            sub = lambda k: sum((v.get(k) or {}).values())
            print(f"경기{i}: {q['home']}:{q['away']} 슛 {q['shots']} xG {q['xg']} | zone {sub('zoneDec')} mate {sub('mateFound')} "
                  f"cutTry {sub('cutTry')}/done {sub('cut')}/fail {sub('cutFail')} "
                  f"crossTry {sub('crossTry')}/done {sub('cross')}/fail {sub('crossFail')} "
                  f"cutin {sub('cutin')} cool {v.get('cutinCool')} cutRecv {sub('cutRecv')} cutGive {v.get('cutGive')} oneFin {v.get('oneFin')} zone발슛 {v.get('crossShot')}")
            pg.evaluate("() => { try { DS.Match.stop(); } catch (e) {} DS.game.closeModal(); }")
            time.sleep(0.1)
        br.close()
finally:
    srv.terminate()
