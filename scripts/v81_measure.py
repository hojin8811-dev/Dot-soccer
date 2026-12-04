#!/usr/bin/env python3
"""v81 측정 — 수비 블록 복귀·골문 앞 인원·3줄 간격 (A/B: qaV81Fix).

사용: python3 scripts/v81_measure.py [matches] [tag]
"""
import os, sys, json, time, subprocess
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu'
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('PORT', '8882'))
Q = os.environ.get('Q', '?v=81&b=84&notitle=1')
N = int(sys.argv[1]) if len(sys.argv) > 1 else 6
TAG = sys.argv[2] if len(sys.argv) > 2 else 'measure'

BUILD_JS = r"""
(a) => {
  const hf = DS.FORMATIONS[a.hform] || DS.FORMATIONS['4-4-2'];
  const af = DS.FORMATIONS[a.aform] || DS.FORMATIONS['4-4-2'];
  function mkExact(pos, idx, tag, ovr) {
    let best = null, bestD = 99;
    for (let v = 1; v <= 10; v += 0.02) {
      const p = DS.makePlayer({ pos: pos, s: v, t: v, p: v, pot: 99, rarity: 'dong',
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
    home.push({ player: mkExact(s.pos, i, 'H', a.hovr), role: s.role, pos: s.pos, x: s.x, y: s.y });
    awayP.push(mkExact(t.pos, i, 'A', a.aovr));
  }
  window.__B = {
    homeName: 'H', awayName: 'A', homeShort: 'H', awayShort: 'A',
    homeKit: '#2f8dff', awayKit: '#ff4b4b', homeEmblem: 1, awayEmblem: 2,
    lineup: home, bench: [], homeFormation: a.hform, awayPlayers: awayP, awayFormation: a.aform,
    homeTacticStyle: a.htac, awayTacticStyle: a.atac, homePower: a.hovr, awayPower: a.aovr,
    tactics: 'balanced', condition: 80, morale: 66,
    ctac: { line: 50, press: 50, wide: 50 }, deck: [], managerFx: {}, roles: {}, kind: 'league'
  };
  return true;
}
"""

SEED_JS = r"""
(seed) => { let a = seed | 0;
  Math.random = function () { a |= 0; a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  return true; }
"""

RUN_JS = r"""
(a) => {
  const M = DS.Match;
  if (M.running) { M.stop(); }
  M.start(Object.assign({}, window.__B));
  M.speed = 3;
  M.qaV81Fix(!!a.fix);
  M.qaV81(true);
  const r = M.qaSim({ maxMin: 100 });
  const o = M.qaV81Out();
  if (!r) { return { out: o }; }
  r.out = o;
  return r;
}
"""


