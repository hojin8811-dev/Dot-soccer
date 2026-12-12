#!/usr/bin/env python3
"""v151c 실기 캡처 — 2골 차 승리 결과서의 수석코치 한 줄(두 골 차 문구)을 실제 경기로 확인."""
import os, sys, json
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v151c_check as C  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

OUT = '/workspace/downloads/v151c'
rows = []

with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
    pg = br.new_page(viewport={'width': 844, 'height': 390})
    C.hook(pg)
    C.to_lobby(pg, 'shot')
    C.close_overlays(pg)
    pg.evaluate("() => DS.game.admin.set(true)")
    hit = False
    for n in range(10):
        pg.evaluate("() => DS.game.admin.skip()")
        got = False
        for _ in range(40):
            pg.wait_for_timeout(900)
            if pg.evaluate("() => { const m = document.getElementById('modal'); return !!(m && m.getAttribute('data-report') === '1'); }"):
                got = True
                break
            C.click_text(pg, ['계속하기', '계속', '확인', '건너뛰기'])
        if not got:
            print('no report', n, flush=True)
            break
        info = pg.evaluate("""() => {
          const m = document.getElementById('modal');
          const sc = m.querySelector('.rs-score');
          const drip = m.querySelector('.cr1-drip');
          const cr1 = m.querySelector('.cr1');
          return { score: sc ? sc.innerText.replace(/\\s+/g, '') : '',
                   drip: drip ? drip.innerText : '', hasCr1: !!cr1,
                   head: (m.querySelector('.cr1-tx') || {}).innerText || '' };
        }""")
        rows.append(info)
        print(n, json.dumps(info, ensure_ascii=False), flush=True)
        if not hit and info['drip']:
            C.shot(pg, 'v151c-1%d-report-%s' % (n, info['score'].replace(':', '-')))
            if '두 골 차' in info['drip']:
                pg.evaluate("() => { const e = document.querySelector('#modal .cr1'); if (e) { e.scrollIntoView({ block: 'center' }); } }")
                pg.wait_for_timeout(400)
                el = pg.query_selector('#modal .cr1')
                if el:
                    el.screenshot(path=os.path.join(OUT, 'v151c-10-coach-2goals.png'))
                hit = True
                C.shot(pg, 'v151c-11-report-2goals-top')
                print('HIT two-goal win — screenshot saved', flush=True)
        C.click_text(pg, ['확인', '닫기 ✕', '닫기'])
        pg.wait_for_timeout(1500)
        C.close_overlays(pg, 4)
        pg.wait_for_timeout(600)
    print('scores:', [r['score'] + ' ' + r['drip'][:12] for r in rows], flush=True)
    br.close()
