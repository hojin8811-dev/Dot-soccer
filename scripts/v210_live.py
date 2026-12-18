#!/usr/bin/env python3
"""v210 라이브 확인 — ① 주요 파일 md5 라이브=로컬 ② 라이브 부팅 DS.VER 210/241 · V210 값 · 1 player · 콘솔 0·404 0."""
import os, sys, json, hashlib, urllib.request, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
OUT = os.environ.get('OUT', '/workspace/downloads/v210-live')
os.makedirs(OUT, exist_ok=True)
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/'
URL = BASE + '?v=210&b=241&lang=ko&noopening=1&notitle=1'
FILES = ['index.html', 'sw.js', 'manifest.webmanifest', 'js/game.js', 'js/data.js', 'js/i18n-dict.js', 'js/iap.js']
PASS, FAIL = [], []


def ck(ok, name, detail=''):
    (PASS if ok else FAIL).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(detail) if detail != '' else ''), flush=True)


def md5(b):
    return hashlib.md5(b).hexdigest()


def fetch(url, tries=4):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={'Cache-Control': 'no-cache'})
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read()
        except Exception as e:
            last = e
            time.sleep(2)
    raise last


def main():
    # ① md5 (캐시 무력화 쿼리)
    bad = []
    for f in FILES:
        loc = md5(open(os.path.join(REPO, f), 'rb').read())
        try:
            live = md5(fetch(BASE + f + '?cb=' + str(int(time.time()))))
        except Exception as e:
            live = 'ERR ' + str(e)[:40]
        ok = (loc == live)
        print(('  ok  ' if ok else '  DIFF') + ' %-24s local %s live %s' % (f, loc[:10], str(live)[:10]), flush=True)
        if not ok:
            bad.append((f, loc[:8], str(live)[:8]))
    ck(not bad, 'L1 md5 라이브=로컬 (%d파일)' % len(FILES), bad or 'all match')

    # ② 라이브 부팅
    errs, herr = [], []
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--no-sandbox'])
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=1, service_workers='block')
        pg = ctx.new_page()
        pg.on('console', lambda m: (errs.append('console.' + m.type + ': ' + m.text[:160]) if m.type == 'error' else None))
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:160]))
        pg.on('response', lambda r: (herr.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None))
        pg.goto(URL, wait_until='load')
        pg.wait_for_timeout(2500)
        st = pg.evaluate("""() => ({ ver: DS.VER, cfg: DS.game.v210.cfg(), guard: getComputedStyle(document.getElementById('ds-boot-guard')).display,
          title: !!document.querySelector('#title-start'), en: (function () { const I = DS.I18N; const was = I.lang; I.setLang('en'); const o = { a: I.t('지친 선수 1명'), b: I.t('지친 선수 11명') }; I.setLang(was || 'ko'); return o; })() })""")
        ck(str(st['ver'].get('v')) == '210' and str(st['ver'].get('b')) == '241', 'L2 라이브 DS.VER 210/241', json.dumps(st['ver']))
        ck(st['cfg']['div2K'] == 1.15 and st['cfg']['condCost'] == {'W': [9, 11], 'D': [11, 13], 'L': [13, 16]} and st['cfg']['benchRecover'] == 18, 'L3 라이브 V210 값(2부 1.15 · 소모 · 벤치 18)', json.dumps({k: st['cfg'][k] for k in ('div2K', 'condCost', 'benchRecover')}))
        ck(st['guard'] == 'none' and not errs and not herr, 'L4 라이브 부팅 — 부팅 가드 숨김 · 콘솔 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')
        ck(st['en']['a'] == 'tired player · 1 player' and '11 players' in st['en']['b'], 'L5 라이브 영문 1 player / 11 players', json.dumps(st['en'], ensure_ascii=False))
        pg.screenshot(path=os.path.join(OUT, 'live-v210-boot.png'))
        ctx.close()
        br.close()
    with open(os.path.join(OUT, 'v210-live-check.json'), 'w', encoding='utf-8') as f:
        json.dump({'pass': PASS, 'fail': FAIL}, f, ensure_ascii=False, indent=1)
    print('\nTOTAL %d PASS / %d FAIL' % (len(PASS), len(FAIL)))
    for x in FAIL:
        print(' FAIL', x)


main()
