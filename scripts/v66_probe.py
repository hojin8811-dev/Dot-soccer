#!/usr/bin/env python3
"""v66 — 밸런스 A/B 프로브: 크로스 존 on/off 로 득점·슛·xG 를 비교한다.

  python3 scripts/v66_probe.py [경기수]
"""
import json, os, subprocess, sys, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                      '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = os.environ.get('ROOT', '/workspace/ds-v66')
PORT = int(os.environ.get('PORT') or 9931)
N = int(sys.argv[1]) if len(sys.argv) > 1 else 6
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
  return true; }"""

PLAY = """(m) => {
  const q = DS.Match.qaSim({ maxMin: m });
  const rep = DS.Match.report ? DS.Match.report() : null;
  return { q: q, rep: rep, v66: DS.Match.v66 ? DS.Match.v66() : null,
           v54: DS.Match.v54 ? DS.Match.v54() : null }; }"""


def run(pg, zonex, n):
    out = []
    for i in range(n):
        pg.evaluate(SEED, 1000 + i)
        pg.evaluate("(z) => { try { DS.Match.qaCrossX(z); } catch (e) {} }", zonex)
        pg.evaluate("() => { const b = document.querySelector('#screen-home [data-act=\"kickoff\"]'); if (b) { b.click(); } }")
        time.sleep(1.5)
        r = pg.evaluate(PLAY, 120)
        pg.evaluate("() => { try { DS.Match.stop(); } catch (e) {} DS.game.closeModal(); }")
        time.sleep(0.1)
        out.append(r)
    return out


def summarize(tag, runs):
    goals, shots, xg, box, zone, cross, cut, cutin, crossShot = [], [], [], [], 0, 0, 0, 0, 0
    mate = cool = 0
    for r in runs:
        q = r.get('q') or {}
        rep = r.get('rep') or {}
        goals.append((q.get('home') or 0) + (q.get('away') or 0))
        sh = rep.get('shots') or []
        shots.append(len(sh))
        x = rep.get('xg') or [0, 0]
        xg.append(round((x[0] or 0) + (x[1] or 0), 2))
        v = r.get('v66') or {}
        box.append(((v.get('boxShots') or 0), (v.get('logN') or 0)))
        zone += sum((v.get('zoneDec') or {}).values())
        cross += sum((v.get('cross') or {}).values())
        cut += sum((v.get('cut') or {}).values())
        cutin += sum((v.get('cutin') or {}).values())
        crossShot += v.get('crossShot') or 0
        mate += sum((v.get('mateFound') or {}).values())
        cool += v.get('cutinCool') or 0
    boxn = sum(b[0] for b in box); logn = sum(b[1] for b in box)
    print(f'{tag}: goals={goals} avg={sum(goals)/max(1,len(goals)):.2f} shots/경기={sum(shots)/max(1,len(shots)):.1f} '
          f'xG/경기={sum(xg)/max(1,len(xg)):.2f} box비중={(boxn/max(1,logn)*100):.0f}% '
          f'zone={zone} cut={cut} cross={cross} cutin={cutin} zone발슛={crossShot} '
          f'mate={mate} cool={cool}')


try:
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=1, has_touch=True)
        pg = ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(f'http://127.0.0.1:{PORT}/index.html?v=66&b=69', wait_until='networkidle')
        time.sleep(0.9)
        print('--- 크로스 존 ON (21)')
        summarize('ON ', run(pg, 21, N))
        print('--- 크로스 존 OFF (999)')
        summarize('OFF', run(pg, 999, N))
        print('errs', errs[:3])
        br.close()
finally:
    srv.terminate()
