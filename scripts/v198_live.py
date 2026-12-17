#!/usr/bin/env python3
"""v198 라이브 검증 — 실제 Pages(https://hojin8811-dev.github.io/Dot-soccer/?v=198&b=229).

  python3 scripts/v198_live.py

L1 버전·캐시(DS.VER v198 · v198.css · v198 사전)
L2 로비 844×390 — 콘솔 0 · 404 0 · 지친 기준 45
L3 로테이션(원클릭 + 자동) 1군 18===18 · 주급 변동 0 (실클릭)
L4 상대 정보 — 포메이션·에이스 단일 출처 · 상대 카드에 내 컨디션 문구 0
L5 S매치 카드 표기 ≥ 800(이용권) · 1:0 기준 문구
L6 md5 라이브 = 로컬 (index · sw · game.js · v198 css · v198 사전)
"""
import os, sys, hashlib, json, functools, http.server, socketserver, threading, urllib.request
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9821'))
OUT = '/workspace/downloads/v198-live'
LIVE = 'https://hojin8811-dev.github.io/Dot-soccer/'
Q = '?v=198&b=229'
STATE_2R = '/workspace/downloads/v189/state-2r.json'
os.makedirs(OUT, exist_ok=True)
PASS, FAIL = [], []
ERRS, HERR = [], []


def ck(ok, name, detail=''):
    (PASS if ok else FAIL).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(detail) if detail else ''), flush=True)


def safe(o):
    return json.dumps(o, ensure_ascii=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT


def md5(b):
    return hashlib.md5(b).hexdigest()[:8]


def wire(pg):
    pg.on('console', lambda m: (ERRS.append('console.' + m.type + ': ' + m.text[:160]) if m.type == 'error' else None))
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:160]))
    pg.on('response', lambda r: (HERR.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None))


def close_modals(pg, n=4):
    for _ in range(n):
        st = pg.evaluate("""() => { const e = document.querySelector('#modal.on'); if (!e) return '';
          const c = e.querySelector('[data-act="closemodal"], .st-next, .sheet-x'); if (c) { c.click(); return 'x'; }
          e.classList.remove('on'); return 'n'; }""")
        if not st:
            return
        pg.wait_for_timeout(160)


def boot_live(pg, lang='ko'):
    pg.goto(LIVE + Q + '&lang=' + lang + '&unlock=1', wait_until='load')
    pg.wait_for_timeout(1600)
    pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
    pg.wait_for_timeout(1600)
    for sel in ('.iad-skip', '#op-skip'):
        pg.evaluate("(s) => { const b = document.querySelector(s); if (b) b.click(); }", sel)
        pg.wait_for_timeout(500)
    for _ in range(3):
        if not pg.evaluate("() => !!document.querySelector('#m-sec .st-btn')"):
            break
        pg.evaluate("() => { const b = document.querySelector('#m-sec .st-btn'); if (b) b.click(); }")
        pg.wait_for_timeout(900)
    close_modals(pg, 4)


def open_squad(pg):
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"tab\"][data-tab=\"squad\"]') || document.querySelector('[data-tab=\"squad\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(800)


def state(pg):
    return pg.evaluate("""() => { const s = JSON.parse(localStorage.getItem('dot-soccer-v3-save') || '{}');
      const w = document.querySelector('.sq-wage'); const l = document.querySelector('.sqb-lbl');
      return { squad: (s.squad || []).length, lineup: (s.lineup || []).length, bench: (s.bench || []).length,
        wage: w ? w.getAttribute('data-wage') : null, label: l ? l.innerText : '', guard: (DS.game.v198.guardLog() || []).length }; }""")


