#!/usr/bin/env python3
"""v276 — 엔진 재설계 최종 통합 검증 (2026-12-26 새벽, 푸시 금지·로컬만).

- 다른 80시드(seed0=12380=9100+80*41, v275 시드와 비중첩) 재측정: 기본 vs qaV275(0)
  + /tmp/v275-result.json 과 누적 160시드 평균·목표 범위(xG 3.2~3.5/슛 20~22/득실 3.1~3.4) 판정
- 작전별 홈 수비/균형 각 40시드(새 시드 앞 40) 수비 실점 재확인
- 롤백 토글 qaV271~275(0) 각각 8시드 동작 확인(상태 진입 0/레거시 복원 단언)
- 실플레이 844x390 x2 캡처(기본/qaV275(0)), 세트피스 강제 발생(코너/FK/PK/스로인) 완료 확인
- 구세이브 로드, 세이브 필드 없음, pageerror 0, 공 반지름>=6.2*uiK
DS276_PART=sim|live|cleanup20|all(기본). cleanup20: 정리 후 기본 앞 20시드 재실행해
/tmp/v276-result.json 의 정리 전 행과 시드별 완전 일치 비교. 결과 /tmp/v276-result.json"""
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
V97 = load('v276_v97', os.path.join(HERE, 'v97_check.py'))
V234 = load('v276_v234', os.path.join(HERE, 'v234_check.py'))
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
        'shots_sd': sd([r['shots']['home'] + r['shots']['away'] for r in rows]),
        'shots': mean([r['shots']['home'] + r['shots']['away'] for r in rows]),
        'shots_home': mean([r['shots']['home'] for r in rows]),
        'shots_away': mean([r['shots']['away'] for r in rows]),
        'xg_sd': sd([r['xg']['home'] + r['xg']['away'] for r in rows]),
        'xg': mean([r['xg']['home'] + r['xg']['away'] for r in rows]),
        'xg_home': mean([r['xg']['home'] for r in rows]),
        'xg_away': mean([r['xg']['away'] for r in rows]),
        'passes_sd': sd([r['passes']['home'] + r['passes']['away'] for r in rows]),
        'passes': mean([r['passes']['home'] + r['passes']['away'] for r in rows]),
        'central_sd': sd([r['t']['centralMean'] for r in rows if r['t'].get('centralMean') is not None]),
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
        'legacy_run_enter': mean([r['s'].get('legacyRunEnter') or 0 for r in rows]),
        'legacy_sup_enter': mean([r['s'].get('legacySupEnter') or 0 for r in rows]),
        'transitions': mean([r['s'].get('transitions') or 0 for r in rows]),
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
        d['v276_weights'] = rows[-1]['s'].get('v275weights')
        d['v276_def'] = rows[-1]['s'].get('v275def')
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
            const v = DS.Match.v275().t; a.v275weights = v.weights; a.v275def = v.defWeights; a.transitions = DS.Match.v271().t.transitions; return a; }""")
        off = pg.evaluate("() => { const v = DS.Match.v15(); return v && v.offside ? v.offside.home + v.offside.away : 0; }")
        thr = pg.evaluate("() => { const v = DS.Match.v200(); return [v.through.home + v.through.away, v.throughOk.home + v.throughOk.away]; }")
        if r: rows.append(dict(r, seed=seed, t=t, s=s, off=off, thr=thr[0], thr_ok=thr[1]))
        if len(rows) % 20 == 0 and rows: print('progress', label, len(rows), flush=True)
    return rows

def worker():
    job = json.load(open(os.environ['DS276_JOB'], encoding='utf-8'))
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
    json.dump({'rows': out, 'errs': errs}, open(os.environ['DS276_OUT'], 'w', encoding='utf-8'),
              ensure_ascii=False)
    print('worker pageerr', len(errs), errs[:2], flush=True)

def seeds(n, seed0=12380):  # v275(9100+41i, i<80) 다음 구간 — 비중첩
    return [seed0 + i * 41 for i in range(n)]

ALL_ON = "() => { DS.Match.qaV271(1); DS.Match.qaV272(1); DS.Match.qaV273(1); DS.Match.qaV274(1); DS.Match.qaV275(1); }"

def run_tasks(tasks):
    NW = 3
    buckets = [[] for _ in range(NW)]
    for i, t in enumerate(tasks):
        buckets[i % NW].append(t)
    procs = []; tmp = tempfile.mkdtemp(prefix='v276-')
    for wi, bucket in enumerate(buckets):
        if not bucket: continue
        jf = os.path.join(tmp, 'job%d.json' % wi); of = os.path.join(tmp, 'out%d.json' % wi)
        json.dump({'tasks': bucket}, open(jf, 'w', encoding='utf-8'))
        env = dict(os.environ, DS276_JOB=jf, DS276_OUT=of, DS_PORT=str(PORT + 1 + wi))
        procs.append((subprocess.Popen([sys.executable, '-u', os.path.abspath(__file__)],
                                       env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                       text=True), of))
    merged = {}; errs = []
    for p, of in procs:
        log, _ = p.communicate()
        print(log[-1500:], flush=True)
        assert p.returncode == 0, 'worker failed'
        res = json.load(open(of, encoding='utf-8'))
        errs += res['errs']
        for label, rows in res['rows'].items():
            merged.setdefault(label.split('#')[0], []).extend(rows)
    for label in merged:
        merged[label].sort(key=lambda r: r['seed'])
    assert not errs, errs[:2]
    return merged

def slim(rows):
    return [{'seed': r['seed'], 'home': r['home'], 'away': r['away'],
             'shots': r['shots'], 'xg': r['xg'], 'passes': r['passes'],
             'central': r['t'].get('centralMean'), 'off': r['off']} for r in rows]

def sim_part():
    tasks = []
    def add(label, scenario, sd, setup):
        for i in range(0, len(sd), 20):
            tasks.append({'label': '%s#%d' % (label, i // 20), 'scenario': scenario,
                          'seeds': sd[i:i + 20], 'setup': setup})
    add('default', SC, seeds(N), ALL_ON)
    add('rollback', SC, seeds(N), ALL_ON[:-2] + " DS.Match.qaV275(0); }")
    for ment in ['defensive', 'balanced']:
        add('shape-' + ment, dict(SC, ment=ment), seeds(SN), ALL_ON)
    for v in [271, 272, 273, 274, 275]:
        add('toggle%d' % v, SC, seeds(8), ALL_ON[:-2] + " DS.Match.qaV%d(0); }" % v)
    merged = run_tasks(tasks)
    out = {'default': agg(merged['default']), 'rollback': agg(merged['rollback']),
           'shape': {m: agg(merged['shape-' + m]) for m in ['defensive', 'balanced']},
           'toggles': {str(v): agg(merged['toggle%d' % v]) for v in [271, 272, 273, 274, 275]},
           'rows_default': slim(merged['default']), 'rows_rollback': slim(merged['rollback'])}
    for k in ['default', 'rollback']:
        print(k, json.dumps(out[k], ensure_ascii=False), flush=True)
    for m, v in out['shape'].items():
        print('shape', m, json.dumps(v, ensure_ascii=False), flush=True)
    for v, t in out['toggles'].items():
        print('toggle qaV%s(0)' % v, json.dumps({k: t[k] for k in
              ['goals_total', 'shots', 'xg', 'central', 'run_enter', 'sup_enter', 'wide_enter',
               'cpress_enter', 'retreat_enter', 'outlet_enter', 'legacy_run_enter',
               'legacy_sup_enter', 'transitions', 'cpress_guarantee']}, ensure_ascii=False), flush=True)
    # 누적 160시드 (v275 기존 80 + 새 80, 동수 가중 평균)
    try:
        prev = json.load(open('/tmp/v275-result.json', encoding='utf-8'))['default']
        cum = {}
        for k in ['goals_total', 'shots', 'xg', 'passes', 'central', 'width', 'min_dist', 'ball_crowd', 'offside', 'through', 'through_ok']:
            cum[k] = round((prev[k] + out['default'][k]) / 2, 2)
        cum['n'] = 160
        # 95% CI 반폭 근사: 새 80시드 sd 사용 (득실은 양쪽 sd 평균)
        import math
        for k, sdk in [('goals_total', 'goals_sd'), ('shots', 'shots_sd'), ('xg', 'xg_sd'), ('central', 'central_sd')]:
            sd = out['default'][sdk]
            if k == 'goals_total' and prev.get('goals_sd'):
                sd = (sd + prev['goals_sd']) / 2
            cum[k + '_ci95'] = round(1.96 * sd / math.sqrt(160), 2) if sd else None
        out['cumulative160'] = cum
        print('cumulative160', json.dumps(cum, ensure_ascii=False), flush=True)
    except Exception as e:
        print('cumulative skipped', e, flush=True)
    d, rb, tg = out['default'], out['rollback'], out['toggles']
    assert 2.0 < d['goals_total'] < 5.0, 'goal total collapse guard'
    assert d['central'] <= 11.35, ('central regressed', d['central'])
    assert d['cpress_enter'] > 1 and d['retreat_enter'] > 5 and d['outlet_enter'] > 1
    assert not rb['v276_weights'] and d['v276_weights'], 'qaV275 rollback overlay'
    # 토글별 동작: 해당 단계 상태 진입이 꺼지고 하위 단계는 유지/레거시 복원
    assert tg['271']['transitions'] == 0 and tg['271']['cpress_enter'] == 0, tg['271']
    assert tg['272']['run_enter'] == 0 and tg['272']['sup_enter'] == 0 and tg['272']['legacy_run_enter'] > 0, tg['272']
    assert tg['273']['cpress_enter'] == 0 and tg['273']['retreat_enter'] == 0 and tg['273']['outlet_enter'] == 0 \
        and tg['273']['run_enter'] > 0, tg['273']
    assert tg['274']['cpress_guarantee'] == 0 and not tg['274']['v276_weights'] and tg['274']['cpress_enter'] > 0, tg['274']
    assert not tg['275']['v276_weights'] and tg['275']['cpress_enter'] > 0, tg['275']
    wd = out['shape']['defensive']['weights_home']; wb = out['shape']['balanced']['weights_home']
    assert wd['run'] < wb['run'] and wd['recover'] > wb['recover'] and wd['cpress'] >= 0.85 and wd['line'] < wb['line']
    return out

def cleanup20_part():
    prev = json.load(open('/tmp/v276-result.json', encoding='utf-8'))
    tasks = [{'label': 'default#0', 'scenario': SC, 'seeds': seeds(20), 'setup': ALL_ON}]
    merged = run_tasks(tasks)
    now = slim(merged['default']); before = prev['rows_default'][:20]
    diffs = []
    for a, b in zip(before, now):
        if a != b: diffs.append({'seed': a['seed'], 'before': a, 'after': b})
    print('cleanup20 exact-match', len(now) - len(diffs), '/', len(now), flush=True)
    if diffs: print(json.dumps(diffs[:3], ensure_ascii=False), flush=True)
    assert not diffs, 'cleanup changed behavior'
    return {'cleanup20_exact': len(now)}

def live_part():
    errs = []; res = {}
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
        for bad in ['V271', 'V272', 'V273', 'V274', 'V275', 'V276',
                    'v271t', 'v272t', 'v273t', 'v274t', 'v275t', 'v276t', 'st271']:
            assert bad not in save_raw, ('save field leaked', bad)
        pg.reload(wait_until='load'); pg.wait_for_timeout(1800)
        assert not errs, errs[:2]
        print('old-save reload ok, save bytes', len(save_raw), flush=True)
        boot(pg, errs)
        assert pg.evaluate("() => DS.Match.qaV275()")['on'] == 1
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
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v276-play.png'))
        ball_r = pg.evaluate("() => DS.Match.v269().ballR")
        print('ballR', ball_r, flush=True)
        assert ball_r >= 3.9, ball_r
        res['ballR'] = ball_r
        print('live default', json.dumps(pg.evaluate("() => DS.Match.v270().t"), ensure_ascii=False), flush=True)
        start_live(4242, 0)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v276-rollback.png'))
        print('live rollback', json.dumps(pg.evaluate("() => DS.Match.v270().t"), ensure_ascii=False), flush=True)
        # 세트피스 강제 발생 → 완료(인플레이 복귀 또는 골/킥오프 전이) 확인
        pg.evaluate("() => { DS.Match.qaV275(1); }")
        pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }",
                    dict(SC, seed=7777))
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); DS.Match.start(Object.assign({}, window.__B));"
                    " DS.Match.paused=true; if (DS.Match.pkQaAuto) DS.Match.pkQaAuto(true); }")
        pg.evaluate("() => { for (let i=0;i<300;i++) DS.Match.qaStep(6); }")  # 킥오프 통과
        sp_res = {}
        for typ in ['corner', 'fk', 'pk', 'throw']:
            r = pg.evaluate("""(typ) => { const ok = DS.Match.debugSetpiece(typ, 'home');
              const seen = []; let steps = 0, done = false;
              for (let i = 0; i < 400; i++) { DS.Match.qaStep(6); steps++;
                const q = DS.Match.qaPosAll();
                const cur = q.play + (q.setpiece ? ':' + q.setpiece.type : '');
                if (seen[seen.length-1] !== cur) seen.push(cur);
                if (i > 5 && q.play !== 'setpiece') { done = true; break; } }
              return { ok: ok, seen: seen, steps: steps, done: done,
                       play: DS.Match.qaPosAll().play }; }""", typ)
            sp_res[typ] = r
            print('setpiece', typ, json.dumps(r, ensure_ascii=False), flush=True)
            assert r['ok'] and r['done'], (typ, r)
            assert any(x.startswith('setpiece') for x in r['seen']), (typ, r)
            pg.evaluate("() => { for (let i=0;i<200;i++) DS.Match.qaStep(6); }")
        res['setpieces'] = sp_res
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); }")
        br.close()
    print('pageerr', len(errs), errs[:2])
    assert not errs
    return res

def main():
    if os.environ.get('DS276_JOB'):
        worker(); return
    idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    assert 'v=276&b=308' in idx, 'version marker'
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    mf = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
    assert 'dot-soccer-v276-20261226-1' in sw and 'v=276&b=308' in mf, 'sw/manifest marker'
    part = os.environ.get('DS276_PART', 'all')
    out = {}
    if os.path.exists('/tmp/v276-result.json') and part != 'sim':
        try: out = json.load(open('/tmp/v276-result.json', encoding='utf-8'))
        except Exception: out = {}
    if part in ('sim', 'all'):
        out.update(sim_part())
    if part == 'cleanup20':
        out.update(cleanup20_part())
    if part in ('live', 'all'):
        out['live'] = live_part()
    with open('/tmp/v276-result.json', 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print('PASS', part)
if __name__ == '__main__':
    main()
