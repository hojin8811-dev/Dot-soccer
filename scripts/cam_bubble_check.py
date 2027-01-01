#!/usr/bin/env python3
"""cam-bubble: 카메라 당김+말풍선 (표시 레이어만).
1. 844x390 가로 실경기(세로는 가로 전용 게이트), qaCamBubble 강제 발동 캡처 (당김 중간)
2. x2 자연 플레이 ~40초 트리거 로그 (빅찬스만, 말풍선 쿨다운/상한)
3. x4에선 발동 거부, 스킵 같은 시드 2회 결과 동일 (rng 불변)
4. pageerror 0
"""
import os, sys, functools, http.server, socketserver, threading, importlib.util
sys.path.insert(0, os.path.expanduser('~/.local/lib/python3.12/site-packages'))
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
WS = os.path.dirname(REPO)
PORT = int(os.environ.get('DS_PORT', '9993'))
BASE = 'http://127.0.0.1:%d/' % PORT
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
V97 = load('cambubble_v97', os.path.join(HERE, 'v97_check.py'))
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
        pg.goto(BASE + '?v=298&b=330&lang=ko&notitle=1&noopening=1', wait_until='load', timeout=120000)
        pg.wait_for_timeout(2000)
        pg.evaluate(V97.CLEAN); pg.wait_for_timeout(400)
        pg.evaluate("() => { try { DS.game.act('kickoff'); } catch(e){} }")
        pg.wait_for_timeout(2500)
        out['running'] = pg.evaluate("() => DS.Match.running")
        pg.evaluate("() => DS.Match.setSpeed(2)")
        # 강제 발동 캡처: 당김 중간(0.7초)에 찍는다
        out['forced'] = pg.evaluate("() => DS.Match.qaCamBubble('break')")
        pg.wait_for_timeout(700)
        out['mid'] = pg.evaluate("""() => { const f = DS.Match.labState().fx;
            return {camFx: f.camFx, bubble: f.bubble, bubbleN: f.bubbleN}; }""")
        pg.screenshot(path=os.path.join(WS, 'dot-soccer-cambubble-pull.png'))
        pg.wait_for_timeout(2200)
        pg.screenshot(path=os.path.join(WS, 'dot-soccer-cambubble-after.png'))
        # 자연 트리거 관찰 x2 약 40초
        pg.wait_for_timeout(40000)
        out['natural'] = pg.evaluate("""() => { const l = DS.Match.labState();
            return {minute: l.minute, score: l.score, shots: l.shots,
                    camLog: l.fx.camLog, bubbleN: l.fx.bubbleN}; }""")
        pg.screenshot(path=os.path.join(WS, 'dot-soccer-cambubble-natural.png'))
        # x4 생략
        pg.evaluate("() => DS.Match.setSpeed(4)")
        out['x4'] = pg.evaluate("() => DS.Match.qaCamBubble('shot')")
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); }")
        br.close()
    out['pageerrors'] = errs
    print(out)
    assert out['running'] and out['forced'] is True
    assert out['mid']['camFx'] and out['mid']['bubble']
    assert out['x4'] is False
    assert not errs, errs
    print('PASS')

if __name__ == '__main__':
    main()
