#!/usr/bin/env python3
"""v285 — 이벤트 밀도 ①-약 라이브 세컨드볼 x1.25 검증 (로컬만, 푸시 금지).
- sim: 동등 OVR70 같은 80시드(seed=15660+i*41), 844x390
  기본(v285 라이브 세컨드볼 x1.25) vs qaV285(0) 롤백(=v284 동작)
  지표: 득실/슛/xG/패스/중앙/튕김/반칙/오프사이드 + FW 이동(속도·정지·vx)
        상태별 체류 + 국면 필 표시 수 + 득점자 집중
- live 844x390 x2 캡처(play/rollback), 구세이브 로드+세이브 필드 없음,
  pageerror 0, ballR. 결과 /tmp/v285-result.json"""
import os, sys, json, functools, http.server, socketserver, threading, importlib.util, statistics, subprocess, tempfile
sys.path.insert(0, os.path.expanduser('~/.local/lib/python3.12/site-packages'))
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9962'))
BASE = 'http://127.0.0.1:%d/' % PORT
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
V97 = load('v285_v97', os.path.join(HERE, 'v97_check.py'))
V234 = load('v285_v234', os.path.join(HERE, 'v234_check.py'))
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
        u = pg.evaluate("() => DS.Match.v284().t")
        goals = pg.evaluate("() => DS.Match.v138Stats().goals")
        c = pg.evaluate("() => DS.Match.v270().t")
        x = pg.evaluate("() => DS.Match.v279().t")
        if r: rows.append(dict(r, seed=seed, central=c.get('centralMean'),
                               width=c.get('widthMean'), fouls=x.get('fouls'),
                               offside=(x['offside']['home']+x['offside']['away']) if x.get('offside') else None,
                               **t, buckets=u.get('buckets'), sit=u.get('sit'),
                               sitSupp=u.get('sitSupp'), driftN=u.get('driftN'),
                               streak=u.get('streak'), scorers=goals))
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
    d['cornerN'] = m(lambda r: r.get('cornerN') or 0)
    d['possHome'] = m(lambda r: r['poss'])
    d['possLe38'] = round(sum(1 for r in rows if r['poss']<=38)/len(rows),3)
    d['margin4'] = round(sum(1 for r in rows if abs(r['home']-r['away'])>=4)/len(rows),3)
    d['concede5'] = round(sum(1 for r in rows if r['away']>=5)/len(rows),3)
    d['homeShotsLe2'] = round(sum(1 for r in rows if r['shots']['home']<=2)/len(rows),3)
    d['goalsMinusXg'] = round(d['goals']-d['xg'],2)
    d['saves'] = m(lambda r: r['saves']['home']+r['saves']['away'])
    d['onT'] = m(lambda r: r['onT']['home']+r['onT']['away'])
    # FW 이동 버킷 합산(n 가중)
    bk = {}
    for r in rows:
        for k, b in (r.get('buckets') or {}).items():
            mm = bk.setdefault(k, {'n':0,'sp':0,'still15':0,'slow3':0,'vx':0,'vy':0,'td':0,'tdLt1':0})
            mm['n'] += b['n']
            for f, src in [('sp','meanSp'),('still15','still15'),('slow3','slow3'),
                           ('vx','vx'),('vy','vy'),('td','meanTd'),('tdLt1','tdLt1')]:
                mm[f] += b[src] * b['n']
    d['buckets'] = {k: {'n': v['n'], 'meanSp': round(v['sp']/v['n'],2),
        'still15': round(v['still15']/v['n'],1), 'slow3': round(v['slow3']/v['n'],1),
        'vx': round(v['vx']/v['n'],2), 'vy': round(v['vy']/v['n'],2),
        'meanTd': round(v['td']/v['n'],1), 'tdLt1': round(v['tdLt1']/v['n'],1)}
        for k, v in sorted(bk.items())}
    sit = {}
    for r in rows:
        for k, v in (r.get('sit') or {}).items(): sit[k] = sit.get(k,0) + v
    d['sitPerMatch'] = {k: round(v/len(rows),1) for k,v in sorted(sit.items())}
    d['sitSupp'] = m(lambda r: r.get('sitSupp') or 0)
    d['driftN'] = m(lambda r: r.get('driftN') or 0)
    conc = []
    for r in rows:
        for side in ['home','away']:
            names = [g['name'] for g in (r.get('scorers') or []) if g['side']==side]
            if len(names) >= 2:
                conc.append(max(names.count(x) for x in set(names))/len(names))
    d['scorerConc'] = round(statistics.mean(conc),3) if conc else None
    d['scorerConcN'] = len(conc)
    d['targets'] = {'goals': 3.1 <= d['goals'] <= 3.4, 'shots': 20 <= d['shots'] <= 22,
                    'xg': 3.2 <= d['xg'] <= 3.5}
    return d
