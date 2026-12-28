#!/usr/bin/env python3
"""v290 — 실험장 이식 3단계 검증 (로컬만, 푸시 금지).
- 세트피스 5종 강제: 코너/FK/스로인/골킥/PK 대형 자리잡기 게이트 + 캡처
- 미션 연결(hudState), 비서 제보 생성/적용, 퇴장 대형 재편(10명)
- 배너 규칙: 일상 필 / 골·PK·퇴장만 크게 (bannerLog), 사운드/중계 로그
- 스킵 종료(미션·경고 결과 포함), 롤백 qaLab(0), 구세이브, pageerror 0
"""
import os, sys, json, functools, http.server, socketserver, threading, importlib.util
sys.path.insert(0, os.path.expanduser('~/.local/lib/python3.12/site-packages'))
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
WS = os.path.dirname(REPO)
PORT = int(os.environ.get('DS_PORT', '9980'))
BASE = 'http://127.0.0.1:%d/' % PORT
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
V97 = load('v290_v97', os.path.join(HERE, 'v97_check.py'))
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
        pg.goto(BASE + '?v=290&b=322&lang=ko&notitle=1&noopening=1', wait_until='load', timeout=120000)
        pg.wait_for_timeout(2000)
        pg.evaluate(V97.CLEAN); pg.wait_for_timeout(400)
        out['qaLabDefault'] = pg.evaluate("() => DS.Match.qaLab()")
        pg.evaluate("() => { try { DS.game.act('kickoff'); } catch(e){ window.__koErr=String(e); } }")
        pg.wait_for_timeout(4000)
        out['lab1'] = pg.evaluate("() => DS.Match.labState()")
        out['missionHud'] = pg.evaluate("""() => ({mission: DS.Match.mission(),
            hudMission: DS.Match.hudNow().mission,
            dom: (document.getElementById('m-mission')||{}).style?.display})""")

        # 세트피스 5종: 강제 -> 자리잡기 대기 -> 킥 직전/직후 상태 + 캡처
        out['setpieces'] = {}
        for kind in ['corner', 'fk', 'throw', 'goalkick', 'pk']:
            pg.evaluate("(k) => DS.Match.qaSetpiece(k, 0)", kind)
            pg.wait_for_timeout(1100)  # 자리잡기 중 장면 캡처 (x2 시뮬 약 2.2초)
            pg.screenshot(path=os.path.join(WS, 'dot-soccer-v290-%s.png' % kind))
            mid = pg.evaluate("() => DS.Match.labState()")
            pg.wait_for_timeout(2600)  # 게이트 통과·킥 이후
            st = pg.evaluate("() => DS.Match.labState()")
            out['setpieces'][kind] = {'mid': mid['setpiece'], 'sp': st['setpiece'],
                                      'spCount': st['spCount'],
                                      'score': st['score'], 'phase': st['phase']}
            pg.wait_for_timeout(1200)

        # 비서 제보: 생성 -> DOM 표시 -> 적용 -> 전술 반영
        out['sec'] = pg.evaluate("""() => {
          const sug = DS.Match.secReportNow();
          const dom = document.getElementById('m-secrep');
          const shown = !!(dom && dom.className.includes('on') && dom.innerText.length > 5);
          const ok = DS.Match.applySecReport();
          const st = DS.Match.labState();
          return {sug, shown, ok, applied: st.sec.applied, touch: st.touch};
        }""")

        # 퇴장: 원정 DF 퇴장 -> 10명 재편 + 큰 배너
        out['red'] = pg.evaluate("""() => {
          const n = DS.Match.qaRed(1);
          const st = DS.Match.labState();
          return {n, teamN: st.teamN, sentOff: st.sentOff, cautions: st.cautions,
                  banner: st.bannerLog[st.bannerLog.length-1]};
        }""")
        pg.wait_for_timeout(1200)
        pg.screenshot(path=os.path.join(WS, 'dot-soccer-v290-red.png'))
        out['pres'] = pg.evaluate("""() => { const st = DS.Match.labState();
          return {bannerLog: st.bannerLog, sfxLog: st.sfxLog, commLog: st.commLog}; }""")

        # 스킵 종료
        pg.evaluate("() => DS.Match.skipToEnd()")
        pg.wait_for_timeout(3500)
        out['afterSkip'] = pg.evaluate("""() => ({running: !!DS.Match.running,
            text: document.body.innerText.slice(0, 200)})""")
        out['saveKeys'] = pg.evaluate("""() => {
            const keys = Object.keys(localStorage); let bad = [];
            for (const k of keys) { const v = localStorage.getItem(k) || '';
              if (v.includes('lab290') || v.includes('V290')) bad.push(k); }
            return {keys: keys.length, bad}; }""")

        # 롤백 구 엔진
        pg.evaluate("() => { DS.Match.qaLab(0); try { DS.game.act('kickoff'); } catch(e){} }")
        pg.wait_for_timeout(5000)
        out['rollback'] = pg.evaluate("""() => ({qa: DS.Match.qaLab(), running: !!DS.Match.running,
            labRunning: DS.Match.labState().running})""")
        pg.screenshot(path=os.path.join(WS, 'dot-soccer-v290-rollback.png'))
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); DS.Match.qaLab(1); }")
        pg.reload(wait_until='load', timeout=120000); pg.wait_for_timeout(2000)
        out['reload'] = pg.evaluate("() => ({state: !!(DS.game && DS.game.state && DS.game.state()), qa: DS.Match.qaLab()})")
        br.close()
    out['errs'] = errs
    print(json.dumps(out, ensure_ascii=False, indent=1))
    sp = out.get('setpieces', {})
    sp_ok = all(sp.get(k, {}).get('spCount', {}).get(k, 0) >= 1
                for k in ['corner', 'fk', 'throw', 'goalkick', 'pk'])
    banners = out.get('pres', {}).get('bannerLog', [])
    big_ok = any(b['big'] and '퇴장' in b['text'] for b in banners)
    pill_ok = any(not b['big'] for b in banners)
    sec = out.get('sec', {}); red = out.get('red', {})
    ok = (out['qaLabDefault']['on'] == 1 and out['lab1']['running']
          and out['missionHud']['mission'] and out['missionHud']['hudMission']
          and sp_ok and sec.get('shown') and sec.get('ok') and sec.get('applied') == 1
          and red.get('n') == 10 and red.get('teamN') == [11, 10]
          and big_ok and pill_ok
          and out['pres']['sfxLog'] and out['pres']['commLog']
          and not out['afterSkip']['running'] and not out['saveKeys']['bad']
          and out['rollback']['running'] and not out['rollback']['labRunning']
          and out['reload']['state'] and not errs)
    print('sp_ok', sp_ok, 'big_ok', big_ok, 'pill_ok', pill_ok)
    print('V290 CHECK', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1

if __name__ == '__main__':
    sys.exit(main())
