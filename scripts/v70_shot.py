#!/usr/bin/env python3
"""v70 — 초대형 피치 중계뷰 스크린샷.

  ROOT=/workspace/ds-v70 python3 scripts/v70_shot.py            # 전부
  ROOT=/workspace/ds-v70 python3 scripts/v70_shot.py base       # 기본 중계뷰 3장
"""
import json, os, subprocess, sys, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                      '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = os.environ.get('ROOT', '/workspace/ds-v70')
PORT = int(os.environ.get('PORT', '8721'))
B = os.environ.get('BUILD', '70')
BB = os.environ.get('BUST', '73')
OUT = os.path.join(ROOT, os.environ.get('OUT', 'preview/v70'))
os.makedirs(OUT, exist_ok=True)
WHAT = sys.argv[1] if len(sys.argv) > 1 else 'all'
DEV = os.environ.get('DEV', '/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome')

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
    time.sleep(0.45)
    pg.screenshot(path=f'{OUT}/{name}.png')
    show_overlays(pg)
    print('shot', name)


def new_match(pg, hform='4-4-2', htac='balanced', aform='4-4-2', atac='balanced', seed=91):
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


def advance_until(pg, cond_js, tries=400):
    for _ in range(tries):
        pg.evaluate("() => DS.Match.qaSim({ maxMin: 0.22 })")
        ok = pg.evaluate("() => { const i = DS.Match.qaInfo(); return (%s) ? i : null; }" % cond_js)
        if ok:
            return ok
    return pg.evaluate("() => DS.Match.qaInfo()")


try:
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=DEV)
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, has_touch=True)
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)))
        pg.on('console', lambda m: errs.append('console:' + m.text) if m.type == 'error' else None)
        pg.goto(f'http://127.0.0.1:{PORT}/index.html?v={B}&b={BB}', wait_until='networkidle')
        time.sleep(1.0)
        pg.evaluate("""() => { localStorage.clear(); DS.game.defaultState();
           const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 }; S.condition = 92; S.morale = 72;
           DS.game.save(); DS.game.renderAll(); try { DS.Match.setCutin(false); } catch (e) {} }""")
        pg.click('#screen-home [data-act="kickoff"]')
        time.sleep(1.8)

        if WHAT in ('all', 'base'):
            new_match(pg, '4-4-2', 'balanced', '4-4-2', 'balanced', 91)
            pg.evaluate("() => DS.Match.qaSim({ maxMin: 12 })")
            adv = advance_to(pg, ('mid',), 'home', xmin=40, xmax=60)
            print('mid', json.dumps(adv, ensure_ascii=False)[:220])
            shot(pg, 'v70-mid-844x390')

            adv = advance_until(pg, "i.atk === 'home' && i.stage === 'final' && i.carrier && i.phase === 'play' && i.carrier.y < 34")
            print('final', json.dumps(adv, ensure_ascii=False)[:220])
            shot(pg, 'v70-box-844x390')

            adv = advance_until(pg, "i.atk === 'away' && i.carrier && i.phase === 'play' && i.carrier.x < 26")
            print('wide', json.dumps(adv, ensure_ascii=False)[:220])
            shot(pg, 'v70-flip-844x390')

            v = pg.evaluate("() => ({ view: DS.Match.viewState(), iso: DS.Match.isoState(), info: DS.Match.qaInfo() })")
            print('view', json.dumps(v['view'], ensure_ascii=False))
            print('info', json.dumps({k: v['info'].get(k) for k in ('k', 'zpx', 'canvas', 'extW', 'extH', 'cam', 'span', 'visible', 'drawn', 'ball')}, ensure_ascii=False))

        if WHAT in ('all', 'sizes'):
            for (w, h, tag) in ((915, 412, '915x412'), (844, 360, '844x360')):
                pg.set_viewport_size({'width': w, 'height': h})
                pg.wait_for_timeout(600)
                pg.evaluate("() => DS.Match.qaSim({ maxMin: 0.3 })")
                shot(pg, f'v70-mid-{tag}')
            pg.set_viewport_size({'width': 844, 'height': 390})
            pg.wait_for_timeout(500)

        if WHAT in ('all', 'views'):
            new_match(pg, '4-4-2', 'balanced', '4-4-2', 'balanced', 95)
            pg.evaluate("() => DS.Match.qaSim({ maxMin: 6 })")
            advance_to(pg, ('mid',), 'home', xmin=40, xmax=60)
            shot(pg, 'v70-view-broadcast')
            pg.evaluate("() => { const b = document.getElementById('m-view'); if (b) { b.click(); } }")
            time.sleep(0.9)
            shot(pg, 'v70-view-full')
            print('full', json.dumps(pg.evaluate("() => DS.Match.viewState()"), ensure_ascii=False))
            pg.evaluate("() => { const b = document.getElementById('m-view'); if (b) { b.click(); } }")
            time.sleep(0.6)
            # 기본(비사선) 뷰 — 초대형 피치가 그대로 동작하는지
            pg.evaluate("() => { const b = document.getElementById('m-iso'); if (b) { b.click(); } }")
            time.sleep(1.0)
            shot(pg, 'v70-view-flat')
            print('flat', json.dumps(pg.evaluate("() => DS.Match.viewState()"), ensure_ascii=False))
            pg.evaluate("() => { const b = document.getElementById('m-iso'); if (b) { b.click(); } }")
            time.sleep(0.8)
            # 세트피스(코너) 순간
            adv = advance_until(pg, "i.phase === 'setpiece'")
            print('setpiece', json.dumps(adv, ensure_ascii=False)[:200])
            shot(pg, 'v70-setpiece')

        if WHAT in ('all', 'corner'):
            # 코너/골라인 끝 — 카메라가 스타디움 밖으로 나가지 않는지
            new_match(pg, '4-4-2', 'balanced', '4-3-3', 'wingplay', 61)
            pg.evaluate("() => DS.Match.qaSim({ maxMin: 5 })")
            adv = advance_until(pg, "i.carrier && i.phase === 'play' && (i.ball.x < 8 && (i.ball.y < 8 || i.ball.y > 112))", tries=900)
            print('corner', json.dumps(adv, ensure_ascii=False)[:200])
            shot(pg, 'v70-corner')

        errs += pg.evaluate("() => (window.__DS_ERRS || [])")
        br.close()
finally:
    srv.terminate()

print('ERRS', errs[:6])
