#!/usr/bin/env python3
"""v275 — 엔진 재설계 4단계: 밸런스 미세 조정 (2026-12-26 새벽).

- 동등 OVR70 같은 80시드 A/B: 기본(v275 on) vs 롤백(qaV275(0)=v274 동작)
  득실·슛·xG·패스·중앙 집중·평균 폭·간격·상태 진입 (목표 xG 3.2~3.5/슛 20~22/득실 3.1~3.4, 중앙<=11.28)
- 작전별 분리 측정: 홈 수비(defensive)/균형(balanced)/공격(attacking) 각 40시드
  (원정은 균형 고정 시작) — 수비 작전 실점(원정 득점/xG) 잔여 개선 확인
- 철학 프로브: 게겐프레싱/역습/점유(티키타카) 가중치 번역 확인
- 실플레이 844x390 ×2 캡처: 기본 / 롤백, 공 반지름>=6.2*uiK
- 구세이브 호환: 저장→새로고침 pageerror 0, 세이브 JSON에 v275 필드 없음
시뮬 배치는 워커 프로세스 3개로 나눠 돌린다(측정 정의·시드는 v274와 동일).
DS_N / DS_SHAPE_N 으로 시드 수 조정. 결과 JSON /tmp/v275-result.json"""
import os, sys, json, functools, http.server, socketserver, threading, importlib.util, statistics, subprocess, tempfile
sys.path.insert(0, os.path.expanduser('~/.local/lib/python3.12/site-packages'))
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9890')); N = int(os.environ.get('DS_N', '80'))
SN = int(os.environ.get('DS_SHAPE_N', '40'))
BASE = 'http://127.0.0.1:%d/' % PORT
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
V97 = load('v275_v97', os.path.join(HERE, 'v97_check.py'))
V234 = load('v275_v234', os.path.join(HERE, 'v234_check.py'))
class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

def agg(rows):
    def mean(vals): return round(statistics.mean(vals), 2) if vals else None
    def sd(vals): return round(statistics.pstdev(vals), 2) if len(vals) > 1 else None
    d = {
        'n': len(rows),
        'goals_total': mean([r['home'] + r['away'] for r in rows]),
        'goals_sd': sd([r['home'] + r['away'] for r in rows]),
        'goals_home': mean([r['home'] for r in rows]),
        'goals_away': mean([r['away'] for r in rows]),
        'shots': mean([r['shots']['home'] + r['shots']['away'] for r in rows]),
        'shots_home': mean([r['shots']['home'] for r in rows]),
        'shots_away': mean([r['shots']['away'] for r in rows]),
        'xg': mean([r['xg']['home'] + r['xg']['away'] for r in rows]),
        'xg_home': mean([r['xg']['home'] for r in rows]),
        'xg_away': mean([r['xg']['away'] for r in rows]),
        'passes': mean([r['passes']['home'] + r['passes']['away'] for r in rows]),
        'central': mean([r['t']['centralMean'] for r in rows if r['t'].get('centralMean') is not None]),
        'width': mean([r['t']['widthMean'] for r in rows if r['t'].get('widthMean') is not None]),
        'min_dist': mean([r['t']['minDistMean'] for r in rows if r['t'].get('minDistMean') is not None]),
        'span': mean([r['t']['spanMean'] for r in rows if r['t'].get('spanMean') is not None]),
        'def_depth': mean([r['t']['defDepthMean'] for r in rows if r['t'].get('defDepthMean') is not None]),
        'atk_fw_prog': mean([r['t']['atkFwProgMean'] for r in rows if r['t'].get('atkFwProgMean') is not None]),
        'ball_crowd': mean([r['t']['ballCrowdMean'] for r in rows if r['t'].get('ballCrowdMean') is not None]),
        'run_enter': mean([r['s']['runEnter'] for r in rows]),
        'sup_enter': mean([r['s']['supEnter'] for r in rows]),
        'wide_enter': mean([r['s']['wideEnter'] for r in rows]),
        'conc_run': mean([r['s']['concRunMean'] or 0 for r in rows]),
        'conc_all_run': mean([r['s']['concAllRunMean'] or 0 for r in rows]),
        'cpress_enter': mean([r['s']['cpressEnter'] for r in rows]),
        'retreat_enter': mean([r['s']['retreatEnter'] for r in rows]),
        'outlet_enter': mean([r['s']['outletEnter'] for r in rows]),
        'cpress_denied': mean([r['s']['cpressDenied'] for r in rows]),
        'outlet_denied': mean([r['s']['outletDenied'] for r in rows]),
        'outlet_run_enter': mean([r['s']['outletRunEnter'] for r in rows]),
        'cpress_guarantee': mean([r['s'].get('cpressGuarantee') or 0 for r in rows]),
        'conc_cpress': mean([r['s']['concCpressMean'] or 0 for r in rows]),
        'conc_retreat': mean([r['s']['concRetreatMean'] or 0 for r in rows]),
        'conc_outlet': mean([r['s']['concOutletMean'] or 0 for r in rows]),
        'home_cpress': mean([r['s']['bySide']['home']['cpress'] for r in rows]),
        'home_retreat': mean([r['s']['bySide']['home']['retreat'] for r in rows]),
        'home_outlet': mean([r['s']['bySide']['home']['outlet'] for r in rows]),
        'home_run_trans': mean([r['s']['bySide']['home']['runTrans'] for r in rows]),
        'offside': mean([r['off'] for r in rows]),
        'through': mean([r['thr'] for r in rows]),
        'through_ok': mean([r['thr_ok'] for r in rows]),
    }
    for st in ['hold', 'block', 'press', 'recover', 'legacy', 'run', 'support',
               'wide', 'cpress', 'retreat', 'outlet']:
        d['st_%s_pct' % st] = mean([(r['s']['stateDistPct'] or {}).get(st) or 0 for r in rows])
    if rows:
        d['weights_home'] = rows[-1]['s'].get('weightsStart', {}).get('home')
        d['weights_away'] = rows[-1]['s'].get('weightsStart', {}).get('away')
        d['press_cap'] = rows[-1]['s']['pressCap']
        d['v275_weights'] = rows[-1]['s'].get('v275weights')
        d['v275_def'] = rows[-1]['s'].get('v275def')
    return d

