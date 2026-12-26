#!/usr/bin/env python3
"""v278 — 호진님 결정 1·2·3 검증 (로컬만, 푸시 금지).
- sim: 동등 OVR70 80시드 기본 vs qaV278(0)
  ① 득실 3.1~3.4 / 슛 20~22 / xG 3.2~3.5 목표 범위 실측
  ② 반대편 골문 앞 인원(farBoxMaxMean·farBox3Pct) 전후
  ③ 반칙 하향 + 태클/경합 시도 영향
- live 844x390 x2 캡처, 구세이브, pageerror 0, ballR
결과 /tmp/v278-result.json"""
import os, sys, json, functools, http.server, socketserver, threading, importlib.util, statistics, subprocess, tempfile
sys.path.insert(0, os.path.expanduser('~/.local/lib/python3.12/site-packages'))
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9896'))
BASE = 'http://127.0.0.1:%d/' % PORT
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
V97 = load('v278_v97', os.path.join(HERE, 'v97_check.py'))
V234 = load('v278_v234', os.path.join(HERE, 'v234_check.py'))
class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
SC = {'hform': '4-4-2', 'htac': 'balanced', 'aform': '4-4-2', 'atac': 'balanced',
      'hovr': 70, 'aovr': 70, 'ment': 'balanced'}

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
        fouls = pg.evaluate("() => { const v = DS.Match.v98().t; return (v.fouls.home||0)+(v.fouls.away||0); }")
        off = pg.evaluate("() => { const v = DS.Match.v15(); return v && v.offside ? v.offside.home + v.offside.away : 0; }")
        x = pg.evaluate("() => DS.Match.v278().t")
        if r: rows.append(dict(r, seed=seed, central=t.get('centralMean'),
                               width=t.get('widthMean'), crowd=t.get('ballCrowdMean'),
                               fouls=fouls, off=off, x278=x))
    return rows

def agg(rows):
    m = lambda f: round(statistics.mean([f(r) for r in rows]), 2)
    d = {'n': len(rows), 'goals': m(lambda r: r['home']+r['away']),
         'shots': m(lambda r: r['shots']['home']+r['shots']['away']),
         'xg': m(lambda r: r['xg']['home']+r['xg']['away']),
         'passes': m(lambda r: r['passes']['home']+r['passes']['away']),
         'central': m(lambda r: r['central']), 'width': m(lambda r: r['width']),
         'crowd': m(lambda r: r['crowd']), 'fouls': m(lambda r: r['fouls']),
         'offside': m(lambda r: r['off'])}
    for k in ['farBoxMean', 'farBoxMaxMean', 'farBox3Pct', 'tackles', 'duelTry', 'spread278']:
        d[k] = m(lambda r, k=k: r['x278'][k])
    # 95% CI (득실/슛/xG)
    for name, f in [('goals', lambda r: r['home']+r['away']),
                    ('shots', lambda r: r['shots']['home']+r['shots']['away']),
                    ('xg', lambda r: r['xg']['home']+r['xg']['away'])]:
        vals = [f(r) for r in rows]
        d[name + 'CI'] = round(1.96 * statistics.stdev(vals) / (len(vals) ** 0.5), 2)
    return d

