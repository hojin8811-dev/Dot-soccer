#!/usr/bin/env python3
"""v208 라이브 실경기 — 배포된 사이트에서 844×390 리그 1라운드를 유저 버튼만으로 끝까지.

  python3 scripts/v208_live_match.py
"""
import os, json
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

OUT = os.environ.get('OUT', '/workspace/downloads/v208-live')
STATE = os.environ.get('STATE', '/workspace/downloads/v189/state-2r.json')
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/'
PASS, FAIL = [], []


def ck(ok, name, detail=''):
    (PASS if ok else FAIL).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(detail) if detail != '' else ''), flush=True)


def click(pg, sel):
    return pg.evaluate("""(s) => { const b = document.querySelector(s); if (!b) { return false; }
      const r = b.getBoundingClientRect();
      b.dispatchEvent(new MouseEvent('click', {bubbles: true, clientX: r.x + r.width/2, clientY: r.y + r.height/2}));
      return true; }""", sel)


def main():
    errs, herr = [], []
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--no-sandbox'])
        # dpr 1 — dpr2 헤드리스에서 프레임이 멈추는 현상(v198·v207 기록)
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=1,
                             storage_state=STATE if os.path.exists(STATE) else None, service_workers='block')
        pg = ctx.new_page()
        pg.on('console', lambda m: errs.append('console.' + m.type + ': ' + m.text[:160]) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:160]))
        pg.on('response', lambda r: herr.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None)

        pg.goto(BASE + 'index.html?v=208&b=239&noopening=1&lang=ko', wait_until='load')
        pg.wait_for_timeout(3000)
        pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
        pg.wait_for_timeout(2200)
        for sel in ('.iad-skip', '#op-skip', '#op-skip2'):
            pg.evaluate("(s) => { const b = document.querySelector(s); if (b) b.click(); }", sel)
            pg.wait_for_timeout(400)
        for _ in range(6):
            if not pg.evaluate("() => !!document.querySelector('#m-sec .st-btn')"):
                break
            pg.evaluate("() => { const b = document.querySelector('#m-sec .st-btn'); if (b) b.click(); }")
            pg.wait_for_timeout(650)
        for _ in range(4):
            if not pg.evaluate("() => !!document.querySelector('#modal.on')"):
                break
            pg.evaluate("""() => { const m = document.querySelector('#modal.on');
              const b = m.querySelector('.x, [data-act="closemodal"], .sheet-foot .btn'); if (b) b.click(); }""")
            pg.wait_for_timeout(500)
        pg.evaluate("""() => { ['#opening','#op','.op-wrap','#iad','.iad-wrap','#title','#screen-title'].forEach(s => {
            document.querySelectorAll(s).forEach(e => e.style.setProperty('display','none','important')); });
          document.querySelectorAll('#modal.on').forEach(m => m.classList.remove('on')); }""")
        pg.wait_for_timeout(400)

        # 관리자 잠금 — 라이브에서도 승부 조작 경로 없음
        adm = pg.evaluate("() => ({on: DS.game.admin.on(), skip: document.querySelectorAll('[data-act=\"adminskip\"], #m-skip').length})")
        ck(adm['on'] is False and adm['skip'] == 0, 'M1 라이브 관리자 OFF · 스킵 버튼 0', json.dumps(adm))

        click(pg, '[data-act="kickoff"]')
        pg.wait_for_timeout(2600)
        ck(pg.evaluate("() => document.body.classList.contains('in-match')"), 'M2 라이브 [킥오프] → 경기 화면')

        def clear_overlays():
            for _ in range(8):
                did = False
                if pg.evaluate("() => !!document.querySelector('#m-overlay [data-act=\"tutnext\"]')"):
                    click(pg, '#m-overlay [data-act="tutnext"]'); did = True
                elif pg.evaluate("() => !!document.querySelector('#m-overlay [data-act=\"advstart\"]')"):
                    click(pg, '#m-overlay [data-act="advstart"]'); did = True
                elif pg.evaluate("() => !!document.querySelector('#m-overlay .sub-panel')"):
                    click(pg, '#m-overlay .sub-panel .x'); did = True
                if not did:
                    return
                pg.wait_for_timeout(500)

        clear_overlays()
        pg.evaluate("() => { const b = document.querySelector('#m-speeds [data-v=\"2\"]'); if (b) b.click(); }")

        got, clock = False, ''
        for _ in range(130):
            pg.wait_for_timeout(1400)
            st = pg.evaluate("""() => ({ running: !!(DS.Match && DS.Match.running),
              clock: (document.getElementById('m-clock') || {}).innerText || '',
              report: !!document.querySelector('#modal[data-report="1"]') })""")
            clock = st['clock']
            if st['report']:
                got = True
                break
            clear_overlays()
            if not st['running'] and not pg.evaluate("() => !!document.querySelector('#m-overlay.on')"):
                pg.wait_for_timeout(1500)
                if pg.evaluate("() => !!document.querySelector('#modal[data-report=\"1\"]')"):
                    got = True
                break
        ck(got, 'M3 라이브 리그 1라운드 완주 → 결과서', clock)

        rep = pg.evaluate("""() => { const m = document.querySelector('#modal[data-report="1"]');
          if (!m) { return null; } const t = (m.innerText || '').replace(/\\s+/g, ' ');
          return { x: !!m.querySelector('.x'), score: (t.match(/(\\d+)\\s*:\\s*(\\d+)/) || [])[0] || '',
            head: t.slice(0, 90), internal: /테스트|관리자|개발자/.test(t) }; }""")
        ck(rep and rep['x'], 'M4 라이브 결과서 · 닫기 ✕ 존재', json.dumps(rep, ensure_ascii=False)[:160])
        ck(rep and not rep['internal'], 'M5 라이브 결과서에 테스트/관리자 문구 0', json.dumps(rep['internal'] if rep else None))
        if rep:
            pg.screenshot(path=os.path.join(OUT, 'v208-M1-live-report.png'))
            hit = pg.evaluate("""() => { const m = document.querySelector('#modal[data-report="1"]');
              const b = m.querySelector('.x'); if (!b) { return 'no-x'; }
              const r = b.getBoundingClientRect();
              const el = document.elementFromPoint(r.x + r.width/2, r.y + r.height/2);
              const ok = !!(el && (el === b || b.contains(el)));
              b.dispatchEvent(new MouseEvent('click', {bubbles: true, clientX: r.x + r.width/2, clientY: r.y + r.height/2}));
              return ok; }""")
            pg.wait_for_timeout(700)
            ck(hit is True and pg.evaluate("() => !document.querySelector('#modal[data-report=\"1\"]')"),
               'M6 라이브 결과서 [✕] 실클릭 닫힘', hit)
        ck(not errs and not herr, 'M7 라이브 실경기 콘솔 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')
        pg.screenshot(path=os.path.join(OUT, 'v208-M2-live-after-match.png'))
        ctx.close()
        br.close()


main()
print('\n=== v208 live match %d PASS / %d FAIL ===' % (len(PASS), len(FAIL)), flush=True)
if FAIL:
    for f in FAIL:
        print('  FAIL', f, flush=True)
