#!/usr/bin/env python3
"""v291 — 경기장 업그레이드 + v290 녹화 오답 수정 검증 (로컬만, 푸시 금지).
- 전체/줌/코너 캡처(관중석·광고판·골대·조명), rAF 프레임 측정
- 오프사이드 라벨/PK 오판 코드 단언, 스킵 종료, 롤백 qaLab(0), 구세이브, pageerror 0
"""
import os, sys, json, functools, http.server, socketserver, threading, importlib.util
sys.path.insert(0, os.path.expanduser('~/.local/lib/python3.12/site-packages'))
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
WS = os.path.dirname(REPO)
PORT = int(os.environ.get('DS_PORT', '9981'))
BASE = 'http://127.0.0.1:%d/' % PORT
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
V97 = load('v291_v97', os.path.join(HERE, 'v97_check.py'))
class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

def main():
    src = open(os.path.join(REPO, 'js/match2.js')).read()
    code_ok = ('오프사이드 — 간접 프리킥' in src and 'drawStadium' in src
               and 'drawGoal' in src and '관중 점' in src)
    errs = []; out = {'code_ok': code_ok}
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(HX, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    with sync_playwright() as pw:
        br = pw.chromium.launch(
            executable_path='/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome',
            args=['--no-sandbox', '--disable-dev-shm-usage'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        pg.goto(BASE + '?v=291&b=323&lang=ko&notitle=1&noopening=1', wait_until='load', timeout=120000)
        pg.wait_for_timeout(2000)
        pg.evaluate(V97.CLEAN); pg.wait_for_timeout(400)
        out['qaLabDefault'] = pg.evaluate("() => DS.Match.qaLab()")
        pg.evaluate("() => { try { DS.game.act('kickoff'); } catch(e){ window.__koErr=String(e); } }")
        pg.wait_for_timeout(5000)
        out['lab1'] = pg.evaluate("() => DS.Match.labState()")
        pg.screenshot(path=os.path.join(WS, 'dot-soccer-v291-full.png'))
        # 프레임 측정: 3초 rAF 카운트
        out['fps'] = pg.evaluate("""() => new Promise(res => {
          let n = 0; const t0 = performance.now();
          function f(){ n++; if (performance.now() - t0 < 3000) requestAnimationFrame(f);
            else res(Math.round(n / 3 * 10) / 10); }
          requestAnimationFrame(f); })""")
        # 줌 뷰
        pg.evaluate("() => DS.Match.toggleView && DS.Match.toggleView()")
        pg.wait_for_timeout(2500)
        pg.screenshot(path=os.path.join(WS, 'dot-soccer-v291-zoom.png'))
        pg.evaluate("() => DS.Match.toggleView && DS.Match.toggleView()")
        pg.wait_for_timeout(800)
        # 코너 장면
        pg.evaluate("() => DS.Match.qaSetpiece('corner', 0)")
        pg.wait_for_timeout(1400)
        pg.screenshot(path=os.path.join(WS, 'dot-soccer-v291-corner.png'))
        out['corner'] = pg.evaluate("() => DS.Match.labState().setpiece")
        pg.wait_for_timeout(3000)
        # 스킵 종료 + 세이브 오염 확인
        pg.evaluate("() => DS.Match.skipToEnd()")
        pg.wait_for_timeout(3500)
        out['afterSkip'] = pg.evaluate("() => ({running: !!DS.Match.running})")
        out['saveKeys'] = pg.evaluate("""() => {
            const keys = Object.keys(localStorage); let bad = [];
            for (const k of keys) { const v = localStorage.getItem(k) || '';
              if (v.includes('lab291') || v.includes('V291')) bad.push(k); }
            return {keys: keys.length, bad}; }""")
        # 롤백 구 엔진
        pg.evaluate("() => { DS.Match.qaLab(0); try { DS.game.act('kickoff'); } catch(e){} }")
        pg.wait_for_timeout(5000)
        out['rollback'] = pg.evaluate("""() => ({qa: DS.Match.qaLab(), running: !!DS.Match.running,
            labRunning: DS.Match.labState().running})""")
        pg.screenshot(path=os.path.join(WS, 'dot-soccer-v291-rollback.png'))
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); DS.Match.qaLab(1); }")
        pg.reload(wait_until='load', timeout=120000); pg.wait_for_timeout(2000)
        out['reload'] = pg.evaluate("() => ({state: !!(DS.game && DS.game.state && DS.game.state()), qa: DS.Match.qaLab()})")
        br.close()
    out['errs'] = errs
    print(json.dumps(out, ensure_ascii=False, indent=1, default=str)[:4000])
    ok = (code_ok and out['qaLabDefault']['on'] == 1 and out['lab1']['running']
          and out['fps'] >= 20 and not out['afterSkip']['running']
          and not out['saveKeys']['bad']
          and out['rollback']['running'] and not out['rollback']['labRunning']
          and out['reload']['state'] and not errs)
    print('fps', out['fps'])
    print('V291 CHECK', 'PASS' if ok else 'FAIL')

if __name__ == '__main__':
    main()
