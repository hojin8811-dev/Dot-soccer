#!/usr/bin/env python3
"""v282 — v281 잔여 오답 전체 수정 검증 (로컬만, 푸시 금지).
- sim: 동등 OVR70 같은 80시드(seed=15660+i*41), 844x390
  기본(v282) vs qaV282(0) 롤백(=v281 동작)
  지표: 득실/슛/xG/패스/중앙 + 라이브 세컨드볼·세트피스 세컨드볼·세컨드볼 슛/골·
        블록·쳐내기·골대·후속 슛·코너
- live 844x390 x2 캡처(play/rollback), 구세이브 로드+세이브 필드 없음,
  pageerror 0, ballR. 결과 /tmp/v282-result.json"""
import os, sys, json, functools, http.server, socketserver, threading, importlib.util, statistics, subprocess, tempfile
sys.path.insert(0, os.path.expanduser('~/.local/lib/python3.12/site-packages'))
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9961'))
BASE = 'http://127.0.0.1:%d/' % PORT
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
V97 = load('v282_v97', os.path.join(HERE, 'v97_check.py'))
V234 = load('v282_v234', os.path.join(HERE, 'v234_check.py'))
class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
SC = {'hform': '4-4-2', 'htac': 'balanced', 'aform': '4-4-2', 'atac': 'balanced',
      'hovr': 70, 'aovr': 70, 'ment': 'balanced'}
GEOM = """() => { const cv = document.getElementById('m-pitch');
  return { canvasAttr: cv ? [cv.width, cv.height] : null,
           ballR: DS.Match.v269 ? DS.Match.v269().ballR : null }; }"""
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
        t = pg.evaluate("() => DS.Match.v281().t")
        u = pg.evaluate("() => DS.Match.v282().t")
        c = pg.evaluate("() => DS.Match.v270().t")
        x = pg.evaluate("() => DS.Match.v279().t")
        if r: rows.append(dict(r, seed=seed, central=c.get('centralMean'),
                               width=c.get('widthMean'), fouls=x.get('fouls'),
                               offside=(x['offside']['home']+x['offside']['away']) if x.get('offside') else None,
                               **t, cornerN=u.get('cornerN'), cornerMarginMin=u.get('cornerMarginMin')))
    return rows
def agg(rows):
    m = lambda f: round(statistics.mean([f(r) for r in rows]), 2)
    d = {'n': len(rows), 'goals': m(lambda r: r['home']+r['away']),
         'shots': m(lambda r: r['shots']['home']+r['shots']['away']),
         'xg': m(lambda r: r['xg']['home']+r['xg']['away']),
         'passes': m(lambda r: r['passes']['home']+r['passes']['away']),
         'central': m(lambda r: r['central']), 'width': m(lambda r: r['width']),
         'fouls': m(lambda r: r['fouls']), 'offside': m(lambda r: r['offside'])}
    for k in ['liveSecond','saveReb','blockSecond','spSecond','rebShot','rebGoal',
              'rebWin','rebClear','parry','postReb','block','follow','quick','corners',
              'saveRebTry','saveRebLive','spTry','spLive','atkRoll','atkRollWin','pill','pillSupp']:
        d[k] = m(lambda r, k=k: r[k])
    d['bounce'] = round(d['liveSecond'] + d['spSecond'], 2)
    for name, f in [('goals', lambda r: r['home']+r['away']),
                    ('shots', lambda r: r['shots']['home']+r['shots']['away']),
                    ('xg', lambda r: r['xg']['home']+r['xg']['away']),
                    ('bounce', lambda r: r['liveSecond']+r['spSecond'])]:
        vals = [f(r) for r in rows]
        d[name + 'CI'] = round(1.96 * statistics.stdev(vals) / (len(vals) ** 0.5), 2)
    shares = [r['shots']['home']/max(1,r['shots']['home']+r['shots']['away']) for r in rows]
    d['shotShareHome'] = round(statistics.mean(shares),3)
    d['oneSided80'] = round(sum(1 for x in shares if x<=0.2 or x>=0.8)/len(shares),3)
    d['shotDiffAbs'] = round(statistics.mean([abs(r['shots']['home']-r['shots']['away']) for r in rows]),2)
    d['cornerN'] = m(lambda r: r['cornerN'] or 0)
    d['targets'] = {'goals': 3.1 <= d['goals'] <= 3.4, 'shots': 20 <= d['shots'] <= 22,
                    'xg': 3.2 <= d['xg'] <= 3.5}
    return d