SC = {'hform': '4-4-2', 'htac': 'balanced', 'aform': '4-4-2', 'atac': 'balanced',
      'hovr': 70, 'aovr': 70, 'ment': 'balanced'}

def boot(pg, errs):
    pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
    pg.goto(BASE + '?lang=ko&notitle=1&noopening=1', wait_until='load')
    pg.wait_for_timeout(1800); pg.evaluate(V97.CLEAN); pg.wait_for_timeout(300)
    pg.evaluate("() => { try { DS.game.act('kickoff'); } catch(e){} }")
    pg.wait_for_timeout(1800)
    pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); if (DS.Match.qaSetFxSeed) DS.Match.qaSetFxSeed(777); }")

def run_rows(pg, scenario, seeds, label):
    rows = []
    for seed in seeds:
        pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }",
                    dict(scenario, seed=seed))
        r = pg.evaluate(V234.SIM, {'seed': seed})
        t = pg.evaluate("() => DS.Match.v270().t")
        s = pg.evaluate("""() => { const a = Object.assign({}, DS.Match.v272().t, DS.Match.v273().t, DS.Match.v274().t);
            const v = DS.Match.v275().t; a.v275weights = v.weights; a.v275def = v.defWeights; return a; }""")
        off = pg.evaluate("() => { const v = DS.Match.v15(); return v && v.offside ? v.offside.home + v.offside.away : 0; }")
        thr = pg.evaluate("() => { const v = DS.Match.v200(); return [v.through.home + v.through.away, v.throughOk.home + v.throughOk.away]; }")
        if r: rows.append(dict(r, seed=seed, t=t, s=s, off=off, thr=thr[0], thr_ok=thr[1]))
        if len(rows) % 20 == 0 and rows: print('progress', label, len(rows), flush=True)
    return rows

def worker():
    job = json.load(open(os.environ['DS275_JOB'], encoding='utf-8'))
    errs = []; out = {}
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(HX, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path='/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome',
                                args=['--no-sandbox', '--disable-dev-shm-usage'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        boot(pg, errs)
        pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }",
                    dict(SC, seed=1234))
        pg.evaluate(V234.SIM, {'seed': 1234})
        for task in job['tasks']:
            pg.evaluate(task['setup'])
            out[task['label']] = run_rows(pg, task['scenario'], task['seeds'], task['label'])
            print('done', task['label'], len(out[task['label']]), flush=True)
        br.close()
    json.dump({'rows': out, 'errs': errs}, open(os.environ['DS275_OUT'], 'w', encoding='utf-8'),
              ensure_ascii=False)
    print('worker pageerr', len(errs), errs[:2], flush=True)

