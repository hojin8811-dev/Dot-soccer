"""v75 작업용 계측 프로브 — 수비수 ↔ GK 전후 질서.
사용: python3 scripts/v75_probe.py            # 기본(전 경기 누적 + 박스 시나리오)
      python3 scripts/v75_probe.py box        # 박스 시나리오만 자세히
"""
import os, sys, json, time, subprocess

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:/workspace/.cache/syslibs/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH', '')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('PORT', '8815'))
CHROME = '/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome'
BASE = 'http://127.0.0.1:%d/' % PORT
Q = '?v=' + os.environ.get('Q', '74&b=77')
MODES = sys.argv[1:] or ['all']

src = open(os.path.join(REPO, 'scripts', 'v74_check.py'), encoding='utf-8').read()
BUILD_JS = src.split('BUILD_JS = r"""')[1].split('"""')[0]
SEED_JS = src.split('SEED_JS = r"""')[1].split('"""')[0]

RESULT = []


def out(tag, obj):
    print(tag, json.dumps(obj, ensure_ascii=False), flush=True)
    RESULT.append((tag, obj))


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
            pg.wait_for_timeout(1500)
            pg.evaluate("() => localStorage.clear()")
            pg.reload(wait_until='load')
            pg.wait_for_timeout(1600)
            pg.evaluate("""() => { const G = DS.game, S = G.state(); S.tut = {done:true,step:0,runs:1}; G.save(); G.renderAll(); G.closeModal(); }""")
            pg.wait_for_timeout(300)
            pg.click('#screen-home [data-act="kickoff"]', force=True)
            pg.wait_for_timeout(1800)
            print('hooks', pg.evaluate("() => ({ v75: typeof DS.Match.v75, qaV75: typeof DS.Match.qaV75, qaStep: typeof DS.Match.qaStep })"), flush=True)

            if 'all' in MODES:
                # ── A) 풀 경기 누적 ──
                combos = [('4-4-2', '4-3-3'), ('4-3-3', '4-4-2'), ('5-3-2', '4-3-3'), ('4-2-3-1', '4-4-2')]
                for hf, af in combos:
                    for k in range(3):
                        pg.evaluate(SEED_JS, 9000 + k * 7)
                        pg.evaluate(BUILD_JS, {'hform': hf, 'htac': 'balanced', 'aform': af, 'atac': 'balanced',
                                               'hovr': 64, 'aovr': 64})
                        r = pg.evaluate("""(seed) => {
                          const M = DS.Match; if (M.running) { M.stop(); }
                          M.start(Object.assign({}, window.__B)); M.speed = 3;
                          M.qaV75(true);
                          const res = M.qaSim({ maxMin: 100 });
                          const c = M.qaV75Out();
                          M.qaV75(false);
                          return { res: { h: res.home, a: res.away, shots: res.shots, xg: res.xg }, c: c };
                        }""", 9000 + k * 7)
                        out('%s v %s #%d' % (hf, af, k), r)

            if 'all' in MODES or 'box' in MODES:
                # ── B) 박스 시나리오: 상대 공격수가 우리 박스에서 공을 몬다 ──
                pg.evaluate(SEED_JS, 4242)
                pg.evaluate(BUILD_JS, {'hform': '4-4-2', 'htac': 'balanced', 'aform': '4-3-3', 'atac': 'balanced',
                                       'hovr': 62, 'aovr': 62})
                pg.evaluate("""() => { const M = DS.Match; if (M.running) { M.stop(); }
                  M.start(Object.assign({}, window.__B)); M.speed = 1; M.qaPause(true); }""")
                pg.wait_for_timeout(300)
                print('drib', pg.evaluate("() => DS.Match.debugDribble('away', 104)"), flush=True)
                rows = []
                for i in range(14):
                    snap = pg.evaluate("""() => { for (let i = 0; i < 20; i++) { DS.Match.qaStep(1); }
                      const v = DS.Match.v75(); const b = v.home;
                      return { min: v.min, phase: v.phase, ball: { x: b.ballY === null ? null : b.ballY, d: b.ballDepth },
                        gk: b.gk, behind: b.behind,
                        df: b.df.map(function (p) { return [p.pos, p.y, p.ty, p.depth, p.tdepth, p.kind, p.gap]; }) }; }""")
                    rows.append(snap)
                    print('T%02d' % i, json.dumps(snap, ensure_ascii=False), flush=True)
                out('box_rows', rows)
            br.close()
    finally:
        srv.terminate()
    print('ERRS', errs[:5], flush=True)


main()
