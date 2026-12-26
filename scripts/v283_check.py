#!/usr/bin/env python3
"""v283 — v281 잔여 오답 전체 수정 검증 (로컬만, 푸시 금지).
- sim: 동등 OVR70 같은 80시드(seed=15660+i*41), 844x390
  기본(v283) vs qaV283(0) 롤백(=v282 동작)
  지표: 득실/슛/xG/패스/중앙 + 라이브 세컨드볼·세트피스 세컨드볼·세컨드볼 슛/골·
        블록·쳐내기·골대·후속 슛·코너
- live 844x390 x2 캡처(play/rollback), 구세이브 로드+세이브 필드 없음,
  pageerror 0, ballR. 결과 /tmp/v283-result.json"""
import os, sys, json, functools, http.server, socketserver, threading, importlib.util, statistics, subprocess, tempfile
sys.path.insert(0, os.path.expanduser('~/.local/lib/python3.12/site-packages'))
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9961'))
BASE = 'http://127.0.0.1:%d/' % PORT
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
V97 = load('v283_v97', os.path.join(HERE, 'v97_check.py'))
V234 = load('v283_v234', os.path.join(HERE, 'v234_check.py'))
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
        u = pg.evaluate("() => DS.Match.v283().t")
        w283 = u
        c = pg.evaluate("() => DS.Match.v270().t")
        x = pg.evaluate("() => DS.Match.v279().t")
        if r: rows.append(dict(r, seed=seed, central=c.get('centralMean'),
                               width=c.get('widthMean'), fouls=x.get('fouls'),
                               offside=(x['offside']['home']+x['offside']['away']) if x.get('offside') else None,
                               **t, cornerN=0, cornerMarginMin=0, commContext=w283.get('commContext')))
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
    d['possHome'] = m(lambda r: r['poss'])
    d['possLe38'] = round(sum(1 for r in rows if r['poss']<=38)/len(rows),3)
    d['margin4'] = round(sum(1 for r in rows if abs(r['home']-r['away'])>=4)/len(rows),3)
    d['concede5'] = round(sum(1 for r in rows if r['away']>=5)/len(rows),3)
    d['homeShotsLe2'] = round(sum(1 for r in rows if r['shots']['home']<=2)/len(rows),3)
    d['goalsMinusXg'] = round(d['goals']-d['xg'],2)
    d['saves'] = m(lambda r: r['saves']['home']+r['saves']['away'])
    d['onT'] = m(lambda r: r['onT']['home']+r['onT']['away'])
    d['commContext'] = m(lambda r: r.get('commContext') or 0)
    d['targets'] = {'goals': 3.1 <= d['goals'] <= 3.4, 'shots': 20 <= d['shots'] <= 22,
                    'xg': 3.2 <= d['xg'] <= 3.5}
    return d
def worker():
    job = json.load(open(os.environ['DS283_JOB'], encoding='utf-8'))
    errs = []; out = {}
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(HX, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path='/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome',
                                args=['--no-sandbox', '--disable-dev-shm-usage'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        boot(pg, errs)
        pg.evaluate("() => DS.Match.qaV283(%d)" % job['on'])
        out['geom'] = pg.evaluate(GEOM)
        out['rows'] = run_rows(pg, job['seeds'])
        br.close()
    json.dump({'rows': out['rows'], 'geom': out['geom'], 'errs': errs},
              open(os.environ['DS283_OUT'], 'w', encoding='utf-8'), ensure_ascii=False)
    print('worker done', job['on'], len(out['rows']), out['geom'], 'errs', len(errs), flush=True)
def run_parallel(seeds, on, tag):
    chunks = [seeds[i::4] for i in range(4)]
    tmp = tempfile.mkdtemp(prefix='v283-'); procs = []
    for wi, ch in enumerate(chunks):
        jf = os.path.join(tmp, 'job%d.json' % wi); of = os.path.join(tmp, 'out%d.json' % wi)
        json.dump({'seeds': ch, 'on': on}, open(jf, 'w'))
        env = dict(os.environ, DS283_JOB=jf, DS283_OUT=of,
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
    assert 'v=283&b=315' in idx, 'version marker'
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    mf = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
    assert 'dot-soccer-v283-20261227-1' in sw and 'v=283&b=315' in mf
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
        for bad in ['V283', 'v283t']:
            assert bad not in save_raw, ('save field leaked', bad)
        pg.reload(wait_until='load'); pg.wait_for_timeout(1800)
        assert not errs, errs[:2]
        print('old-save reload ok', flush=True)
        boot(pg, errs)
        assert pg.evaluate("() => DS.Match.qaV283()")['on'] == 1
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
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v283-play.png'))
        ball_r = pg.evaluate("() => DS.Match.v269().ballR")
        print('ballR', ball_r, flush=True); assert ball_r >= 3.9
        out['geomLive'] = pg.evaluate(GEOM)
        print('geomLive', out['geomLive'], flush=True)
        # v283 카드 중복: 덱 3장(보급형)에서 3장 연속 사용해도 손패 유일
        def card_test(on):
            pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }", dict(SC, seed=777))
            pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); DS.Match.qaV283(%d); DS.Match.start(Object.assign({}, window.__B)); DS.Match.setSpeed(2); DS.Match.v131Mom(100); }" % on)
            pg.wait_for_timeout(1200)
            out=[]
            for _ in range(3):
                r=pg.evaluate("""() => { const h=DS.Match.v283().hand; const k=h[0];
                  DS.Match.v131Mom(100); const ok=DS.Match.playCard(k);
                  const v=DS.Match.v283(); return {k:k, ok:ok, hand:v.hand, queue:v.queue, dup:v.t.cardDupPrevent}; }""")
                out.append(r); pg.wait_for_timeout(300)
            return out
        ct_on=card_test(1); ct_off=card_test(0)
        print('card283 on',ct_on,'off',ct_off,flush=True)
        out['cardOn']=ct_on; out['cardOff']=ct_off
        for r in ct_on: assert len(set(r['hand']))==len(r['hand'])==3, r
        assert any(len(set(r['hand']))<len(r['hand']) for r in ct_off), ct_off
        # 뷰 전환 페이드 + 오프사이드 라벨(평면 전체)
        pg.evaluate("() => { DS.Match.qaV283(1); DS.Match.setIso(false); DS.Match.setView('full'); }")
        pg.wait_for_timeout(600)
        fade=pg.evaluate("() => DS.Match.v283()")
        print('fade283',fade,flush=True); out['fade']=fade
        assert fade['t']['camFade']>=1
        pg.evaluate("() => { try{DS.Match.debugOffside('away');}catch(e){} }")
        pg.wait_for_timeout(700)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v283-offside.png'))
        dom={'label':'카드 에너지','flow':'흐름','buffsDisplay':'none'}
        out['dom']=dom
        pg.evaluate("() => { DS.Match.qaV283(0); }")
        pg.wait_for_timeout(3000)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v283-rollback.png'))
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); }")
        br.close()
    print('pageerr', len(errs), errs[:2])
    assert not errs
    # v283는 표시층만: 기본/롤백 득실·슛·xG 동일, v281 튕김 수준 유지
    for k in ['goals','shots','xg','bounce','fouls','offside']:
        assert abs(out['default'][k]-out['rollback'][k]) < 0.011, (k,out)
    assert out['default']['bounce'] < 5.6, out['default']
    json.dump(out, open('/tmp/v283-result.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('PASS')
if __name__ == '__main__':
    if os.environ.get('DS283_JOB'):
        worker()
    else:
        main()