def main():
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--disable-dev-shm-usage'])

        # L1 버전·캐시
        ERRS.clear(); HERR.clear()
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                             storage_state=STATE_2R, service_workers='allow')
        pg = ctx.new_page(); wire(pg)
        boot_live(pg)
        ver = pg.evaluate("() => DS.VER")
        ck((ver or {}).get('label') == 'v198', 'L1 DS.VER v198', safe(ver))
        css = pg.evaluate("""() => Array.prototype.some.call(document.styleSheets, s => (s.href || '').indexOf('v198.css') >= 0)""")
        ck(bool(css), 'L1 v198.css 로드', str(css))
        tr = pg.evaluate("""() => { const d = DS.I18N.DICT.en || {}; return !!d['지친 기준 {n}']; }""")
        ck(bool(tr), 'L1 v198 사전 병합', str(tr))
        ck(pg.evaluate("() => (DS.game.v198.tired() || {}).tiredAt") == 45, 'L2 지친 기준 45', str(pg.evaluate("() => DS.game.v198.tired()")))
        pg.screenshot(path=os.path.join(OUT, 'live-L1-lobby.png'))

        # L3 로테이션
        open_squad(pg)
        pg.evaluate("() => DS.game.v198.setCondAll(30)")
        pg.wait_for_timeout(400)
        before = state(pg)
        pg.evaluate("() => { const b = document.querySelector('[data-act=\"kickoff\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(1000)
        has = pg.evaluate("() => !!document.querySelector('#modal.on[data-lowxi=\"1\"]')")
        pg.evaluate("() => { const b = document.querySelector('#modal.on [data-act=\"lowxirot\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(900)
        after = state(pg)
        ck(has and before['squad'] == after['squad'] == 18, 'L3 원클릭 로테이션 18===18', '%s→%s' % (before['squad'], after['squad']))
        ck(before['wage'] == after['wage'], 'L3 주급 변동 0', '%s→%s' % (before['wage'], after['wage']))
        pg.screenshot(path=os.path.join(OUT, 'live-L3-rot.png'))
        close_modals(pg, 3)
        # 자동 로테이션
        pg.evaluate("() => DS.game.v198.setCondAll(30)")
        pg.wait_for_timeout(300)
        pg.evaluate("() => { const b = document.querySelector('[data-tab=\"home\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(700)
        b2 = state(pg)
        pg.evaluate("() => { const b = document.querySelector('[data-act=\"autorot\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(400)
        pg.evaluate("() => { const b = document.querySelector('[data-act=\"kickoff\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(800)
        if pg.evaluate("() => !!document.querySelector('#modal.on[data-lowxi=\"1\"]')"):
            pg.evaluate("() => { const b = document.querySelector('#modal.on [data-act=\"lowxigo\"]'); if (b) b.click(); }")
            pg.wait_for_timeout(1500)
        a2 = state(pg)
        ck(b2['squad'] == a2['squad'] == 18, 'L3 자동 로테이션 18===18', '%s→%s' % (b2['squad'], a2['squad']))
        ck(b2['wage'] == a2['wage'], 'L3 자동 로테이션 주급 변동 0', '%s→%s' % (b2['wage'], a2['wage']))
        ck(a2['guard'] == 0, 'L3 가드 발동 0', str(a2['guard']))
        pg.screenshot(path=os.path.join(OUT, 'live-L3-autorot.png'))
        ck(not ERRS and not HERR, 'L2 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
        ctx.close()

        # L4 상대 정보
        ERRS.clear(); HERR.clear()
        seen = []
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                             storage_state=STATE_2R, service_workers='allow')
        pg = ctx.new_page(); wire(pg)
        for _ in range(2):
            boot_live(pg)
            o = pg.evaluate("() => DS.game.v198.opp()")
            seen.append(o)
        o = seen[-1]
        ck(o['formation'] in o['heroVS'] and o['formation'] in o['cardForm'] and o['formation'] in o['detailHead'],
           'L4 로비 VS·카드·상세 포메이션 일치', '%s | %s | %s' % (o['heroVS'], o['cardForm'][:20], o['detailHead'][:28]))
        ck(('OVR %s' % (o['ace'] or {}).get('ovr')) in o['cardAce'], 'L4 에이스 OVR 일치', o['cardAce'][:40])
        ck(o['awayHasMyCond'] == 0, 'L4 상대 카드에 내 컨디션 문구 0', str(o['awayHasMyCond']))
        ck(len({(x['formation'], (x['ace'] or {}).get('ovr')) for x in seen}) == 1, 'L4 새로고침 2회 동일', safe([(x['formation'], (x['ace'] or {}).get('ovr')) for x in seen]))
        pg.screenshot(path=os.path.join(OUT, 'live-L4-opp.png'))
        ck(not ERRS and not HERR, 'L4 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
        ctx.close()

        # L5 S매치 카드
        ERRS.clear(); HERR.clear()
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                             storage_state=STATE_2R, service_workers='allow')
        pg = ctx.new_page(); wire(pg)
        boot_live(pg)
        sm = pg.evaluate("() => DS.game.v198.smatch()")
        ck(all(x['reward'] >= 800 for x in sm['list']) and sm['floor'] == 1020, 'L5 S매치 표기 ≥ 이용권 800', safe(sm['list']))
        pg.evaluate("() => { const b = document.querySelector('[data-tab=\"smatch\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(900)
        pg.evaluate("() => { const b = document.querySelector('#screen-smatch [data-hub=\"smatch:stadium\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(800)
        txt = pg.evaluate("() => { const m = document.querySelector('#modal.on'); return m ? m.innerText.replace(/\\n/g, ' ') : ''; }")
        ck('1:0' in txt and str(sm['list'][0]['reward']) in txt.replace(',', ''), 'L5 카드 표기 = 계산액 · 1:0 기준', txt[:90])
        pg.screenshot(path=os.path.join(OUT, 'live-L5-smatch.png'))
        ck(not ERRS and not HERR, 'L5 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
        ctx.close()
        br.close()

    # L6 md5 — 라이브(캐시 우회 쿼리) vs 로컬
    files = ['index.html', 'sw.js', 'js/game.js', 'css/v198.css', 'js/i18n/v198-tags.js']
    bad = []
    for f in files:
        try:
            req = urllib.request.Request(LIVE + f + '?cb=' + str(os.getpid()), headers={'User-Agent': 'ds-v198-live'})
            live = urllib.request.urlopen(req, timeout=30).read()
            loc = open(os.path.join(REPO, f), 'rb').read()
            ok = md5(live) == md5(loc)
            print('   md5', f, md5(live), md5(loc), 'OK' if ok else 'DIFF', flush=True)
            if not ok:
                bad.append('%s %s/%s' % (f, md5(live), md5(loc)))
        except Exception as e:
            bad.append('%s %s' % (f, e))
    ck(not bad, 'L6 라이브 md5 = 로컬', '; '.join(bad)[:200] or '0')

    print('\n===== v198 라이브 검증: PASS %d / FAIL %d =====' % (len(PASS), len(FAIL)), flush=True)
    for f in FAIL:
        print('  FAIL', f, flush=True)
    return 0 if not FAIL else 1


if __name__ == '__main__':
    sys.exit(main())
