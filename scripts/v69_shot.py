#!/usr/bin/env python3
"""v69 — 포메이션 인 포제션 대형 비교 스크린샷 + 퇴장 10v11 장면.

  ROOT=/workspace/ds-v68 python3 scripts/v69_shot.py            # 전부
  ROOT=/workspace/ds-v68 python3 scripts/v69_shot.py shape      # 포메이션 비교만
  ROOT=/workspace/ds-v68 python3 scripts/v69_shot.py red        # 10v11 만
  ROOT=/workspace/ds-v68 python3 scripts/v69_shot.py ui         # 로비/스쿼드/회전
"""
import json, os, subprocess, sys, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                      '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = os.environ.get('ROOT', '/workspace/ds-v68')
PORT = int(os.environ.get('PORT', '8720'))
B = os.environ.get('BUILD', '69')
BB = os.environ.get('BUST', '72')
OUT = os.path.join(ROOT, 'preview/v69')
os.makedirs(OUT, exist_ok=True)
WHAT = sys.argv[1] if len(sys.argv) > 1 else 'all'

srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.2)
errs = []

BUILD_JS = r"""
(a) => {
  const hf = DS.FORMATIONS[a.hform] || DS.FORMATIONS['4-4-2'];
  const af = DS.FORMATIONS[a.aform] || DS.FORMATIONS['4-4-2'];
  function mk(pos, idx, tag) {
    const p = DS.makePlayer({ pos: pos, s: 6.4, t: 6.4, p: 6.4, pot: 84, rarity: 'geum',
      trait: 'diligent', lock: 'fight', age: 24, tenure: 2, number: idx + 1, name: tag + '-' + (idx + 1) });
    p.role = DS.pickRoleFor(p); p.pic = (idx * 7 + (tag === 'H' ? 1 : 3)) % 500 + 1;
    return p;
  }
  const home = [], awayP = [];
  for (let i = 0; i < 11; i++) {
    const s = hf.slots[i]; home.push({ player: mk(s.pos, i, 'H'), role: s.role, pos: s.pos, x: s.x, y: s.y });
    const t = af.slots[i]; awayP.push(mk(t.pos, i, 'A'));
  }
  window.__B = {
    homeName: '우리', awayName: '상대', homeShort: '우리', awayShort: '상대',
    homeKit: '#2f8dff', awayKit: '#ff4b4b', homeEmblem: 1, awayEmblem: 2,
    lineup: home, bench: [], homeFormation: a.hform, awayPlayers: awayP, awayFormation: a.aform,
    homeTacticStyle: a.htac, awayTacticStyle: a.atac, homePower: 70, awayPower: 66,
    tactics: 'balanced', condition: 85, morale: 70,
    ctac: { line: 50, press: 50, wide: 50 }, deck: [], managerFx: {}, roles: {}, kind: 'league'
  };
  return true;
}
"""


def hide_overlays(pg):
    pg.evaluate("""() => { try { DS.game.closeModal(); } catch (e) {}
      ['m-overlay', 'm-cutin', 'm-wcut', 'm-banner', 'm-tip', 'toast'].forEach(function (id) {
        const e = document.getElementById(id); if (e) { e.style.display = 'none'; }
      });
      document.querySelectorAll('.tac-call, .m-hint, .callout, .toast, #toast').forEach(function (e) { e.style.display = 'none'; });
      DS.Match.qaPause(true); }""")


def show_overlays(pg):
    pg.evaluate("""() => { ['m-overlay', 'm-banner'].forEach(function (id) {
        const e = document.getElementById(id); if (e) { e.style.display = ''; } });
      DS.Match.qaPause(false); }""")


def shot(pg, name):
    hide_overlays(pg)
    time.sleep(0.5)
    pg.screenshot(path=f'{OUT}/{name}.png')
    show_overlays(pg)


def new_match(pg, hform, htac, aform='4-4-2', atac='balanced', seed=91):
    pg.evaluate("() => { const M = DS.Match; if (M.running) { M.stop(); } }")
    pg.evaluate(BUILD_JS, {'hform': hform, 'htac': htac, 'aform': aform, 'atac': atac})
    pg.evaluate("""(seed) => { let a = seed | 0;
      Math.random = function () { a |= 0; a = a + 0x6D2B79F5 | 0;
        let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
        return ((t ^ t >>> 14) >>> 0) / 4294967296; };
      DS.Match.start(Object.assign({}, window.__B)); DS.Match.speed = 3; }""", seed)
    pg.wait_for_timeout(500)


