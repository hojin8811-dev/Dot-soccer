#!/usr/bin/env python3
"""v286 — 판정 기하 기준 캔버스 고정(안 B) 검증 (로컬만, 푸시 금지).
- sim: 동등 OVR70 같은 80시드(seed=15660+i*41)
  기본(qaV286 on) 4개 화면 844x390/844x320/844x430/390x844 — 시드별 지표 완전 일치 단언
  + 롤백 qaV286(0) 844x390 — 기본과 시드별 완전 일치 단언(=기준 화면 v285 동작 유지)
- live 844x390 x2 캡처(play/rollback), 구세이브 로드+세이브 필드 없음,
  pageerror 0, ballR. 결과 /tmp/v286-result.json
  DS286_N=<시드수> 로 축소 실행 가능(스모크)."""
import os, sys, json, functools, http.server, socketserver, threading, importlib.util, statistics, subprocess, tempfile
sys.path.insert(0, os.path.expanduser('~/.local/lib/python3.12/site-packages'))
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9966'))
BASE = 'http://127.0.0.1:%d/' % PORT
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
V97 = load('v286_v97', os.path.join(HERE, 'v97_check.py'))
V234 = load('v286_v234', os.path.join(HERE, 'v234_check.py'))
class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
SC = {'hform': '4-4-2', 'htac': 'balanced', 'aform': '4-4-2', 'atac': 'balanced',
      'hovr': 70, 'aovr': 70, 'ment': 'balanced'}
CONDS = [('844x390', 844, 390), ('844x320', 844, 320),
         ('844x430', 844, 430), ('390x844', 390, 844)]
GEOM = """() => { const cv = document.getElementById('m-pitch');
  return { canvasAttr: cv ? [cv.width, cv.height] : null,
           ballR: DS.Match.v269 ? DS.Match.v269().ballR : null,
           v286: DS.Match.v286() }; }"""
def boot(pg, errs):
    pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
    pg.set_default_timeout(600000)
    pg.goto(BASE + '?lang=ko&notitle=1&noopening=1', wait_until='load', timeout=180000)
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
        t = pg.evaluate("() => DS.Match.v281().t")
        c = pg.evaluate("() => DS.Match.v270().t")
        x = pg.evaluate("() => DS.Match.v279().t")
        if r: rows.append({
            'seed': seed, 'home': r['home'], 'away': r['away'],
            'shotsH': r['shots']['home'], 'shotsA': r['shots']['away'],
            'xgH': r['xg']['home'], 'xgA': r['xg']['away'],
            'passesH': r['passes']['home'], 'passesA': r['passes']['away'],
            'tacklesH': r['tackles']['home'], 'tacklesA': r['tackles']['away'],
            'savesH': r['saves']['home'], 'savesA': r['saves']['away'],
            'onTH': r['onT']['home'], 'onTA': r['onT']['away'],
            'poss': r['poss'], 'steps': r['steps'], 'clock': r['clock'],
            'central': c.get('centralMean'), 'width': c.get('widthMean'),
            'fouls': x.get('fouls'),
            'offside': (x['offside']['home'] + x['offside']['away']) if x.get('offside') else None,
            'liveSecond': t['liveSecond'], 'spSecond': t['spSecond'],
            'saveReb': t['saveReb'], 'rebShot': t['rebShot'], 'corners': t['corners']})
    return rows
def agg(rows):
    m = lambda f: round(statistics.mean([f(r) for r in rows]), 2)
    d = {'n': len(rows), 'goals': m(lambda r: r['home'] + r['away']),
         'shots': m(lambda r: r['shotsH'] + r['shotsA']),
         'xg': m(lambda r: r['xgH'] + r['xgA']),
         'passes': m(lambda r: r['passesH'] + r['passesA']),
         'central': m(lambda r: r['central']), 'width': m(lambda r: r['width']),
         'fouls': m(lambda r: r['fouls']), 'offside': m(lambda r: r['offside']),
         'bounce': m(lambda r: r['liveSecond'] + r['spSecond']),
         'rebShot': m(lambda r: r['rebShot']), 'corners': m(lambda r: r['corners']),
         'possHome': m(lambda r: r['poss'])}
    for name, f in [('goals', lambda r: r['home'] + r['away']),
                    ('shots', lambda r: r['shotsH'] + r['shotsA']),
                    ('xg', lambda r: r['xgH'] + r['xgA']),
                    ('bounce', lambda r: r['liveSecond'] + r['spSecond'])]:
        vals = [f(r) for r in rows]
        d[name + 'CI'] = round(1.96 * statistics.stdev(vals) / (len(vals) ** 0.5), 2) if len(vals) > 1 else 0
    d['targets'] = {'goals': 3.1 <= d['goals'] <= 3.4, 'shots': 20 <= d['shots'] <= 22,
                    'xg': 3.2 <= d['xg'] <= 3.5}
    return d
