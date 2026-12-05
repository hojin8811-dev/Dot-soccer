#!/usr/bin/env python3
"""꼬마일레븐 FC v95 — 캐릭터 모션 캡처/계측(작업용).

  python3 scripts/v95_cap.py run pose goal perf
"""
import os, sys, time, json, subprocess
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu'
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('PORT', '8973'))
Q = os.environ.get('Q', '?v=95&b=100')
OUT = os.path.join(REPO, 'preview/v95')
os.makedirs(OUT, exist_ok=True)
WHICH = sys.argv[1:] or ['run', 'pose', 'goal']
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


def start(pg, vp=(844, 390)):
    pg.set_viewport_size({'width': vp[0], 'height': vp[1]})
    pg.goto(BASE + Q + '&notitle=1&noopening=1', wait_until='load')
    pg.wait_for_timeout(1400)
    pg.evaluate(CLEAN)
    pg.wait_for_timeout(250)
    pg.evaluate("() => DS.game.setTab('home')")
    pg.wait_for_timeout(250)
    pg.evaluate("() => { const a = document.querySelector('[data-act=kickoff]'); if (a) a.click(); }")
    pg.wait_for_timeout(4200)
    # 컷인/말풍선이 화면을 가리지 않게
    pg.evaluate("() => { if (DS.Match.setCutin) DS.Match.setCutin(false); }")


def shot(pg, name, vp=(844, 390)):
    p = os.path.join(OUT, 'v95-%s-%dx%d.png' % (name, vp[0], vp[1]))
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
            pg.on('console', lambda m: ERRS.append('console: ' + m.text[:180]) if m.type == 'error' else None)
            pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:200]))
            errs = pg
            start(pg)
            print('state0', json.dumps(pg.evaluate("() => DS.Match.v95()"), ensure_ascii=False)[:600])

            if 'run' in WHICH:
                pg.evaluate("() => DS.Match.debugDribble('home', 62)")
                pg.wait_for_timeout(700)
                for i in range(6):
                    shot(pg, 'run-%d' % i)
                    pg.wait_for_timeout(120)
                pg.evaluate("() => DS.Match.qaV95Reset()")
                pg.wait_for_timeout(1200)
                st = pg.evaluate("() => DS.Match.v95()")
                print('run-state', json.dumps(st, ensure_ascii=False)[:600])

            if 'pose' in WHICH:
                from PIL import Image
                for pose in ['kick', 'pass', 'tackle', 'header', 'dive', 'celebrate', 'run', 'idle']:
                    r = pg.evaluate("(p) => DS.Match.qaV95Pose(p, 'home')", pose)
                    pg.wait_for_timeout(170)
                    pg.evaluate("() => DS.Match.qaPause(true)")
                    pg.wait_for_timeout(90)
                    r = pg.evaluate("(p) => DS.Match.qaV95Pose(p, 'home')", pose)
                    pg.wait_for_timeout(90)
                    shot(pg, 'pose-' + pose)
                    if r:
                        p = os.path.join(OUT, 'v95-pose-%s-844x390.png' % pose)
                        im = Image.open(p)
                        cx, cy = int(r['px']), int(r['py'])
                        box = (max(0, cx - 50), max(0, cy - 46), min(844, cx + 50), min(390, cy + 12))
                        im.crop(box).resize(((box[2] - box[0]) * 6, (box[3] - box[1]) * 6), Image.NEAREST).save(
                            os.path.join(OUT, '_zoom-%s.png' % pose))
                        print('  zoom', pose, box, flush=True)
                    print('  pose', pose, r, flush=True)
                    pg.evaluate("() => DS.Match.qaPause(false)")

            if 'goal' in WHICH:
                pg.evaluate("() => DS.Match.qaGoal('home')")
                for i in range(5):
                    pg.wait_for_timeout(260)
                    shot(pg, 'goal-%d' % i)
                pg.wait_for_timeout(1200)
                shot(pg, 'goal-celeb')

            if 'perf' in WHICH:
                for sp in (1, 3):
                    pg.evaluate("(s) => DS.Match.setSpeed(s)", sp)
                    pg.wait_for_timeout(800)
                    r = pg.evaluate("""() => new Promise(res => {
                        const M = DS.Match; let n = 0; const t0 = performance.now(); const frames = [];
                        let last = t0;
                        function tick() {
                          const now = performance.now();
                          frames.push(now - last); last = now; n++;
                          if (now - t0 < 3000) { requestAnimationFrame(tick); }
                          else {
                            frames.sort((a,b)=>a-b);
                            const sum = frames.reduce((a,b)=>a+b,0);
                            res({ fps: Math.round(frames.length / ((now - t0)/1000) * 10)/10,
                                  avgMs: Math.round(sum/frames.length*100)/100 === 0 ? 0 : Math.round(sum/frames.length*100)/100,
                                  p95Ms: Math.round(frames[Math.floor(frames.length*0.95)]*100)/100,
                                  frames: frames.length, st: M.v95() });
                          }
                        }
                        requestAnimationFrame(tick);
                    })""")
                    print('perf x%d' % sp, json.dumps(r, ensure_ascii=False)[:700])
                    shot(pg, 'perf-x%d' % sp)

            b.close()
    finally:
        srv.terminate()
    print('ERRS:', ERRS[:8])


if __name__ == '__main__':
    main()
