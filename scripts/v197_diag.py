import os, json, sys, functools, http.server, socketserver, threading, importlib.util
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = 9696
spec = importlib.util.spec_from_file_location('v97', os.path.join(HERE, 'v97_check.py')); V97 = importlib.util.module_from_spec(spec); spec.loader.exec_module(V97)
src = open(os.path.join(HERE, 'v197_sim.py')).read()
BUILD = src.split('BUILD = r"""')[1].split('"""')[0]
SIM = src.split('SIM = r"""')[1].split('"""')[0]
SIM = SIM.replace("return { r: r, v: M.v195(),", "return { t130: (M.v130 ? M.v130().t : null), v69: (M.v69 ? M.v69() : null), v60: (M.v60 ? M.v60() : null), r: r, v: M.v195(),")
class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(HX, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
COMB = "(a) => { (" + V97.SEED + ")(a.seed); return (" + BUILD + ")(a); }"
with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--disable-dev-shm-usage'])
    pg = br.new_page(viewport={'width': 844, 'height': 390})
    pg.goto('http://127.0.0.1:%d/?v=197&b=228&notitle=1&noopening=1' % PORT, wait_until='load')
    pg.wait_for_timeout(1500)
    pg.evaluate(V97.CLEAN); pg.wait_for_timeout(250)
    pg.evaluate("() => { try { DS.game.act('kickoff'); } catch (e) {} }"); pg.wait_for_timeout(1800)
    pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } }"); pg.wait_for_timeout(250)
    pg.evaluate("() => { if (DS.Match.qaSetFxSeed) { DS.Match.qaSetFxSeed(777); } }")
    TUNE = json.loads(os.environ.get('DS_TUNE')) if os.environ.get('DS_TUNE') else None
    def run(seed, v197=True):
        pg.evaluate(COMB, {'seed': seed, 'hform': '4-4-2', 'htac': 'balanced', 'aform': '4-3-3', 'atac': 'balanced', 'hovr': 62, 'aovr': 62, 'ment': 'balanced'})
        pg.evaluate(SIM, {'v197': v197, 'tune': TUNE, 'seed': seed})  # warm
        return pg.evaluate(SIM, {'v197': v197, 'tune': TUNE, 'seed': seed})
    for seed in [8100, 8141, 8182, 8223, 8264]:
        o = run(seed, True)
        print('seed', seed, 'score', o['r'].get('home'), o['r'].get('away'), 'shots', o['r'].get('shots'))
        t = o.get('t130') or {}
        print('  t130', {k: t.get(k) for k in ['passTry','passOk','passFail','tackleTry','tackleWin','shot','goal','laneNear'] if k in t}, 'keys', list(t.keys())[:12])
        break
    print('v69keys', list((o.get('v69') or {}).keys())[:20])
    v69 = o.get('v69') or {}
    print('  pass', json.dumps(v69.get('pass'), ensure_ascii=False)[:300])
    for k in ['pos','posIn']:
        d=v69.get(k) or {}
        print('  '+k, {kk:(vv.get('pos'), round(vv.get('y',0),1)) for kk,vv in (d.get('home') or {}).items()})
    v7 = o.get('v197') or {}
    print('  v66', json.dumps(o.get('v66') or {}, ensure_ascii=False)[:700])
    print('  v48', json.dumps({k:(o.get('d') or {}).get(k) for k in ['diag','penetrate','boxPass','finishShot','airCross'] if k in (o.get('d') or {})}, ensure_ascii=False)[:500])
    print('  v7 passMat', v7.get('passMat'), 'passSw', v7.get('passSw'), 'passType', v7.get('passType'))
    print('  v7 ent', v7.get('ent66'), v7.get('ent28'), v7.get('entBox'), 'dec', v7.get('decAll'), v7.get('decFinal'), v7.get('decRange'), v7.get('decBox'))
    print('  snap', v7.get('snap'))
    print('  div', v7.get('div'))
    print('  v7 turn', v7.get('turn'), 'solo', v7.get('solo'), v7.get('soloOk'), 'midCalls', v7.get('midCalls'), 'candFinal', v7.get('candFinal'), 'pickFinal', v7.get('pickFinal'), 'mateMax', v7.get('mateMaxAvg'), 'mateFinalAvg', v7.get('mateFinalAvg'), 'midDecN', v7.get('midDecN'))
    print('  v60.routes', json.dumps((o.get('v60') or {}).get('routes'), ensure_ascii=False))
    br.close()
