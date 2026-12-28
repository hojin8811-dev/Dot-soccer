#!/usr/bin/env python3
"""v288 — 실험장 엔진 이식 0~1단계 검증 (로컬만, 푸시 금지).
- 새 엔진(qaLab 기본 on): 실제 킥오프 동선으로 경기 시작, 844x390 x2 캡처(전체/줌),
  labState 진행, skipToEnd 로 종료 결과(onEnd)까지 흐름 확인
- 롤백 qaLab(0): 구 엔진 경기 시작 확인
- 구세이브 로드 + 세이브에 lab287/V288 필드 없음, pageerror 0
"""
import os, sys, json, functools, http.server, socketserver, threading, importlib.util
sys.path.insert(0, os.path.expanduser('~/.local/lib/python3.12/site-packages'))
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
WS = os.path.dirname(REPO)
PORT = int(os.environ.get('DS_PORT', '9978'))
BASE = 'http://127.0.0.1:%d/' % PORT
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
V97 = load('v288_v97', os.path.join(HERE, 'v97_check.py'))
class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

def main():
    errs = []; out = {}
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(HX, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    with sync_playwright() as pw:
        br = pw.chromium.launch(
            executable_path='/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome',
            args=['--no-sandbox', '--disable-dev-shm-usage'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        pg.goto(BASE + '?v=287&b=319&lang=ko&notitle=1&noopening=1', wait_until='load', timeout=120000)
        pg.wait_for_timeout(2000)
        pg.evaluate(V97.CLEAN); pg.wait_for_timeout(400)
        out['qaLabDefault'] = pg.evaluate("() => DS.Match.qaLab()")
        # 새 엔진 킥오프
        pg.evaluate("() => { try { DS.game.act('kickoff'); } catch(e){ window.__koErr=String(e); } }")
        pg.wait_for_timeout(6000)
        out['lab1'] = pg.evaluate("() => DS.Match.labState()")
        out['running'] = pg.evaluate("() => !!DS.Match.running")
        pg.screenshot(path=os.path.join(WS, 'dot-soccer-v288-play.png'))
        # 줌 전환 (실제 버튼)
        try:
            pg.click('#m-tools-btn', timeout=3000); pg.wait_for_timeout(400)
            pg.click('#m-view', timeout=3000); pg.wait_for_timeout(2500)
        except Exception as e:
            out['zoomClickErr'] = str(e)[:120]
            pg.evaluate("() => DS.Match.toggleView()"); pg.wait_for_timeout(2000)
        out['labZoom'] = pg.evaluate("() => DS.Match.labState()")
        pg.screenshot(path=os.path.join(WS, 'dot-soccer-v288-zoom.png'))
        # 스킵으로 종료까지 — onEnd 결과서 흐름
        pg.evaluate("() => DS.Match.skipToEnd()")
        pg.wait_for_timeout(3500)
        out['afterSkip'] = pg.evaluate("""() => ({running: !!DS.Match.running,
            lab: DS.Match.labState(),
            bodyHasReport: !!document.querySelector('[data-report], .report, #screen-report'),
            text: document.body.innerText.slice(0, 300)})""")
        pg.screenshot(path=os.path.join(WS, 'dot-soccer-v288-end.png'))
        # 세이브 필드 확인
        out['saveKeys'] = pg.evaluate("""() => {
            const keys = Object.keys(localStorage);
            let bad = [];
            for (const k of keys) { const v = localStorage.getItem(k) || '';
              if (v.includes('lab287') || v.includes('V288')) bad.push(k); }
            return {keys: keys.length, bad}; }""")
        # 롤백: 구 엔진
        pg.evaluate("() => { DS.Match.qaLab(0); try { DS.game.act('kickoff'); } catch(e){} }")
        pg.wait_for_timeout(5000)
        out['rollback'] = pg.evaluate("""() => ({qa: DS.Match.qaLab(), running: !!DS.Match.running,
            labRunning: DS.Match.labState().running})""")
        pg.screenshot(path=os.path.join(WS, 'dot-soccer-v288-rollback.png'))
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); DS.Match.qaLab(1); }")
        # 구세이브 로드: 새로고침 후 상태 존재
        pg.reload(wait_until='load', timeout=120000); pg.wait_for_timeout(2000)
        out['reload'] = pg.evaluate("() => ({state: !!(DS.game && DS.game.state && DS.game.state()), qa: DS.Match.qaLab()})")
        br.close()
    out['errs'] = errs
    print(json.dumps(out, ensure_ascii=False, indent=1))
    ok = (out['qaLabDefault']['on'] == 1 and out['running'] and out['lab1']['running']
          and out['lab1']['face'] and out['labZoom']['cam'] == 'zoom'
          and not out['afterSkip']['running'] and not out['saveKeys']['bad']
          and out['rollback']['running'] and not out['rollback']['labRunning']
          and out['reload']['state'] and not errs
          and all(out['lab1']['onTarget'][i] <= max(out['lab1']['shots'][i],0) for i in (0,1)))
    print('V288 CHECK', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1

if __name__ == '__main__':
    sys.exit(main())