def worker():
    job = json.load(open(os.environ['DS286_JOB'], encoding='utf-8'))
    errs = []; out = {}
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(HX, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path='/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome',
                                args=['--no-sandbox', '--disable-dev-shm-usage'])
        pg = br.new_page(viewport={'width': job['vw'], 'height': job['vh']})
        boot(pg, errs)
        pg.evaluate("() => DS.Match.qaV286(%d)" % job['on'])
        out['geom'] = pg.evaluate(GEOM)
        # 평면 뷰 판정 기하도 같은 기준값인지 프로브 후 사선으로 복원
        pg.evaluate("() => DS.Match.setIso(false)")
        out['geomFlat'] = pg.evaluate(GEOM)
        pg.evaluate("() => DS.Match.setIso(true)")
        out['rows'] = run_rows(pg, job['seeds'])
        out['geomAfter'] = pg.evaluate(GEOM)
        br.close()
    json.dump({'rows': out['rows'], 'geom': out['geom'], 'geomFlat': out['geomFlat'],
               'geomAfter': out['geomAfter'], 'errs': errs},
              open(os.environ['DS286_OUT'], 'w', encoding='utf-8'), ensure_ascii=False)
    print('worker done', job['label'], 'on', job['on'], len(out['rows']),
          out['geom']['canvasAttr'], 'errs', len(errs), flush=True)