def advance_to(pg, stages=('mid',), side='home', tries=240, xmin=26, xmax=74):
    for _ in range(tries):
        pg.evaluate("() => DS.Match.qaSim({ maxMin: 0.22 })")
        info = pg.evaluate("() => DS.Match.qaInfo()")
        if (info and info['atk'] == side and info['stage'] in stages and info['carrier']
                and info['phase'] == 'play' and info['min'] > 8 and xmin <= info['carrier']['x'] <= xmax):
            return info
    return pg.evaluate("() => DS.Match.qaInfo()")


try:
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, has_touch=True)
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)))
        pg.on('console', lambda m: errs.append('console:' + m.text) if m.type == 'error' else None)
        pg.goto(f'http://127.0.0.1:{PORT}/index.html?v={B}&b={BB}', wait_until='networkidle')
        time.sleep(1.0)
        pg.evaluate("""() => { localStorage.clear(); DS.game.defaultState();
           const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 }; S.condition = 92; S.morale = 72;
           DS.game.save(); DS.game.renderAll(); try { DS.Match.setCutin(false); } catch (e) {} }""")

        if WHAT in ('all', 'ui'):
            pg.screenshot(path=f'{OUT}/v69-home-844x390.png')
            pg.click('#screen-home [data-act="lobbygo"][data-tab="squad"]')
            time.sleep(0.7)
            pg.screenshot(path=f'{OUT}/v69-squad-844x390.png')
            pg.evaluate("() => DS.game.setTab('home')")
            time.sleep(0.4)

        # 경기 화면으로 들어간 뒤(#m-pitch 존재) 커스텀 대진으로 바꿔 끼운다
        pg.click('#screen-home [data-act="kickoff"]')
        time.sleep(1.8)

        if WHAT in ('all', 'shape'):
            combos = [
                ('4-3-3', 'tikitaka', 'v69-shape-433-tiki'),
                ('3-5-2', 'wingplay', 'v69-shape-352-wing'),
                ('4-4-2', 'counter', 'v69-shape-442-counter'),
                ('4-2-3-1', 'balanced', 'v69-shape-4231-bal')
            ]
            for i, (hform, htac, name) in enumerate(combos):
                new_match(pg, hform, htac, '4-4-2', 'balanced', 91 + i)
                info = advance_to(pg, ('mid', 'wide'), 'home')
                pg.evaluate("() => { const b = document.getElementById('m-view'); if (b) { b.click(); } }")
                time.sleep(0.8)
                shot(pg, name + '-fullview')
                print(name, json.dumps(info, ensure_ascii=False))
                pg.evaluate("() => { const b = document.getElementById('m-view'); if (b) { b.click(); } }")
                time.sleep(0.4)
                shot(pg, name + '-844x390')

        if WHAT in ('all', 'red'):
            new_match(pg, '4-4-2', 'balanced', '4-3-3', 'tikitaka', 77)
            pg.evaluate("() => DS.Match.qaSim({ maxMin: 22 })")
            pg.evaluate("() => DS.Match.qaRed('home', 23)")
            pg.evaluate("() => DS.Match.qaSim({ maxMin: 30 })")
            info = advance_to(pg, 'mid', 'away')
            pg.evaluate("() => { const b = document.getElementById('m-view'); if (b) { b.click(); } }")
            time.sleep(0.8)
            shot(pg, 'v69-red-10v11-fullview')
            print('red', json.dumps(info, ensure_ascii=False))
            pg.evaluate("() => { const b = document.getElementById('m-view'); if (b) { b.click(); } }")
            time.sleep(0.4)
            shot(pg, 'v69-red-10v11-844x390')
            print('red stats', json.dumps(pg.evaluate("""() => { const v = DS.Match.v69();
               return { red: v.red, active: v.active, short: v.short, poss: v.poss }; }"""), ensure_ascii=False))

        errs += pg.evaluate("() => (window.__DS_ERRS || [])")
        br.close()
finally:
    srv.terminate()

print('ERRS', errs[:6])
