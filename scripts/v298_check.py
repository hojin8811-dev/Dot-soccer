#!/usr/bin/env python3
"""v298 — 제안급 전부: 카드 지속×1.34+티키타카 tempo / 총공세 fwd 1.5 /
스킵 dt 1/60+관전 누적기 / 공 비행 비중 축소 (로컬만, 푸시 금지).
1. ×2 실플레이 캡처
2. 카드 지속·총공세 파라미터 단언
3. 스킵 vs 관전(×24 rAF) 같은 시드 스코어·점유 일치
4. 스킵 표본 12경기 득실·공 비행 비중
5. 롤백 qaLab(0), 구세이브 재로드, pageerror 0
"""
import os, sys, json, functools, http.server, socketserver, threading, importlib.util, statistics, time
sys.path.insert(0, os.path.expanduser('~/.local/lib/python3.12/site-packages'))
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
WS = os.path.dirname(REPO)
PORT = int(os.environ.get('DS_PORT', '9991'))
BASE = 'http://127.0.0.1:%d/' % PORT
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
V97 = load('v298c_v97', os.path.join(HERE, 'v97_check.py'))
class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

BUILD_FIX = """(a) => { const r = (%s)(a);
  window.__B.lineup.forEach((e,i)=>{ e.player.id = 'H'+i; });
  window.__B.awayPlayers.forEach((p,i)=>{ p.id = 'A'+i; });
  return r; }""" % V97.BUILD

def start_match(pg, seed, skip):
    pg.evaluate("""(a) => { (%s)(a.seed); return (%s)(a); }""" % (V97.SEED, BUILD_FIX),
                {'seed': seed, 'hform': '4-4-2D', 'aform': '4-2-3-1W',
                 'hovr': 70, 'aovr': 70, 'htac': 'balanced', 'atac': 'gegenpress'})
    pg.evaluate("""() => { window.__res = null;
      const cfg = Object.assign({}, window.__B);
      cfg.seed = %d; cfg.onEnd = r => { window.__res = r; };
      cfg.onHalftime = () => { DS.Match.resume(true); };
      DS.Match.qaLab(1); DS.Match.setAuto(false); DS.Match.start(cfg); }""" % seed)
    if skip:
        t0 = time.time()
        pg.evaluate("() => { DS.Match.skipToEnd(); }")
        pg.wait_for_timeout(1150)
        return time.time() - t0
    pg.evaluate("() => { DS.Match.setSpeed(24); }")
    for _ in range(120):
        pg.wait_for_timeout(500)
        if pg.evaluate("() => !!window.__res"):
            break
    return None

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
        pg.evaluate("() => { DS.Match.setSpeed(2); }")
        pg.wait_for_timeout(6000)
        out['play'] = pg.evaluate("""() => { const l = DS.Match.labState();
            return {minute: l.minute, score: l.score, poss: l.poss, ballTime: l.ballTime}; }""")
        pg.screenshot(path=os.path.join(WS, 'dot-soccer-v298-play.png'))
        # 카드 지속 ×1.34 + 총공세 fwd
        out['card'] = pg.evaluate("""() => { DS.Match.qaCard('gegen');
            const h = DS.Match.handState();
            const b = (h.buffs || []).filter(x => x.key === 'gegen')[0];
            const def = DS.cardOf('gegen');
            DS.Match.setTouch('mentality', 'allout');
            const p = DS.Match.labState().params;
            return {dur: b && b.dur, left: b && b.left, defDur: def.dur,
                    expect: Math.round(def.dur * 1.34), fwd: p && p.fwd}; }""")
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); }")
        # 스킵 vs 관전 일치 (같은 시드 3경기)
        pairs = []
        for seed in (4100, 4200, 4300):
            start_match(pg, seed, skip=True)
            sk = pg.evaluate("() => ({res: window.__res, lab: DS.Match.labState()})")
            start_match(pg, seed, skip=False)
            wa = pg.evaluate("() => ({res: window.__res, lab: DS.Match.labState()})")
            pairs.append({'seed': seed,
                          'skip': [sk['res']['homeScore'], sk['res']['awayScore'], sk['res']['possession'][0]],
                          'watch': [wa['res']['homeScore'], wa['res']['awayScore'], wa['res']['possession'][0]]})
        out['skipWatch'] = pairs
        # 스킵 표본 12경기
        rows = []; skip_t = []
        for i in range(12):
            skip_t.append(start_match(pg, 5100 + i * 61, skip=True))
            rows.append(pg.evaluate("() => ({res: window.__res, lab: DS.Match.labState()})"))
        out['sampleGoals'] = round(statistics.mean(
            r['res']['homeScore'] + r['res']['awayScore'] for r in rows), 2)
        out['flightPct'] = round(statistics.mean(r['lab']['ballTime']['flightPct'] for r in rows), 1)
        out['poss'] = round(statistics.mean(r['res']['possession'][0] for r in rows), 1)
        out['skipSec'] = round(statistics.median(skip_t), 2)
        out['saveKeys'] = pg.evaluate("""() => {
            const keys = Object.keys(localStorage); let bad = [];
            for (const k of keys) { const v = localStorage.getItem(k) || '';
              if (v.includes('lab298') || v.includes('ballTime')) bad.push(k); }
            return {keys: keys.length, bad}; }""")
        pg.evaluate("() => { DS.Match.qaLab(0); try { DS.game.act('kickoff'); } catch(e){} }")
        pg.wait_for_timeout(4000)
        out['rollback'] = pg.evaluate("""() => ({qa: DS.Match.qaLab(), running: !!DS.Match.running,
            labRunning: DS.Match.labState().running})""")
        pg.screenshot(path=os.path.join(WS, 'dot-soccer-v298-rollback.png'))
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); DS.Match.qaLab(1); }")
        pg.reload(wait_until='load', timeout=120000); pg.wait_for_timeout(2000)
        out['reload'] = pg.evaluate("() => ({state: !!(DS.game && DS.game.state && DS.game.state()), qa: DS.Match.qaLab()})")
        br.close()
    out['errs'] = errs
    print(json.dumps(out, ensure_ascii=False, indent=1, default=str)[:3500])
    ok = (out['card']['dur'] == out['card']['expect']
          and abs(out['card']['fwd'] - 1.5) < 0.01
          and all(p['skip'] == p['watch'] for p in out['skipWatch'])
          and out['sampleGoals'] < 5.0 and out['flightPct'] < 41
          and not out['saveKeys']['bad']
          and out['rollback']['running'] and not out['rollback']['labRunning']
          and out['reload']['state'] and not errs)
    print('V298 CHECK', 'PASS' if ok else 'FAIL')

if __name__ == '__main__':
    main()
