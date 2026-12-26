#!/usr/bin/env python3
"""v280 — v279 표시층 + 템포 레이어(V280) 병합 검증 (로컬만, 푸시 금지).
- sim: 동등 OVR70 같은 80시드(seed=15660+i*41)
  ① 844x390 기본 vs qaV280(0) 롤백(=v279 동작, 슛 22.64/득실 3.45/xG 3.25 기대)
  ② 화면 높이 흔들림: 844x360 / 844x430 기본 80시드 (SPR_H 계단 구간이 달라짐)
  기하 가드: 측정 전 캔버스 W/H 기록, SPR_H=round(clamp(H*0.084,20,42)) 계산.
- live 844x390 x2 캡처(play/rollback), 구세이브 로드+세이브 필드 없음,
  pageerror 0, ballR. 결과 /tmp/v280-result.json"""
import os, sys, json, functools, http.server, socketserver, threading, importlib.util, statistics, subprocess, tempfile
sys.path.insert(0, os.path.expanduser('~/.local/lib/python3.12/site-packages'))
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9936'))
BASE = 'http://127.0.0.1:%d/' % PORT
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
V97 = load('v280_v97', os.path.join(HERE, 'v97_check.py'))
V234 = load('v280_v234', os.path.join(HERE, 'v234_check.py'))
class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
SC = {'hform': '4-4-2', 'htac': 'balanced', 'aform': '4-4-2', 'atac': 'balanced',
      'hovr': 70, 'aovr': 70, 'ment': 'balanced'}
GEOM = """() => { const cv = document.getElementById('m-pitch');
  const r = cv ? cv.getBoundingClientRect() : null;
  return { canvasAttr: cv ? [cv.width, cv.height] : null,
           canvasRect: r ? [Math.round(r.width*10)/10, Math.round(r.height*10)/10] : null,
           ballR: DS.Match.v269 ? DS.Match.v269().ballR : null }; }"""
def spr_h(h): return round(max(20, min(42, h * 0.084)))

def boot(pg, errs):
    pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
    pg.goto(BASE + '?lang=ko&notitle=1&noopening=1', wait_until='load')
    pg.wait_for_timeout(1800); pg.evaluate(V97.CLEAN); pg.wait_for_timeout(300)
    pg.evaluate("() => { try { DS.game.act('kickoff'); } catch(e){} }")
    pg.wait_for_timeout(1800)
    pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); if (DS.Match.qaSetFxSeed) DS.Match.qaSetFxSeed(777); }")

def run_rows(pg, seeds):
    rows = []
    for seed in seeds:
        pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }",
                    dict(SC, seed=seed))
        r = pg.evaluate(V234.SIM, {'seed': seed})
        t = pg.evaluate("() => DS.Match.v270().t")
        x = pg.evaluate("() => DS.Match.v279().t")
        z = pg.evaluate("() => DS.Match.v280().t")
        if r: rows.append(dict(r, seed=seed, central=t.get('centralMean'),
                               width=t.get('widthMean'), crowd=t.get('ballCrowdMean'),
                               fouls=x.get('fouls'), offside=(x['offside']['home']+x['offside']['away']) if x.get('offside') else None,
                               tempoN=z.get('tempoN'), closeN=z.get('closeN')))
    return rows

def agg(rows):
    m = lambda f: round(statistics.mean([f(r) for r in rows]), 2)
    d = {'n': len(rows), 'goals': m(lambda r: r['home']+r['away']),
         'shots': m(lambda r: r['shots']['home']+r['shots']['away']),
         'xg': m(lambda r: r['xg']['home']+r['xg']['away']),
         'passes': m(lambda r: r['passes']['home']+r['passes']['away']),
         'central': m(lambda r: r['central']), 'width': m(lambda r: r['width']),
         'crowd': m(lambda r: r['crowd']), 'fouls': m(lambda r: r['fouls']),
         'offside': m(lambda r: r['offside']),
         'tempoN': m(lambda r: r['tempoN']), 'closeN': m(lambda r: r['closeN'])}
    for name, f in [('goals', lambda r: r['home']+r['away']),
                    ('shots', lambda r: r['shots']['home']+r['shots']['away']),
                    ('xg', lambda r: r['xg']['home']+r['xg']['away'])]:
        vals = [f(r) for r in rows]
        d[name + 'CI'] = round(1.96 * statistics.stdev(vals) / (len(vals) ** 0.5), 2)
    d['targets'] = {'goals': 3.1 <= d['goals'] <= 3.4, 'shots': 20 <= d['shots'] <= 22,
                    'xg': 3.2 <= d['xg'] <= 3.5}
    return d

