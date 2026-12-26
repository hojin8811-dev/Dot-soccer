#!/usr/bin/env python3
"""v274 — 엔진 재설계 4단계: 밸런스 재조정 1차 (2026-12-26 새벽).

- 동등 OVR70 같은 80시드 A/B: 기본(v274 on) vs 롤백(qaV274(0)=v273 동작)
  득실·슛·xG·패스·중앙 집중·평균 폭·간격·상태 진입 (목표 xG 3.2~3.5/슛 20~22/득실 3.1~3.4)
- 작전별 분리 측정: 홈 수비(defensive)/균형(balanced)/공격(attacking) 각 40시드
  (원정은 균형 고정 시작) — 수비 작전 실점(원정 득점/xG)이 균형보다 많지 않은지
- 철학 프로브: 게겐프레싱/역습/점유(티키타카) 가중치 번역 확인
- 실플레이 844x390 ×2 캡처: 기본 / 롤백, 공 반지름>=6.2*uiK
- 구세이브 호환: 저장→새로고침 pageerror 0, 세이브 JSON에 v273 필드 없음
DS_N / DS_SHAPE_N 으로 시드 수 조정. 결과 JSON /tmp/v274-result.json"""
import os, sys, json, functools, http.server, socketserver, threading, importlib.util, statistics
sys.path.insert(0, os.path.expanduser('~/.local/lib/python3.12/site-packages'))
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9880')); N = int(os.environ.get('DS_N', '80'))
SN = int(os.environ.get('DS_SHAPE_N', '40'))
BASE = 'http://127.0.0.1:%d/' % PORT
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
V97 = load('v274_v97', os.path.join(HERE, 'v97_check.py'))
V234 = load('v274_v234', os.path.join(HERE, 'v234_check.py'))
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
        'xg': mean([r['xg']['home'] + r['xg']['away'] for r in rows]),
        'xg_home': mean([r['xg']['home'] for r in rows]),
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
    return d

