#!/usr/bin/env python3
"""v279 — 영상(v278 x2 전반 1-1) 후속 표시층 패치 검증 (로컬만, 푸시 금지).
- sim: 동등 OVR70 80시드 기본 vs qaV279(0) — 표시층이라 시드별 득실/슛/xG/패스
  완전 일치해야 한다. 후보 계측: 오프사이드·코너(전반 홈 0개 비율)·슛 몰림
  (2분 창 최대 슛)·압박 필 표시 횟수·반칙·중앙 집중.
- live 844x390 x2 캡처(play/rollback), 패널 공백/티커/상황 필 기하 측정,
  구세이브 로드+세이브 필드 없음, pageerror 0, ballR.
결과 /tmp/v279-result.json"""
import os, sys, json, functools, http.server, socketserver, threading, importlib.util, statistics, subprocess, tempfile
sys.path.insert(0, os.path.expanduser('~/.local/lib/python3.12/site-packages'))
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9916'))
BASE = 'http://127.0.0.1:%d/' % PORT
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
V97 = load('v279_v97', os.path.join(HERE, 'v97_check.py'))
V234 = load('v279_v234', os.path.join(HERE, 'v234_check.py'))
class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
SC = {'hform': '4-4-2', 'htac': 'balanced', 'aform': '4-4-2', 'atac': 'balanced',
      'hovr': 70, 'aovr': 70, 'ment': 'balanced'}

def boot(pg, errs):
    pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
    pg.goto(BASE + '?lang=ko&notitle=1&noopening=1', wait_until='load')
    pg.wait_for_timeout(1800); pg.evaluate(V97.CLEAN); pg.wait_for_timeout(300)
    pg.evaluate("() => { try { DS.game.act('kickoff'); } catch(e){} }")
    pg.wait_for_timeout(1800)
    pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); if (DS.Match.qaSetFxSeed) DS.Match.qaSetFxSeed(777); }")

def run_rows(pg, seeds):
    rows = []
    for seed in seeds:
        pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }",
                    dict(SC, seed=seed))
        r = pg.evaluate(V234.SIM, {'seed': seed})
        t = pg.evaluate("() => DS.Match.v270().t")
        x = pg.evaluate("() => DS.Match.v279().t")
        if r: rows.append(dict(r, seed=seed, central=t.get('centralMean'),
                               width=t.get('widthMean'), crowd=t.get('ballCrowdMean'),
                               x279=x))
    return rows

def shot_burst(mins, win=2):
    """win분 창 안 최대 슛 수 (영상: 42' 전후 1분 내 3슛)"""
    if not mins: return 0
    return max(sum(1 for m in mins if a <= m <= a + win) for a in mins)

def agg(rows):
    m = lambda f: round(statistics.mean([f(r) for r in rows]), 2)
    pct = lambda f: round(100.0 * sum(1 for r in rows if f(r)) / len(rows), 1)
    d = {'n': len(rows), 'goals': m(lambda r: r['home']+r['away']),
         'shots': m(lambda r: r['shots']['home']+r['shots']['away']),
         'xg': m(lambda r: r['xg']['home']+r['xg']['away']),
         'passes': m(lambda r: r['passes']['home']+r['passes']['away']),
         'central': m(lambda r: r['central']), 'width': m(lambda r: r['width']),
         'crowd': m(lambda r: r['crowd']),
         'offside': m(lambda r: r['x279']['offside']['home']+r['x279']['offside']['away']),
         'offside3plusPct': pct(lambda r: r['x279']['offside']['home']+r['x279']['offside']['away'] >= 3),
         'offsideFirstH3Pct': None,
         'corners': m(lambda r: r['x279']['corners']['home']+r['x279']['corners']['away']),
         'cornersHome': m(lambda r: r['x279']['corners']['home']),
         'cornerFirstHHome': m(lambda r: r['x279']['cornerFirstH']),
         'cornerFirstHZeroPct': pct(lambda r: r['x279']['cornerFirstH'] == 0),
         'fouls': m(lambda r: r['x279']['fouls']),
         'pressPill': m(lambda r: r['x279']['pressPill']),
         'pressPillSupp': m(lambda r: r['x279']['pressPillSupp']),
         'shotBurst2minMean': m(lambda r: shot_burst(r['x279']['shotMins'])),
         'shotBurst3plusPct': pct(lambda r: shot_burst(r['x279']['shotMins']) >= 3)}
    for name, f in [('goals', lambda r: r['home']+r['away']),
                    ('shots', lambda r: r['shots']['home']+r['shots']['away']),
                    ('xg', lambda r: r['xg']['home']+r['xg']['away'])]:
        vals = [f(r) for r in rows]
        d[name + 'CI'] = round(1.96 * statistics.stdev(vals) / (len(vals) ** 0.5), 2)
    return d

