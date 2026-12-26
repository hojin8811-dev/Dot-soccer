#!/usr/bin/env python3
"""v272 — 엔진 재설계 2단계: 침투·지원·폭 유지 상태화 (2026-12-26 새벽).

- 동등 OVR70 같은 80시드 A/B: 기본(v272 on) vs 롤백(qaV272(0)=v271 동작)
  득실·슛·xG·패스·중앙 집중·평균 폭·간격·침투 빈도·오프사이드·스루패스
- 포메이션 가중치 표 프로브(3-5-2/4-3-3/4-4-2 각 2시드)
- 실플레이 844x390 ×2 캡처: 기본 / 롤백 (같은 시드 대형 비교), 공 반지름>=6.2
- 구세이브 호환: 저장→새로고침 pageerror 0, 세이브 JSON에 v272 필드 없음
DS_N 으로 시드 수 조정. 결과 JSON /tmp/v272-result.json"""
import os, sys, json, functools, http.server, socketserver, threading, importlib.util, statistics
sys.path.insert(0, os.path.expanduser('~/.local/lib/python3.12/site-packages'))
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9874')); N = int(os.environ.get('DS_N', '80'))
BASE = 'http://127.0.0.1:%d/' % PORT
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
V97 = load('v272_v97', os.path.join(HERE, 'v97_check.py'))
V234 = load('v272_v234', os.path.join(HERE, 'v234_check.py'))
class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

def agg(rows):
    def mean(vals): return round(statistics.mean(vals), 2) if vals else None
    def sd(vals): return round(statistics.pstdev(vals), 2) if len(vals) > 1 else None
    return {
        'n': len(rows),
        'goals_total': mean([r['home'] + r['away'] for r in rows]),
        'goals_sd': sd([r['home'] + r['away'] for r in rows]),
        'goals_home': mean([r['home'] for r in rows]),
        'goals_away': mean([r['away'] for r in rows]),
        'shots': mean([r['shots']['home'] + r['shots']['away'] for r in rows]),
        'xg': mean([r['xg']['home'] + r['xg']['away'] for r in rows]),
        'passes': mean([r['passes']['home'] + r['passes']['away'] for r in rows]),
        'central': mean([r['t272']['centralMean'] for r in rows if r['t272'].get('centralMean') is not None]),
        'width': mean([r['t272']['widthMean'] for r in rows if r['t272'].get('widthMean') is not None]),
        'min_dist': mean([r['t272']['minDistMean'] for r in rows if r['t272'].get('minDistMean') is not None]),
        'span': mean([r['t272']['spanMean'] for r in rows if r['t272'].get('spanMean') is not None]),
        'def_depth': mean([r['t272']['defDepthMean'] for r in rows if r['t272'].get('defDepthMean') is not None]),
        'atk_fw_prog': mean([r['t272']['atkFwProgMean'] for r in rows if r['t272'].get('atkFwProgMean') is not None]),
        'ball_crowd': mean([r['t272']['ballCrowdMean'] for r in rows if r['t272'].get('ballCrowdMean') is not None]),
        'sep_push': mean([r['t272']['sepPushPerFrame'] for r in rows if r['t272'].get('sepPushPerFrame') is not None]),
        'role_ds1': mean([r['t272']['roleDS1'] for r in rows]),
        'role_pen': mean([r['t272']['rolePen'] for r in rows]),
        'st_trans': mean([r['s272']['transitions'] for r in rows]),
        'st_event': mean([r['s272']['eventTrans'] for r in rows]),
        'st_shift': mean([r['s272']['shiftMean'] or 0 for r in rows]),
        'st_hold_pct': mean([(r['s272']['stateDistPct'] or {}).get('hold') or 0 for r in rows]),
        'st_block_pct': mean([(r['s272']['stateDistPct'] or {}).get('block') or 0 for r in rows]),
        'st_press_pct': mean([(r['s272']['stateDistPct'] or {}).get('press') or 0 for r in rows]),
        'st_recover_pct': mean([(r['s272']['stateDistPct'] or {}).get('recover') or 0 for r in rows]),
        'st_legacy_pct': mean([(r['s272']['stateDistPct'] or {}).get('legacy') or 0 for r in rows]),
        'st_run_pct': mean([(r['s272']['stateDistPct'] or {}).get('run') or 0 for r in rows]),
        'st_sup_pct': mean([(r['s272']['stateDistPct'] or {}).get('support') or 0 for r in rows]),
        'st_wide_pct': mean([(r['s272']['stateDistPct'] or {}).get('wide') or 0 for r in rows]),
        'run_enter': mean([r['s272']['runEnter'] for r in rows]),
        'run_denied': mean([r['s272']['runDenied'] for r in rows]),
        'sup_enter': mean([r['s272']['supEnter'] for r in rows]),
        'sup_denied': mean([r['s272']['supDenied'] for r in rows]),
        'wide_enter': mean([r['s272']['wideEnter'] for r in rows]),
        'wide_denied': mean([r['s272']['wideDenied'] for r in rows]),
        'legacy_run_enter': mean([r['s272']['legacyRunEnter'] for r in rows]),
        'legacy_sup_enter': mean([r['s272']['legacySupEnter'] for r in rows]),
        'legacy_run_skip': mean([r['s272']['legacyRunSkip'] for r in rows]),
        'conc_run': mean([r['s272']['concRunMean'] or 0 for r in rows]),
        'conc_run_max': mean([r['s272']['concRunMax'] for r in rows]),
        'conc_sup': mean([r['s272']['concSupMean'] or 0 for r in rows]),
        'conc_wide': mean([r['s272']['concWideMean'] or 0 for r in rows]),
        'conc_all_run': mean([r['s272']['concAllRunMean'] or 0 for r in rows]),
        'offside': mean([r['off'] for r in rows]),
        'through': mean([r['thr'] for r in rows]),
        'through_ok': mean([r['thr_ok'] for r in rows]),
    }