def worker():
    job = json.load(open(os.environ['DS282_JOB'], encoding='utf-8'))
    errs = []; out = {}
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(HX, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path='/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome',
                                args=['--no-sandbox', '--disable-dev-shm-usage'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        boot(pg, errs)
        pg.evaluate("() => DS.Match.qaV282(%d)" % job['on'])
        out['geom'] = pg.evaluate(GEOM)
        out['rows'] = run_rows(pg, job['seeds'])
        br.close()
    json.dump({'rows': out['rows'], 'geom': out['geom'], 'errs': errs},
              open(os.environ['DS282_OUT'], 'w', encoding='utf-8'), ensure_ascii=False)
    print('worker done', job['on'], len(out['rows']), out['geom'], 'errs', len(errs), flush=True)
def run_parallel(seeds, on, tag):
    chunks = [seeds[i::4] for i in range(4)]
    tmp = tempfile.mkdtemp(prefix='v282-'); procs = []
    for wi, ch in enumerate(chunks):
        jf = os.path.join(tmp, 'job%d.json' % wi); of = os.path.join(tmp, 'out%d.json' % wi)
        json.dump({'seeds': ch, 'on': on}, open(jf, 'w'))
        env = dict(os.environ, DS282_JOB=jf, DS282_OUT=of,
                   DS_PORT=str(PORT + 10 + wi + (0 if on else 5)))
        procs.append((subprocess.Popen([sys.executable, '-u', os.path.abspath(__file__)], env=env,
                                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True), of))
    rows = []; geoms = []
    for pr, of in procs:
        log, _ = pr.communicate(); print(tag, log[-400:], flush=True)
        assert pr.returncode == 0
        res = json.load(open(of, encoding='utf-8')); assert not res['errs'], res['errs'][:2]
        rows += res['rows']; geoms.append(res['geom'])
    rows.sort(key=lambda r: r['seed'])
    return rows, geoms[0]
def main():
    idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    assert 'v=282&b=314' in idx, 'version marker'
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    mf = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
    assert 'dot-soccer-v282-20261226-1' in sw and 'v=282&b=314' in mf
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
        for bad in ['V282', 'v282t']:
            assert bad not in save_raw, ('save field leaked', bad)
        pg.reload(wait_until='load'); pg.wait_for_timeout(1800)
        assert not errs, errs[:2]
        print('old-save reload ok', flush=True)
        boot(pg, errs)
        assert pg.evaluate("() => DS.Match.qaV282()")['on'] == 1
        assert pg.evaluate("() => DS.Match.qaV281()")['on'] == 1
        for tag, on in [('default', 1), ('rollback', 0)]:
            rows, geom = run_parallel(seeds, on, tag)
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
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v282-play.png'))
        ball_r = pg.evaluate("() => DS.Match.v269().ballR")
        print('ballR', ball_r, flush=True); assert ball_r >= 3.9
        out['geomLive'] = pg.evaluate(GEOM)
        print('geomLive', out['geomLive'], flush=True)
        dom = pg.evaluate("""() => { const q=id=>document.getElementById(id);
          DS.Match.v131Mom(90);
          const tl=q('m-tl-chips'); const vals=tl?tl.querySelector('.tl-vals'):null;
          return {label:(q('m-mom-lbl')||{}).textContent, flow:(q('m-flow')||{}).textContent,
            buffsDisplay:(q('m-buffs')||{}).style?.display,
            tlText: tl?tl.innerText.replace(/\\n/g,'/'):'',
            valsSW: vals?vals.scrollWidth:null, valsCW: vals?vals.clientWidth:null,
            valsH: vals?vals.clientHeight:null}; }""")
        print('dom282', dom, flush=True); out['dom']=dom
        assert dom['label']=='카드 에너지' and dom['flow'].startswith('흐름'), dom
        assert dom['buffsDisplay']=='none', dom
        pg.evaluate("() => { DS.Match.qaV282(0); }")
        pg.wait_for_timeout(3000)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v282-rollback.png'))
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); }")
        br.close()
    print('pageerr', len(errs), errs[:2])
    assert not errs
    # v282는 표시층만: 기본/롤백 득실·슛·xG 동일, v281 튕김 수준 유지
    for k in ['goals','shots','xg','bounce','fouls','offside']:
        assert abs(out['default'][k]-out['rollback'][k]) < 0.011, (k,out)
    assert out['default']['bounce'] < 5.6, out['default']
    json.dump(out, open('/tmp/v282-result.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('PASS')
if __name__ == '__main__':
    if os.environ.get('DS282_JOB'):
        worker()
    else:
        main()
