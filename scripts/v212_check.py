#!/usr/bin/env python3
"""v212 정적·부팅·훅 검사 — 844×390 로컬. 버전 212/243 · V212 상수 · 잠금/세컨드볼 훅 · 콘솔0·4040."""
import os, re, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9712')); OUT = os.environ.get('OUT', '/tmp/v212-local')
os.makedirs(OUT, exist_ok=True)
PASS, FAIL = [], []
def ck(ok, name, detail=''):
    (PASS if ok else FAIL).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(detail) if detail != '' else ''), flush=True)

# ① 정적
idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
mfs = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
mt = open(os.path.join(REPO, 'js/match.js'), encoding='utf-8').read()
q212 = idx.count('?v=212&b=243'); qold = idx.count('?v=210&b=241')
ck(q212 >= 300 and qold == 0, 'S1 index.html 쿼리 ?v=212&b=243 일괄 갱신', 'v212=%d old=%d' % (q212, qold))
ck('?v=212&b=243' in mfs and 'dot-soccer-v212-20261218-1' in sw, 'S2 manifest start_url · sw CACHE v212', '')
ck('var V211 = {' in mt and 'function v211LockDrive' in mt and 'function v211LiveSecond' in mt and 'M.qaV211' in mt,
   'S3 js/match.js V212 구현·훅 존재', '')

class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()

errs, herr = [], []
with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=1, service_workers='block')
    pg = ctx.new_page()
    pg.on('console', lambda m: (errs.append('console.' + m.type + ': ' + m.text[:160]) if m.type == 'error' else None))
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:160]))
    pg.on('response', lambda r: (herr.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None))
    pg.goto('http://127.0.0.1:%d/index.html?v=212&b=243&lang=ko&notitle=1&noopening=1' % PORT, wait_until='load')
    pg.wait_for_timeout(2200)
    st = pg.evaluate("""() => { const I = DS.I18N; return { ver: DS.VER, guard: getComputedStyle(document.getElementById('ds-boot-guard')).display,
      hooks: { v212: typeof (DS.Match && DS.Match.v211), qa: typeof (DS.Match && DS.Match.qaV211) },
      cfg: DS.Match.qaV211(true, null).cfg,
      off: DS.Match.qaV211(false, null).cfg.on, on: DS.Match.qaV211(true, null).cfg.on,
      en: I.t('지친 선수 1명') }; }""")
    ck(str(st['ver'].get('v')) == '212' and str(st['ver'].get('b')) == '243', 'B1 로컬 부팅 DS.VER 212/243', json.dumps(st['ver']))
    ck(st['hooks'] == {'v212': 'function', 'qa': 'function'}, 'B2 M.v212 · M.qaV211 훅', json.dumps(st['hooks']))
    c = st['cfg']
    ck(c['throughK'] == 1.0 and c['throughAccAdd'] == 0.25 and c['lockBox'] == 16.5 and c['saveRebP'] == 0.72 and c['rebShotP'] == 0.85 and c['rebChainMax'] == 3 and c['superSaveXg'] == 0.42 and c['xgK'] == 0.18 and c['cornerAtkK'] == 1.15,
       'B3 V212 핵심 상수(전방 스루·잠금·세컨드볼·xgK)', json.dumps({k: c[k] for k in ('throughK','throughAccAdd','lockBox','saveRebP','rebShotP','xgK','cornerAtkK','rebChainMax','superSaveXg')}))
    ck(st['off'] is False and st['on'] is True, 'B4 V212 A/B 스위치 on/off', '%s/%s' % (st['off'], st['on']))
    ck(st['guard'] == 'none' and not errs and not herr, 'B5 부팅 가드 숨김 · 콘솔 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')
    pg.screenshot(path=os.path.join(OUT, 'v212-check-boot.png'))
    ctx.close(); br.close()

with open(os.path.join(OUT, 'v212-check.json'), 'w', encoding='utf-8') as f:
    json.dump({'pass': PASS, 'fail': FAIL, 'errs': errs[:5], 'herr': herr[:5]}, f, ensure_ascii=False, indent=1)
print('\nTOTAL %d PASS / %d FAIL' % (len(PASS), len(FAIL)))
for x in FAIL: print(' FAIL', x)
