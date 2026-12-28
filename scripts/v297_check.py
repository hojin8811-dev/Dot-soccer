#!/usr/bin/env python3
"""v297 — 능력치/평점/코너 수비 검증 (로컬만, 푸시 금지).
1. ×2 실플레이 캡처 + 코너 강제 장면 캡처 (마킹 대형)
2. 스킵 표본: 평점 분산(전원 6.4 아님), 개인 기록 존재, 코너 통계
3. 롤백 qaLab(0), 구세이브 재로드, pageerror 0
"""
import os, sys, json, functools, http.server, socketserver, threading, importlib.util, statistics
sys.path.insert(0, os.path.expanduser('~/.local/lib/python3.12/site-packages'))
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
WS = os.path.dirname(REPO)
PORT = int(os.environ.get('DS_PORT', '9990'))
BASE = 'http://127.0.0.1:%d/' % PORT
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
V97 = load('v297c_v97', os.path.join(HERE, 'v97_check.py'))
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
        pg.goto(BASE + '?v=296&b=329&lang=ko&notitle=1&noopening=1', wait_until='load', timeout=120000)
        pg.wait_for_timeout(2000)
        pg.evaluate(V97.CLEAN); pg.wait_for_timeout(400)
        pg.evaluate("() => { try { DS.game.act('kickoff'); } catch(e){} }")
        pg.wait_for_timeout(2500)
        pg.evaluate("() => { DS.Match.setSpeed(2); }")
        pg.wait_for_timeout(6000)
        out['play'] = pg.evaluate("""() => { const l = DS.Match.labState();
            return {minute: l.minute, score: l.score, poss: l.poss}; }""")
        pg.screenshot(path=os.path.join(WS, 'dot-soccer-v297-play.png'))
        # 코너 강제: 원정 코너 (홈 수비 마킹 대형 캡처)
        pg.evaluate("""() => { DS.Match.setSpeed(2);
            if (DS.Match.qaCorner) DS.Match.qaCorner(1); }""")
        pg.wait_for_timeout(1200)
        pg.screenshot(path=os.path.join(WS, 'dot-soccer-v297-corner.png'))
        pg.wait_for_timeout(5000)
        out['cornerAfter'] = pg.evaluate("""() => { const l = DS.Match.labState();
            return {minute: l.minute, score: l.score, cornerStats: l.cornerStats,
                    setPiece: l.setPiece}; }""")
        pg.screenshot(path=os.path.join(WS, 'dot-soccer-v297-corner-after.png'))
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); }")
        # 스킵 표본 8경기: 평점 분산 + 개인 기록 + 코너 통계
        rows = []
        for i in range(8):
            sp = {'seed': 3100 + i * 61, 'hform': '4-4-2D', 'aform': '4-2-3-1W',
                  'hovr': 70, 'aovr': 70, 'htac': 'balanced', 'atac': 'gegenpress'}
            pg.evaluate("""(a) => { (%s)(a.seed); return (%s)(a); }""" % (V97.SEED, V97.BUILD), sp)
            pg.evaluate("""() => { window.__res = null;
              const cfg = Object.assign({}, window.__B);
              cfg.seed = %d; cfg.onEnd = r => { window.__res = r; };
              DS.Match.qaLab(1); DS.Match.start(cfg); DS.Match.skipToEnd(); }""" % sp['seed'])
            pg.wait_for_timeout(1150)
            rows.append(pg.evaluate("() => ({res: window.__res, lab: DS.Match.labState()})"))
        sds, uniq = [], []
        cs = {'n': 0, 'shots': 0, 'onTarget': 0, 'goals': 0, 'clear': 0, 'gkClaim': 0, 'second': 0}
        for r in rows:
            rats = [x['rating'] for x in r['res']['ratings']]
            sds.append(statistics.pstdev(rats)); uniq.append(len(set(rats)))
            for side in (r['lab'].get('cornerStats') or []):
                for k in cs: cs[k] += side.get(k, 0)
        out['ratingSD'] = round(statistics.mean(sds), 3)
        out['ratingUniq'] = round(statistics.mean(uniq), 1)
        out['cornerStats8'] = cs
        out['sampleRatings'] = [(x['name'], x['rating'], x['goals'], x['assists'],
                                 x['tackles'], x['intercepts'], x['clears'])
                                for x in rows[0]['res']['ratings'][:11]]
        out['sampleGoals'] = round(statistics.mean(
            r['res']['homeScore'] + r['res']['awayScore'] for r in rows), 2)
        out['halfOk'] = all((g['half'] == (0 if g['min'] <= 45 else 1))
                            for r in rows for g in (r['res'].get('goals') or []))
        out['halfShape'] = rows[0]['res'].get('half')
        out['saveKeys'] = pg.evaluate("""() => {
            const keys = Object.keys(localStorage); let bad = [];
            for (const k of keys) { const v = localStorage.getItem(k) || '';
              if (v.includes('lab296') || v.includes('cornerStats')) bad.push(k); }
            return {keys: keys.length, bad}; }""")
        pg.evaluate("() => { DS.Match.qaLab(0); try { DS.game.act('kickoff'); } catch(e){} }")
        pg.wait_for_timeout(4000)
        out['rollback'] = pg.evaluate("""() => ({qa: DS.Match.qaLab(), running: !!DS.Match.running,
            labRunning: DS.Match.labState().running})""")
        pg.screenshot(path=os.path.join(WS, 'dot-soccer-v297-rollback.png'))
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); DS.Match.qaLab(1); }")
        pg.reload(wait_until='load', timeout=120000); pg.wait_for_timeout(2000)
        out['reload'] = pg.evaluate("() => ({state: !!(DS.game && DS.game.state && DS.game.state()), qa: DS.Match.qaLab()})")
        br.close()
    out['errs'] = errs
    print(json.dumps(out, ensure_ascii=False, indent=1, default=str)[:3500])
    ok = (out['ratingSD'] > 0.25 and out['ratingUniq'] >= 5
          and out['sampleGoals'] < 5.0
          and not out['saveKeys']['bad']
          and out['rollback']['running'] and not out['rollback']['labRunning']
          and out['reload']['state'] and out['halfOk'] and not errs)
    print('V297 CHECK', 'PASS' if ok else 'FAIL')

if __name__ == '__main__':
    main()
