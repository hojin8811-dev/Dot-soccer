#!/usr/bin/env python3
"""v262 — 경기력 다듬기 5: 세트피스 배정 근접화·자리 잡기 속도 하한·표시 점프 상한·짧은 FK 조기 재개.
- 동등 OVR70 같은 40시드 A/B(qaV262 0/1): 득실·슛·패스·xG·점유, 종류별 세트피스
  대기/상한/키커 게이트/쿼럼, 킥 순간 박스 공격수·최소 간격, 역할별 미도착, 배정 거리
- 실플레이 qaStep 0.1초 샘플링 5경기 x 전후: 세트피스 비중·종류별 대기, 선수
  판정/표시 점프(>3유닛/0.1초, 킥오프 암전 재배치 제외), 뭉침, 중앙 집중, 루즈볼
- 844x390 캡처: 인플레이·코너 대기·FK 벽
DS_SKIP_SIM=1 이면 A/B 생략, DS_LIVE_N 으로 실플레이 경기 수 조정.
캡처는 workspace/projects/dot-soccer-v262-*.png"""
import os, sys, json, math, functools, http.server, socketserver, threading, importlib.util, statistics, collections
sys.path.insert(0, os.path.expanduser('~/.local/lib/python3.12/site-packages'))
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9862')); N = int(os.environ.get('DS_N', '40'))
BASE = 'http://127.0.0.1:%d/' % PORT
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
V97 = load('v262_v97', os.path.join(HERE, 'v97_check.py'))
V234 = load('v262_v234', os.path.join(HERE, 'v234_check.py'))
class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

