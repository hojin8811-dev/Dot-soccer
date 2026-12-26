#!/usr/bin/env python3
"""v271 — 경기력 구조 개편 (2026-12-26 새벽, 호진님 지시).

- 동등 OVR70 같은 80시드 A/B: 기본(v271 on) vs 롤백(qaV271(0))
  득실·슛·xG·패스·중앙 집중·평균 폭·선수 간 최소 거리·팀 폭(span)
- 실플레이 844x390 ×2 캡처: 기본 / 롤백 (같은 시드 대형 비교)
- 구세이브 호환: 저장→새로고침 pageerror 0, 세이브 JSON에 v271 필드 없음
DS_N 으로 시드 수 조정. 결과 JSON /tmp/v271-result.json"""
import os, sys, json, functools, http.server, socketserver, threading, importlib.util, statistics
sys.path.insert(0, os.path.expanduser('~/.local/lib/python3.12/site-packages'))
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9873')); N = int(os.environ.get('DS_N', '80'))
BASE = 'http://127.0.0.1:%d/' % PORT
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
V97 = load('v271_v97', os.path.join(HERE, 'v97_check.py'))
V234 = load('v271_v234', os.path.join(HERE, 'v234_check.py'))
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
        'central': mean([r['t271']['centralMean'] for r in rows if r['t271'].get('centralMean') is not None]),
        'width': mean([r['t271']['widthMean'] for r in rows if r['t271'].get('widthMean') is not None]),
        'min_dist': mean([r['t271']['minDistMean'] for r in rows if r['t271'].get('minDistMean') is not None]),
        'span': mean([r['t271']['spanMean'] for r in rows if r['t271'].get('spanMean') is not None]),
        'def_depth': mean([r['t271']['defDepthMean'] for r in rows if r['t271'].get('defDepthMean') is not None]),
        'atk_fw_prog': mean([r['t271']['atkFwProgMean'] for r in rows if r['t271'].get('atkFwProgMean') is not None]),
        'ball_crowd': mean([r['t271']['ballCrowdMean'] for r in rows if r['t271'].get('ballCrowdMean') is not None]),
        'sep_push': mean([r['t271']['sepPushPerFrame'] for r in rows if r['t271'].get('sepPushPerFrame') is not None]),
        'role_ds1': mean([r['t271']['roleDS1'] for r in rows]),
        'role_pen': mean([r['t271']['rolePen'] for r in rows]),
        'st_trans': mean([r['s271']['transitions'] for r in rows]),
        'st_event': mean([r['s271']['eventTrans'] for r in rows]),
        'st_shift': mean([r['s271']['shiftMean'] or 0 for r in rows]),
        'st_hold_pct': mean([(r['s271']['stateDistPct'] or {}).get('hold') or 0 for r in rows]),
        'st_block_pct': mean([(r['s271']['stateDistPct'] or {}).get('block') or 0 for r in rows]),
        'st_press_pct': mean([(r['s271']['stateDistPct'] or {}).get('press') or 0 for r in rows]),
        'st_recover_pct': mean([(r['s271']['stateDistPct'] or {}).get('recover') or 0 for r in rows]),
        'st_legacy_pct': mean([(r['s271']['stateDistPct'] or {}).get('legacy') or 0 for r in rows]),
    }

def main():
    idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    assert 'v=271&b=303' in idx, 'version marker'
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    mf = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
    assert 'dot-soccer-v271-20261226-1' in sw and 'v=271&b=303' in mf, 'sw/manifest marker'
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
        assert 'V271' not in save_raw and 'v271t' not in save_raw and 'st271' not in save_raw, 'save field leaked'
        pg.reload(wait_until='load'); pg.wait_for_timeout(1800)
        assert not errs, errs[:2]
        print('old-save reload ok, save bytes', len(save_raw), flush=True)
        pg.evaluate("() => { try { DS.game.act('kickoff'); } catch(e){} }")
        pg.wait_for_timeout(1800)
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); if (DS.Match.qaSetFxSeed) DS.Match.qaSetFxSeed(777); }")
        cfg = pg.evaluate("() => DS.Match.qaV271()")
        print('default cfg', cfg, flush=True)
        assert cfg['on'] == 1 and cfg['tickMin'] == 0.3
        pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }",
                    dict(sc, seed=1234))
        pg.evaluate(V234.SIM, {'seed': 1234})
        modes = [('default', "() => { DS.Match.qaV271(1); }"),
                 ('rollback', "() => { DS.Match.qaV271(0); }")]
        if os.environ.get('DS_MODES') == 'default': modes = modes[:1]
        for mode, setup in modes:
            pg.evaluate(setup)
            rows = []
            for i in range(N):
                seed = 9100 + i * 41
                pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }",
                            dict(sc, seed=seed))
                r = pg.evaluate(V234.SIM, {'seed': seed})
                t271 = pg.evaluate("() => DS.Match.v270().t")
                s271 = pg.evaluate("() => DS.Match.v271().t")
                if r: rows.append(dict(r, seed=seed, t271=t271, s271=s271))
                if len(rows) % 20 == 0: print('progress', mode, len(rows), '/', N, flush=True)
            out[mode] = agg(rows)
            print(mode, json.dumps(out[mode], ensure_ascii=False), flush=True)
        # 실플레이 ×2 캡처: 같은 시드 기본 vs 롤백 대형 비교
        def start_live(seed, on):
            pg.evaluate("() => DS.Match.qaV271(%d)" % on)
            pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }",
                        dict(sc, seed=seed))
            pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); DS.Match.paused=false;"
                        " DS.Match.start(Object.assign({}, window.__B)); DS.Match.setSpeed(2); }")
            for _ in range(40):
                pg.wait_for_timeout(500)
                if pg.evaluate("() => DS.Match.qaPosAll().play") == 'play': break
            pg.wait_for_timeout(14000)
        start_live(4242, 1)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v271-play.png'))
        live = pg.evaluate("() => DS.Match.v270()")
        print('live state', json.dumps(pg.evaluate("() => DS.Match.v271().t"), ensure_ascii=False), flush=True)
        print('live default', json.dumps(live['t'], ensure_ascii=False), flush=True)
        start_live(4242, 0)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v271-rollback.png'))
        live_rb = pg.evaluate("() => DS.Match.v270()")
        print('live rollback', json.dumps(live_rb['t'], ensure_ascii=False), flush=True)
        pg.evaluate("() => { DS.Match.qaV271(1); if (DS.Match.running) DS.Match.stop(); }")
        br.close()
    print('pageerr', len(errs), errs[:2])
    assert not errs
    d, rb = out['default'], out.get('rollback', out['default'])
    if N >= 20:
        assert 2.0 < d['goals_total'] < 5.0, 'goal total out of range'
        assert d['st_trans'] > 100, ('state machine not transitioning', d)
        assert d['st_hold_pct'] + d['st_block_pct'] > 30, ('hold/block share too low', d)
    with open('/tmp/v271-result.json', 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print('PASS')
if __name__ == '__main__':
    main()