def main():
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                           cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.0)
    try:
        with sync_playwright() as p:
            br = p.chromium.launch()
            ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=1, is_mobile=True, has_touch=True)
            pg = ctx.new_page()
            errs = []
            pg.on('console', lambda m: errs.append(m.text[:200]) if m.type == 'error' else None)
            pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
            pg.goto('http://127.0.0.1:%d/%s' % (PORT, Q), wait_until='load')
            pg.wait_for_timeout(1500)
            pg.evaluate("() => localStorage.clear()")
            pg.reload(wait_until='load')
            pg.wait_for_timeout(1800)
            pg.evaluate("""() => { const G = DS.game, S = G.state(); S.tut = {done:true,step:0,runs:1}; G.save(); G.renderAll(); G.closeModal(); }""")
            pg.wait_for_timeout(300)
            pg.evaluate("() => document.querySelector('#screen-home [data-act=\"kickoff\"]').click()")
            pg.wait_for_timeout(2200)

            combos = [('4-4-2', '4-3-3'), ('4-3-3', '4-4-2'), ('4-2-3-1', '5-3-2')]
            for fix in (False, True):
                agg = {}
                goals = []
                for i in range(N):
                    hf, af = combos[i % len(combos)]
                    if i and i % 3 == 0:
                        pg.evaluate("() => localStorage.clear()")
                        pg.reload(wait_until='load')
                        pg.wait_for_timeout(1500)
                        pg.evaluate("""() => { const G = DS.game, S = G.state(); S.tut = {done:true,step:0,runs:1}; G.save(); G.renderAll(); G.closeModal(); }""")
                        pg.evaluate("() => document.querySelector('#screen-home [data-act=\"kickoff\"]').click()")
                        pg.wait_for_timeout(2000)
                    if pg.evaluate("() => !DS.Match.running"):
                        pg.evaluate("() => document.querySelector('#screen-home [data-act=\"kickoff\"]').click()")
                        pg.wait_for_timeout(2200)
                    pg.evaluate(SEED_JS, 4300 + i * 17)
                    pg.evaluate(BUILD_JS, {'hform': hf, 'htac': 'balanced', 'aform': af, 'atac': 'balanced',
                                           'hovr': 62, 'aovr': 62})
                    r = pg.evaluate(RUN_JS, {'fix': fix})
                    o = r.get('out') or {}
                    for k, v in o.items():
                        if isinstance(v, (int, float)) and k not in ('worst',):
                            agg[k] = agg.get(k, 0) + v
                    goals.append((r.get('home'), r.get('away'), o.get('dfTgtAheadPct'), o.get('inBoxMean'),
                                  o.get('dfTgtGapMean'), o.get('gapDFMean')))
                    print('  fix=%d #%d %s v %s  %s-%s | 목표공뒤 %s%%  골문앞 %s  공여유 %s  3줄(DF→MF) %s'
                          % (fix, i, hf, af, r.get('home'), r.get('away'), o.get('dfTgtAheadPct'),
                             o.get('inBoxMean'), o.get('dfTgtGapMean'), o.get('gapDFMean')), flush=True)
                n = max(1, N)
                print('== fix=%d %s == 프레임 %d (깊이<45 %d) · DF목표공뒤 %s%% · DF위치공뒤 %s%% · 골문앞평균 %s · 공여유평균 %s'
                      % (fix, TAG, agg.get('frames', 0), agg.get('deepFrames', 0),
                         round(agg.get('dfTgtAheadPct', 0) / n, 1), round(agg.get('dfPosAheadPct', 0) / n, 1),
                         round(agg.get('inBoxMean', 0) / n, 2), round(agg.get('dfTgtGapMean', 0) / n, 1)), flush=True)
                print('   3줄간격 DF→MF %s · MF→FW %s · 복귀스프린트 %s%% (평균 %s)'
                      % (round(agg.get('gapDFMean', 0) / n, 1), round(agg.get('gapMFMean', 0) / n, 1),
                         round(agg.get('retSprintPct', 0) / n, 1), round(agg.get('retSpeedMean', 0) / n, 1)), flush=True)
                print('   박스앞(깊이<35) 프레임 %d · 그때 박스 안 수비 %s · 골문앞(20) %s | 공격팀 3줄 DF→MF %s · MF→FW %s'
                      % (agg.get('nearFrames', 0), round(agg.get('nearBoxMean', 0) / n, 2) if agg.get('nearBoxMean') else None,
                         round(agg.get('nearMouthMean', 0) / n, 2) if agg.get('nearMouthMean') else None,
                         round(agg.get('atkGapDFMean', 0) / n, 1) if agg.get('atkGapDFMean') else None,
                         round(agg.get('atkGapMFMean', 0) / n, 1) if agg.get('atkGapMFMean') else None), flush=True)
                print('   골 평균 %s' % round(sum((g[0] or 0) + (g[1] or 0) for g in goals) / len(goals), 2), flush=True)
            print('ERRS', errs[:6], flush=True)
            br.close()
    finally:
        srv.terminate()


if __name__ == '__main__':
    main()
