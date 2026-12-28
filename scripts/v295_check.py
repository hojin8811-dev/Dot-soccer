#!/usr/bin/env python3
"""v295 — 제안 3개 검증 (로컬만, 푸시 금지).
1. 카드 미사용 힌트: 에너지 95 강제 + 배속 진행 → 힌트 발동/손패 글로우
2. GK 배급 다양화: 스킵 표본에서 short/throw/mid/long 분포
3. GOAL 배너 축소: compact295 클래스 강제 표시 → 높이/위치 측정
+ 롤백 qaLab(0), 구세이브, pageerror 0, 세이브 필드 없음
"""
import os, sys, json, functools, http.server, socketserver, threading, importlib.util, statistics
sys.path.insert(0, os.path.expanduser('~/.local/lib/python3.12/site-packages'))
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
WS = os.path.dirname(REPO)
PORT = int(os.environ.get('DS_PORT', '9986'))
BASE = 'http://127.0.0.1:%d/' % PORT
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
V97 = load('v295c_v97', os.path.join(HERE, 'v97_check.py'))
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
        pg.goto(BASE + '?v=295&b=327&lang=ko&notitle=1&noopening=1', wait_until='load', timeout=120000)
        pg.wait_for_timeout(2000)
        pg.evaluate(V97.CLEAN); pg.wait_for_timeout(400)
        pg.evaluate("() => { try { DS.game.act('kickoff'); } catch(e){} }")
        pg.wait_for_timeout(2500)
        # 1) 카드 힌트: 배속 + 에너지 강제 유지
        pg.evaluate("() => { DS.Match.setSpeed(16); }")
        hint = None
        for _ in range(40):
            pg.evaluate("() => { if (DS.Match.qaMomentum) DS.Match.qaMomentum(95); }")
            pg.wait_for_timeout(500)
            st = pg.evaluate("""() => { const l = DS.Match.labState();
                const hand = document.getElementById('m-hand');
                return {min: l.minute, hint: l.cardHint, mom: l.momentum,
                        glow: !!(hand && hand.classList.contains('hint295'))}; }""")
            if st['hint'] and st['hint']['n'] >= 1:
                hint = st; break
        out['hint'] = hint
        pg.evaluate("() => { DS.Match.setSpeed(2); if (DS.Match.qaMomentum) DS.Match.qaMomentum(95); }")
        pg.wait_for_timeout(600)
        pg.screenshot(path=os.path.join(WS, 'dot-soccer-v295-hint.png'))
        # 3) GOAL 배너 축소 측정 (클래스 강제 — 실제 골 장면은 녹화 판정)
        out['banner'] = pg.evaluate("""() => {
            const el = document.getElementById('m-banner');
            const pitch = document.getElementById('m-pitch');
            el.className = 'goal-banner on compact295';
            el.innerHTML = '<div class="gb-text">GOAL! 테스트</div><div class="gb-sub">홈 1 : 0 원정</div>';
            const r = el.getBoundingClientRect(), pr = pitch.getBoundingClientRect();
            const fs = getComputedStyle(el.querySelector('.gb-text')).fontSize;
            return {h: Math.round(r.height), w: Math.round(r.width),
                    topPct: Math.round(100 * (r.top - pr.top) / pr.height),
                    pitchH: Math.round(pr.height), font: fs}; }""")
        pg.screenshot(path=os.path.join(WS, 'dot-soccer-v295-goal.png'))
        pg.evaluate("() => { const el=document.getElementById('m-banner'); el.className='goal-banner'; el.innerHTML=''; if (DS.Match.running) DS.Match.stop(); }")
        # 2) GK 배급 분포 표본
        rows = []
        fams = pg.evaluate("() => DS.ALL_FORMATION_KEYS")
        for i, f in enumerate(fams[:8]):
            sp = {'seed': 2000 + i * 53, 'hform': f, 'aform': '4-4-2',
                  'hovr': 70, 'aovr': 70, 'htac': 'balanced', 'atac': 'balanced'}
            pg.evaluate("""(a) => { (%s)(a.seed); return (%s)(a); }""" % (V97.SEED, V97.BUILD), sp)
            pg.evaluate("""() => { window.__res = null;
              const cfg = Object.assign({}, window.__B);
              cfg.seed = %d; cfg.onEnd = r => { window.__res = r; };
              DS.Match.qaLab(1); DS.Match.start(cfg); DS.Match.skipToEnd(); }""" % sp['seed'])
            pg.wait_for_timeout(1150)
            r = pg.evaluate("() => ({res: window.__res, lab: DS.Match.labState()})")
            rows.append(r)
        gk = {'short': 0, 'throw': 0, 'mid': 0, 'long': 0}
        for r in rows:
            for side in (r['lab'].get('gkDist') or []):
                for k in gk: gk[k] += side.get(k, 0)
        tot = sum(gk.values()) or 1
        out['gkDist'] = {k: round(100 * v / tot, 1) for k, v in gk.items()}
        out['gkTotal'] = tot
        out['sampleGoals'] = round(statistics.mean(
            r['res']['homeScore'] + r['res']['awayScore'] for r in rows), 2)
        out['saveKeys'] = pg.evaluate("""() => {
            const keys = Object.keys(localStorage); let bad = [];
            for (const k of keys) { const v = localStorage.getItem(k) || '';
              if (v.includes('lab295') || v.includes('V295')) bad.push(k); }
            return {keys: keys.length, bad}; }""")
        pg.evaluate("() => { DS.Match.qaLab(0); try { DS.game.act('kickoff'); } catch(e){} }")
        pg.wait_for_timeout(4000)
        out['rollback'] = pg.evaluate("""() => ({qa: DS.Match.qaLab(), running: !!DS.Match.running,
            labRunning: DS.Match.labState().running})""")
        pg.screenshot(path=os.path.join(WS, 'dot-soccer-v295-rollback.png'))
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); DS.Match.qaLab(1); }")
        pg.reload(wait_until='load', timeout=120000); pg.wait_for_timeout(2000)
        out['reload'] = pg.evaluate("() => ({state: !!(DS.game && DS.game.state && DS.game.state()), qa: DS.Match.qaLab()})")
        br.close()
    out['errs'] = errs
    print(json.dumps(out, ensure_ascii=False, indent=1, default=str)[:2500])
    kinds = sum(1 for v in out['gkDist'].values() if v >= 3)
    ok = (out['hint'] and out['hint']['hint']['n'] >= 1
          and kinds >= 3 and out['gkTotal'] >= 20
          and out['banner']['h'] < 70 and out['banner']['topPct'] < 40
          and out['sampleGoals'] < 5.0
          and not out['saveKeys']['bad']
          and out['rollback']['running'] and not out['rollback']['labRunning']
          and out['reload']['state'] and not errs)
    print('V295 CHECK', 'PASS' if ok else 'FAIL')

if __name__ == '__main__':
    main()
