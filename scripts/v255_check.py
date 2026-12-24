#!/usr/bin/env python3
"""v255 — PK 판정 접촉점 기준 + PK 대형 팀 섞임 검증.
강제 케이스(양쪽 골대) + 동등 OVR70 40경기 반칙 로그 전수 대조."""
import os, sys, json, math, functools, http.server, socketserver, threading, importlib.util
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9855')); N = int(os.environ.get('DS_N', '40'))
BASE = 'http://127.0.0.1:%d/' % PORT
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
V97 = load('v255_v97', os.path.join(HERE, 'v97_check.py'))
V234 = load('v255_v234', os.path.join(HERE, 'v234_check.py'))
class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

def pk_stats(players, side):
    gy = 0 if side == 'home' else 154
    pts = [p for p in players if not p['gk']]
    md = min(math.hypot(a['x']-b['x'], a['y']-b['y']) for i, a in enumerate(pts) for b in pts[i+1:])
    def sub(q):
        return [min(p['x'] for p in q), max(p['x'] for p in q)]
    atk = [p for p in pts if p['side'] == side]; dfn = [p for p in pts if p['side'] != side]
    return {'minD': round(md, 2), 'atkX': sub(atk), 'defX': sub(dfn),
            'dGoal': [round(min(abs(p['y']-gy) for p in pts), 1), round(max(abs(p['y']-gy) for p in pts), 1)]}

