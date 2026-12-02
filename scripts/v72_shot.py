"""v72 클로즈업 캡처 — 드리블 발끝 밀착 · 전술 화살표/말풍선.
사용: python3 qa_v72_shot.py [tag] [--live]
"""
import os, sys, time, json, subprocess

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', os.path.expanduser('~/.cache/ms-playwright'))
os.environ['LD_LIBRARY_PATH'] = '/workspace/.libs-chromium:' + os.environ.get('LD_LIBRARY_PATH', '')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 8772
TAG = sys.argv[1] if len(sys.argv) > 1 else 'after'
LIVE = '--live' in sys.argv
SHOT = os.path.join(REPO, 'preview/v72_qa')
os.makedirs(SHOT, exist_ok=True)
Q = '?v=72&b=75'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
errs = []


def main():
    srv = None
    if not LIVE:
        srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                               cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1.0)
    try:
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage',
                                          '--autoplay-policy=no-user-gesture-required'])
            ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=3,
                                 is_mobile=True, has_touch=True)
            pg = ctx.new_page()
            pg.on('console', lambda m: errs.append('console: ' + m.text[:200]) if m.type == 'error' else None)
            pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:200]))
            pg.on('response', lambda r: errs.append('http%d %s' % (r.status, r.url)) if r.status >= 400 else None)
            pg.goto(BASE + Q, wait_until='load')
            pg.wait_for_timeout(1200)
            pg.evaluate("() => localStorage.clear()")
            pg.reload(wait_until='load')
            pg.wait_for_timeout(1600)
            pg.evaluate("() => { const G = DS.game, S = G.state(); S.tut={done:true,step:0,runs:1}; G.save(); G.renderAll(); G.closeModal(); }")
            pg.wait_for_timeout(400)
            pg.click('#screen-home [data-act="kickoff"]', force=True)
            pg.wait_for_timeout(2600)
            # 컷인 끄기(전술 화살표·말풍선이 가려지지 않게)
            toggled = pg.evaluate("""() => {
              const b = [...document.querySelectorAll('button')].find(x => /컷인/.test(x.textContent||''));
              if (b && /ON/.test(b.textContent)) { b.click(); return true; } return false; }""")
            print('cutin off', toggled)

            # ── 드리블 클로즈업: 공 소유자가 움직일 때 ──
            got = 0
            t0 = time.time()
            while time.time() - t0 < 55 and got < 4:
                pg.wait_for_timeout(120)
                info = pg.evaluate("""() => { const v = DS.Match.v71(); const bs = DS.Match.ballScreen();
                    let c = null; try { c = DS.Match.v71().carrierOffset; } catch(e) {}
                    return {off: v.carrierOffset, carrier: v.carrier, phase: v.phase, bs: bs, min: v.min}; }""")
                if info.get('off') and info['off'].get('px') is not None and info['off']['px'] < 40:
                    bs = info['bs']
                    pg.screenshot(path=os.path.join(SHOT, TAG + '_dribble_%d.png' % got),
                                  clip={'x': max(0, bs['x'] - 110), 'y': max(0, bs['y'] - 80), 'width': 220, 'height': 160})
                    print('dribble shot', got, info['off'], 'min', info['min'])
                    got += 1
                    pg.wait_for_timeout(700)
            if not got:
                print('NO DRIBBLE SHOT')

            # ── 전술: 하프스페이스 침투 카드 ──
            buff = pg.evaluate("() => DS.Match.buffs()")
            pg.evaluate("() => DS.Match.qaCard('halfspace')")
            pg.wait_for_timeout(600)
            for i in range(10):
                pg.wait_for_timeout(420)
                st = pg.evaluate("() => { const v = DS.Match.v71(); return {phase: v.phase, buffs: DS.Match.buffs(), bubbles: v.bubbles.slice(-3), conf: DS.Match.v71().view.zoom}; }")
                pg.screenshot(path=os.path.join(SHOT, TAG + '_tac_%d.png' % i))
                if i == 2:
                    print('TAC', json.dumps(st, ensure_ascii=False)[:300])
            pg.screenshot(path=os.path.join(SHOT, TAG + '_tac_full.png'))
            print('ERRS', json.dumps(errs[:8], ensure_ascii=False))
            br.close()
    finally:
        if srv:
            srv.terminate()


main()
