#!/usr/bin/env python3
"""v65 계측 프로브 — 같은 계측 코드를 얹은 v64 기준본(ds-v65-base)과 v65 를 같은 조건으로 비교한다.

경기 1회당:
  · 88분을 실제 엔진(qaSim)으로 돌린 뒤 M.v65(패스맵·터치·루트) · M.v52(스페이싱) · M.report(평균 포지션·패스망)
  · M.v35(레인·크로스·컷백) · M.v39(패스 방향) · M.v48(박스 안 슈팅) · M.v49(원투) · M.v54(컷백·박스 슈팅)
사용:
  ROOT=/workspace/ds-v65 python3 scripts/v65_probe.py 5 [442W|4231]
"""
import json, os, subprocess, sys, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                      '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = os.environ.get('ROOT', '/workspace/ds-v65')
N = int(sys.argv[1]) if len(sys.argv) > 1 else 5
FORM = (sys.argv[2] if len(sys.argv) > 2 else '4231').upper()
PORT = int(os.environ.get('PORT') or (9800 + (os.getpid() % 150)))
BASE = f'http://127.0.0.1:{PORT}/index.html?v=64&b=67'
SPEC_442W = ['GK', 'CB', 'CB', 'LWB', 'RWB', 'DM', 'DM', 'AM', 'AM', 'ST', 'ST']

srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.2)
ERRS = []

SETUP = """(spec) => {
  localStorage.clear();
  DS.game.closeModal();
  if (DS.Match && DS.Match.running) { DS.Match.stop(); }
  /* 같은 시드 → 두 버전이 '같은 스쿼드·같은 상대'로 경기한다(엔진 차이만 남긴다) */
  let a = (spec && spec.seed) || 777;
  Math.random = function () {
    a |= 0; a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
  DS.game.defaultState();
  const S = DS.game.state();
  S.tut = { done: true, step: 0, runs: 1 };
  S.condition = 92; S.morale = 70;
  if (spec && spec.spec && spec.spec.length) {
    S.formation = '4-4-2W';
    for (let i = 0; i < S.lineup.length && i < spec.spec.length; i++) {
      const p = S.squad.find(x => x.id === S.lineup[i]);
      if (p) { p.pos = spec.spec[i]; p.apt = {}; }
    }
  }
  DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
  return { formation: S.formation, lineup: S.lineup.length, club: S.club.name, ovr: S.squad.slice(0, 11).map(p => p.pos) };
}"""

READ = """() => {
  const r = {};
  try { r.q = DS.Match.qaSim({ maxMin: 120 }) || null; } catch (e) { r.e1 = String(e); }
  try { r.v65 = DS.Match.v65 ? DS.Match.v65() : null; } catch (e) { r.e2 = String(e); }
  try { r.v52 = DS.Match.v52 ? DS.Match.v52() : null; } catch (e) { r.e3 = String(e); }
  try { r.rep = DS.Match.report(); } catch (e) { r.e4 = String(e); }
  try { r.v35 = DS.Match.v35(); } catch (e) { r.e5 = String(e); }
  try { r.v39 = DS.Match.v39(); } catch (e) { r.e6 = String(e); }
  try { r.v48 = DS.Match.v48(); } catch (e) { r.e7 = String(e); }
  try { r.v49 = DS.Match.v49(); } catch (e) { r.e8 = String(e); }
  try { r.v54 = DS.Match.v54(); } catch (e) { r.e9 = String(e); }
  try { r.v19 = DS.Match.v19(); } catch (e) { r.e10 = String(e); }
  try { r.v63 = DS.Match.v63 ? DS.Match.v63() : null; } catch (e) { r.e11 = String(e); }
  r.errs = (window.__DS_ERRS || []).slice(0, 4);
  return r;
}"""


def main():
    runs = []
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=1, has_touch=True)
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: ERRS.append('pageerror:' + str(e)))
        pg.on('console', lambda m: ERRS.append('console:' + m.text) if m.type == 'error' and '404' not in m.text else None)
        pg.goto(BASE, wait_until='networkidle')
        time.sleep(0.8)
        for n in range(N):
            spec = {'seed': 1000 + n, 'spec': SPEC_442W if FORM == '442W' else None}
            pg.goto(BASE, wait_until='networkidle')
            time.sleep(0.5)
            pg.evaluate(SETUP, spec)
            time.sleep(0.2)
            pg.evaluate("""() => { const b = document.querySelector('#screen-home [data-act=\"kickoff\"]'); if (b) { b.click(); } }""")
            time.sleep(1.6)
            running = pg.evaluate("() => !!(DS.Match && DS.Match.running)")
            if not running:
                print('kickoff failed')
                break
            d = pg.evaluate(READ)
            runs.append(d)
            print(f'run {n + 1}:', json.dumps({
                'q': d.get('q'), 'err': [d.get('e%d' % i) for i in range(1, 12) if d.get('e%d' % i)],
                'errs': d.get('errs')}, ensure_ascii=False))
            pg.evaluate("() => { try { DS.Match.stop(); } catch (e) {} DS.game.closeModal(); }")
            time.sleep(0.2)
        br.close()
    with open('/workspace/tmp/v65_probe_%s_%s.json' % (FORM, os.path.basename(ROOT.rstrip('/'))), 'w') as f:
        json.dump({'root': ROOT, 'form': FORM, 'runs': runs, 'errs': ERRS}, f, ensure_ascii=False)
    print('saved', '/workspace/tmp/v65_probe_%s_%s.json' % (FORM, os.path.basename(ROOT.rstrip('/'))))
    if ERRS:
        print('CONSOLE ERRORS:', ERRS[:5])


try:
    main()
finally:
    srv.terminate()
