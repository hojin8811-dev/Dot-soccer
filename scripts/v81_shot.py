#!/usr/bin/env python3
"""v81 스크린샷 — 박스 앞 수비 복귀(ON/OFF) · 실경기 박스 진입 장면 · 페널티 아크 제거.

사용: python3 scripts/v81_shot.py [preview|live]
"""
import os, sys, json, time, subprocess
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu'
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('PORT', '8883'))
LIVE = 'live' in sys.argv[1:]
Q = os.environ.get('Q', '?v=81&b=84&notitle=1')
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
OUT = os.path.join(REPO, 'preview/v81')
os.makedirs(OUT, exist_ok=True)

BUILD = r"""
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

SHOT_JS = r"""
(a) => {
  const M = DS.Match;
  if (M.running) { M.stop(); }
  M.start(Object.assign({}, window.__B));
  M.speed = 1; M.qaPause(true);
  M.qaV81Fix(!!a.fix);
  for (let f = 0; f < a.frames; f++) { M.qaHoldBall(a.side, a.x, a.y); M.qaStep(1); }
  M.setView(a.view || 'broadcast');
  M.qaPause(true);
  M.qaStep(0);
  return { v: M.v81(), box: M.v71().box.boxBlock, mouth: M.v63 ? M.v63().pts.ownMouth : null };
}
"""

INPLAY_JS = r"""
(a) => {
  const M = DS.Match;
  if (M.running) { M.stop(); }
  M.start(Object.assign({}, window.__B));
  M.speed = 1; M.qaPause(true);
  M.qaV81Fix(!!a.fix);
  let hit = null;
  for (let f = 0; f < 60 * 60 * 9; f++) {
    M.qaStep(1);
    const v = M.v81();
    const s = v.home;                       // 홈 수비 장면
    if (!s.atk && s.ballDepth < a.maxDepth) { hit = v; break; }
  }
  if (!hit) { hit = M.v81(); }
  M.setView('broadcast'); M.qaPause(true); M.qaStep(0);
  return { v: hit };
}
"""


def shot(pg, name):
    f = os.path.join(OUT, name + '.png')
    pg.screenshot(path=f)
    return f


def main():
    srv = None
    if not LIVE:
        srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                               cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1.0)
    try:
        with sync_playwright() as p:
            br = p.chromium.launch()
            pg = br.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=1, is_mobile=True, has_touch=True)
            errs = []
            pg.on('console', lambda m: errs.append(m.text[:200]) if m.type == 'error' else None)
            pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
            pg.goto(BASE + Q, wait_until='load')
            pg.wait_for_timeout(1600 if not LIVE else 2800)
            pg.evaluate("""() => { localStorage.clear(); DS.game.defaultState();
                const S = DS.game.state(); S.tut = {done:true, step:0, runs:1}; DS.game.save(); DS.game.renderAll(); DS.game.closeModal(); }""")
            pg.wait_for_timeout(300)
            pg.evaluate("() => document.querySelector('#screen-home [data-act=\"kickoff\"]').click()")
            pg.wait_for_timeout(2500)

            # ① 고정 장면 — 공을 박스 앞에 묶고 수비 대형이 정착한 모습 (ON/OFF · 중계/전체)
            for fix in (0, 1):
                for (name, side, x, y, frames, view) in [
                        ('defbox', 'away', 50, 92, 400, 'broadcast'),
                        ('defbox-wide', 'away', 50, 92, 400, 'full'),
                        ('defbox-full', 'away', 50, 100, 400, 'broadcast')]:
                    pg.evaluate(SEED_JS, 4242)
                    pg.evaluate(BUILD, {'hform': '4-4-2', 'htac': 'balanced', 'aform': '4-3-3', 'atac': 'balanced',
                                        'hovr': 62, 'aovr': 62})
                    r = pg.evaluate(SHOT_JS, {'fix': fix, 'side': side, 'x': x, 'y': y, 'frames': frames, 'view': view})
                    pg.wait_for_timeout(700)
                    shot(pg, 'v81-%s-fix%d' % (name, fix))
                    h = r['v']['home']
                    print('[%s fix=%d] ball %.1f · GK %s · DF %s | MF %s | FW %s' % (
                        name, fix, h['ballDepth'], (h['gk'] or {}).get('d'),
                        [(d['pos'], d['d']) for d in h['df']],
                        [(d['pos'], d['d']) for d in h['mf']],
                        [(d['pos'], d['d']) for d in h['fw']]), flush=True)

            # ② 실경기 — 상대가 공을 몰고 박스 안으로 들어온 순간
            for fix in (0, 1):
                pg.evaluate(SEED_JS, 777)
                pg.evaluate(BUILD, {'hform': '4-4-2', 'htac': 'balanced', 'aform': '4-3-3', 'atac': 'balanced',
                                    'hovr': 62, 'aovr': 62})
                r = pg.evaluate(INPLAY_JS, {'fix': fix, 'maxDepth': 20})
                pg.wait_for_timeout(700)
                shot(pg, 'v81-inplay-box-fix%d' % fix)
                h = r['v']['home']
                print('[inplay fix=%d] min %s · ball %.1f · DF %s | MF %s' % (
                    fix, r['v'].get('min'), h['ballDepth'], [(d['pos'], d['d'], d['sp'], d['sprint']) for d in h['df']],
                    [(d['pos'], d['d']) for d in h['mf']]), flush=True)
            print('ERRS', errs[:6], flush=True)
            br.close()
    finally:
        if srv:
            srv.terminate()


if __name__ == '__main__':
    main()