def main():
    idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    assert 'v=272&b=304' in idx, 'version marker'
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    mf = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
    assert 'dot-soccer-v272-20261226-1' in sw and 'v=272&b=304' in mf, 'sw/manifest marker'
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
        assert 'V272' not in save_raw and 'v272t' not in save_raw and 'st272' not in save_raw and 'run272' not in save_raw and 'sup272' not in save_raw, 'save field leaked'
        pg.reload(wait_until='load'); pg.wait_for_timeout(1800)
        assert not errs, errs[:2]
        print('old-save reload ok, save bytes', len(save_raw), flush=True)
        pg.evaluate("() => { try { DS.game.act('kickoff'); } catch(e){} }")
        pg.wait_for_timeout(1800)
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); if (DS.Match.qaSetFxSeed) DS.Match.qaSetFxSeed(777); }")
        cfg = pg.evaluate("() => DS.Match.qaV272()")
        print('default cfg', cfg, flush=True)
        assert cfg['on'] == 1 and cfg['supCap'] == 3
        pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }",
                    dict(sc, seed=1234))
        pg.evaluate(V234.SIM, {'seed': 1234})
        modes = [('default', "() => { DS.Match.qaV272(1); }"),
                 ('rollback', "() => { DS.Match.qaV272(0); }")]
        if os.environ.get('DS_MODES') == 'default': modes = modes[:1]
        for mode, setup in modes:
            pg.evaluate(setup)
            rows = []
            for i in range(N):
                seed = 9100 + i * 41
                pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }",
                            dict(sc, seed=seed))
                r = pg.evaluate(V234.SIM, {'seed': seed})
                t272 = pg.evaluate("() => DS.Match.v270().t")
                s272 = pg.evaluate("() => Object.assign({}, DS.Match.v271().t, DS.Match.v272().t)")
                off = pg.evaluate("() => { const v = DS.Match.v15(); return v && v.offside ? v.offside.home + v.offside.away : 0; }")
                thr = pg.evaluate("() => { const v = DS.Match.v200(); return [v.through.home + v.through.away, v.throughOk.home + v.throughOk.away]; }")
                if r: rows.append(dict(r, seed=seed, t272=t272, s272=s272, off=off, thr=thr[0], thr_ok=thr[1]))
                if len(rows) % 20 == 0: print('progress', mode, len(rows), '/', N, flush=True)
            out[mode] = agg(rows)
            print(mode, json.dumps(out[mode], ensure_ascii=False), flush=True)
        # 포메이션 가중치 표 프로브: 표가 실제로 읽히고 포메이션마다 다른지
        pg.evaluate("() => { DS.Match.qaV272(1); }")
        probe = {}
        for form in ['3-5-2', '4-3-3', '4-4-2']:
            scf = dict(sc, hform=form, aform=form)
            for i in range(2):
                seed = 5550 + i * 41
                pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }",
                            dict(scf, seed=seed))
                pg.evaluate(V234.SIM, {'seed': seed})
                t = pg.evaluate("() => DS.Match.v272().t")
                probe[form] = {'formW': t['formW'].get(form), 'wide_enter': t['wideEnter'],
                               'run_enter': t['runEnter'], 'sup_enter': t['supEnter'],
                               'conc_wide': t['concWideMean']}
        out['form_probe'] = probe
        print('form_probe', json.dumps(probe, ensure_ascii=False), flush=True)
        assert probe['3-5-2']['formW']['wide'] > probe['4-4-2']['formW']['wide'], probe
        assert probe['4-3-3']['formW']['run'] > probe['4-4-2']['formW']['run'], probe
        # 실플레이 ×2 캡처: 같은 시드 기본 vs 롤백 대형 비교
        def start_live(seed, on):
            pg.evaluate("() => DS.Match.qaV272(%d)" % on)
            pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }",
                        dict(sc, seed=seed))
            pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); DS.Match.paused=false;"
                        " DS.Match.start(Object.assign({}, window.__B)); DS.Match.setSpeed(2); }")
            for _ in range(40):
                pg.wait_for_timeout(500)
                if pg.evaluate("() => DS.Match.qaPosAll().play") == 'play': break
            pg.wait_for_timeout(14000)
        start_live(4242, 1)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v272-play.png'))
        ball_r = pg.evaluate("() => DS.Match.v269().ballR")
        print('ballR', ball_r, flush=True)
        assert ball_r >= 3.9, ball_r  # 최소 반지름 6.2*uiK(844x390 uiK~0.64) 유지
        live = pg.evaluate("() => DS.Match.v270()")
        print('live state', json.dumps(pg.evaluate("() => DS.Match.v272().t"), ensure_ascii=False), flush=True)
        print('live default', json.dumps(live['t'], ensure_ascii=False), flush=True)
        start_live(4242, 0)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v272-rollback.png'))
        live_rb = pg.evaluate("() => DS.Match.v270()")
        print('live rollback', json.dumps(live_rb['t'], ensure_ascii=False), flush=True)
        pg.evaluate("() => { DS.Match.qaV272(1); if (DS.Match.running) DS.Match.stop(); }")
        br.close()
    print('pageerr', len(errs), errs[:2])
    assert not errs
    d, rb = out['default'], out.get('rollback', out['default'])
    if N >= 20:
        assert 2.0 < d['goals_total'] < 5.0, 'goal total out of range'
        assert d['run_enter'] > 5, ('run state not entering', d)
        assert d['sup_enter'] > 5, ('support state not entering', d)
        assert d['wide_enter'] > 1, ('wide state not entering', d)
        assert d['legacy_run_enter'] == 0 and d['legacy_sup_enter'] == 0, ('legacy assign still picking', d)
        assert d['legacy_run_skip'] > 0, ('assignRuns guard not hit', d)
        assert d['conc_run_max'] <= 3.01, ('run cap exceeded', d)
        if 'rollback' in out:
            assert rb['run_enter'] == 0 and rb['legacy_run_enter'] > 5, ('rollback not v271 behavior', rb)
            assert rb['legacy_sup_enter'] > 5, ('rollback support not legacy', rb)
    with open('/tmp/v272-result.json', 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print('PASS')
if __name__ == '__main__':
    main()