def main():
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(HX, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    errs = []; rows = []; forced = {}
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
        for side in ['home', 'away']:
            pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }", dict(sc, seed=4242))
            pg.evaluate("() => { DS.Match.start(Object.assign({}, window.__B)); DS.Match.setSpeed(1); }")
            pg.wait_for_timeout(2200)
            # 접촉점 기준: 캐리어 박스 안(d=23) + 수비수 박스 밖(d=27) -> 접촉 d=25 -> 프리킥
            # qaFoulNow는 수비수를 캐리어+1.6에 두므로, 경계 케이스는 qaInBox로 직접 확인
            edge = pg.evaluate("""(side) => {
              const gy = side === 'home' ? 0 : 154, sgn = side === 'home' ? 1 : -1;
              const at = d => DS.Match.qaInBox(side === 'home' ? 'away' : 'home', 50, gy + sgn * d);
              return {d23: at(23), d24: at(24), d245: at(24.5), d25: at(25), d28: at(28),
                      sideIn: DS.Match.qaInBox(side === 'home' ? 'away' : 'home', 21, gy + sgn * 10),
                      sideOut: DS.Match.qaInBox(side === 'home' ? 'away' : 'home', 19, gy + sgn * 10)};
            }""", side)
            pg.evaluate("s => DS.Match.debugSetpiece('pk', s)", side)
            pg.wait_for_timeout(2800)
            q = pg.evaluate("() => DS.Match.qaPosAll()")
            forced[side] = {'edge': edge, 'pk': pk_stats(q['players'], side)}
            pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v255-pk-%s.png' % side))
            pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); }")
        import time as _t
        for side in ['home', 'away']:
            pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }", dict(sc, seed=4242))
            pg.evaluate("() => { DS.Match.start(Object.assign({}, window.__B)); DS.Match.setSpeed(1); }")
            pg.wait_for_timeout(5000)
            pg.evaluate("s => DS.Match.debugSetpiece('corner', s)", side)
            samples = []; t0 = _t.time()
            for i in range(70):
                q = pg.evaluate("() => DS.Match.qaPosAll()")
                samples.append((_t.time() - t0, q))
                if i == 20:
                    pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v255-corner-%s.png' % side))
                pg.wait_for_timeout(100)
                if q['play'] != 'setpiece' and i > 5:
                    break
            speeds = []
            for (ta, a), (tb, b) in zip(samples, samples[1:]):
                dt = max(tb - ta, 0.01)
                for pa, pb in zip(a['players'], b['players']):
                    speeds.append(math.hypot(pb['x']-pa['x'], pb['y']-pa['y']) / dt)
            speeds.sort()
            forced[side]['corner'] = {'kickAt': round(samples[-1][0], 2),
                'spP50': round(speeds[len(speeds)//2], 1), 'spP90': round(speeds[int(len(speeds)*0.9)], 1)}
            pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); }")
            pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }", dict(sc, seed=777))
            pg.evaluate("() => { DS.Match.start(Object.assign({}, window.__B)); DS.Match.setSpeed(1); }")
            pg.wait_for_timeout(4000)
            pg.evaluate("s => DS.Match.qaThrowIn239(s, s === 'home' ? 0 : 100, 77)", side)
            pg.wait_for_timeout(500)
            forced[side]['throw'] = pg.evaluate("() => ({pill: (document.getElementById('m-sit') || {}).textContent || '', bubbleDrawn: DS.Match.qaPosAll().players.some(p => p.bub.indexOf('스로인') >= 0)})")
            pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v255-throw-%s.png' % side))
            pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); }")
        for i in range(N):
            seed = 9100 + i * 41
            pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }", dict(sc, seed=seed))
            r = pg.evaluate(V234.SIM, {'seed': seed})
            t = pg.evaluate("() => DS.Match.v255()")
            if r: rows.append(dict(r, t=t))
        br.close()
    n = len(rows)
    fouls = sum(r['t']['fouls'] for r in rows); pks = sum(r['t']['pk'] for r in rows)
    carrier_in = sum(r['t']['carrierInContactOut'] for r in rows)
    # 로그 전수: 접촉점이 박스 밖인데 PK(inBox)인 건이 없어야 한다
    bad = 0; logged = 0
    for r in rows:
        for e in r['t']['log']:
            logged += 1
            gy = 0 if e['side'] == 'home' else 154
            d = abs(e['fy'] - gy)
            contact_in = d <= 24.26 and 20.35 <= e['fx'] <= 79.65
            if e['inBox'] and not contact_in: bad += 1
    print('forced', json.dumps(forced, ensure_ascii=False))
    print('n', n, 'pageerr', len(errs), errs[:2])
    print('반칙/경기 %.2f PK/경기 %.3f 캐리어만박스안(접촉밖) %d건 로그 %d건 접촉밖PK %d건' % (
        fouls / n, pks / n, carrier_in, logged, bad))
    print('득점 %.2f 실점 %.2f' % (sum(r['home'] for r in rows) / n, sum(r['away'] for r in rows) / n))
    punt = sum(r['t']['punt']['n'] for r in rows)
    by = {}
    for r in rows:
        for k, v in r['t']['punt']['byType'].items(): by[k] = by.get(k, 0) + v
    print('뻥볼/경기 %.2f' % (punt / n), by)
    assert not errs
    for side in ['home', 'away']:
        e = forced[side]['edge']
        assert e['d23'] and e['d24'] and not e['d245'] and not e['d25'] and not e['d28'], (side, e)
        assert e['sideIn'] and not e['sideOut'], (side, e)
        pk = forced[side]['pk']
        # 두 팀 x 범위가 겹쳐야 한다 (한 팀이 한쪽 절반에 몰리면 실패)
        assert pk['atkX'][0] < 50 < pk['atkX'][1] or pk['defX'][0] < 50 < pk['defX'][1], (side, pk)
        assert pk['atkX'][1] - pk['atkX'][0] > 40 and pk['defX'][1] - pk['defX'][0] > 40, (side, pk)
        assert pk['minD'] > 3.5, (side, pk)
    assert bad == 0
    assert punt / n < 25, punt / n
    for side in ['home', 'away']:
        assert forced[side]['corner']['spP90'] < 24, forced[side]['corner']
        assert '스로인' in forced[side]['throw']['pill'], forced[side]['throw']
        assert forced[side]['throw']['bubbleDrawn'], forced[side]['throw']
    assert fouls / n > 3
    print('v255_check PASS')
    return 0
if __name__ == '__main__':
    sys.exit(main())
