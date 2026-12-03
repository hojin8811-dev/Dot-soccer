"""v75 박스 수비 시나리오 정밀 프로브 — 공을 우리 박스에 붙이고 프레임별로 GK·DF 깊이를 본다.
사용: python3 scripts/v75_box.py [side] [y] [frames]
  side: away(우리 골문으로 공격) 기본 / home(상대 골문으로 공격)
"""
import os, sys, json, time, subprocess

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:/workspace/.cache/syslibs/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH', '')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('PORT', '8816'))
CHROME = '/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome'
BASE = 'http://127.0.0.1:%d/' % PORT
Q = '?v=' + os.environ.get('Q', '74&b=77')
HFORM = os.environ.get('HFORM', '4-4-2')
AFORM = os.environ.get('AFORM', '4-3-3')
ATKSIDE = sys.argv[1] if len(sys.argv) > 1 else 'away'
Y0 = int(sys.argv[2]) if len(sys.argv) > 2 else 106
NF = int(sys.argv[3]) if len(sys.argv) > 3 else 240
STEP = int(os.environ.get('STEP', '10'))

src = open(os.path.join(REPO, 'scripts', 'v74_check.py'), encoding='utf-8').read()
BUILD_JS = src.split('BUILD_JS = r"""')[1].split('"""')[0]
SEED_JS = src.split('SEED_JS = r"""')[1].split('"""')[0]

SNAP_JS = """() => {
  const v = DS.Match.v75();
  const def = v.%s, atk = v.%s;
  return { min: v.min, phase: v.phase,
    ball: { y: v.min === null ? null : null },
    d: { ball: def.ballDepth, gk: def.gk ? def.gk.depth : null, gkty: def.gk ? def.gk.tdepth : null,
         rush: def.gk ? def.gk.rush : null,
         df: def.df.map(function (p) { return [p.pos, p.depth, p.tdepth, p.kind, p.gap]; }) },
    a: { gk: atk.gk ? atk.gk.depth : null,
         df: atk.df.map(function (p) { return [p.pos, p.depth, p.tdepth, p.kind]; }) } };
}"""


def main():
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                           cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.0)
    errs = []
    try:
        with sync_playwright() as pw:
            br = pw.chromium.launch(executable_path=CHROME, args=['--no-sandbox', '--disable-dev-shm-usage'])
            ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=1)
            pg = ctx.new_page()
            pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:300]))
            pg.on('console', lambda m: errs.append('console: ' + m.text[:300]) if m.type == 'error' else None)
            pg.goto(BASE + Q, wait_until='load')
            pg.wait_for_timeout(1400)
            pg.evaluate("() => localStorage.clear()")
            pg.reload(wait_until='load')
            pg.wait_for_timeout(1500)
            pg.evaluate("""() => { const G = DS.game, S = G.state(); S.tut = {done:true,step:0,runs:1}; G.save(); G.renderAll(); G.closeModal(); }""")
            pg.wait_for_timeout(300)
            pg.click('#screen-home [data-act="kickoff"]', force=True)
            pg.wait_for_timeout(1600)
            pg.evaluate(SEED_JS, 4242)
            pg.evaluate(BUILD_JS, {'hform': HFORM, 'htac': 'balanced', 'aform': AFORM, 'atac': 'balanced',
                                   'hovr': 62, 'aovr': 62})
            pg.evaluate("""() => { const M = DS.Match; if (M.running) { M.stop(); }
              M.start(Object.assign({}, window.__B)); M.speed = 1; M.qaPause(true); }""")
            pg.wait_for_timeout(300)
            print('drib', pg.evaluate("(a) => DS.Match.debugDribble(a, %d)" % Y0, ATKSIDE), flush=True)
            # 공격 방향 기준 수비 팀
            defside = 'home' if ATKSIDE == 'away' else 'away'
            worst = []
            for i in range(NF // STEP + 1):
                s = pg.evaluate(SNAP_JS % (defside, ATKSIDE))
                worst.append(s)
                print('T%03d' % (i * STEP), json.dumps(s, ensure_ascii=False), flush=True)
                pg.evaluate("() => DS.Match.qaStep(%d)" % STEP)
                if os.environ.get('HOLD'):
                    pg.evaluate("(a) => DS.Match.debugDribble(a[0], a[1])", [ATKSIDE, Y0])
            br.close()
    finally:
        srv.terminate()
    print('ERRS', errs[:5], flush=True)


main()
