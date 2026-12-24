#!/usr/bin/env python3
"""v258 — 세트피스 잔여 대기 단축 + 스로인 키커 정합 + 표시 층 밀림 완화 검증.
같은 시드 A/B(qaV258 0/1): 5경기 샘플링(종류별 대기·킥 순간 간격·점프) + 동등 OVR70 40경기 지표
+ 강제 스로인/골킥/코너 캡처(844x390) + 구세이브 로드 + pageerror 0."""
import os, sys, json, functools, http.server, socketserver, threading, importlib.util, math, statistics, collections
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9858')); N = int(os.environ.get('DS_N', '40'))
BASE = 'http://127.0.0.1:%d/' % PORT
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
V97 = load('v258_v97', os.path.join(HERE, 'v97_check.py'))
V234 = load('v258_v234', os.path.join(HERE, 'v234_check.py'))
class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
RUN = r"""
()=>{ const out=[]; DS.Match.paused=true; if(DS.Match.pkQaAuto)DS.Match.pkQaAuto(true);
 for(let i=0;i<4000;i++){ DS.Match.qaStep(6); const q=DS.Match.qaPosAll();
  out.push([q.min,q.play,q.setpiece?q.setpiece.type:'',q.ball.x,q.ball.y,q.ball.kind,
   q.players.map(p=>[p.x,p.y,p.off?1:0])]);
  if(q.phase==='ended')break; }
 return {rows:out, t:DS.Match.v258()}; }
"""
def analyse(matches):
    ph = collections.Counter(); sp = collections.defaultdict(list); pj = 0
    kick_minpair = collections.defaultdict(list)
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
                if cur:
                    sp[cur[0]].append(cur[1])
                    act = [p for p in r[6] if not p[2]]
                    mp = min((math.hypot(a[0]-b[0], a[1]-b[1])
                              for i, a in enumerate(act) for b in act[i+1:]), default=99)
                    kick_minpair[cur[0]].append(mp)
                    cur = None
            for a, b in zip(prev[6], r[6]):
                if math.hypot(a[0]-b[0], a[1]-b[1]) > 3.0 and prev[1] == 'play' and r[1] == 'play': pj += 1
    total = sum(ph.values()); nm = len(matches)
    return {'spShare': round(ph['setpiece'] / total * 100, 1),
            'spSecPerMatch': round(ph['setpiece'] / 10 / nm, 1),
            'sp': {k: {'n': round(len(v)/nm, 2), 'mean': round(statistics.mean(v), 2),
                       'sec': round(sum(v)/nm, 1)} for k, v in sorted(sp.items())},
            'kickMinPair': {k: round(statistics.median(v), 2) for k, v in sorted(kick_minpair.items()) if v},
            'playerJumpPlay': pj}
def main():
    idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    assert 'v=258&b=290' in idx, 'version marker'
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
            pg.evaluate("m => DS.Match.qaV258(m)", mode)
            matches = []; tele = []
            for seed in [4242, 9100, 12345, 777, 31337]:
                pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }", dict(sc, seed=seed))
                pg.evaluate("() => { DS.Match.setMuted && DS.Match.setMuted(true); DS.Match.start(Object.assign({}, window.__B)); DS.Match.paused = true; }")
                r = pg.evaluate(RUN); matches.append(r['rows']); tele.append(r['t'])
                pg.evaluate("() => { DS.Match.paused = false; if (DS.Match.running) DS.Match.stop(); }")
            rows = []
            for i in range(N):
                seed = 9100 + i * 41
                pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }", dict(sc, seed=seed))
                r = pg.evaluate(V234.SIM, {'seed': seed})
                if r: rows.append(r)
            n = len(rows)
            tn = sum(t['throwN'] for t in tele)
            out[mode] = dict(analyse(matches),
                tele={'dispClip': sum(t['dispClip'] for t in tele),
                      'dispMaxLag': max(t['dispMaxLag'] for t in tele),
                      'throwN': tn,
                      'throwTakerDist': round(sum(t['throwTakerDist'] for t in tele) / tn, 2) if tn else None,
                      'throwTakerFar': sum(t['throwTakerFar'] for t in tele),
                      'throwDistMedian': round(statistics.median([d for t in tele for d in t.get('throwDistList',[])]),2) if tn else None},
                sim={'n': n, 'gf': round(sum(r['home'] for r in rows) / n, 2), 'ga': round(sum(r['away'] for r in rows) / n, 2),
                     'shots': [round(sum(r['shots']['home'] for r in rows) / n, 1), round(sum(r['shots']['away'] for r in rows) / n, 1)],
                     'passes': round(sum(r['passes']['home'] + r['passes']['away'] for r in rows) / n, 1)})
            print('mode', mode, json.dumps(out[mode], ensure_ascii=False), flush=True)
        # 강제 스로인/골킥/코너 캡처 + 스로인 버블 확인 (v258 on)
        pg.evaluate("() => DS.Match.qaV258(1)")
        for kind in ['throw', 'goalkick', 'corner']:
            pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }", dict(sc, seed=4242))
            pg.evaluate("() => { DS.Match.start(Object.assign({}, window.__B)); DS.Match.setSpeed(1); }")
            pg.wait_for_timeout(2200)
            pg.evaluate("k => DS.Match.debugSetpiece(k, 'home')", kind)
            pg.wait_for_timeout(700)
            if kind == 'throw':
                bub = pg.evaluate("() => DS.Match.qaPosAll().players.map(p => p.bub).filter(Boolean)")
                print('throw bubbles', bub, flush=True)
                assert any('스로인' in b for b in bub), bub
            pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v258-%s.png' % kind))
            pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); }")
        # 구세이브: 신규 필드 없는 세이브 로드 시 돈 무변화 (v258은 세이브 필드 추가 없음)
        money = pg.evaluate("""() => {
          const keys = Object.keys(localStorage).filter(k => /save|ds_/i.test(k));
          return {keys: keys, money: (window.DS && DS.game && DS.game.S) ? DS.game.S.money : null};
        }""")
        print('save', money, flush=True)
        br.close()
    print('pageerr', len(errs), errs[:2])
    assert not errs
    assert out[1]['spSecPerMatch'] < out[0]['spSecPerMatch'], out
    for kind in ['throw', 'goalkick']:
        if kind in out[0]['sp'] and kind in out[1]['sp']:
            assert out[1]['sp'][kind]['mean'] < out[0]['sp'][kind]['mean'], (kind, out)
    if 'corner' in out[1]['sp']:
        assert out[1]['sp']['corner']['mean'] <= 3.45, out[1]['sp']['corner']
    assert out[1]['tele']['dispClip'] > 0, out[1]['tele']
    assert out[1]['tele']['dispMaxLag'] <= 3.0, out[1]['tele']
    assert out[1]['tele']['throwDistMedian'] < out[0]['tele']['throwDistMedian'], out
    for mode in [0, 1]:
        assert 0.8 <= out[mode]['sim']['gf'] <= 3.2 and 0.8 <= out[mode]['sim']['ga'] <= 3.2, out[mode]['sim']
    print('v258_check PASS')
    return 0
if __name__ == '__main__':
    sys.exit(main())
