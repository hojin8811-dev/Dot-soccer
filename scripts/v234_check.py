#!/usr/bin/env python3
"""v234 — 표시 xG 보정 검증: xG 합계 vs 실제 득점 비율 측정.

  python3 scripts/v234_check.py            # 60경기(동등 전력 + 전력차 혼합)
  DS_N=20 python3 scripts/v234_check.py

표시 xG(dispXg)는 골 추첨과 분리된 표기 전용 값이라, 보정 전후 같은 시드에서
득점·슛은 동일하고 xG 합계만 바뀌어야 한다. 비율 xG/득점이 1.0±0.10 안이면 PASS.
"""
import os, sys, json, functools, http.server, socketserver, threading, importlib.util
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9786'))
N = int(os.environ.get('DS_N', '60'))
SEED0 = int(os.environ.get('SEED0', '9100'))
BASE = 'http://127.0.0.1:%d/' % PORT
BOOT = '?notitle=1&noopening=1'


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


V97 = _load('v234_v97', os.path.join(HERE, 'v97_check.py'))
V228 = _load('v234_v228', os.path.join(HERE, 'v228_sim.py')) if False else None

# BUILD/SIM 은 v228_sim 과 동일 하네스 (복사본 — 그 파일은 import 시 서버를 띄우므로 직접 재사용 불가)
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
    tactics: 'balanced', condition: 80, morale: 66,
    ctac: { line: 50, press: 50, wide: 50 }, deck: [], managerFx: {}, roles: {}, kind: 'league',
    tips: false, touch: { mentality: a.ment || 'balanced', pressing: 'normal', line: 'standard', focus: 'balance' }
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
    const r = M.qaSim({ maxMin: 100 });
    return r;
  } finally { Math.random = savedRandom; }
}
"""


class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def scenarios(n):
    pairs = [(62, 62), (70, 58), (58, 70), (80, 66), (66, 80), (62, 62)]
    aforms = ['4-3-3', '4-4-2', '4-2-3-1', '3-5-2']
    atacs = ['balanced', 'tikitaka', 'counter', 'direct']
    ments = ['balanced', 'attacking', 'defensive', 'allout']
    out = []
    for i in range(n):
        h, a = pairs[i % len(pairs)]
        out.append({'hform': '4-4-2', 'htac': 'balanced', 'aform': aforms[i % len(aforms)],
                    'atac': atacs[i % len(atacs)], 'hovr': h, 'aovr': a,
                    'ment': ments[i % len(ments)], 'pair': '%d:%d' % (h, a)})
    return out


def main():
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(HX, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    errs, rows = [], []
    with sync_playwright() as pw:
        br = pw.chromium.launch(
            executable_path='/home/hatch/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome',
            args=['--no-sandbox', '--disable-dev-shm-usage'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
        pg.goto(BASE + BOOT, wait_until='load')
        pg.wait_for_timeout(1500)
        pg.evaluate(V97.CLEAN)
        pg.wait_for_timeout(250)
        pg.evaluate("() => { try { DS.game.act('kickoff'); } catch (e) {} }")
        pg.wait_for_timeout(1800)
        pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } }")
        pg.wait_for_timeout(250)
        if pg.evaluate("() => { if (DS.Match.qaSetFxSeed) { DS.Match.qaSetFxSeed(777); } return true; }"):
            pass
        for idx, sc in enumerate(scenarios(N)):
            seed = SEED0 + idx * 41
            pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + BUILD + ")(a); }",
                        dict(sc, seed=seed))
            r = pg.evaluate(SIM, {'seed': seed})
            if not r:
                print('DBG null', seed, sc, flush=True)
                continue
            rows.append({'seed': seed, 'pair': sc['pair'],
                         'hg': r['home'], 'ag': r['away'],
                         'hxg': r['xg']['home'], 'axg': r['xg']['away'],
                         'hsh': r['shots']['home'], 'ash': r['shots']['away']})
        br.close()

    def agg(lst, label):
        g = sum(x['hg'] + x['ag'] for x in lst)
        xg = sum(x['hxg'] + x['axg'] for x in lst)
        sh = sum(x['hsh'] + x['ash'] for x in lst)
        n = len(lst)
        print('%-10s n=%2d 득점/경기 %.2f  xG/경기 %.2f  슛/경기 %.1f  xG/득점 %.3f  xG/슛 %.3f'
              % (label, n, g / n, xg / n, sh / n, xg / g if g else 0, xg / sh if sh else 0), flush=True)
        return g, xg

    print('===== v234 xG 측정 (%d경기) =====' % len(rows))
    g, xg = agg(rows, '전체')
    for pair in sorted(set(x['pair'] for x in rows)):
        agg([x for x in rows if x['pair'] == pair], pair)
    ratio = xg / g if g else 0
    print('pageerrors', len(errs), errs[:3])
    ok = 0.90 <= ratio <= 1.10 and not errs
    print('비율 %.3f -> %s' % (ratio, 'PASS' if ok else 'FAIL (보정 필요)'))
    if os.environ.get('DS_STRICT') == '1' and not ok:
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
