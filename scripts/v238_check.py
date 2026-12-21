#!/usr/bin/env python3
"""v238 — 이름·역할 명패 제거 + 실플레이 관전/경기 지표 검증.

DS_MODE=measure  : 수정 전후 측정만(스크린샷·영상·40경기 지표)
기본(check)      : label238/명패 부재 단언 포함
"""
import os, sys, json, functools, http.server, socketserver, threading, importlib.util
from collections import Counter
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9791')); N = int(os.environ.get('DS_N', '40'))
MODE = os.environ.get('DS_MODE', 'check')
SHOT = os.environ.get('DS_SHOT', os.path.expanduser('~/workspace/projects/dot-soccer-v238-after.png'))
VIDEO_DIR = os.environ.get('DS_VIDEO_DIR', '')
BASE = 'http://127.0.0.1:%d/' % PORT

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod

V97 = load('v238_v97', os.path.join(HERE, 'v97_check.py'))
V234 = load('v238_v234', os.path.join(HERE, 'v234_check.py'))

class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

def main():
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(HX, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    errs, rows = [], []
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path='/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome',
                                args=['--no-sandbox', '--disable-dev-shm-usage'])
        kw = {'viewport': {'width': 844, 'height': 390}}
        if VIDEO_DIR:
            os.makedirs(VIDEO_DIR, exist_ok=True)
            kw['record_video_dir'] = VIDEO_DIR; kw['record_video_size'] = {'width': 844, 'height': 390}
        ctx = br.new_context(**kw); pg = ctx.new_page()
        pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
        pg.goto(BASE + '?lang=ko&notitle=1&noopening=1', wait_until='load')
        pg.wait_for_timeout(1800); pg.evaluate(V97.CLEAN); pg.wait_for_timeout(300)
        pg.evaluate("() => { try { DS.game.act('kickoff'); } catch(e){} }")
        pg.wait_for_timeout(1800)
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); }")
        pg.evaluate("() => { if (DS.Match.qaSetFxSeed) DS.Match.qaSetFxSeed(777); }")

        # 실플레이 관전: 동등 전력 경기를 실제로 재생하며 프레임 캡처
        sc = V234.scenarios(1)[0]
        pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }", dict(sc, seed=4242))
        pg.evaluate("""() => { const M=DS.Match; if(M.setMuted)M.setMuted(true);
          M.start(Object.assign({}, window.__B)); if(M.setAuto)M.setAuto(true);
          if(M.setSpeed)M.setSpeed(2); }""")
        plates = []
        for i in range(0 if os.environ.get('DS_SKIP_WATCH') else 6):
            for _ in range(8):
                pg.wait_for_timeout(500)
                plates.append(pg.evaluate("() => ({plate: DS.Match.v97b().plate, clock: DS.Match.clock, phase: DS.Match.phase, score:[DS.Match.homeScore,DS.Match.awayScore]})"))
            if i == 2:
                pg.screenshot(path=SHOT)
            if VIDEO_DIR:
                pg.screenshot(path=os.path.join(VIDEO_DIR, 'frame-%d.png' % i))
        print('watch plateSamples=%d/%d last=%s' % (sum(1 for p in plates if p['plate']), len(plates), plates[-1] if plates else None))
        print('screenshot', SHOT)
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); }")

        cfg = pg.evaluate("() => DS.Match.v216().cfg")
        print('cfg label225=%s label231=%s label238=%s chance226=%s cutK227=%s goalK228=%s' %
              (cfg.get('label225'), cfg.get('label231'), cfg.get('label238'), cfg.get('chance226'), cfg.get('cutK227'), cfg.get('goalK228')))

        for idx, sc in enumerate(V234.scenarios(N)):
            seed = 9100 + idx * 41
            pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }", dict(sc, seed=seed))
            if os.environ.get('DS_TUNE'):
                pg.evaluate("(t) => DS.Match.qaV216(true, t)", json.loads(os.environ['DS_TUNE']))
            r = pg.evaluate(V234.SIM, {'seed': seed})
            extra = pg.evaluate("""() => { const t=DS.Match.v216().t; const v=DS.Match.v183();
              return {pick:t.pick, cand:t.cand, shotMin:t.shotMin227, stam:v.stam,
                      rest:v.rest, box:v.box, sync:v.sync, ov:v.ov}; }""")
            if r: rows.append(dict(r, **extra, pair=sc['pair']))
        ctx.close(); br.close()

    n = len(rows)
    goals = sum(r['home'] + r['away'] for r in rows)
    shots = sum(r['shots']['home'] + r['shots']['away'] for r in rows)
    xg = sum(r['xg']['home'] + r['xg']['away'] for r in rows)
    picks = Counter(); cand = Counter(); shotmin = [0, 0, 0, 0]
    for r in rows:
        for side in ('home', 'away'):
            for k, v in r['pick'][side].items(): picks[k] += v
        for k, v in r['cand'].items(): cand[k] += v
        for i in range(4): shotmin[i] += r['shotMin'][i]
    tot_pick = sum(picks.values()) or 1
    print('===== v238 지표 %d경기 =====' % n)
    print('득점/경기 %.2f 슛/경기 %.1f xG/경기 %.2f xG/득점 %.3f 유효슛/경기 %.1f 점유홈 %.1f%%' %
          (goals/n, shots/n, xg/n, xg/goals if goals else 0,
           sum(r['onT']['home']+r['onT']['away'] for r in rows)/n,
           sum(r['poss'] for r in rows)/n))
    print('홈 득점 %.2f 원정 %.2f 홈 슛 %.1f 원정 %.1f' % (
        sum(r['home'] for r in rows)/n, sum(r['away'] for r in rows)/n,
        sum(r['shots']['home'] for r in rows)/n, sum(r['shots']['away'] for r in rows)/n))
    print('루트 선택 비중', {k: round(v/tot_pick*100,1) for k,v in picks.most_common()})
    print('측면 후보/경기', {k: round(v/n,2) for k,v in cand.items()}, '슛 시간대', shotmin)
    print('종료 체력 홈 %.1f 원정 %.1f | 박스인원 %.2f 크로스박스2+ %.1f%% | 동기이동 %.1f%%' %
          (sum(r['stam']['home']['avg'] for r in rows)/n,
           sum(r['stam']['away']['avg'] for r in rows)/n,
           sum(r['box']['avg'] for r in rows)/n,
           sum(r['box']['cross2Pct'] for r in rows)/n,
           sum(r['sync']['pct'] for r in rows)/n))
    print('pageerrors', len(errs), errs[:3])
    if MODE == 'check':
        assert cfg.get('label238') == 1, cfg.get('label238')
        assert all(p['plate'] is None for p in plates), plates
        assert not errs
        print('phases', Counter(r['phase'] for r in rows), 'clockMin', min(r['clock'] for r in rows))
        assert n == N and all(r['clock'] >= 88 for r in rows)
        print('v238_check PASS')
    return 0

if __name__ == '__main__':
    sys.exit(main())
