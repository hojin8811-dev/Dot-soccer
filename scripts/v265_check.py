#!/usr/bin/env python3
"""v265 — 영상 분석 15개 (호진님 실플레이 녹화, 2026-12-25 밤 "싹다 고쳐").

- 동등 OVR70 같은 40시드: 기본(v265 on) vs 롤백(qaV265(0)) —
  배너 대형/필 횟수·점유시간, 중앙 집중·평균 폭, 반칙 총/초반10분,
  득실·슛·패스 (폭 유지·초반 반칙 완화의 밸런스 영향)
- 실플레이 844x390 캡처: 인플레이(공·링·패널·상단) / 필 배너 / 피치 확대 시안
- 구세이브 호환: 저장→새로고침 pageerror 0, 세이브 JSON에 v265 필드 없음
DS_N 으로 시드 수 조정. 결과 JSON /tmp/v265-result.json"""
import os, sys, json, functools, http.server, socketserver, threading, importlib.util, statistics
sys.path.insert(0, os.path.expanduser('~/.local/lib/python3.12/site-packages'))
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9866')); N = int(os.environ.get('DS_N', '40'))
BASE = 'http://127.0.0.1:%d/' % PORT
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
V97 = load('v265_v97', os.path.join(HERE, 'v97_check.py'))
V234 = load('v265_v234', os.path.join(HERE, 'v234_check.py'))
class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

def agg(rows):
    n = len(rows)
    def mean(key):
        vals = [r['t'][key] for r in rows if r['t'].get(key) is not None]
        return round(statistics.mean(vals), 2) if vals else None
    return {
        'n': n,
        'goals_total': round(statistics.mean([r['home'] + r['away'] for r in rows]), 2),
        'shots': round(statistics.mean([r['shots']['home'] + r['shots']['away'] for r in rows]), 1),
        'passes': round(statistics.mean([r['passes']['home'] + r['passes']['away'] for r in rows]), 1),
        'bannerBig': mean('bannerBig'), 'bannerPill': mean('bannerPill'),
        'bannerBigT': mean('bannerBigT'), 'bannerPillT': mean('bannerPillT'),
        'centralMean': mean('centralMean'), 'widthMean': mean('widthMean'),
        'fouls': mean('fouls'), 'foulsEarly': mean('foulsEarly'),
    }

def main():
    idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    assert 'v=265&b=297' in idx, 'version marker'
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
        assert 'V265' not in save_raw and 'pill265' not in save_raw, 'save field leaked'
        pg.reload(wait_until='load'); pg.wait_for_timeout(1800)
        assert not errs, errs[:2]
        print('old-save reload ok, save bytes', len(save_raw), flush=True)
        pg.evaluate("() => { try { DS.game.act('kickoff'); } catch(e){} }")
        pg.wait_for_timeout(1800)
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); if (DS.Match.qaSetFxSeed) DS.Match.qaSetFxSeed(777); }")
        cfg = pg.evaluate("() => DS.Match.qaV265()")
        print('default cfg', cfg, flush=True)
        assert cfg['on'] == 1
        for mode, on in [('default', 1), ('rollback', 0)]:
            pg.evaluate("(o) => DS.Match.qaV265(o)", on)
            rows = []
            for i in range(N):
                seed = 9100 + i * 41
                pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }",
                            dict(sc, seed=seed))
                r = pg.evaluate(V234.SIM, {'seed': seed})
                t = pg.evaluate("() => DS.Match.v265().t")
                if r: rows.append(dict(r, seed=seed, t=t))
                if len(rows) % 10 == 0: print('progress', mode, len(rows), '/', N, flush=True)
            out[mode] = agg(rows)
            print(mode, json.dumps(out[mode], ensure_ascii=False), flush=True)
        pg.evaluate("() => DS.Match.qaV265(1)")
        # 실플레이 캡처: 인플레이 + 필 배너 강제 + 피치 확대 시안
        pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }", dict(sc, seed=4242))
        pg.evaluate("() => { DS.Match.paused=false; DS.Match.start(Object.assign({}, window.__B)); DS.Match.setSpeed(2); }")
        for _ in range(40):
            pg.wait_for_timeout(500)
            if pg.evaluate("() => DS.Match.qaPosAll().play") == 'play': break
        pg.wait_for_timeout(3000)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v265-play.png'))
        # 필 배너 강제 표시 (반칙 배너 형태)
        pg.evaluate("() => { DS.Match.paused = true; }")
        pg.evaluate("""() => { const el = document.getElementById('m-banner');
          el.className = 'goal-banner on pill265';
          el.innerHTML = '<div class="gb-text">🦵 반칙!</div><div class="gb-sub">김민재 · 거친 태클</div>'; }""")
        pg.wait_for_timeout(350)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v265-pill.png'))
        pg.evaluate("() => { const el = document.getElementById('m-banner'); el.className = 'goal-banner'; }")
        # 피치 다이아몬드 시안: 피치 래퍼 확대(구조 변경 전 미리보기)
        pg.evaluate("""() => { const w = document.querySelector('.pitch-wrap');
          if (w) { w.style.transform = 'scale(1.18)'; w.style.transformOrigin = '50% 55%'; } }""")
        pg.wait_for_timeout(400)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v265-pitch-mock.png'))
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); }")
        br.close()
    print('pageerr', len(errs), errs[:2])
    assert not errs
    d, rb = out['default'], out['rollback']
    assert d['bannerPill'] > 0 and d['bannerBig'] < rb['bannerBig'], 'banner demotion failed'
    assert 2.2 < d['goals_total'] < 4.6, 'goal total out of range'
    with open('/tmp/v265-result.json', 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print('PASS')
if __name__ == '__main__':
    main()