def main():
    idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    assert 'v=274&b=306' in idx, 'version marker'
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    mf = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
    assert 'dot-soccer-v274-20261226-1' in sw and 'v=274&b=306' in mf, 'sw/manifest marker'
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(HX, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    errs = []; out = {}
    sc = {'hform': '4-4-2', 'htac': 'balanced', 'aform': '4-4-2', 'atac': 'balanced',
          'hovr': 70, 'aovr': 70, 'ment': 'balanced'}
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
        assert 'V274' not in save_raw and 'v274t' not in save_raw and 'V273' not in save_raw \
            and 'v273t' not in save_raw and 'outlet273' not in save_raw, 'save field leaked'
        pg.reload(wait_until='load'); pg.wait_for_timeout(1800)
        assert not errs, errs[:2]
        print('old-save reload ok, save bytes', len(save_raw), flush=True)
        pg.evaluate("() => { try { DS.game.act('kickoff'); } catch(e){} }")
        pg.wait_for_timeout(1800)
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); if (DS.Match.qaSetFxSeed) DS.Match.qaSetFxSeed(777); }")
        cfg = pg.evaluate("() => DS.Match.qaV274()")
        print('default cfg', cfg, flush=True)
        assert cfg['on'] == 1

        def run_rows(scenario, n, seed0, label):
            rows = []
            for i in range(n):
                seed = seed0 + i * 41
                pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }",
                            dict(scenario, seed=seed))
                r = pg.evaluate(V234.SIM, {'seed': seed})
                t = pg.evaluate("() => DS.Match.v270().t")
                s = pg.evaluate("() => Object.assign({}, DS.Match.v272().t, DS.Match.v273().t, DS.Match.v274().t)")
                off = pg.evaluate("() => { const v = DS.Match.v15(); return v && v.offside ? v.offside.home + v.offside.away : 0; }")
                thr = pg.evaluate("() => { const v = DS.Match.v200(); return [v.through.home + v.through.away, v.throughOk.home + v.throughOk.away]; }")
                if r: rows.append(dict(r, seed=seed, t=t, s=s, off=off, thr=thr[0], thr_ok=thr[1]))
                if len(rows) % 20 == 0 and rows: print('progress', label, len(rows), '/', n, flush=True)
            return rows

        # 워밍업 1경기 (하네스 첫 경기 누수 분리)
        pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }",
                    dict(sc, seed=1234))
        pg.evaluate(V234.SIM, {'seed': 1234})
        modes = [('default', "() => { DS.Match.qaV274(1); }"),
                 ('rollback', "() => { DS.Match.qaV274(0); }")]
        if os.environ.get('DS_MODES') == 'default': modes = modes[:1]
        for mode, setup in modes:
            pg.evaluate(setup)
            rows = run_rows(sc, N, 9100, mode)
            out[mode] = agg(rows)
            print(mode, json.dumps(out[mode], ensure_ascii=False), flush=True)
        # 작전별 분리 측정 (홈 작전만 바꿈, 같은 시드)
        pg.evaluate("() => { DS.Match.qaV274(1); }")
        out['shape'] = {}
        for ment in ['defensive', 'balanced', 'attacking']:
            rows = run_rows(dict(sc, ment=ment), SN, 9100, 'shape-' + ment)
            out['shape'][ment] = agg(rows)
            print('shape', ment, json.dumps(out['shape'][ment], ensure_ascii=False), flush=True)
        # 철학 프로브: 가중치 번역이 실제로 갈리는지
        probe = {}
        for tac in ['gegenpress', 'counter', 'tikitaka']:
            rows = run_rows(dict(sc, htac=tac), 1, 5550, 'style-' + tac)
            probe[tac] = {'weights_home': rows[-1]['s'].get('weightsStart', {}).get('home'),
                          'press_cap': rows[-1]['s']['pressCap'],
                          'home_cpress': rows[-1]['s']['bySide']['home']['cpress'],
                          'home_outlet': rows[-1]['s']['bySide']['home']['outlet']}
        out['style_probe'] = probe
        print('style_probe', json.dumps(probe, ensure_ascii=False), flush=True)
        # 실플레이 ×2 캡처: 같은 시드 기본 vs 롤백
        def start_live(seed, on):
            pg.evaluate("() => DS.Match.qaV274(%d)" % on)
            pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }",
                        dict(sc, seed=seed))
            pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); DS.Match.paused=false;"
                        " DS.Match.start(Object.assign({}, window.__B)); DS.Match.setSpeed(2); }")
            for _ in range(40):
                pg.wait_for_timeout(500)
                if pg.evaluate("() => DS.Match.qaPosAll().play") == 'play': break
            pg.wait_for_timeout(14000)
        start_live(4242, 1)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v274-play.png'))
        ball_r = pg.evaluate("() => DS.Match.v269().ballR")
        print('ballR', ball_r, flush=True)
        assert ball_r >= 3.9, ball_r
        print('live v274', json.dumps(pg.evaluate("() => DS.Match.v273().t"), ensure_ascii=False), flush=True)
        print('live default', json.dumps(pg.evaluate("() => DS.Match.v270().t"), ensure_ascii=False), flush=True)
        start_live(4242, 0)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v274-rollback.png'))
        print('live rollback', json.dumps(pg.evaluate("() => DS.Match.v270().t"), ensure_ascii=False), flush=True)
        pg.evaluate("() => { DS.Match.qaV274(1); if (DS.Match.running) DS.Match.stop(); }")
        br.close()
    print('pageerr', len(errs), errs[:2])
    assert not errs
    d, rb = out['default'], out.get('rollback', out['default'])
    if N >= 20:
        assert 2.0 < d['goals_total'] < 5.0, 'goal total out of range (collapse guard)'
        assert d['cpress_enter'] > 1, ('cpress state not entering', d)
        assert d['retreat_enter'] > 5, ('retreat state not entering', d)
        assert d['outlet_enter'] > 1, ('outlet state not entering', d)
        if 'rollback' in out:
            assert rb['cpress_guarantee'] == 0, ('rollback not v273 behavior', rb)
            assert rb['xg'] > d['xg'], ('v274 did not lower xG vs rollback', d, rb)
    if SN >= 20:
        sh = out['shape']
        wd = sh['defensive']['weights_home']; wb = sh['balanced']['weights_home']
        wa = sh['attacking']['weights_home']
        assert wd['run'] < wb['run'] < wa['run'], (wd, wb, wa)
        assert wd['recover'] > wb['recover'] > wa['recover'], (wd, wb, wa)
        assert wd['pressCap'] == 2 and wb['pressCap'] == 2 and wa['pressCap'] == 2, (wd, wb, wa)
        assert wd['cpress'] >= 0.85, ('defense cpress floor', wd)
        assert wd['line'] < wb['line'] < wa['line'], (wd, wb, wa)
    pr = out['style_probe']
    assert pr['gegenpress']['weights_home']['cpressCap'] == 3, pr
    assert pr['gegenpress']['weights_home']['cpress'] > pr['counter']['weights_home']['cpress'], pr
    assert pr['counter']['weights_home']['outlet'] > pr['tikitaka']['weights_home']['outlet'], pr
    assert pr['tikitaka']['weights_home']['support'] > pr['counter']['weights_home']['support'], pr
    with open('/tmp/v274-result.json', 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print('PASS')
if __name__ == '__main__':
    main()
