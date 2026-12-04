#!/usr/bin/env python3
"""v81 수비 블록 시각 확인 — 공-골문을 함께 담는 중간 줌 + 전체 뷰(공격 시 3줄)."""
import os, sys, json, time, subprocess
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu'
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('PORT', '8886'))
Q = '?v=81&b=84&notitle=1'
OUT = os.path.join(REPO, 'preview/v81')
os.makedirs(OUT, exist_ok=True)
src = open(os.path.join(REPO, 'scripts/v81_check.py'), encoding='utf-8').read()
BUILD = src.split('BUILD = r"""')[1].split('"""')[0]
SEED = src.split('SEED = r"""')[1].split('"""')[0]

SHOT = r"""
(a) => {
  const M = DS.Match;
  if (M.running) { M.stop(); }
  M.start(Object.assign({}, window.__B));
  M.speed = 1; M.qaPause(true); M.qaV81Fix(!!a.fix);
  if (a.mode === 'hold') {
    for (let f = 0; f < a.frames; f++) { M.qaHoldBall('away', a.x, a.y); M.qaStep(1); }
  } else {
    for (let f = 0; f < 60 * 60 * 9; f++) {
      M.qaStep(1);
      const v = M.v81();
      if (v.home.atk && v.home.ballDepth > a.lo && v.home.ballDepth < a.hi) { break; }
    }
  }
  M.qaPause(true);
  const v = M.v81();
  const mouth = M.v63().pts.ownMouth;
  const scr = M.v63().pts;
  // 공과 골문을 함께 담는다
  const b = M.v71().ball;
  const bp = M.scrOf ? M.scrOf(b.x, b.y) : null;
  return { v: v, mouth: mouth, ball: b, bp: bp, zoom: M.viewState ? M.viewState() : null };
}
"""


def main():
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                           cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1)
    try:
        with sync_playwright() as p:
            br = p.chromium.launch()
            pg = br.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2, is_mobile=True, has_touch=True)
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
            pg.goto('http://127.0.0.1:%d/%s' % (PORT, Q), wait_until='load')
            pg.wait_for_timeout(1500)
            pg.evaluate("""() => { localStorage.clear(); DS.game.defaultState();
                const S = DS.game.state(); S.tut = {done:true,step:0,runs:1}; DS.game.save(); DS.game.renderAll(); DS.game.closeModal(); }""")
            pg.evaluate("() => document.querySelector('#screen-home [data-act=\"kickoff\"]').click()")
            pg.wait_for_timeout(2400)
            for fix in (0, 1):
                pg.evaluate(SEED, 4242)
                pg.evaluate(BUILD, {'hform': '4-4-2', 'htac': 'balanced', 'aform': '4-3-3', 'atac': 'balanced', 'hovr': 62, 'aovr': 62})
                r = pg.evaluate(SHOT, {'fix': fix, 'mode': 'hold', 'x': 52, 'y': 92, 'frames': 420})
                # 공과 골문 중간으로 카메라를 옮기고 줌 1.7
                pg.evaluate("""() => { const M = DS.Match, v = M.v63().pts;
                    const b = M.v71().ball;
                    const p1 = M.v63().pts.ownMouth; const p2 = M.v63().pts.ball || null;
                    M.qaCam((p1.x + (p2 ? p2.x : p1.x)) / 2, (p1.y + (p2 ? p2.y : p1.y)) / 2, 1.7); }""")
                pg.wait_for_timeout(600)
                pg.screenshot(path=os.path.join(OUT, 'v81-block-fix%d.png' % fix))
                h = r['v']['home']
                print('[block fix=%d] ball %s · DF %s' % (fix, r['ball'], [(d['pos'], d['d'], d['x']) for d in h['df']]), flush=True)
            # 공격 3줄(전체 뷰)
            for fix in (1,):
                pg.evaluate(SEED, 999)
                pg.evaluate(BUILD, {'hform': '4-4-2', 'htac': 'balanced', 'aform': '4-3-3', 'atac': 'balanced', 'hovr': 62, 'aovr': 62})
                r = pg.evaluate(SHOT, {'fix': fix, 'mode': 'atk', 'lo': 68, 'hi': 84})
                pg.evaluate("() => DS.Match.setView('full')")
                pg.wait_for_timeout(700)
                pg.screenshot(path=os.path.join(OUT, 'v81-attack-full.png'))
                print('[atk] min %s home atk %s ballDepth %s | DF %s | MF %s | FW %s'
                      % (r['v'].get('min'), r['v']['home']['atk'], r['v']['home']['ballDepth'],
                         [d['d'] for d in r['v']['home']['df']], [d['d'] for d in r['v']['home']['mf']],
                         [d['d'] for d in r['v']['home']['fw']]), flush=True)
            print('ERRS', errs[:4], flush=True)
            br.close()
    finally:
        srv.terminate()


if __name__ == '__main__':
    main()