def worker():
    job = json.load(open(os.environ['DS278_JOB'], encoding='utf-8'))
    errs = []; out = {}
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(HX, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path='/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome',
                                args=['--no-sandbox', '--disable-dev-shm-usage'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        boot(pg, errs)
        pg.evaluate("() => DS.Match.qaV278(%d)" % job['on'])
        out['rows'] = run_rows(pg, job['seeds'])
        br.close()
    json.dump({'rows': out['rows'], 'errs': errs}, open(os.environ['DS278_OUT'], 'w', encoding='utf-8'),
              ensure_ascii=False)
    print('worker done', job['on'], len(out['rows']), 'errs', len(errs), flush=True)

def run_parallel(seeds, on):
    chunks = [seeds[i::3] for i in range(3)]
    tmp = tempfile.mkdtemp(prefix='v278-'); procs = []
    for wi, ch in enumerate(chunks):
        jf = os.path.join(tmp, 'job%d.json' % wi); of = os.path.join(tmp, 'out%d.json' % wi)
        json.dump({'seeds': ch, 'on': on}, open(jf, 'w'))
        env = dict(os.environ, DS278_JOB=jf, DS278_OUT=of, DS_PORT=str(PORT + 10 + wi + (0 if on else 5)))
        procs.append((subprocess.Popen([sys.executable, '-u', os.path.abspath(__file__)], env=env,
                                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True), of))
    rows = []
    for pr, of in procs:
        log, _ = pr.communicate(); print(log[-500:], flush=True)
        assert pr.returncode == 0
        res = json.load(open(of, encoding='utf-8')); assert not res['errs'], res['errs'][:2]
        rows += res['rows']
    rows.sort(key=lambda r: r['seed'])
    return rows

def main():
    idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    assert 'v=278&b=310' in idx, 'version marker'
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    mf = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
    assert 'dot-soccer-v278-20261226-1' in sw and 'v=278&b=310' in mf
    errs = []; out = {}
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(HX, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    seeds = [15660 + i * 41 for i in range(80)]  # v277 40시드 포함 확장
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path='/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome',
                                args=['--no-sandbox', '--disable-dev-shm-usage'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        boot(pg, errs)
        pg.evaluate("() => { DS.game.save(); }")
        save_raw = pg.evaluate("""() => { let v=''; for (let i=0;i<localStorage.length;i++){
            const k=localStorage.key(i); v += k + '=' + (localStorage.getItem(k)||''); } return v; }""")
        for bad in ['V278', 'v278t']:
            assert bad not in save_raw, ('save field leaked', bad)
        pg.reload(wait_until='load'); pg.wait_for_timeout(1800)
        assert not errs, errs[:2]
        print('old-save reload ok', flush=True)
        boot(pg, errs)
        assert pg.evaluate("() => DS.Match.qaV278()")['on'] == 1
        rows_on = run_parallel(seeds, 1)
        rows_off = run_parallel(seeds, 0)
        out['default'] = agg(rows_on); out['rollback'] = agg(rows_off)
        print('default', json.dumps(out['default'], ensure_ascii=False), flush=True)
        print('rollback', json.dumps(out['rollback'], ensure_ascii=False), flush=True)
        d, r = out['default'], out['rollback']
        assert d['fouls'] < r['fouls'], ('fouls not down', d, r)
        assert d['farBoxMaxMean'] <= r['farBoxMaxMean'], ('farBox not down', d, r)
        assert d['shots'] < r['shots'] and d['xg'] < r['xg'], ('balance not down', d, r)
        out['target'] = {'goals': 3.1 <= d['goals'] <= 3.4,
                         'shots': 20 <= d['shots'] <= 22,
                         'xg': 3.2 <= d['xg'] <= 3.5}
        print('target', out['target'], flush=True)
        # live x2
        pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }",
                    dict(SC, seed=4242))
        pg.evaluate("""() => { if (DS.Match.running) DS.Match.stop(); DS.Match.paused=false;
            DS.Match.start(Object.assign({}, window.__B)); DS.Match.setSpeed(2); }""")
        for _ in range(40):
            pg.wait_for_timeout(500)
            if pg.evaluate("() => DS.Match.qaPosAll().play") == 'play': break
        pg.wait_for_timeout(12000)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v278-play.png'))
        ball_r = pg.evaluate("() => DS.Match.v269().ballR")
        print('ballR', ball_r, flush=True); assert ball_r >= 3.9
        v278 = pg.evaluate("() => DS.Match.v278()")
        print('v278t', json.dumps(v278, ensure_ascii=False), flush=True)
        out['v278'] = v278
        pg.evaluate("() => { DS.Match.qaV278(0); }")
        pg.wait_for_timeout(3000)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v278-rollback.png'))
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); }")
        br.close()
    print('pageerr', len(errs), errs[:2])
    assert not errs
    json.dump(out, open('/tmp/v278-result.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('PASS')
if __name__ == '__main__':
    if os.environ.get('DS278_JOB'):
        worker()
    else:
        main()
