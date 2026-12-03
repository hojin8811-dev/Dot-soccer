"""v75 A/B — 박스 수비 정지 장면에서 '수비수가 GK 뒤' 비율 (수정 OFF vs ON)."""
import os, sys, json, time, subprocess
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:/workspace/.cache/syslibs/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH', '')
from playwright.sync_api import sync_playwright
REPO = '/workspace/ds-v74'; PORT = 8819
CHROME = '/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome'
Q = '?v=' + os.environ.get('Q', '74&b=77')
src = open(os.path.join(REPO, 'scripts', 'v74_check.py'), encoding='utf-8').read()
BUILD_JS = src.split('BUILD_JS = r"""')[1].split('"""')[0]
SEED_JS = src.split('SEED_JS = r"""')[1].split('"""')[0]

RUN = r"""() => {
  const M = DS.Match;
  const out = {};
  function run(fix, frames) {
    if (M.running) { M.stop(); }
    M.start(Object.assign({}, window.__B)); M.speed = 1; M.qaPause(true);
    M.qaV75Fix(fix); M.qaV75(true);
    const trace = [];
    for (let f = 0; f < frames; f++) {
      M.qaHoldBall('away', 60, 108);
      M.qaStep(1);
      if (f % 60 === 0) { const v = M.v75().home; trace.push({ f: f, gk: v.gk.depth, df: v.df.map(function (p) { return [p.pos, p.depth, p.tdepth]; }) }); }
    }
    const c = M.qaV75Out(); M.qaV75(false); M.qaPause(false);
    c.trace = trace;
    return c;
  }
  out.off = run(false, 300);
  out.on = run(true, 300);
  return out;
}"""

srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=REPO,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.0)
try:
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        pg.goto(f'http://127.0.0.1:{PORT}/index.html{Q}', wait_until='load'); pg.wait_for_timeout(1400)
        pg.evaluate("() => localStorage.clear()"); pg.reload(wait_until='load'); pg.wait_for_timeout(1500)
        pg.evaluate("() => { const G=DS.game,S=G.state(); S.tut={done:true,step:0,runs:1}; G.save(); G.renderAll(); G.closeModal(); }")
        pg.click('#screen-home [data-act="kickoff"]', force=True); pg.wait_for_timeout(1500)
        for i, (hf, af) in enumerate([('4-4-2', '4-3-3'), ('4-3-3', '4-4-2'), ('5-3-2', '4-3-3')]):
            pg.evaluate(SEED_JS, 4242 + i)
            pg.evaluate(BUILD_JS, {'hform': hf, 'htac': 'balanced', 'aform': af, 'atac': 'balanced', 'hovr': 62, 'aovr': 62})
            r = pg.evaluate(RUN)
            for k in ('off', 'on'):
                c = r[k]
                print('%s v %s %s: behind %d/%d = %s%%  out %d/%d = %s%%  gapMin %s runMax %s' % (
                    hf, af, k, c['behind'], c['pairs'], c['behindPct'], c['outBehind'], c['outPairs'],
                    c['outBehindPct'], c['gapMin'], c['runMax']))
                print('   trace', json.dumps(c['trace'], ensure_ascii=False))
        print('errs', errs[:3])
        br.close()
finally:
    srv.terminate()
