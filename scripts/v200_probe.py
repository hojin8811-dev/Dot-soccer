#!/usr/bin/env python3
"""v200 진단 프로브 — 한 경기의 구역별 결정 스냅샷을 찍는다."""
import os, json, functools, http.server, socketserver, threading, importlib.util, sys
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = 9601
spec = importlib.util.spec_from_file_location('v97', os.path.join(HERE, 'v97_check.py')); V97 = importlib.util.module_from_spec(spec); spec.loader.exec_module(V97)
src = open(os.path.join(HERE, 'v200_sim.py')).read()
BUILD = src.split('BUILD = r"""')[1].split('"""')[0]
SIM = src.split('SIM = r"""')[1].split('"""')[0]

class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(HX, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
SEED = int(os.environ.get('SEED', '8100'))
TUNE = json.loads(os.environ.get('DS_TUNE')) if os.environ.get('DS_TUNE') else None
with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--disable-dev-shm-usage'])
    pg = br.new_page(viewport={'width': 844, 'height': 390})
    pg.goto('http://127.0.0.1:%d/?v=200&b=231&notitle=1&noopening=1' % PORT, wait_until='load')
    pg.wait_for_timeout(1500)
    pg.evaluate(V97.CLEAN); pg.wait_for_timeout(250)
    pg.evaluate("() => { try { DS.game.act('kickoff'); } catch (e) {} }"); pg.wait_for_timeout(1800)
    pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } }"); pg.wait_for_timeout(250)
    COMB = "(a) => { (" + V97.SEED + ")(a.seed); return (" + BUILD + ")(a); }"
    sc = {'hform': '4-4-2', 'htac': 'balanced', 'aform': '4-3-3', 'atac': 'balanced', 'hovr': 62, 'aovr': 62, 'ment': 'balanced'}
    pg.evaluate(COMB, dict(sc, seed=SEED))
    out = pg.evaluate(SIM, {'v197': True, 'v200': True, 'tune': TUNE, 'seed': SEED})
    out = pg.evaluate(SIM, {'v197': True, 'v200': True, 'tune': TUNE, 'seed': SEED})
    v = out['v200']
    print('score', out['r']['home'], out['r']['away'], 'shots', out['r']['shots'])
    for sn in v.get('snaps', []):
        print('\nmin %s %s zone %s stage %s carrier %s' % (sn['min'], sn['side'], sn['zone'], sn['stage'], sn['carrier']))
        print('  ATT', ' '.join('%s:y%d(t%d)/pr%.2f%s' % (a['pos'], a['y'], a.get('ty', -1), a['pr'], 'R' if a['run'] else '') for a in sorted(sn['att'], key=lambda a: -a['pr'])))
        print('  DEF', ' '.join('%s:y%d(t%d)/pr%.2f%s' % (a['pos'], a['y'], a.get('ty', -1), a['pr'], 'R' if a['run'] else '') for a in sorted(sn['def'], key=lambda a: -a['pr'])))
    print('dec', v['dec'])
    print('shotZ', v['shotZ'])
    print('passZ', v['passZ'])
    print('runs', v['runs'], 'runPass', v['runPass'], 'through', v['through'], v['throughOk'])
    print('passInBy', v.get('passInBy'))
    print('loss', v['loss'])
    br.close()
