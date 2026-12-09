#!/usr/bin/env python3
"""v138 진단 — 반칙 지점 vs 프리킥 시작 공 좌표 실측.

부르는 법:  python3 scripts/v138_probe_fk.py
로컬(127.0.0.1:8893)에서 844×390 으로 경기를 돌리며
  ① qaFoulNow 로 지정 상황 반칙을 만들고
  ② 세트피스가 실제로 '차는 순간'의 공 위치(spLaunch)와 반칙 지점을 비교한다.
"""
import os, sys, json, subprocess, time
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
LIBS = '/workspace/.libs-chromium'
os.environ['LD_LIBRARY_PATH'] = LIBS + (':' + os.environ['LD_LIBRARY_PATH'] if os.environ.get('LD_LIBRARY_PATH') else '')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('PORT', '8893'))
BASE = 'http://127.0.0.1:%d/' % PORT
Q = '?v=138&b=153'
ERRS = []

BUILD = r"""
(a) => {
  const hf = DS.FORMATIONS[a.hform] || DS.FORMATIONS['4-4-2'];
  const af = DS.FORMATIONS[a.aform] || DS.FORMATIONS['4-3-3'];
  function mk(pos, idx, tag) {
    const p = DS.makePlayer({ pos: pos, s: 6, t: 6, p: 6, pot: 90, rarity: 'dong',
      trait: 'diligent', lock: 'fight', age: 25, tenure: 2, number: idx + 1, name: tag + '-' + (idx + 1) });
    p.role = DS.pickRoleFor(p); p.pic = (idx * 7 + 3) % 500 + 1; return p;
  }
  const home = [], awayP = [];
  for (let i = 0; i < 11; i++) {
    const s = hf.slots[i], t = af.slots[i];
    home.push({ player: mk(s.pos, i, 'H'), role: s.role, pos: s.pos, x: s.x, y: s.y });
    awayP.push(mk(t.pos, i, 'A'));
  }
  window.__B = {
    homeName: '호진 FC', awayName: '오창 유나이티드', homeShort: '호진', awayShort: '오창',
    homeKit: { shirt: '#2f8dff', shorts: '#123a6b', trim: '#ffffff' },
    awayKit: { shirt: '#ff4b4b', shorts: '#5a1414', trim: '#ffffff' },
    homeEmblem: 1, awayEmblem: 2,
    lineup: home, bench: [], homeFormation: a.hform, awayPlayers: awayP, awayFormation: a.aform,
    homeTacticStyle: 'balanced', awayTacticStyle: 'balanced', homePower: 62, awayPower: 62,
    tactics: 'balanced', condition: 80, morale: 66,
    ctac: { line: 50, press: 50, wide: 50 }, deck: [], managerFx: {}, roles: {}, kind: 'league'
  };
  return true;
}
"""

CLEAN = "() => { document.querySelectorAll('#modal,#m-sec,#m-cutin,#m-wcut,#m-iap,#m-iap-rw,#title-splash,#opening,#m-overlay').forEach(e => { e.className = ''; e.innerHTML = ''; }); document.getElementById('title-splash').style.display='none'; document.getElementById('opening').style.display='none'; }"


def hook(pg):
    pg.on('console', lambda m: ERRS.append('console: ' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:240]))


def boot(pg):
    pg.set_viewport_size({'width': 844, 'height': 390})
    pg.goto(BASE + Q + '&notitle=1', wait_until='load')
    pg.wait_for_timeout(1700)
    pg.evaluate("""() => { localStorage.clear(); DS.game.defaultState();
        const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 };
        try { S.secretary.tut.done = true; S.secretary.found = true; } catch (e) {}
        DS.game.save(); DS.game.renderAll(); DS.game.closeModal(); }""")
    pg.evaluate(CLEAN)
    pg.wait_for_timeout(200)


def start_match(pg):
    if pg.evaluate("() => !DS.Match.running"):
        pg.click('[data-act=kickoff]')
        pg.wait_for_timeout(2600)
    pg.evaluate(CLEAN)
    pg.evaluate(BUILD, {'hform': '4-4-2', 'aform': '4-3-3'})
    pg.evaluate("""() => { const M = DS.Match; if (M.running) { M.stop(); }
        M.start(Object.assign({}, window.__B)); M.speed = 1; M.qaPause(true);
        M.qaV82Fix(true); M.qaV81(true); M.qaV82(true); M.qaStep(90); }""")
    pg.wait_for_timeout(150)
    pg.evaluate(CLEAN)


PROBE = r"""
(a) => {
  const M = DS.Match;
  const before = M.diag();
  const v = M.qaFoulNow({ side: a.side || 'home', dist: a.dist, x: a.x, y: a.y });
  const d0 = M.diag();
  const sp0 = v && v.setpiece ? v.setpiece : null;
  const out = { foul: { x: d0.ballX, y: d0.ballY }, setpiece: sp0, phase0: d0.phase };
  let n = 0;
  while (n++ < 900) {
    M.qaStep(1);
    const s = M.diag();
    if (s.phase === 'play' && s.setpiece === null) { break; }
  }
  const d1 = M.diag();
  const v18 = M.v18();
  const L = (v18.spLaunch || [])[(v18.spLaunch || []).length - 1] || null;
  out.steps = n;
  out.after = { x: d1.ballX, y: d1.ballY, phase: d1.phase, kind: d1.kind };
  out.launch = L;
  out.errFromFoul = L ? Math.round(Math.hypot(L.x - out.foul.x, L.y - out.foul.y) * 100) / 100 : null;
  return out;
}
"""


def main():
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                           cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.0)
    try:
        with sync_playwright() as p:
            br = p.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
            pg = br.new_page()
            hook(pg)
            boot(pg)
            cases = [
                ('own-half deep', {'side': 'home', 'dist': 80}),
                ('own-half', {'side': 'home', 'dist': 60}),
                ('mid', {'side': 'home', 'dist': 45}),
                ('attacking', {'side': 'home', 'dist': 28}),
                ('direct', {'side': 'home', 'dist': 20}),
                ('box', {'side': 'home', 'x': 50, 'y': 10}),
                ('away mid', {'side': 'away', 'dist': 45}),
            ]
            for name, a in cases:
                start_match(pg)
                r = pg.evaluate(PROBE, a)
                print('--- %-14s %s' % (name, json.dumps(a)), flush=True)
                print('    foul=%s  sp=%s  launch=%s  errFromFoul=%s steps=%s' % (
                    r['foul'], r['setpiece'], r['launch'], r['errFromFoul'], r['steps']), flush=True)
                print('    after=%s' % (r['after'],), flush=True)
            print('\nERRS:', [e for e in ERRS if 'favicon' not in e][:6], flush=True)
            br.close()
    finally:
        srv.terminate()


if __name__ == '__main__':
    main()
