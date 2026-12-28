#!/usr/bin/env python3
"""v292 — 이식 4단계 포메이션 전종 검증 (로컬만, 푸시 금지).
- 14가족 전부 해결+대형 캡처(844x390), 변형(D/W/S/C) 해결
- 상성 단일화: labMatchup.score == DS.matchupOf.score (전 쌍 표본)
- 스킵 종료, 롤백 qaLab(0), 구세이브, pageerror 0
"""
import os, sys, json, functools, http.server, socketserver, threading, importlib.util
sys.path.insert(0, os.path.expanduser('~/.local/lib/python3.12/site-packages'))
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
WS = os.path.dirname(REPO)
PORT = int(os.environ.get('DS_PORT', '9982'))
BASE = 'http://127.0.0.1:%d/' % PORT
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
V97 = load('v292_v97', os.path.join(HERE, 'v97_check.py'))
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
        pg.goto(BASE + '?v=292&b=324&lang=ko&notitle=1&noopening=1', wait_until='load', timeout=120000)
        pg.wait_for_timeout(2000)
        pg.evaluate(V97.CLEAN); pg.wait_for_timeout(400)
        out['forms'] = pg.evaluate("() => DS.Match.labFormations()")
        # 상성 단일화 전 쌍
        out['mu'] = pg.evaluate("""() => {
          const keys = DS.ALL_FORMATION_KEYS; let bad = [], nz = 0, dirOk = 0, dirN = 0;
          for (const a of keys) for (const b of keys) {
            const m = DS.Match.labMatchup(a, b);
            if (!m || m.score !== m.dsScore) bad.push(a + ' vs ' + b);
            if (m && m.score !== 0) { nz++;
              dirN++; if (Math.sign(m.f) === Math.sign(m.score) || Math.abs(m.f) < 0.05) dirOk++; }
          }
          return {pairs: keys.length * keys.length, bad: bad.slice(0, 5), nz, dirOk, dirN};
        }""")
        # 경기 화면 DOM 생성 (m-pitch 캔버스)
        pg.evaluate("() => { try { DS.game.act('kickoff'); } catch(e){} }")
        pg.wait_for_timeout(2500)
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop && DS.Match.stop(); }")
        # 포메이션별 대형 캡처 (동등 OVR70, 같은 시드, 원정 4-4-2)
        shots = {}
        for fam in out['forms']['families']:
            k = fam['key']
            pg.evaluate("""(a) => { (%s)(a.seed); return (%s)(a); }""" % (V97.SEED, V97.BUILD),
                        {'seed': 4242, 'hform': k, 'aform': '4-4-2', 'hovr': 70, 'aovr': 70,
                         'htac': 'balanced', 'atac': 'balanced'})
            pg.evaluate("() => { DS.Match.qaLab(1); DS.Match.start(Object.assign({}, window.__B)); }")
            pg.wait_for_timeout(2600)
            st = pg.evaluate("() => DS.Match.labState()")
            shots[k] = {'forms': st['forms'], 'central': st['central'], 'mu': st['mu'][0]}
            pg.screenshot(path=os.path.join(WS, 'dot-soccer-v292-form-%s.png' % k))
            pg.evaluate("() => { if (DS.Match.running) DS.Match.stop && DS.Match.stop(); }")
            pg.wait_for_timeout(200)
        out['shots'] = shots
        # 변형 샘플: 4-4-2W 홈 vs 5-3-2D 원정
        pg.evaluate("""(a) => { (%s)(a.seed); return (%s)(a); }""" % (V97.SEED, V97.BUILD),
                    {'seed': 4242, 'hform': '4-4-2W', 'aform': '5-3-2D', 'hovr': 70, 'aovr': 70,
                     'htac': 'balanced', 'atac': 'balanced'})
        pg.evaluate("() => DS.Match.start(Object.assign({}, window.__B))")
        pg.wait_for_timeout(2600)
        out['variant'] = pg.evaluate("() => DS.Match.labState()")
        pg.screenshot(path=os.path.join(WS, 'dot-soccer-v292-variant.png'))
        pg.evaluate("() => DS.Match.skipToEnd()")
        pg.wait_for_timeout(3500)
        out['afterSkip'] = pg.evaluate("() => ({running: !!DS.Match.running})")
        out['saveKeys'] = pg.evaluate("""() => {
            const keys = Object.keys(localStorage); let bad = [];
            for (const k of keys) { const v = localStorage.getItem(k) || '';
              if (v.includes('lab292') || v.includes('V292')) bad.push(k); }
            return {keys: keys.length, bad}; }""")
        pg.evaluate("() => { DS.Match.qaLab(0); try { DS.game.act('kickoff'); } catch(e){} }")
        pg.wait_for_timeout(4000)
        out['rollback'] = pg.evaluate("""() => ({qa: DS.Match.qaLab(), running: !!DS.Match.running,
            labRunning: DS.Match.labState().running})""")
        pg.screenshot(path=os.path.join(WS, 'dot-soccer-v292-rollback.png'))
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); DS.Match.qaLab(1); }")
        pg.reload(wait_until='load', timeout=120000); pg.wait_for_timeout(2000)
        out['reload'] = pg.evaluate("() => ({state: !!(DS.game && DS.game.state && DS.game.state()), qa: DS.Match.qaLab()})")
        br.close()
    out['errs'] = errs
    fams = out['forms']['families']; vars_ = out['forms']['variants']
    print(json.dumps({k: out[k] for k in ('mu', 'variant', 'afterSkip', 'saveKeys', 'rollback', 'reload', 'errs')},
                     ensure_ascii=False, indent=1, default=str)[:3000])
    print('families', len(fams), [(f['key'], f['n']) for f in fams])
    print('variants', len(vars_), 'bad', [v for v in vars_ if v['n'] != 11])
    print('shot forms', {k: v['forms'] for k, v in out['shots'].items()})
    ok = (len(fams) == 14 and all(f['n'] == 11 and f['family'] == f['key'] for f in fams)
          and len(vars_) >= 28 and all(v['n'] == 11 for v in vars_)
          and not out['mu']['bad'] and out['mu']['nz'] > 0
          and all(v['forms'][0] == k for k, v in out['shots'].items())
          and out['variant']['forms'] == ['4-4-2W', '5-3-2D']
          and not out['afterSkip']['running'] and not out['saveKeys']['bad']
          and out['rollback']['running'] and not out['rollback']['labRunning']
          and out['reload']['state'] and not errs)
    print('V292 CHECK', 'PASS' if ok else 'FAIL')

if __name__ == '__main__':
    main()