def seeds(n, seed0=9100):
    return [seed0 + i * 41 for i in range(n)]

def main():
    if os.environ.get('DS275_JOB'):
        worker(); return
    idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    assert 'v=275&b=307' in idx, 'version marker'
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    mf = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
    assert 'dot-soccer-v275-20261226-1' in sw and 'v=275&b=307' in mf, 'sw/manifest marker'
    # 시뮬 작업 분할 (워커 3개)
    tasks = []
    def add(label, scenario, sd, setup):
        for i in range(0, len(sd), 20):
            tasks.append({'label': '%s#%d' % (label, i // 20), 'scenario': scenario,
                          'seeds': sd[i:i + 20], 'setup': setup})
    add('default', SC, seeds(N), "() => { DS.Match.qaV275(1); }")
    if os.environ.get('DS_MODES') != 'default':
        add('rollback', SC, seeds(N), "() => { DS.Match.qaV275(0); }")
    for ment in ['defensive', 'balanced', 'attacking']:
        add('shape-' + ment, dict(SC, ment=ment), seeds(SN), "() => { DS.Match.qaV275(1); }")
    for tac in ['gegenpress', 'counter', 'tikitaka']:
        add('style-' + tac, dict(SC, htac=tac), seeds(1, 5550), "() => { DS.Match.qaV275(1); }")
    NW = 3
    buckets = [[] for _ in range(NW)]
    for i, t in enumerate(tasks):
        buckets[i % NW].append(t)
    procs = []; tmp = tempfile.mkdtemp(prefix='v275-')
    for wi, bucket in enumerate(buckets):
        jf = os.path.join(tmp, 'job%d.json' % wi); of = os.path.join(tmp, 'out%d.json' % wi)
        json.dump({'tasks': bucket}, open(jf, 'w', encoding='utf-8'))
        env = dict(os.environ, DS275_JOB=jf, DS275_OUT=of, DS_PORT=str(PORT + 1 + wi))
        procs.append((subprocess.Popen([sys.executable, '-u', os.path.abspath(__file__)],
                                       env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                       text=True), of))
    merged = {}; errs = []
    for p, of in procs:
        log, _ = p.communicate()
        print(log[-2000:], flush=True)
        assert p.returncode == 0, 'worker failed'
        res = json.load(open(of, encoding='utf-8'))
        errs += res['errs']
        for label, rows in res['rows'].items():
            merged.setdefault(label.split('#')[0], []).extend(rows)
    for label in merged:
        merged[label].sort(key=lambda r: r['seed'])
    out = {'default': agg(merged['default'])}
    print('default', json.dumps(out['default'], ensure_ascii=False), flush=True)
    if 'rollback' in merged:
        out['rollback'] = agg(merged['rollback'])
        print('rollback', json.dumps(out['rollback'], ensure_ascii=False), flush=True)
    out['shape'] = {}
    for ment in ['defensive', 'balanced', 'attacking']:
        out['shape'][ment] = agg(merged['shape-' + ment])
        print('shape', ment, json.dumps(out['shape'][ment], ensure_ascii=False), flush=True)
    probe = {}
    for tac in ['gegenpress', 'counter', 'tikitaka']:
        rows = merged['style-' + tac]
        probe[tac] = {'weights_home': rows[-1]['s'].get('weightsStart', {}).get('home'),
                      'press_cap': rows[-1]['s']['pressCap'],
                      'home_cpress': rows[-1]['s']['bySide']['home']['cpress'],
                      'home_outlet': rows[-1]['s']['bySide']['home']['outlet']}
    out['style_probe'] = probe
    print('style_probe', json.dumps(probe, ensure_ascii=False), flush=True)
    # 구세이브 + 실플레이 캡처 (메인 프로세스)
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(HX, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path='/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome',
                                args=['--no-sandbox', '--disable-dev-shm-usage'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
        pg.goto(BASE + '?lang=ko&notitle=1&noopening=1', wait_until='load')
        pg.wait_for_timeout(1800); pg.evaluate(V97.CLEAN); pg.wait_for_timeout(300)
        pg.evaluate("() => { DS.game.save(); }")
        save_raw = pg.evaluate("""() => { let v=''; for (let i=0;i<localStorage.length;i++){
            const k=localStorage.key(i); v += k + '=' + (localStorage.getItem(k)||''); } return v; }""")
        assert 'V275' not in save_raw and 'v275t' not in save_raw and 'V274' not in save_raw \
            and 'v274t' not in save_raw, 'save field leaked'
        pg.reload(wait_until='load'); pg.wait_for_timeout(1800)
        assert not errs, errs[:2]
        print('old-save reload ok, save bytes', len(save_raw), flush=True)
        boot(pg, errs)
        cfg = pg.evaluate("() => DS.Match.qaV275()")
        print('default cfg', cfg, flush=True)
        assert cfg['on'] == 1
        def start_live(seed, on):
            pg.evaluate("() => DS.Match.qaV275(%d)" % on)
            pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }",
                        dict(SC, seed=seed))
            pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); DS.Match.paused=false;"
                        " DS.Match.start(Object.assign({}, window.__B)); DS.Match.setSpeed(2); }")
            for _ in range(40):
                pg.wait_for_timeout(500)
                if pg.evaluate("() => DS.Match.qaPosAll().play") == 'play': break
            pg.wait_for_timeout(14000)
        start_live(4242, 1)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v275-play.png'))
        ball_r = pg.evaluate("() => DS.Match.v269().ballR")
        print('ballR', ball_r, flush=True)
        assert ball_r >= 3.9, ball_r
        print('live v275', json.dumps(pg.evaluate("() => DS.Match.v275()"), ensure_ascii=False), flush=True)
        print('live default', json.dumps(pg.evaluate("() => DS.Match.v270().t"), ensure_ascii=False), flush=True)
        start_live(4242, 0)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v275-rollback.png'))
        print('live rollback', json.dumps(pg.evaluate("() => DS.Match.v270().t"), ensure_ascii=False), flush=True)
        pg.evaluate("() => { DS.Match.qaV275(1); if (DS.Match.running) DS.Match.stop(); }")
        br.close()
    print('pageerr', len(errs), errs[:2])
    assert not errs
    d, rb = out['default'], out.get('rollback', out['default'])
    if N >= 20:
        assert 2.0 < d['goals_total'] < 5.0, 'goal total out of range (collapse guard)'
        assert d['central'] <= 11.35, ('central concentration regressed', d['central'])
        assert d['cpress_enter'] > 1, ('cpress state not entering', d)
        assert d['retreat_enter'] > 5, ('retreat state not entering', d)
        assert d['outlet_enter'] > 1, ('outlet state not entering', d)
        if 'rollback' in out:
            # 롤백=v274: v275 가중치 오버레이가 기록되지 않아야 한다
            assert not rb['v275_weights'], ('rollback not v274 behavior', rb['v275_weights'])
            assert d['v275_weights'], ('v275 overlay not active', d)
    if SN >= 20:
        sh = out['shape']
        wd = sh['defensive']['weights_home']; wb = sh['balanced']['weights_home']
        wa = sh['attacking']['weights_home']
        assert wd['run'] < wb['run'] < wa['run'], (wd, wb, wa)
        assert wd['recover'] > wb['recover'] > wa['recover'], (wd, wb, wa)
        assert wd['cpress'] >= 0.85, ('defense cpress floor', wd)
        assert wd['line'] < wb['line'] < wa['line'], (wd, wb, wa)
    pr = out['style_probe']
    assert pr['gegenpress']['weights_home']['cpressCap'] >= 3, pr
    assert pr['gegenpress']['weights_home']['cpress'] > pr['counter']['weights_home']['cpress'], pr
    assert pr['counter']['weights_home']['outlet'] > pr['tikitaka']['weights_home']['outlet'], pr
    assert pr['tikitaka']['weights_home']['support'] > pr['counter']['weights_home']['support'], pr
    with open('/tmp/v275-result.json', 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print('PASS')
if __name__ == '__main__':
    main()
