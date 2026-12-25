#!/usr/bin/env python3
"""v261 — 세트피스 대기 병목 구조 수정(슬롯 근접 배정·벽 슬롯 배정·키커 거리) + 슛 감소 판정.
- 동등 OVR70 같은 40시드 A/B(qaV261 0/1): 득실·슛·패스, 종류별 세트피스 대기/상한 도달/
  키커 게이트·쿼럼 도달 시각, 킥 순간 박스 공격수·최소 간격, 역할별 미도착
- 실플레이 qaStep 0.1초 샘플링 5경기: 세트피스 비중·종류별 대기, 공/선수(판정·표시) 점프,
  뭉침, 루즈볼, GK 깊이, 스로인 버블
- 844x390 캡처: 코너 대기·FK 벽·인플레이
DS_SKIP_SIM=1 이면 A/B 생략. 캡처는 workspace/projects/dot-soccer-v261-*.png"""
import os, json, math, functools, http.server, socketserver, threading, importlib.util, statistics, collections
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9861')); N = int(os.environ.get('DS_N', '40'))
BASE = 'http://127.0.0.1:%d/' % PORT
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
V97 = load('v261_v97', os.path.join(HERE, 'v97_check.py'))
V234 = load('v261_v234', os.path.join(HERE, 'v234_check.py'))
class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

