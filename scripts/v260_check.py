#!/usr/bin/env python3
"""v260 — 타이틀 다른작품 바 아래 이동 + 코너/크로스 조준 앵커 + 실플레이 점검.
- 타이틀 844x390 / 844x360(크롬으로 짧아진 세로) 캡처 + 바가 시작 리본 아래인지 단언
- 동등 OVR70 같은 40시드 A/B(qaV260 0/1): 코너/FK 조준-수신자·빈공간·경합승자 거리,
  크로스(c244)·컷백 조준, 득실 총합
- 실플레이 x2 샘플링: 순간이동(공/선수), 뭉침, 세트피스 대기, 스로인 글씨, 캡처
DS_SKIP_SIM=1 이면 A/B 생략. 캡처는 workspace/projects/dot-soccer-v260-*.png"""
import os, json, math, functools, http.server, socketserver, threading, importlib.util, statistics
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9860')); N = int(os.environ.get('DS_N', '40'))
BASE = 'http://127.0.0.1:%d/' % PORT
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
V97 = load('v260_v97', os.path.join(HERE, 'v97_check.py'))
V234 = load('v260_v234', os.path.join(HERE, 'v234_check.py'))
class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

def main():
    idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    assert 'v=260&b=292' in idx, 'version marker'
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(HX, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    errs = []; out = {}
    sc = {'hform': '4-4-2', 'htac': 'balanced', 'aform': '4-4-2', 'atac': 'balanced',
          'hovr': 70, 'aovr': 70, 'ment': 'balanced'}
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path='/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome',
                                args=['--no-sandbox', '--disable-dev-shm-usage'])
        # ── 타이틀 ──
        for h in (390, 360):
            pg = br.new_page(viewport={'width': 844, 'height': h})
            pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
            pg.goto(BASE + '?lang=ko', wait_until='load')
            pg.wait_for_timeout(2200)
            r = pg.evaluate("""() => { const m = document.getElementById('title-more').getBoundingClientRect();
              const b = document.getElementById('title-start').getBoundingClientRect();
              return {moreTop: Math.round(m.top), moreBottom: Math.round(m.bottom), moreH: Math.round(m.height),
                      btnTop: Math.round(b.top), btnBottom: Math.round(b.bottom),
                      rect: window.__DS_TITLE_MORE_RECT || null}; }""")
            print('title h=%d' % h, r, flush=True)
            assert r['moreTop'] >= r['btnTop'] + (r['btnBottom'] - r['btnTop']) * 0.72, 'bar not below start'
            assert r['moreBottom'] <= h, 'bar off screen'
            if h == 390:
                pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v260-title.png'))
            pg.close()
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
        pg.goto(BASE + '?lang=ko&notitle=1&noopening=1', wait_until='load')
        pg.wait_for_timeout(1800); pg.evaluate(V97.CLEAN); pg.wait_for_timeout(300)
        pg.evaluate("() => { try { DS.game.act('kickoff'); } catch(e){} }")
        pg.wait_for_timeout(1800)
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); if (DS.Match.qaSetFxSeed) DS.Match.qaSetFxSeed(777); }")
        # ── A/B 40경기 ──
        modes = [int(x) for x in os.environ.get('DS_MODES','0,1').split(',') if x!='']
        for mode in ([] if os.environ.get('DS_SKIP_SIM') else modes):
            pg.evaluate("m => DS.Match.qaV260(m)", mode)
            rows = []
            for i in range(N):
                seed = 9100 + i * 41
                pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }", dict(sc, seed=seed))
                r = pg.evaluate(V234.SIM, {'seed': seed})
                ex = pg.evaluate("""() => { const t = DS.Match.v216().t; return {
                  c: {n: t.c244n, air: t.c244air, gnd: t.c244gnd, aimTgt: t.c244aimTgt, empty: t.c244empty,
                      farWin: t.c244farWin},
                  v260: DS.Match.v260()}; }""")
                if r: rows.append(dict(r, **ex))
            n = len(rows)
            def tot(f): return sum(f(r) for r in rows)
            sp = tot(lambda r: r['v260']['spN']) or 1
            cn = tot(lambda r: r['c']['n']) or 1
            cut = tot(lambda r: r['v260']['cutN']) or 1
            win = tot(lambda r: r['v260']['spWinN']) or 1
            out[mode] = {
                'n': n,
                'gf': round(tot(lambda r: r['home']) / n, 2), 'ga': round(tot(lambda r: r['away']) / n, 2),
                'shots': round(tot(lambda r: r['shots']['home'] + r['shots']['away']) / n, 1),
                'passes': round(tot(lambda r: r['passes']['home'] + r['passes']['away']) / n, 1),
                'sp_per': round(sp / n, 2), 'corner_per': round(tot(lambda r: r['v260']['spCorner']) / n, 2),
                'sp_aim_player': round(tot(lambda r: r['v260']['spAimPlayer']) / sp, 2),
                'sp_aim_near': round(tot(lambda r: r['v260']['spAimNear']) / sp, 2),
                'sp_empty_pct': round(tot(lambda r: r['v260']['spEmpty']) / sp * 100, 1),
                'sp_slot_gap': round(tot(lambda r: r['v260']['spSlotGap']) / sp, 2),
                'sp_box_atk': round(tot(lambda r: r['v260']['spBoxAtk']) / sp, 2),
                'sp_win_atk_d': round(tot(lambda r: r['v260']['spWinAtkD']) / win, 2),
                'sp_win_def_d': round(tot(lambda r: r['v260']['spWinDefD']) / win, 2),
                'sp_far_win': tot(lambda r: r['v260']['spFarWin']),
                'cross_per': round(cn / n, 2),
                'cross_aim_tgt': round(tot(lambda r: r['c']['aimTgt']) / cn, 2),
                'cross_empty_pct': round(tot(lambda r: r['c']['empty']) / cn * 100, 1),
                'cut_per': round(cut / n, 2),
                'cut_aim_tgt': round(tot(lambda r: r['v260']['cutAimTgt']) / cut, 2),
                'cut_empty_pct': round(tot(lambda r: r['v260']['cutEmpty']) / cut * 100, 1),
            }
            print('mode', mode, json.dumps(out[mode], ensure_ascii=False), flush=True)
        # ── 실플레이 샘플링 (qaStep 0.1초 간격, 5경기) ──
        import collections
        pg.evaluate("() => DS.Match.qaV260(1)")
        RUN = r"""()=>{ const out=[]; DS.Match.paused=true; if(DS.Match.pkQaAuto)DS.Match.pkQaAuto(true);
         for(let i=0;i<4000;i++){ DS.Match.qaStep(6); const q=DS.Match.qaPosAll();
          out.push([q.min,q.play,q.setpiece?q.setpiece.type:'',q.ball.x,q.ball.y,q.ball.kind,
           q.players.map(p=>[p.x,p.y,p.off?1:0,p.bub||''])]);
          if(q.phase==='ended')break; }
         return out; }"""
        ph = collections.Counter(); sp = collections.defaultdict(list)
        pj = 0; bj = 0; bj_max = 0; bunch = []; throw_bub = 0; throw_n = 0
        NM = int(os.environ.get('DS_LIVE_N', '5'))
        for mi in range(NM):
            seed = 4242 + mi * 977
            pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }", dict(sc, seed=seed))
            pg.evaluate("() => { DS.Match.start(Object.assign({}, window.__B)); }")
            rows = pg.evaluate(RUN)
            cur = None
            for prev, r in zip(rows, rows[1:]):
                ph[r[1]] += 1
                if r[1] == 'setpiece':
                    if cur and cur[0] == r[2]: cur[1] += 0.1
                    else:
                        if cur: sp[cur[0]].append(cur[1])
                        cur = [r[2], 0.1]
                        if r[2] == 'throw': throw_n += 1
                else:
                    if cur: sp[cur[0]].append(cur[1]); cur = None
                if r[2] == 'throw' and any('스로인' in p[3] for p in r[6]): throw_bub += 1
                bunch.append(sum(1 for p in r[6] if not p[2] and math.hypot(p[0]-r[3], p[1]-r[4]) < 8))
                if prev[1] == 'play' and r[1] == 'play':
                    db = math.hypot(r[3]-prev[3], r[4]-prev[4])
                    bj_max = max(bj_max, db)
                    if db > 12: bj += 1
                    for a2, b2 in zip(prev[6], r[6]):
                        if not a2[2] and math.hypot(a2[0]-b2[0], a2[1]-b2[1]) > 3.0: pj += 1
            print('live match', mi, 'rows', len(rows), 'lastMin', rows[-1][0] if rows else None, flush=True)
        bunch.sort()
        total = sum(ph.values()) or 1
        print('live', NM, 'matches spShare', round(ph['setpiece']/total*100, 1),
              'sp', {k: {'n': round(len(v)/NM, 2), 'mean': round(statistics.mean(v), 2),
                         'sec': round(sum(v)/NM, 1)} for k, v in sorted(sp.items())},
              'ballJump>12', bj, 'ballJumpMax', round(bj_max, 1), 'playerJump>3', pj,
              'bunchP90', bunch[int(len(bunch)*0.9)] if bunch else None,
              'throwN', throw_n, 'throwBubbleSamples', throw_bub, flush=True)
        # 캡처: 코너 강제 + 인플레이
        pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }", dict(sc, seed=4242))
        pg.evaluate("() => { DS.Match.paused=false; DS.Match.start(Object.assign({}, window.__B)); DS.Match.setSpeed(2); }")
        pg.wait_for_timeout(2500)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v260-play.png'))
        pg.evaluate("() => DS.Match.debugSetpiece('corner','home')")
        pg.wait_for_timeout(1600)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v260-corner.png'))
        pg.wait_for_timeout(1400)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v260-corner-kick.png'))
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); }")
        br.close()
    print('pageerr', len(errs), errs[:2])
    assert not errs
    if 0 in out and 1 in out:
        assert out[1]['sp_empty_pct'] <= out[0]['sp_empty_pct'] + 0.1, 'corner empty aim worse'
        assert out[1]['sp_far_win'] <= out[0]['sp_far_win'], 'far winner worse'
        assert 2.4 < out[1]['gf'] + out[1]['ga'] < 4.4, 'goal total out of range'
    print('PASS')
if __name__ == '__main__':
    main()
