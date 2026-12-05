#!/usr/bin/env python3
"""꼬마일레븐 FC v94c — 화면 캡처(작업용). theme · korean · toast · lobby 확인.

  python3 scripts/v94c_cap.py            # 기본 세트
  python3 scripts/v94c_cap.py squad club shop smatch match toast lobby
"""
import os, sys, time, subprocess
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu'
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('PORT', '8953'))
Q = os.environ.get('Q', '?v=94&b=99')
OUT = os.path.join(REPO, 'preview/v94c')
os.makedirs(OUT, exist_ok=True)
WHICH = sys.argv[1:] or ['lobby', 'squad', 'club', 'shop', 'smatch', 'match', 'toast']
BASE = 'http://127.0.0.1:%d/' % PORT
ERRS = []

CLEAN = r"""() => {
  const m = document.getElementById('m-sec'); if (m) { while (m.firstChild) m.removeChild(m.firstChild); m.classList.remove('on'); m.className = ''; }
  document.body.classList.remove('sec-open');
  const md = document.getElementById('modal'); if (md) { md.classList.remove('on'); md.innerHTML = ''; }
  document.querySelectorAll('.tut').forEach(e => e.remove());
  const S = DS.game.state(); S.totals.matches = Math.max(3, S.totals.matches || 0);
  S.tut = { done: true, step: 0, runs: 1 }; S.secretary.tut.done = true; S.secretary.found = true;
  S.guide = { done: {}, open: false, hidden: true };
  DS.game.save();
}"""


def hook(pg):
    pg.on('console', lambda m: ERRS.append('console: ' + m.text[:180]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:200]))


def boot(pg, vp=(844, 390), extra=''):
    pg.set_viewport_size({'width': vp[0], 'height': vp[1]})
    pg.goto(BASE + Q + '&notitle=1&noopening=1' + extra, wait_until='load')
    pg.wait_for_timeout(1500)
    pg.evaluate(CLEAN)
    pg.wait_for_timeout(300)


def shot(pg, name, vp=(844, 390)):
    p = os.path.join(OUT, 'v94c-%s-%dx%d.png' % (name, vp[0], vp[1]))
    pg.screenshot(path=p)
    print('  shot', os.path.relpath(p, REPO), flush=True)


def main():
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                           cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.9)
    try:
        with sync_playwright() as pw:
            b = pw.chromium.launch()
            pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=1)
            hook(pg)
            for vp in [(844, 390), (740, 360)]:
                boot(pg, vp)
                if 'lobby' in WHICH:
                    shot(pg, 'lobby', vp)
                    pg.evaluate("() => { document.querySelector('main').scrollTop = 400; }")
                    pg.wait_for_timeout(400)
                    shot(pg, 'lobby-scroll', vp)
                    pg.evaluate("() => { document.querySelector('main').scrollTop = 2000; }")
                    pg.wait_for_timeout(400)
                    shot(pg, 'lobby-bottom', vp)
                if 'squad' in WHICH:
                    pg.evaluate("() => DS.game.setTab('squad')")
                    pg.wait_for_timeout(600)
                    shot(pg, 'squad', vp)
                    pg.evaluate("() => { document.querySelector('main').scrollTop = 400; }")
                    pg.wait_for_timeout(400)
                    shot(pg, 'squad-scroll', vp)
                if 'club' in WHICH:
                    pg.evaluate("() => DS.game.setTab('club')")
                    for k in ['team', 'youth', 'record']:
                        pg.evaluate("(k) => document.querySelector('[data-act=clubsub][data-k=' + k + ']').click()", k)
                        pg.wait_for_timeout(600)
                        shot(pg, 'club-' + k, vp)
                        pg.evaluate("() => { document.querySelector('main').scrollTop = 350; }")
                        pg.wait_for_timeout(350)
                        shot(pg, 'club-%s-scroll' % k, vp)
                        pg.evaluate("() => { document.querySelector('main').scrollTop = 0; }")
                if 'shop' in WHICH:
                    pg.evaluate("() => DS.game.setTab('shop')")
                    pg.wait_for_timeout(700)
                    shot(pg, 'shop', vp)
                    pg.evaluate("() => { document.querySelector('main').scrollTop = 350; }")
                    pg.wait_for_timeout(350)
                    shot(pg, 'shop-scroll', vp)
                    pg.evaluate("() => { document.querySelector('main').scrollTop = 1200; }")
                    pg.wait_for_timeout(350)
                    shot(pg, 'shop-bottom', vp)
                if 'smatch' in WHICH:
                    pg.evaluate("() => DS.game.setTab('smatch')")
                    pg.wait_for_timeout(700)
                    shot(pg, 'smatch', vp)
                    pg.evaluate("() => { document.querySelector('main').scrollTop = 500; }")
                    pg.wait_for_timeout(400)
                    shot(pg, 'smatch-scroll', vp)
                    pg.evaluate("() => { document.querySelector('main').scrollTop = 2000; }")
                    pg.wait_for_timeout(400)
                    shot(pg, 'smatch-bottom', vp)
                if 'toast' in WHICH:
                    pg.evaluate("() => DS.game.setTab('home')")
                    pg.wait_for_timeout(400)
                    pg.evaluate("() => { const t = document.getElementById('toast'); t.textContent = '컨디션이 회복되었습니다 · 선수 11명 컨디션 +8'; t.classList.add('on'); }")
                    pg.wait_for_timeout(400)
                    shot(pg, 'toast', vp)
                if 'match' in WHICH:
                    pg.evaluate("() => DS.game.setTab('home')")
                    pg.wait_for_timeout(300)
                    pg.evaluate("() => { const a = document.querySelector('[data-act=kickoff]'); if (a) a.click(); }")
                    pg.wait_for_timeout(700)
                    shot(pg, 'match-kickoff-banner', vp)
                    pg.wait_for_timeout(2200)
                    shot(pg, 'match-inplay', vp)
                    pg.evaluate("() => { if (DS.Match && DS.Match.stop) DS.Match.stop(); }")
                    pg.wait_for_timeout(400)
                ERRS.clear()
            b.close()
    finally:
        srv.terminate()
    print('ERRS:', ERRS[:8])


if __name__ == '__main__':
    main()
