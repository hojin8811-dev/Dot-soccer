#!/usr/bin/env python3
"""v257 — 세트피스 쿼럼 도착 + 공/GK 표시 이동 + 킥오프 암전 정점 재배치 검증.
같은 시드 A/B(qaV257 0/1): 5경기 샘플링(세트피스 시간·점프) + 동등 OVR70 40경기 지표."""
import os, sys, json, functools, http.server, socketserver, threading, importlib.util, math, statistics, collections
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9857')); N = int(os.environ.get('DS_N', '40'))
BASE = 'http://127.0.0.1:%d/' % PORT
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
V97 = load('v257_v97', os.path.join(HERE, 'v97_check.py'))
V234 = load('v257_v234', os.path.join(HERE, 'v234_check.py'))
class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
RUN = r"""
()=>{ const out=[]; DS.Match.paused=true; if(DS.Match.pkQaAuto)DS.Match.pkQaAuto(true);
 for(let i=0;i<4000;i++){ DS.Match.qaStep(6); const q=DS.Match.qaPosAll();
  out.push([q.min,q.play,q.setpiece?q.setpiece.type:'',q.ball.x,q.ball.y,q.ball.kind,
   q.players.map(p=>[p.x,p.y])]);
  if(q.phase==='ended')break; }
 return {rows:out, t:DS.Match.v257()}; }
"""
def analyse(matches):
    ph = collections.Counter(); sp = collections.defaultdict(list); pj = 0; bj = 0
    for rows in matches:
        cur = None
        for prev, r in zip(rows, rows[1:]):
            ph[r[1]] += 1
            if r[1] == 'setpiece':
                if cur and cur[0] == r[2]: cur[1] += 0.1
                else:
                    if cur: sp[cur[0]].append(cur[1])
                    cur = [r[2], 0.1]
            else:
                if cur: sp[cur[0]].append(cur[1]); cur = None
            for a, b in zip(prev[6], r[6]):
                if math.hypot(a[0]-b[0], a[1]-b[1]) > 3.0 and prev[1] == 'play' and r[1] == 'play': pj += 1
            if math.hypot(prev[3]-r[3], prev[4]-r[4]) > 8 and prev[1] == 'play': bj += 1
    total = sum(ph.values())
    return {'spShare': round(ph['setpiece'] / total * 100, 1),
            'spSecPerMatch': round(ph['setpiece'] / 10 / len(matches), 1),
            'spDur': {k: round(statistics.mean(v), 2) for k, v in sorted(sp.items())},
            'spTimeout': {k: round(sum(1 for x in v if x >= 4.9) / len(v) * 100) for k, v in sorted(sp.items()) if k in ('corner', 'fk', 'pk')},
            'playerJumpPlay': pj, 'ballJumpPlay': bj}
def main():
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
        for mode in [0, 1]:
            pg.evaluate("m => DS.Match.qaV257(m)", mode)
            matches = []; travel = []
            for seed in [4242, 9100, 12345, 777, 31337]:
                pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }", dict(sc, seed=seed))
                pg.evaluate("() => { DS.Match.setMuted && DS.Match.setMuted(true); DS.Match.start(Object.assign({}, window.__B)); DS.Match.paused = true; }")
                r = pg.evaluate(RUN); matches.append(r['rows']); travel.append(r['t'])
                pg.evaluate("() => { DS.Match.paused = false; if (DS.Match.running) DS.Match.stop(); }")
            rows = []
            for i in range(N):
                seed = 9100 + i * 41
                pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }", dict(sc, seed=seed))
                r = pg.evaluate(V234.SIM, {'seed': seed})
                if r: rows.append(r)
            n = len(rows)
            out[mode] = dict(analyse(matches),
                travel={'ball': sum(t['ballTravel'] for t in travel), 'ballMax': max(t['ballTravelMax'] for t in travel),
                        'pl': sum(t['plTravel'] for t in travel), 'plMax': max(t['plTravelMax'] for t in travel)},
                sim={'n': n, 'gf': round(sum(r['home'] for r in rows) / n, 2), 'ga': round(sum(r['away'] for r in rows) / n, 2),
                     'shots': [round(sum(r['shots']['home'] for r in rows) / n, 1), round(sum(r['shots']['away'] for r in rows) / n, 1)],
                     'passes': round(sum(r['passes']['home'] + r['passes']['away'] for r in rows) / n, 1)})
            print('mode', mode, json.dumps(out[mode], ensure_ascii=False), flush=True)
        # 강제 코너/PK 캡처 (v257 on)
        pg.evaluate("() => DS.Match.qaV257(1)")
        for kind in ['corner', 'pk']:
            pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }", dict(sc, seed=4242))
            pg.evaluate("() => { DS.Match.start(Object.assign({}, window.__B)); DS.Match.setSpeed(1); }")
            pg.wait_for_timeout(2200)
            pg.evaluate("k => DS.Match.debugSetpiece(k, 'home')", kind)
            pg.wait_for_timeout(1600)
            pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v257-%s.png' % kind))
            pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); }")
        br.close()
    print('pageerr', len(errs), errs[:2])
    assert not errs
    assert out[1]['spShare'] < out[0]['spShare'], out
    assert out[1]['travel']['ball'] > 0, out[1]['travel']
    for mode in [0, 1]:
        assert 0.8 <= out[mode]['sim']['gf'] <= 3.2 and 0.8 <= out[mode]['sim']['ga'] <= 3.2, out[mode]['sim']
    print('v257_check PASS')
    return 0
if __name__ == '__main__':
    sys.exit(main())