def worker():
    job = json.load(open(os.environ['DS279_JOB'], encoding='utf-8'))
    errs = []; out = {}
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(HX, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path='/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome',
                                args=['--no-sandbox', '--disable-dev-shm-usage'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        boot(pg, errs)
        pg.evaluate("() => DS.Match.qaV279(%d)" % job['on'])
        out['rows'] = run_rows(pg, job['seeds'])
        br.close()
    json.dump({'rows': out['rows'], 'errs': errs}, open(os.environ['DS279_OUT'], 'w', encoding='utf-8'),
              ensure_ascii=False)
    print('worker done', job['on'], len(out['rows']), 'errs', len(errs), flush=True)

def run_parallel(seeds, on):
    chunks = [seeds[i::3] for i in range(3)]
    tmp = tempfile.mkdtemp(prefix='v279-'); procs = []
    for wi, ch in enumerate(chunks):
        jf = os.path.join(tmp, 'job%d.json' % wi); of = os.path.join(tmp, 'out%d.json' % wi)
        json.dump({'seeds': ch, 'on': on}, open(jf, 'w'))
        env = dict(os.environ, DS279_JOB=jf, DS279_OUT=of, DS_PORT=str(PORT + 10 + wi + (0 if on else 5)))
        procs.append((subprocess.Popen([sys.executable, '-u', os.path.abspath(__file__)], env=env,
                                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True), of))
    rows = []
    for pr, of in procs:
        log, _ = pr.communicate(); print(log[-500:], flush=True)
        assert pr.returncode == 0
        res = json.load(open(of, encoding='utf-8')); assert not res['errs'], res['errs'][:2]
        rows += res['rows']
    rows.sort(key=lambda r: r['seed'])
    return rows

GEOM = """() => {
  const q = (s) => document.querySelector(s);
  const rect = (el) => el ? {x: Math.round(el.getBoundingClientRect().x),
    y: Math.round(el.getBoundingClientRect().y),
    w: Math.round(el.getBoundingClientRect().width),
    h: Math.round(el.getBoundingClientRect().height),
    bottom: Math.round(el.getBoundingClientRect().bottom)} : null;
  const hand = q('#screen-match .hand.v7');
  const cards = [...document.querySelectorAll('#screen-match .tcard.v7')];
  const live = q('#screen-match .m-live');
  const ticker = q('#screen-match .m-ticker');
  const sit = q('#m-sit');
  const chip = q('#screen-match .mom-buffs .buffchip');
  return {
    innerH: window.innerHeight,
    hand: rect(hand), live: rect(live), ticker: rect(ticker),
    cardHeights: cards.map(c => Math.round(c.getBoundingClientRect().height)),
    gapCardToLive: (cards.length && live)
      ? Math.round(live.getBoundingClientRect().top - cards[cards.length-1].getBoundingClientRect().bottom) : null,
    tickerFont: ticker ? getComputedStyle(q('#screen-match .m-ticker .cmt-body')).fontSize : null,
    tickerOpacity: ticker ? getComputedStyle(ticker).opacity : null,
    sitMaxWidth: sit ? getComputedStyle(sit).maxWidth : null,
    sitText: sit ? sit.textContent : null,
    sitTrunc: sit ? (sit.scrollWidth > sit.clientWidth + 1) : null,
    chipText: chip ? chip.textContent : null,
    chipTrunc: chip ? (chip.scrollWidth > chip.clientWidth + 1) : null,
    momText: (q('#screen-match .mom .val') || {}).textContent || null
  };
}"""

def main():
    idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    assert 'v=279&b=311' in idx, 'version marker'
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    mf = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
    assert 'dot-soccer-v279-20261226-1' in sw and 'v=279&b=311' in mf
    bundle = open(os.path.join(REPO, 'css', 'bundle.css'), encoding='utf-8').read()
    assert 'v279 — 영상' in bundle, 'bundle not regenerated'
    errs = []; out = {}
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(HX, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    seeds = [15660 + i * 41 for i in range(80)]  # v278과 같은 80시드
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path='/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome',
                                args=['--no-sandbox', '--disable-dev-shm-usage'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        boot(pg, errs)
        pg.evaluate("() => { DS.game.save(); }")
        save_raw = pg.evaluate("""() => { let v=''; for (let i=0;i<localStorage.length;i++){
            const k=localStorage.key(i); v += k + '=' + (localStorage.getItem(k)||''); } return v; }""")
        for bad in ['V279', 'v279t']:
            assert bad not in save_raw, ('save field leaked', bad)
        pg.reload(wait_until='load'); pg.wait_for_timeout(1800)
        assert not errs, errs[:2]
        print('old-save reload ok', flush=True)
        boot(pg, errs)
        assert pg.evaluate("() => DS.Match.qaV279()")['on'] == 1
        rows_on = run_parallel(seeds, 1)
        rows_off = run_parallel(seeds, 0)
        out['default'] = agg(rows_on); out['rollback'] = agg(rows_off)
        print('default', json.dumps(out['default'], ensure_ascii=False), flush=True)
        print('rollback', json.dumps(out['rollback'], ensure_ascii=False), flush=True)
        # 표시층 증거: 시드별 득실/슛/xG/패스 완전 일치
        diff = 0
        for a, b in zip(rows_on, rows_off):
            assert a['seed'] == b['seed']
            ka = (a['home'], a['away'], a['shots']['home'], a['shots']['away'],
                  round(a['xg']['home'], 3), round(a['xg']['away'], 3),
                  a['passes']['home'], a['passes']['away'])
            kb = (b['home'], b['away'], b['shots']['home'], b['shots']['away'],
                  round(b['xg']['home'], 3), round(b['xg']['away'], 3),
                  b['passes']['home'], b['passes']['away'])
            if ka != kb: diff += 1
        out['seedDiff'] = diff
        print('seedDiff', diff, flush=True)
        assert diff == 0, ('display-only violated', diff)
        assert out['default']['pressPill'] <= out['rollback']['pressPill'], 'press pill not reduced'
        # live x2
        pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }",
                    dict(SC, seed=4242))
        pg.evaluate("""() => { if (DS.Match.running) DS.Match.stop(); DS.Match.paused=false;
            DS.Match.start(Object.assign({}, window.__B)); DS.Match.setSpeed(2); }""")
        for _ in range(40):
            pg.wait_for_timeout(500)
            if pg.evaluate("() => DS.Match.qaPosAll().play") == 'play': break
        # 모멘텀 표시 급락 샘플링 (250ms 간격 16초)
        moms = []
        for _ in range(64):
            pg.wait_for_timeout(250)
            g = pg.evaluate(GEOM)
            if g['momText']:
                try: moms.append(int(''.join(ch for ch in g['momText'] if ch.isdigit()) or 0))
                except Exception: pass
        drops = [moms[i] - moms[i+4] for i in range(len(moms)-4)] if len(moms) > 4 else [0]
        out['momMaxDropPerSec'] = max(drops) if drops else 0
        out['geom'] = pg.evaluate(GEOM)
        print('geom', json.dumps(out['geom'], ensure_ascii=False), flush=True)
        print('momMaxDropPerSec', out['momMaxDropPerSec'], 'samples', len(moms), flush=True)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v279-play.png'))
        ball_r = pg.evaluate("() => DS.Match.v269().ballR")
        print('ballR', ball_r, flush=True); assert ball_r >= 3.9
        v279 = pg.evaluate("() => DS.Match.v279()")
        print('v279t', json.dumps(v279, ensure_ascii=False), flush=True)
        out['v279'] = v279
        g = out['geom']
        assert g['ticker'] and g['ticker']['h'] >= 19, ('ticker height', g['ticker'])
        assert g['ticker']['bottom'] <= g['innerH'] + 1, ('ticker clipped', g['ticker'], g['innerH'])
        if g['gapCardToLive'] is not None:
            assert g['gapCardToLive'] <= 12, ('panel gap remains', g['gapCardToLive'])
        pg.evaluate("() => { DS.Match.qaV279(0); }")
        pg.wait_for_timeout(3000)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v279-rollback.png'))
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); }")
        br.close()
    print('pageerr', len(errs), errs[:2])
    assert not errs
    json.dump(out, open('/tmp/v279-result.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('PASS')
if __name__ == '__main__':
    if os.environ.get('DS279_JOB'):
        worker()
    else:
        main()
