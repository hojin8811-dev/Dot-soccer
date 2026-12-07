#!/usr/bin/env python3
"""v100 개발용 빠른 부팅 검사 — 로비·경기 부팅 · JS 오류 · BGM 테마/클라이맥스 · 독/엠블럼 배치.

  python3 scripts/v100_dev.py            # 로비 + 1경기 + BGM 3테마
  python3 scripts/v100_dev.py shot       # 스크린샷 preview/v100/dev-*.png
"""
import os, sys, subprocess, time, json
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu'
from playwright.sync_api import sync_playwright  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('PORT', '9077'))
Q = '?v=100&b=111'
OUT = os.path.join(REPO, 'preview/v100')
os.makedirs(OUT, exist_ok=True)

CLEAN = """() => {
  try { localStorage.clear(); } catch (e) {}
  document.getElementById('title-splash').style.display = 'none';
  document.querySelectorAll('.opening').forEach(function (e) { e.style.display = 'none'; });
  if (window.__DS_SKIP_TITLE) { window.__DS_SKIP_TITLE(); }
}"""


def main():
    shot = 'shot' in sys.argv[1:]
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                           cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.0)
    errs = []
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required',
                                        '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
            pg = b.new_page(viewport={'width': 844, 'height': 390})
            msgs = []
            pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text) if m.type in ('error', 'warning') else None)
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.goto('http://127.0.0.1:%d/%s&notitle=1&noopening=1' % (PORT, Q), wait_until='load')
            pg.wait_for_timeout(1600)
            print('errs after boot:', pg.evaluate('() => window.__DS_ERRS'))
            print('emblemReady:', pg.evaluate('() => DS.Art.emblemReady()'))
            print('tabbar box:', pg.evaluate("() => { const r = document.querySelector('#tabbar').getBoundingClientRect(); return [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)]; }"))
            print('main margin-left:', pg.evaluate("() => getComputedStyle(document.querySelector('main')).marginLeft"))
            print('icon loaded:', pg.evaluate("() => { const i = document.querySelector('#tabbar img.tb-ico'); return [i.complete, i.naturalWidth, i.naturalHeight]; }"))
            print('overlap dock/main:', pg.evaluate("""() => {
                const d = document.querySelector('#tabbar').getBoundingClientRect();
                const cards = [...document.querySelectorAll('#screen-home .card')].map(e => e.getBoundingClientRect());
                return cards.filter(r => r.left < d.right - 0.5).length;
            }"""))
            if shot:
                pg.screenshot(path=os.path.join(OUT, 'dev-lobby-844x390.png'))
            # BGM
            print('bgm lobby:', pg.evaluate("() => { try { DS.Bgm.unlock(); DS.Bgm.play('lobby'); } catch(e){ return 'ERR '+e; } return null; }"))
            pg.wait_for_timeout(1200)
            print('bgm state:', pg.evaluate('() => DS.Bgm.state()'))
            print('bgm meter:', pg.evaluate('() => DS.Bgm.meter()'))
            for th in ('match', 'bigmatch'):
                pg.evaluate("(t) => { DS.Bgm.play(t, 0); }", th)
                pg.wait_for_timeout(900)
                print('theme', th, pg.evaluate('() => DS.Bgm.meter()'), pg.evaluate('() => DS.Bgm.state().theme'))
            print('climax:', pg.evaluate("() => { DS.Bgm.setIntensity('climax'); return DS.Bgm.v100(); }"))
            pg.wait_for_timeout(700)
            print('climax meter:', pg.evaluate('() => DS.Bgm.meter()'))
            print('normal:', pg.evaluate("() => { DS.Bgm.setIntensity('normal'); return DS.Bgm.state().intensity; }"))
            print('score:', json.dumps(pg.evaluate('() => DS.Bgm.score()'), ensure_ascii=False))
            print('cfg big?', pg.evaluate("() => { return DS.Game && DS.Game.qaCfg ? 'has qaCfg' : 'no'; }"))
            print('errs end:', pg.evaluate('() => window.__DS_ERRS'))
            print('console:', msgs[:8])
            b.close()
    finally:
        srv.terminate()
    if errs:
        print('PAGE ERRORS:', errs[:5])
        return 1
    return 0


sys.exit(main())