def worker():
    job = json.load(open(os.environ['DS280_JOB'], encoding='utf-8'))
    errs = []; out = {}
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(HX, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path='/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome',
                                args=['--no-sandbox', '--disable-dev-shm-usage'])
        pg = br.new_page(viewport={'width': 844, 'height': job['vh']})
        boot(pg, errs)
        pg.evaluate("() => DS.Match.qaV280(%d)" % job['on'])
        out['geom'] = pg.evaluate(GEOM)
        out['rows'] = run_rows(pg, job['seeds'])
        br.close()
    json.dump({'rows': out['rows'], 'geom': out['geom'], 'errs': errs},
              open(os.environ['DS280_OUT'], 'w', encoding='utf-8'), ensure_ascii=False)
    print('worker done', job['on'], job['vh'], len(out['rows']), out['geom'], 'errs', len(errs), flush=True)

def run_parallel(seeds, on, vh, tag):
    chunks = [seeds[i::3] for i in range(3)]
    tmp = tempfile.mkdtemp(prefix='v280-'); procs = []
    for wi, ch in enumerate(chunks):
        jf = os.path.join(tmp, 'job%d.json' % wi); of = os.path.join(tmp, 'out%d.json' % wi)
        json.dump({'seeds': ch, 'on': on, 'vh': vh}, open(jf, 'w'))
        env = dict(os.environ, DS280_JOB=jf, DS280_OUT=of,
                   DS_PORT=str(PORT + 10 + wi + (0 if on else 5) + (vh % 100)))
        procs.append((subprocess.Popen([sys.executable, '-u', os.path.abspath(__file__)], env=env,
                                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True), of))
    rows = []; geoms = []
    for pr, of in procs:
        log, _ = pr.communicate(); print(tag, log[-400:], flush=True)
        assert pr.returncode == 0
        res = json.load(open(of, encoding='utf-8')); assert not res['errs'], res['errs'][:2]
        rows += res['rows']; geoms.append(res['geom'])
    rows.sort(key=lambda r: r['seed'])
    g = geoms[0]
    assert all(x['canvasAttr'] == g['canvasAttr'] for x in geoms), geoms
    g = dict(g, sprH=spr_h(g['canvasAttr'][1]) if g['canvasAttr'] else None)
    return rows, g

def main():
    idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    assert 'v=280&b=312' in idx, 'version marker'
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    mf = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
    assert 'dot-soccer-v280-20261226-1' in sw and 'v=280&b=312' in mf
    bundle = open(os.path.join(REPO, 'css', 'bundle.css'), encoding='utf-8').read()
    assert 'v279 — 영상' in bundle, 'bundle stale (v279 ticker CSS missing)'
    errs = []; out = {}
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(HX, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    seeds = [15660 + i * 41 for i in range(80)]
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path='/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome',
                                args=['--no-sandbox', '--disable-dev-shm-usage'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        boot(pg, errs)
        pg.evaluate("() => { DS.game.save(); }")
        save_raw = pg.evaluate("""() => { let v=''; for (let i=0;i<localStorage.length;i++){
            const k=localStorage.key(i); v += k + '=' + (localStorage.getItem(k)||''); } return v; }""")
        for bad in ['V280', 'v280t']:
            assert bad not in save_raw, ('save field leaked', bad)
        pg.reload(wait_until='load'); pg.wait_for_timeout(1800)
        assert not errs, errs[:2]
        print('old-save reload ok', flush=True)
        boot(pg, errs)
        assert pg.evaluate("() => DS.Match.qaV280()")['on'] == 1
        assert pg.evaluate("() => DS.Match.qaV279()")['on'] == 1
        for tag, on, vh in [('default390', 1, 390), ('rollback390', 0, 390),
                            ('default360', 1, 360), ('default430', 1, 430)]:
            rows, geom = run_parallel(seeds, on, vh, tag)
            out[tag] = agg(rows); out[tag + 'Geom'] = geom
            print(tag, json.dumps(out[tag], ensure_ascii=False), geom, flush=True)
        # live x2 844x390
        pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }",
                    dict(SC, seed=4242))
        pg.evaluate("""() => { if (DS.Match.running) DS.Match.stop(); DS.Match.paused=false;
            DS.Match.start(Object.assign({}, window.__B)); DS.Match.setSpeed(2); }""")
        for _ in range(40):
            pg.wait_for_timeout(500)
            if pg.evaluate("() => DS.Match.qaPosAll().play") == 'play': break
        pg.wait_for_timeout(6000)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v280-play.png'))
        ball_r = pg.evaluate("() => DS.Match.v269().ballR")
        print('ballR', ball_r, flush=True); assert ball_r >= 3.9
        out['geomLive'] = pg.evaluate(GEOM)
        print('geomLive', out['geomLive'], flush=True)
        pg.evaluate("() => { DS.Match.qaV280(0); }")
        pg.wait_for_timeout(3000)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v280-rollback.png'))
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); }")
        br.close()
    print('pageerr', len(errs), errs[:2])
    assert not errs
    json.dump(out, open('/tmp/v280-result.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('PASS')
if __name__ == '__main__':
    if os.environ.get('DS280_JOB'):
        worker()
    else:
        main()