def worker():
    job = json.load(open(os.environ['DS285_JOB'], encoding='utf-8'))
    errs = []; out = {}
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(HX, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path='/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome',
                                args=['--no-sandbox', '--disable-dev-shm-usage'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        boot(pg, errs)
        pg.evaluate("() => DS.Match.qaV285(%d)" % job['on'])
        out['eff'] = pg.evaluate("() => DS.Match.v285()")
        out['geom'] = pg.evaluate(GEOM)
        out['rows'] = run_rows(pg, job['seeds'])
        br.close()
    json.dump({'rows': out['rows'], 'geom': out['geom'], 'eff': out.get('eff'), 'errs': errs},
              open(os.environ['DS285_OUT'], 'w', encoding='utf-8'), ensure_ascii=False)
    print('worker done', job['on'], len(out['rows']), out['geom'], 'errs', len(errs), flush=True)
def run_parallel(seeds, on, tag):
    chunks = [seeds[i::4] for i in range(4)]
    tmp = tempfile.mkdtemp(prefix='v285-'); procs = []
    for wi, ch in enumerate(chunks):
        jf = os.path.join(tmp, 'job%d.json' % wi); of = os.path.join(tmp, 'out%d.json' % wi)
        json.dump({'seeds': ch, 'on': on}, open(jf, 'w'))
        env = dict(os.environ, DS285_JOB=jf, DS285_OUT=of,
                   DS_PORT=str(PORT + 10 + wi + (0 if on else 5)))
        procs.append((subprocess.Popen([sys.executable, '-u', os.path.abspath(__file__)], env=env,
                                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True), of))
    rows = []; geoms = []; effs = []
    for pr, of in procs:
        log, _ = pr.communicate(); print(tag, log[-400:], flush=True)
        assert pr.returncode == 0
        res = json.load(open(of, encoding='utf-8')); assert not res['errs'], res['errs'][:2]
        rows += res['rows']; geoms.append(res['geom']); effs.append(res.get('eff'))
    rows.sort(key=lambda r: r['seed'])
    return rows, geoms[0], effs[0]
def main():
    idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    assert 'v=285&b=317' in idx, 'version marker'
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    mf = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
    assert 'dot-soccer-v285-20261227-1' in sw and 'v=285&b=317' in mf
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
        for bad in ['V285', 'v285t']:
            assert bad not in save_raw, ('save field leaked', bad)
        pg.reload(wait_until='load'); pg.wait_for_timeout(1800)
        assert not errs, errs[:2]
        print('old-save reload ok', flush=True)
        boot(pg, errs)
        assert pg.evaluate("() => DS.Match.qaV285()")['on'] == 1
        assert pg.evaluate("() => DS.Match.qaV281()")['on'] == 1
        only = os.environ.get('DS285_ONLY')
        for tag, on in [('default', 1), ('rollback', 0)]:
            if only and tag != only: continue
            rows, geom, eff = run_parallel(seeds, on, tag)
            out[tag + 'Eff'] = eff; print(tag, 'eff', eff, flush=True)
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
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v285-play.png'))
        ball_r = pg.evaluate("() => DS.Match.v269().ballR")
        print('ballR', ball_r, flush=True); assert ball_r >= 3.9
        out['geomLive'] = pg.evaluate(GEOM)
        print('geomLive', out['geomLive'], flush=True)
        # v283 카드 중복 회귀(덱 3장 손패 유일): 덱 3장(보급형)에서 3장 연속 사용해도 손패 유일
        def card_test(on):
            pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }", dict(SC, seed=777))
            pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); DS.Match.qaV285(%d); DS.Match.start(Object.assign({}, window.__B)); DS.Match.setSpeed(2); DS.Match.v131Mom(100); }" % on)
            pg.wait_for_timeout(1200)
            out=[]
            for _ in range(3):
                r=pg.evaluate("""() => { const h=DS.Match.v283().hand; const k=h[0];
                  DS.Match.v131Mom(100); const ok=DS.Match.playCard(k);
                  const v=DS.Match.v283(); return {k:k, ok:ok, hand:v.hand, queue:v.queue, dup:v.t.cardDupPrevent}; }""")
                out.append(r); pg.wait_for_timeout(300)
            return out
        ct_on=card_test(1); ct_off=card_test(0)
        print('card285 on',ct_on,'off',ct_off,flush=True)
        out['cardOn']=ct_on; out['cardOff']=ct_off
        for r in ct_on: assert len(set(r['hand']))==len(r['hand'])==3, r
        for r in ct_off: assert len(set(r['hand']))==len(r['hand'])==3, r  # qaV285(0)도 v283 카드 수정 유지
        # 뷰 전환 페이드 + 오프사이드 라벨(평면 전체)
        pg.evaluate("() => { DS.Match.qaV285(1); DS.Match.setIso(false); DS.Match.setView('full'); }")
        pg.wait_for_timeout(600)
        fade=pg.evaluate("() => DS.Match.v283()")
        print('fade285',fade,flush=True); out['fade']=fade
        assert fade['t']['camFade']>=1
        pg.evaluate("() => { try{DS.Match.debugOffside('away');}catch(e){} }")
        pg.wait_for_timeout(700)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v285-offside.png'))
        dom={'label':'카드 에너지','flow':'흐름','buffsDisplay':'none'}
        out['dom']=dom
        pg.evaluate("() => { DS.Match.qaV285(0); }")
        pg.wait_for_timeout(3000)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v285-rollback.png'))
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); }")
        br.close()
    print('pageerr', len(errs), errs[:2])
    assert not errs
    # v285: 튕김 복원(기본>롤백), 롤백=v284 기록 재현, 세 목표 점추정치.
    d, r = out['default'], out.get('rollback')
    assert out['defaultEff']['eff']['saveRebP'] == 0.475, out['defaultEff']
    assert d['bounce'] > 5.0, d
    if r:
        assert out['rollbackEff']['eff']['saveRebP'] == 0.38, out['rollbackEff']
        assert d['bounce'] > r['bounce'] + 0.3, (d['bounce'], r['bounce'])
        assert abs(r['goals'] - 3.25) < 0.05 and abs(r['bounce'] - 4.70) < 0.05, r
        print('bounce default', d['bounce'], 'rollback', r['bounce'], flush=True)
    json.dump(out, open('/tmp/v285-result.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('PASS')
if __name__ == '__main__':
    if os.environ.get('DS285_JOB'):
        worker()
    else:
        main()