def run_parallel(seeds, on, label, vw, vh, port0):
    nw = int(os.environ.get('DS286_WORKERS', '4'))
    chunks = [seeds[i::nw] for i in range(nw)]
    tmp = tempfile.mkdtemp(prefix='v286-'); procs = []
    for wi, ch in enumerate(chunks):
        jf = os.path.join(tmp, 'job%d.json' % wi); of = os.path.join(tmp, 'out%d.json' % wi)
        json.dump({'seeds': ch, 'on': on, 'label': label, 'vw': vw, 'vh': vh}, open(jf, 'w'))
        env = dict(os.environ, DS286_JOB=jf, DS286_OUT=of, DS_PORT=str(port0 + wi))
        procs.append((subprocess.Popen([sys.executable, '-u', os.path.abspath(__file__)], env=env,
                                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True), of, jf, env))
        import time as _t; _t.sleep(2)
    rows = []; geoms = []; flats = []
    for pr, of, jf, env in procs:
        log, _ = pr.communicate(); print(label, log[-300:], flush=True)
        if pr.returncode != 0:
            print(label, 'worker retry', flush=True)
            pr = subprocess.Popen([sys.executable, '-u', os.path.abspath(__file__)], env=env,
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            log, _ = pr.communicate(); print(label, log[-300:], flush=True)
        assert pr.returncode == 0, log[-2000:]
        res = json.load(open(of, encoding='utf-8')); assert not res['errs'], res['errs'][:2]
        rows += res['rows']; geoms.append(res['geom']); flats.append(res['geomFlat'])
    rows.sort(key=lambda r: r['seed'])
    return rows, geoms[0], flats[0]
def diff_rows(a, b):
    """시드별 완전 일치 여부와 불일치 상세"""
    bm = {r['seed']: r for r in b}; bad = []
    for r in a:
        o = bm.get(r['seed'])
        if o is None or any(r[k] != o[k] for k in r if k != 'seed'):
            bad.append({'seed': r['seed'],
                        'keys': [k for k in r if k != 'seed' and (o is None or r[k] != o[k])]})
    return bad
def main():
    idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    assert 'v=286&b=318' in idx and 'v=285' not in idx, 'version marker'
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    mf = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
    assert 'dot-soccer-v286-20261228-1' in sw and 'v=286&b=318' in sw and 'v=286&b=318' in mf
    n = int(os.environ.get('DS286_N', '80'))
    seeds = [15660 + i * 41 for i in range(n)]
    errs = []; out = {'n': n, 'conds': {}, 'diff': {}}
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(HX, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path='/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome',
                                args=['--no-sandbox', '--disable-dev-shm-usage'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        boot(pg, errs)
        pg.evaluate("() => { DS.game.save(); }")
        save_raw = pg.evaluate("""() => { let v=''; for (let i=0;i<localStorage.length;i++){
            const k=localStorage.key(i); v += k + '=' + (localStorage.getItem(k)||''); } return v; }""")
        for bad in ['V286', 'v286t', 'judgeSprH']:
            assert bad not in save_raw, ('save field leaked', bad)
        pg.reload(wait_until='load'); pg.wait_for_timeout(1800)
        assert not errs, errs[:2]
        print('old-save reload ok', flush=True)
        boot(pg, errs)
        assert pg.evaluate("() => DS.Match.qaV286()")['on'] == 1
        assert pg.evaluate("() => DS.Match.qaV285()")['on'] == 1
        base_rows = None
        for ci, (label, vw, vh) in enumerate(CONDS):
            rows, geom, geom_flat = run_parallel(seeds, 1, label, vw, vh, PORT + 10 + ci * 10)
            out['conds'][label] = {'agg': agg(rows), 'geom': geom, 'geomFlat': geom_flat, 'rows': rows}
            print(label, json.dumps(out['conds'][label]['agg'], ensure_ascii=False),
                  geom['canvasAttr'], 'judge', geom['v286']['judge'],
                  'display', geom['v286']['display'], flush=True)
            if base_rows is None:
                base_rows = rows
            else:
                bad = diff_rows(base_rows, rows)
                out['diff'][label] = {'mismatchSeeds': len(bad), 'bad': bad[:5]}
                print('diff vs 844x390', label, 'mismatch', len(bad), '/', n, bad[:3], flush=True)
        rows_rb, geom_rb, geom_rb_flat = run_parallel(seeds, 0, 'rollback844x390', 844, 390, PORT + 60)
        out['rollback'] = {'agg': agg(rows_rb), 'geom': geom_rb, 'rows': rows_rb}
        bad_rb = diff_rows(base_rows, rows_rb)
        out['diff']['rollback844x390'] = {'mismatchSeeds': len(bad_rb), 'bad': bad_rb[:5]}
        print('rollback', json.dumps(out['rollback']['agg'], ensure_ascii=False),
              'mismatch vs default', len(bad_rb), '/', n, flush=True)
        # live x2 844x390
        pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }",
                    dict(SC, seed=4242))
        pg.evaluate("""() => { if (DS.Match.running) DS.Match.stop(); DS.Match.qaV286(1);
            DS.Match.paused=false; DS.Match.start(Object.assign({}, window.__B));
            DS.Match.setSpeed(2); }""")
        for _ in range(40):
            pg.wait_for_timeout(500)
            if pg.evaluate("() => DS.Match.qaPosAll().play") == 'play': break
        pg.wait_for_timeout(6000)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v286-play.png'))
        ball_r = pg.evaluate("() => DS.Match.v269().ballR")
        print('ballR', ball_r, flush=True); assert ball_r >= 3.9
        out['geomLive'] = pg.evaluate(GEOM)
        print('geomLive', out['geomLive'], flush=True)
        pg.evaluate("() => { DS.Match.qaV286(0); }")
        pg.wait_for_timeout(3000)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v286-rollback.png'))
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); }")
        br.close()
    print('pageerr', len(errs), errs[:2])
    assert not errs
    # 판정 기하 고정 단언: 4조건 judge 동일 + 기준 캔버스 값
    judges = [out['conds'][label]['geom']['v286']['judge'] for label, _, _ in CONDS]
    for j in judges:
        assert j['sprH'] == 28 and j['field'] == {'x': 0, 'y': 0, 'w': 690, 'h': 338}, j
    assert all(j == judges[0] for j in judges), judges
    out['judge'] = judges[0]
    flats = [out['conds'][label]['geomFlat']['v286']['judge'] for label, _, _ in CONDS]
    for j in flats:
        assert j['sprH'] == 28 and j['field'] == {'x': 0, 'y': 0, 'w': 690, 'h': 338} and not j['iso'], j
    assert all(j == flats[0] for j in flats), flats
    out['judgeFlat'] = flats[0]
    print('judgeFlat', flats[0], flush=True)
    json.dump(out, open('/tmp/v286-result.json', 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    mism = {k: v['mismatchSeeds'] for k, v in out['diff'].items()}
    print('mismatchSeeds', mism, flush=True)
    assert all(v == 0 for v in mism.values()), ('seed mismatch', mism)
    print('PASS')
if __name__ == '__main__':
    if os.environ.get('DS286_JOB'):
        worker()
    else:
        main()
