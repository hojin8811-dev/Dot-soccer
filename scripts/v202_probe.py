#!/usr/bin/env python3
"""v202 진단 — 한 경기 스냅(중원·28m 부근 결정 순간 22명 위치)과 구역 계측을 찍는다.

  python3 scripts/v202_probe.py                 # v202 off/on 두 번
  DS_SEED=8100 python3 scripts/v202_probe.py
"""
import os, sys, json, functools, http.server, socketserver, threading, importlib.util
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9691'))
SEED = int(os.environ.get('DS_SEED', '8100'))
BASE = 'http://127.0.0.1:%d/' % PORT
BOOT = '?v=202&b=233&notitle=1&noopening=1'


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


V97 = _load('v202_v97', os.path.join(HERE, 'v97_check.py'))
V200SIM = _load('v202_sim200', os.path.join(HERE, 'v200_sim.py')) if False else None

BUILD = r"""
(a) => {
  const hf = DS.FORMATIONS[a.hform] || DS.FORMATIONS['4-4-2'];
  const af = DS.FORMATIONS[a.aform] || DS.FORMATIONS['4-4-2'];
  function mk(pos, idx, tag, ovr) {
    let best = null, bestD = 99;
    for (let v = 1; v <= 10; v += 0.02) {
      const p = DS.makePlayer({ id: 'q' + tag + (idx + 1), pos: pos, s: v, t: v, p: v, pot: 99, rarity: 'dong',
        trait: 'diligent', lock: 'fight', age: 25, tenure: 2, number: idx + 1, name: tag + '-' + (idx + 1) });
      const r = DS.ratingOf(p), d = Math.abs(r - ovr);
      if (d < bestD) { bestD = d; best = p; }
      if (r === ovr) { break; }
    }
    best.role = DS.pickRoleFor(best); best.pic = (idx * 7 + (tag === 'H' ? 1 : 3)) % 500 + 1;
    return best;
  }
  const home = [], awayP = [];
  for (let i = 0; i < 11; i++) {
    const s = hf.slots[i], t = af.slots[i];
    home.push({ player: mk(s.pos, i, 'H', a.hovr), role: s.role, pos: s.pos, x: s.x, y: s.y });
    awayP.push(mk(t.pos, i, 'A', a.aovr));
  }
  window.__B = {
    homeName: 'H', awayName: 'A', homeShort: 'H', awayShort: 'A',
    homeKit: '#2f8dff', awayKit: '#ff4b4b', homeEmblem: 1, awayEmblem: 2,
    lineup: home, bench: [], homeFormation: a.hform, awayPlayers: awayP, awayFormation: a.aform,
    homeTacticStyle: a.htac, awayTacticStyle: a.atac, homePower: a.hovr, awayPower: a.aovr,
    tactics: a.tactic || 'balanced', condition: 80, morale: 66,
    ctac: { line: 50, press: 50, wide: 50 }, deck: [], managerFx: {}, roles: {}, kind: 'league',
    tips: false, touch: { mentality: a.ment || 'balanced', pressing: a.pressing || 'normal', line: a.line || 'standard', focus: a.focus || 'balance' }
  };
  return true;
}
"""

SIM = r"""
(a) => {
  const M = DS.Match;
  let gs = (a.seed | 0) >>> 0;
  const savedRandom = Math.random;
  Math.random = function () {
    gs = (gs + 0x6D2B79F5) | 0;
    let t = Math.imul(gs ^ (gs >>> 15), 1 | gs);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  try {
    if (M.setMuted) { M.setMuted(true); }
    if (M.running) { M.stop(); }
    M.start(Object.assign({}, window.__B));
    M.qaV195(true, null);
    M.qaV197(true, null);
    M.qaV200(true, a.tune200 || null);
    if (M.qaV202) { M.qaV202(!!a.v202, a.tune || null); }
    const r = M.qaSim({ maxMin: 100 });
    const v20 = M.v200 ? M.v200() : {};
    return { r: r, v20: v20, v202: (M.v202 ? M.v202() : null), v195: M.v195 ? M.v195() : null };
  } finally { Math.random = savedRandom; }
}
"""


class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(HX, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()


def main():
    errs = []
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--disable-dev-shm-usage'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(BASE + BOOT, wait_until='load')
        pg.wait_for_timeout(1500)
        pg.evaluate(V97.CLEAN)
        pg.wait_for_timeout(200)
        pg.evaluate("() => { try { DS.game.act('kickoff'); } catch (e) {} }")
        pg.wait_for_timeout(1800)
        pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } }")
        pg.wait_for_timeout(200)
        print('hooks', pg.evaluate("() => ({ v202: typeof (DS.Match && DS.Match.v202), q202: typeof (DS.Match && DS.Match.qaV202), qv200: typeof (DS.Match && DS.Match.qaV200) })"), flush=True)
        pg.evaluate("() => { if (DS.Match.qaSetFxSeed) { DS.Match.qaSetFxSeed(777); } }")
        sc = {'hform': '4-4-2', 'htac': 'balanced', 'aform': '4-3-3', 'atac': 'balanced',
              'hovr': 62, 'aovr': 62, 'ment': 'balanced', 'focus': 'balance'}
        import json as _j
        tune = _j.loads(os.environ['DS_TUNE']) if os.environ.get('DS_TUNE') else None
        for name, v202 in (('v201', False), ('v202', True)):
            pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + BUILD + ")(a); }", dict(sc, seed=SEED))
            out = pg.evaluate(SIM, {'v202': v202, 'tune': tune, 'seed': SEED})
            print('\n==== %s ====' % name, flush=True)
            print('score', out['r'].get('home'), out['r'].get('away'), 'shots', out['r'].get('shots'), 'xg', out['r'].get('xg'), flush=True)
            print('v200', json.dumps({k: v for k, v in (out['v20'] or {}).items() if k != 'snaps'}, ensure_ascii=False)[:1500], flush=True)
            if out.get('v202'):
                print('v202', json.dumps(out['v202'], ensure_ascii=False)[:1500], flush=True)
            for sn in (out['v20'] or {}).get('snaps') or []:
                print('--- min %s side %s zone %s stage %s carrier %s' % (sn['min'], sn['side'], sn['zone'], sn['stage'], sn['carrier']), flush=True)
                print('   att', ' '.join('%s@%d/%s%s' % (i['pos'], i['y'], i['pr'], 'R' if i['run'] else '') for i in sn['att']), flush=True)
                print('   def', ' '.join('%s@%d/%s%s' % (i['pos'], i['y'], i['pr'], 'R' if i['run'] else '') for i in sn['def']), flush=True)
        br.close()
    if errs:
        print('CONSOLE ERRORS', errs[:6], flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