def main():
    idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    assert 'v=262&b=294' in idx, 'version marker'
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
            pg.evaluate("m => DS.Match.qaV262(m)", mode)
            rows = []
            for i in range(N):
                seed = 9100 + i * 41
                pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }", dict(sc, seed=seed))
                r = pg.evaluate(V234.SIM, {'seed': seed})
                ex = pg.evaluate("() => DS.Match.v261()")
                ex2 = pg.evaluate("() => DS.Match.v262()")
                if r: rows.append(dict(r, v261=ex, v262=ex2))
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
            poss = [r['poss'] for r in rows]
            xgshare = [100 * r['xg']['home'] / max(0.01, r['xg']['home'] + r['xg']['away']) for r in rows]
            out[mode] = {
                'n': n,
                'gf': round(tot(lambda r: r['home']) / n, 2), 'ga': round(tot(lambda r: r['away']) / n, 2),
                'shots': round(tot(lambda r: r['shots']['home'] + r['shots']['away']) / n, 1),
                'passes': round(tot(lambda r: r['passes']['home'] + r['passes']['away']) / n, 1),
                'xg': [round(tot(lambda r: r['xg']['home']) / n, 2), round(tot(lambda r: r['xg']['away']) / n, 2)],
                'poss_mean': round(statistics.mean(poss), 1),
                'poss_sd': round(statistics.pstdev(poss), 1),
                'xgshare_sd': round(statistics.pstdev(xgshare), 1),
                'margin3_pct': round(sum(1 for r in rows if abs(r['home'] - r['away']) >= 3) / n * 100, 1),
                'sp': sp,
                'assign_dist': round(tot(lambda r: r['v261']['assignDist']) /
                                     max(1, tot(lambda r: r['v261']['assignN'])), 1),
                'def_assign_dist': round(tot(lambda r: r['v262']['defAssignDist']) /
                                         max(1, tot(lambda r: r['v262']['defAssignN'])), 1) if mode else None,
                'short_fk_early_per': round(tot(lambda r: r['v262']['shortFkN']) / n, 2),
                'role_miss': {k: {'miss_pct': round(v['miss'] / v['n'] * 100, 1),
                                  'dist': round(v['dist'] / v['n'], 1)} for k, v in sorted(rm.items())},
            }
            print('mode', mode, json.dumps(out[mode], ensure_ascii=False), flush=True)
        # ── 실플레이 샘플링 (qaStep 0.1초, 전후 각 5경기) ──
        RUN = r"""()=>{ const out=[]; DS.Match.paused=true; if(DS.Match.pkQaAuto)DS.Match.pkQaAuto(true);
         for(let i=0;i<4000;i++){ DS.Match.qaStep(6); const q=DS.Match.qaPosAll();
          let plan=''; if(q.setpiece&&(q.setpiece.type==='fk'||q.setpiece.type==='corner')){try{plan=(DS.Match.v98().setpiece||{}).plan||''}catch(e){}}
          out.push([q.min,q.play,q.setpiece?q.setpiece.type:'',q.ball.x,q.ball.y,q.ball.kind,q.ball.carrier||'',plan,
           q.players.map(p=>[p.x,p.y,p.off?1:0,p.bub||'',p.gk?1:0,p.ownD,p.dx,p.dy])]);
          if(q.phase==='ended')break; }
         return out; }"""
        NM = int(os.environ.get('DS_LIVE_N', '5'))
        live = {}
        for mode in [int(x) for x in os.environ.get('DS_LIVE_MODES', '0,1').split(',') if x != '']:
            pg.evaluate("m => DS.Match.qaV262(m)", mode)
            ph = collections.Counter(); sp = collections.defaultdict(list)
            pj = 0; dj = 0; dj_play = 0; bunch = []; central = []; loose = []; gkdepth = []
            throw_bub = 0; throw_n = 0; disp_lag = []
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
                        central.append(sum(1 for p in r[8] if not p[2] and 35 <= p[0] <= 65))
                        if not r[6] and r[5] == 'idle': loose_cur += 0.1
                        else:
                            if loose_cur > 0: loose.append(loose_cur)
                            loose_cur = 0
                        for p in r[8]:
                            if p[4] and not p[2]: gkdepth.append(p[5])
                            if not p[2]: disp_lag.append(math.hypot(p[0]-p[6], p[1]-p[7]))
                    # 킥오프 암전 재배치(goal->kickoff 등)는 가려지는 연출이라 점프에서 제외
                    if r[1] != 'kickoff' and prev[1] != 'kickoff':
                        for a2, b2 in zip(prev[8], r[8]):
                            if a2[2]: continue
                            if math.hypot(a2[0]-b2[0], a2[1]-b2[1]) > 3.0: pj += 1
                            if math.hypot(a2[6]-b2[6], a2[7]-b2[7]) > 3.0:
                                dj += 1
                                if prev[1] == 'play' and r[1] == 'play': dj_play += 1
                print('live mode', mode, 'match', mi, 'rows', len(rows), flush=True)
            bunch.sort(); gkdepth.sort(); loose.sort(); disp_lag.sort()
            total = sum(ph.values()) or 1
            live[mode] = {
                'phase_pct': {k: round(v/total*100, 1) for k, v in ph.items()},
                'sp': {k: {'per': round(len(v)/NM, 2), 'mean': round(statistics.mean(v), 2),
                           'sec': round(sum(v)/NM, 1)} for k, v in sorted(sp.items())},
                'player_jump_per': round(pj/NM, 1), 'disp_jump_per': round(dj/NM, 1),
                'disp_jump_play_per': round(dj_play/NM, 1),
                'bunch_p90': bunch[int(len(bunch)*0.9)] if bunch else None,
                'central_mean': round(statistics.mean(central), 2) if central else None,
                'loose_max': round(max(loose), 2) if loose else 0,
                'gk_depth_p99': gkdepth[int(len(gkdepth)*0.99)] if gkdepth else None,
                'disp_lag_p99': round(disp_lag[int(len(disp_lag)*0.99)], 2) if disp_lag else None,
                'throw_n': throw_n, 'throw_bubble_samples': throw_bub,
            }
            print('live', mode, NM, 'matches', json.dumps(live[mode], ensure_ascii=False), flush=True)
        # 캡처: 인플레이 + 코너 대기 + FK 벽 (v262 on)
        pg.evaluate("() => DS.Match.qaV262(1)")
        pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }", dict(sc, seed=4242))
        pg.evaluate("() => { DS.Match.paused=false; DS.Match.start(Object.assign({}, window.__B)); DS.Match.setSpeed(2); }")
        for _ in range(40):
            pg.wait_for_timeout(500)
            if pg.evaluate("() => DS.Match.qaPosAll().play") == 'play':
                break
        pg.wait_for_timeout(1200)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v262-play.png'))
        pg.evaluate("() => { DS.Match.setSpeed(1); DS.Match.debugSetpiece('corner','home'); }")
        pg.wait_for_timeout(1600)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v262-corner.png'))
        for _ in range(40):
            pg.wait_for_timeout(500)
            if pg.evaluate("() => DS.Match.qaPosAll().play") == 'play':
                break
        pg.evaluate("() => { if (DS.Match.qaFreeKick) DS.Match.qaFreeKick('home', 24, false); }")
        pg.wait_for_timeout(1600)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v262-fkwall.png'))
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); }")
        br.close()
    print('pageerr', len(errs), errs[:2])
    assert not errs
    if 0 in out and 1 in out:
        for key in ('corner/-', 'fk/cross'):
            c0, c1 = out[0]['sp'].get(key), out[1]['sp'].get(key)
            if c0 and c1:
                assert c1['wait'] <= c0['wait'] + 0.05, key + ' wait worse'
                assert c1['box_atk'] >= c0['box_atk'] - 0.6, key + ' box collapse'
                assert c1['min_sep'] >= c0['min_sep'] - 0.4, key + ' spacing collapse'
        assert 2.4 < out[1]['gf'] + out[1]['ga'] < 4.4, 'goal total out of range'
        assert out[1]['assign_dist'] < out[0]['assign_dist'], 'assign distance not improved'
    if 0 in live and 1 in live:
        assert live[1]['disp_jump_play_per'] < live[0]['disp_jump_play_per'], 'disp jump not improved'
        assert live[1]['phase_pct'].get('setpiece', 99) <= live[0]['phase_pct'].get('setpiece', 0) + 0.5, \
            'setpiece share worse'
    print('PASS')
if __name__ == '__main__':
    main()
