#!/usr/bin/env python3
"""v239 — 스로인·골 효과음 분기·오프사이드/반칙/득점/패스 빈도 검증.

DS_MODE=measure : 수정 전후 측정만
기본(check)      : v239 설정·스로인 강제 재개·골 사운드 분기 단언 포함
"""
import os, sys, functools, http.server, socketserver, threading, importlib.util
from collections import Counter
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9792')); N = int(os.environ.get('DS_N', '40'))
MODE = os.environ.get('DS_MODE', 'check')
SHOT = os.environ.get('DS_SHOT', os.path.expanduser('~/workspace/projects/dot-soccer-v239-throwin.png'))
BASE = 'http://127.0.0.1:%d/' % PORT

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod

V97 = load('v239_v97', os.path.join(HERE, 'v97_check.py'))
V234 = load('v239_v234', os.path.join(HERE, 'v234_check.py'))

class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

EXTRA = r"""() => {
  const M = DS.Match, v15 = M.v15(), v156 = M.v156();
  return {
    offside: v15.offside, setpiece: v15.setpiece,
    fouls: v156.fouls,
    v239: M.v239 ? M.v239() : null
  };
}"""

def main():
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(HX, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    errs, rows = [], []
    forced = None
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path='/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome',
                                args=['--no-sandbox', '--disable-dev-shm-usage', '--autoplay-policy=no-user-gesture-required'])
        ctx = br.new_context(viewport={'width': 844, 'height': 390})
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
        pg.goto(BASE + '?lang=ko&notitle=1&noopening=1', wait_until='load')
        pg.wait_for_timeout(1800); pg.evaluate(V97.CLEAN); pg.wait_for_timeout(300)
        pg.evaluate("() => { try { DS.game.act('kickoff'); } catch(e){} }")
        pg.wait_for_timeout(1800)
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); if (DS.Match.qaSetFxSeed) DS.Match.qaSetFxSeed(777); }")

        # 강제 스로인 장면(수정 후 API가 있을 때) + 스크린샷
        sc = V234.scenarios(1)[0]
        pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }", dict(sc, seed=4242))
        pg.evaluate("""() => { const M=DS.Match; if(M.setMuted)M.setMuted(true);
          M.start(Object.assign({}, window.__B)); if(M.setAuto)M.setAuto(true); if(M.setSpeed)M.setSpeed(1); }""")
        pg.wait_for_timeout(2600)
        if not os.environ.get('DS_SKIP_FORCED') and pg.evaluate("() => !!DS.Match.qaThrowIn239"):
            forced = pg.evaluate("() => DS.Match.qaThrowIn239('home', 0, 72)")
            pg.wait_for_timeout(450)
            pg.screenshot(path=SHOT)
            print('forcedThrow', forced, 'screenshot', SHOT)
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); }")

        for idx, sc in enumerate(V234.scenarios(N)):
            seed = 9100 + idx * 41
            pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }", dict(sc, seed=seed))
            r = pg.evaluate(V234.SIM.replace('maxMin: 100', 'maxMin: 130'), {'seed': seed})
            extra = pg.evaluate(EXTRA)
            if r: rows.append(dict(r, **extra, pair=sc['pair']))
        ctx.close(); br.close()

    n = len(rows)
    def avg(fn): return sum(fn(r) for r in rows) / n if n else 0
    goals = avg(lambda r: r['home'] + r['away'])
    passes = avg(lambda r: r['passes']['home'] + r['passes']['away'])
    offs = avg(lambda r: r['offside']['home'] + r['offside']['away'])
    fouls = avg(lambda r: r['fouls']['home'] + r['fouls']['away'])
    throws = avg(lambda r: r['setpiece']['throw'])
    print('===== v239 지표 %d경기 (225초 설계) =====' % n)
    print('득점 %.2f 패스 %.1f 슛 %.1f xG %.2f' % (goals, passes,
          avg(lambda r: r['shots']['home'] + r['shots']['away']),
          avg(lambda r: r['xg']['home'] + r['xg']['away'])))
    print('오프사이드 %.2f (홈 %.2f 원정 %.2f) 반칙 %.2f (홈 %.2f 원정 %.2f) PK %.2f' % (
        offs, avg(lambda r: r['offside']['home']), avg(lambda r: r['offside']['away']),
        fouls, avg(lambda r: r['fouls']['home']), avg(lambda r: r['fouls']['away']),
        avg(lambda r: r['fouls']['pk']['home'] + r['fouls']['pk']['away'])))
    print('세트피스', {k: round(avg(lambda r, k=k: r['setpiece'][k]), 2)
                      for k in ('throw', 'goalkick', 'corner', 'fk', 'pk', 'indirect')})
    print('분포 offside', Counter(r['offside']['home'] + r['offside']['away'] for r in rows))
    print('분포 fouls', Counter(r['fouls']['home'] + r['fouls']['away'] for r in rows))
    print('분포 throw', Counter(r['setpiece']['throw'] for r in rows))
    print('clocks', [r['clock'] for r in rows])
    print('pageerrors', len(errs), errs[:3])
    if MODE == 'check':
        assert n == N and all(r['phase'] == 'ended' and r['clock'] >= 85 for r in rows), [(r['phase'], r['clock']) for r in rows]
        assert not errs
        assert forced and forced.get('type') == 'throw' and forced.get('side') == 'home', forced
        cfg = rows[-1].get('v239') or {}
        assert cfg.get('matchSeconds') == 225, cfg
        assert cfg.get('goalSound', {}).get('home') == 'cheer+fanfare', cfg
        assert cfg.get('goalSound', {}).get('away') == 'groan', cfg
        # 압축 경기에서도 사건이 읽히는 범위: 실제 90분 환산이 아니라 경기당 체감 기준
        assert 0.8 <= throws <= 6.0, throws
        assert 0.8 <= offs <= 5.0, offs
        assert 4.0 <= fouls <= 16.0, fouls
        print('v239_check PASS')
    return 0

if __name__ == '__main__':
    sys.exit(main())
