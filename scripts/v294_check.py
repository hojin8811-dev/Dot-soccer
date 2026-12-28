#!/usr/bin/env python3
"""v294 — 이식 5단계 밸런스 검증 (로컬만, 푸시 금지).
- 동등 OVR70 표본 붕괴 없음(득실합/6골+/점유 쏠림), 전력차 방향
- 캡처, 스킵 종료, 롤백 qaLab(0), 구세이브, pageerror 0
전체 측정(42+16경기)은 scripts/v294_measure.py 기록 참조.
"""
import os, sys, json, functools, http.server, socketserver, threading, importlib.util, statistics
sys.path.insert(0, os.path.expanduser('~/.local/lib/python3.12/site-packages'))
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
WS = os.path.dirname(REPO)
PORT = int(os.environ.get('DS_PORT', '9985'))
BASE = 'http://127.0.0.1:%d/' % PORT
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
V97 = load('v294c_v97', os.path.join(HERE, 'v97_check.py'))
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
        pg.goto(BASE + '?v=293&b=326&lang=ko&notitle=1&noopening=1', wait_until='load', timeout=120000)
        pg.wait_for_timeout(2000)
        pg.evaluate(V97.CLEAN); pg.wait_for_timeout(400)
        pg.evaluate("() => { try { DS.game.act('kickoff'); } catch(e){} }")
        pg.wait_for_timeout(4000)
        out['lab1'] = pg.evaluate("() => { const l=DS.Match.labState(); return {running:l.running, bgmTheme:l.bgm&&l.bgm.theme, bgmLayer:l.bgm&&l.bgm.layer, sfx:l.sfxLog.slice(-8), fx:l.fx}; }")
        pg.screenshot(path=os.path.join(WS, 'dot-soccer-v294-play.png'))
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); }")
        rows = []
        fams = pg.evaluate("() => DS.ALL_FORMATION_KEYS")
        for i, f in enumerate(fams[:12]):
            sp = {'seed': 1000 + i * 37, 'hform': f, 'aform': '4-4-2',
                  'hovr': 70, 'aovr': 70, 'htac': 'balanced', 'atac': 'balanced'}
            pg.evaluate("""(a) => { (%s)(a.seed); return (%s)(a); }""" % (V97.SEED, V97.BUILD), sp)
            pg.evaluate("""() => { window.__res = null;
              const cfg = Object.assign({}, window.__B);
              cfg.seed = %d; cfg.onEnd = r => { window.__res = r; };
              DS.Match.qaLab(1); DS.Match.start(cfg); DS.Match.skipToEnd(); }""" % sp['seed'])
            pg.wait_for_timeout(1150)
            r = pg.evaluate("() => ({res: window.__res, lab: DS.Match.labState()})")
            rows.append({'score': [r['res']['homeScore'], r['res']['awayScore']],
                         'shots': r['lab']['shots'], 'poss': r['lab']['poss'],
                         'missionDone': bool(r['lab']['mission'] and r['lab']['mission']['done']),'intercepts': sum(r['lab']['intercepts']), 'offsides': sum(r['lab']['offsides']),'passOk': sum(r['lab']['passOk']), 'passes': sum(r['lab']['passes'])})
        out['sample'] = {
            'n': len(rows),
            'goals': round(statistics.mean(sum(r['score']) for r in rows), 2),
            'shots': round(statistics.mean(sum(r['shots']) for r in rows), 2),
            'poss': round(statistics.mean(r['poss'] for r in rows), 1),
            'sixPlus': sum(1 for r in rows if sum(r['score']) >= 6),
            'missionDone': sum(1 for r in rows if r['missionDone']),'intercepts': round(statistics.mean(r['intercepts'] for r in rows),2),'offsides': round(statistics.mean(r['offsides'] for r in rows),2),'passRate': round(100*sum(r['passOk'] for r in rows)/max(1,sum(r['passes'] for r in rows)),1),
        }
        out['saveKeys'] = pg.evaluate("""() => {
            const keys = Object.keys(localStorage); let bad = [];
            for (const k of keys) { const v = localStorage.getItem(k) || '';
              if (v.includes('lab293') || v.includes('V293')) bad.push(k); }
            return {keys: keys.length, bad}; }""")
        pg.evaluate("() => { DS.Match.qaLab(0); try { DS.game.act('kickoff'); } catch(e){} }")
        pg.wait_for_timeout(4000)
        out['rollback'] = pg.evaluate("""() => ({qa: DS.Match.qaLab(), running: !!DS.Match.running,
            labRunning: DS.Match.labState().running})""")
        pg.screenshot(path=os.path.join(WS, 'dot-soccer-v294-rollback.png'))
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); DS.Match.qaLab(1); }")
        pg.reload(wait_until='load', timeout=120000); pg.wait_for_timeout(2000)
        out['reload'] = pg.evaluate("() => ({state: !!(DS.game && DS.game.state && DS.game.state()), qa: DS.Match.qaLab()})")
        br.close()
    out['errs'] = errs
    print(json.dumps(out, ensure_ascii=False, indent=1, default=str)[:2500])
    ok = (out['lab1']['running'] and out['sample']['goals'] < 5.0
          and out['sample']['sixPlus'] <= 4 and 35 <= out['sample']['poss'] <= 65
          and not out['saveKeys']['bad']
          and out['rollback']['running'] and not out['rollback']['labRunning']
          and out['reload']['state'] and not errs)
    print('V294 CHECK', 'PASS' if ok else 'FAIL')

if __name__ == '__main__':
    main()