def main():
    idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    assert 'v=261&b=293' in idx, 'version marker'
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
        pg.evaluate("() => { try { DS.game.act('kickoff'); } catch(e){} }")
        pg.wait_for_timeout(1800)
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); if (DS.Match.qaSetFxSeed) DS.Match.qaSetFxSeed(777); }")
        # ── A/B 40경기 ──
        modes = [int(x) for x in os.environ.get('DS_MODES', '0,1').split(',') if x != '']
        for mode in ([] if os.environ.get('DS_SKIP_SIM') else modes):
            pg.evaluate("m => DS.Match.qaV261(m)", mode)
            rows = []
            for i in range(N):
                seed = 9100 + i * 41
                pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }", dict(sc, seed=seed))
                r = pg.evaluate(V234.SIM, {'seed': seed})
                ex = pg.evaluate("() => DS.Match.v261()")
                if r: rows.append(dict(r, v261=ex))
                print('ab mode', mode, 'match', i + 1, '/', N, flush=True)
            n = len(rows)
            def tot(f): return sum(f(r) for r in rows)
            sp = {}
            keys = set()
            for r in rows: keys.update(r['v261']['sp'].keys())
            for k in sorted(keys):
                def g(r, f, k=k):
                    v = r['v261']['sp'].get(k); return f(v) if v else 0
                cnt = tot(lambda r: g(r, lambda v: v['n'])) or 1
                sp[k] = {
                    'per': round(cnt / n, 2),
                    'wait': round(tot(lambda r: g(r, lambda v: v['wait'])) / cnt, 2),
                    'cap_pct': round(tot(lambda r: g(r, lambda v: v['cap'])) / cnt * 100, 1),
                    'taker_gate': round(tot(lambda r: g(r, lambda v: v['takerGate'])) / cnt, 2),
                    'quorum': round(tot(lambda r: g(r, lambda v: v['quorum'])) / cnt, 2),
                    'box_atk': round(tot(lambda r: g(r, lambda v: v['boxAtk'])) / cnt, 2),
                    'min_sep': round(tot(lambda r: g(r, lambda v: v['minSep'])) / cnt, 2),
                    'arrived_pct': round(tot(lambda r: g(r, lambda v: v['arrived'])) /
                                         max(1, tot(lambda r: g(r, lambda v: v['slots']))) * 100, 1),
                }
            rm = {}
            for r in rows:
                for k, v in r['v261']['roleMiss'].items():
                    a = rm.setdefault(k, {'n': 0, 'miss': 0, 'dist': 0})
                    a['n'] += v['n']; a['miss'] += v['miss']; a['dist'] += v['dist']
            out[mode] = {
                'n': n,
                'gf': round(tot(lambda r: r['home']) / n, 2), 'ga': round(tot(lambda r: r['away']) / n, 2),
                'shots': round(tot(lambda r: r['shots']['home'] + r['shots']['away']) / n, 1),
                'passes': round(tot(lambda r: r['passes']['home'] + r['passes']['away']) / n, 1),
                'sp': sp,
                'taker_start_d': round(tot(lambda r: r['v261']['takerDist']) /
                                       max(1, tot(lambda r: r['v261']['takerDistN'])), 1),
                'role_miss': {k: {'miss_pct': round(v['miss'] / v['n'] * 100, 1),
                                  'dist': round(v['dist'] / v['n'], 1)} for k, v in sorted(rm.items())},
            }
            print('mode', mode, json.dumps(out[mode], ensure_ascii=False), flush=True)
        # ── 실플레이 샘플링 (qaStep 0.1초, 5경기) ──
        pg.evaluate("() => DS.Match.qaV261(1)")
        RUN = r"""()=>{ const out=[]; DS.Match.paused=true; if(DS.Match.pkQaAuto)DS.Match.pkQaAuto(true);
         for(let i=0;i<4000;i++){ DS.Match.qaStep(6); const q=DS.Match.qaPosAll();
          let plan=''; if(q.setpiece&&(q.setpiece.type==='fk'||q.setpiece.type==='corner')){try{plan=(DS.Match.v98().setpiece||{}).plan||''}catch(e){}}
          out.push([q.min,q.play,q.setpiece?q.setpiece.type:'',q.ball.x,q.ball.y,q.ball.kind,q.ball.carrier||'',plan,
           q.players.map(p=>[p.x,p.y,p.off?1:0,p.bub||'',p.gk?1:0,p.ownD,p.dx,p.dy])]);
          if(q.phase==='ended')break; }
         return out; }"""
        ph = collections.Counter(); sp = collections.defaultdict(list)
        pj = 0; dj = 0; bj = 0; bj_max = 0; bunch = []; loose = []; gkdepth = []
        throw_bub = 0; throw_n = 0
        NM = int(os.environ.get('DS_LIVE_N', '5'))
        for mi in range(NM):
            seed = 4242 + mi * 977
            pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }", dict(sc, seed=seed))
            pg.evaluate("() => { DS.Match.start(Object.assign({}, window.__B)); }")
            rows = pg.evaluate(RUN)
            cur = None; loose_cur = 0
            for prev, r in zip(rows, rows[1:]):
                ph[r[1]] += 1
                key = r[2] + ('/' + r[7] if r[7] else '')
                if r[1] == 'setpiece':
                    if cur and cur[0] == key: cur[1] += 0.1
                    else:
                        if cur: sp[cur[0]].append(cur[1])
                        cur = [key, 0.1]
                        if r[2] == 'throw': throw_n += 1
                else:
                    if cur: sp[cur[0]].append(cur[1]); cur = None
                if r[2] == 'throw' and any('스로인' in p[3] for p in r[8]): throw_bub += 1
                if r[1] == 'play':
                    bunch.append(sum(1 for p in r[8] if not p[2] and math.hypot(p[0]-r[3], p[1]-r[4]) < 8))
                    if not r[6] and r[5] == 'idle': loose_cur += 0.1
                    else:
                        if loose_cur > 0: loose.append(loose_cur)
                        loose_cur = 0
                    for p in r[8]:
                        if p[4] and not p[2]: gkdepth.append(p[5])
                if prev[1] == 'play' and r[1] == 'play':
                    db = math.hypot(r[3]-prev[3], r[4]-prev[4])
                    bj_max = max(bj_max, db)
                    if db > 12: bj += 1
                    for a2, b2 in zip(prev[8], r[8]):
                        if a2[2]: continue
                        if math.hypot(a2[0]-b2[0], a2[1]-b2[1]) > 3.0: pj += 1
                        if math.hypot(a2[6]-b2[6], a2[7]-b2[7]) > 3.0: dj += 1
            print('live match', mi, 'rows', len(rows), flush=True)
        bunch.sort(); gkdepth.sort(); loose.sort()
        total = sum(ph.values()) or 1
        print('live', NM, 'matches phase', {k: round(v/total*100, 1) for k, v in ph.items()},
              'sp', {k: {'n': round(len(v)/NM, 2), 'mean': round(statistics.mean(v), 2),
                         'sec': round(sum(v)/NM, 1)} for k, v in sorted(sp.items())},
              'ballJump>12', bj, 'ballJumpMax', round(bj_max, 1),
              'playerJump>3', pj, 'dispJump>3', dj,
              'bunchP90', bunch[int(len(bunch)*0.9)] if bunch else None,
              'looseMax', round(max(loose), 2) if loose else 0,
              'gkDepthP99', gkdepth[int(len(gkdepth)*0.99)] if gkdepth else None,
              'throwN', throw_n, 'throwBubbleSamples', throw_bub, flush=True)
        # 캡처: 인플레이 + 코너 대기 + FK 벽
        pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }", dict(sc, seed=4242))
        pg.evaluate("() => { DS.Match.paused=false; DS.Match.start(Object.assign({}, window.__B)); DS.Match.setSpeed(2); }")
        pg.wait_for_timeout(2500)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v261-play.png'))
        pg.evaluate("() => DS.Match.debugSetpiece('corner','home')")
        pg.wait_for_timeout(1400)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v261-corner.png'))
        pg.evaluate("() => { if (DS.Match.qaFreeKick) DS.Match.qaFreeKick('home', 24, false); }")
        pg.wait_for_timeout(1400)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v261-fkwall.png'))
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); }")
        br.close()
    print('pageerr', len(errs), errs[:2])
    assert not errs
    if 0 in out and 1 in out:
        c0 = out[0]['sp'].get('corner/-') or next((v for k, v in out[0]['sp'].items() if k.startswith('corner')), None)
        c1 = out[1]['sp'].get('corner/-') or next((v for k, v in out[1]['sp'].items() if k.startswith('corner')), None)
        if c0 and c1:
            assert c1['wait'] <= c0['wait'] + 0.05, 'corner wait worse'
            assert c1['box_atk'] >= c0['box_atk'] - 0.6, 'corner box collapse'
            assert c1['min_sep'] >= c0['min_sep'] - 0.4, 'corner spacing collapse'
        assert 2.4 < out[1]['gf'] + out[1]['ga'] < 4.4, 'goal total out of range'
    print('PASS')
if __name__ == '__main__':
    main()
