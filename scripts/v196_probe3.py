#!/usr/bin/env python3
"""v196 탐침 3 — 하프타임 추천서/팀토크 + 결과서 문구(로마자·xG) 덤프. 844×390.

  python3 scripts/v196_probe3.py [lang]
"""
import os, sys, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9793'))
OUT = os.environ.get('OUT', '/workspace/downloads/v196-probe')
Q = '?v=195&b=226'
os.makedirs(OUT, exist_ok=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT


def safe(o):
    return json.dumps(o, ensure_ascii=True)


def run(lang):
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--disable-dev-shm-usage'])
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                             storage_state='/workspace/downloads/v189/state-2r.json', service_workers='block')
        pg = ctx.new_page()
        errs = []
        pg.on('console', lambda m: errs.append(m.text[:160]) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
        pg.goto(BASE + 'index.html' + Q + '&lang=' + lang + '&unlock=1', wait_until='load')
        pg.wait_for_timeout(1300)
        pg.evaluate("() => { const b=document.querySelector('#title-start'); if(b) b.click(); }")
        pg.wait_for_timeout(1200)
        pg.evaluate("() => { const b=document.querySelector('[data-act=\"kickoff\"]'); if(b) b.click(); }")
        pg.wait_for_timeout(900)
        if pg.evaluate("() => !!document.querySelector('#modal.on[data-lowxi=\"1\"]')"):
            pg.evaluate("() => { const b=document.querySelector('#modal.on [data-act=\"lowxigo\"]'); if(b) b.click(); }")
            pg.wait_for_timeout(1000)
        for _ in range(8):
            pg.wait_for_timeout(200)
            pg.evaluate("() => { const b=document.querySelector('[data-act=\"tutskip\"]'); if(b) b.click(); }")
            pg.evaluate("() => { const b=document.querySelector('[data-act=\"closemodal\"]'); if(b && document.querySelector('#modal.on')) b.click(); }")
        # 카드 1장 + 터치라인 지시 1회(전술 개입 재료)
        pg.evaluate("() => { try { DS.Match.qaCard(DS.Match.handState ? DS.Match.handState().hand[0].key : 'atk'); } catch(e) {} }")
        pg.evaluate("() => { try { DS.Match.setTouch('line', 'high'); } catch(e) {} }")
        pg.evaluate("() => { try { DS.Match.setSpeed(4); } catch (e) {} }")
        seen = {}
        for i in range(120):
            pg.wait_for_timeout(400)
            pg.evaluate("() => { const t = document.querySelector('[data-act=\"tutskip\"]'); if (t) t.click(); }")
            ov = pg.evaluate("""() => { const o = document.querySelector('#m-overlay.on');
              return o ? { adv: !!o.querySelector('.adv-panel'), sub: !!o.querySelector('.sub-head'),
                txt: (o.innerText || '').replace(/\\n/g, ' | ').slice(0, 900) } : null; }""")
            if ov and 'half' not in seen:
                seen['half'] = ov
                pg.screenshot(path=os.path.join(OUT, 'P3-halftime-%s.png' % lang))
                # 팀 토크 한마디 선택
                pg.evaluate("() => { const b=document.querySelector('#m-overlay.on [data-act=\"advtalk\"]'); if (b) b.click(); }")
                pg.wait_for_timeout(400)
                seen['talk'] = pg.evaluate("() => { const o=document.querySelector('#m-overlay.on'); return o ? (o.innerText||'').replace(/\\n/g,' | ').slice(0,600) : ''; }")
                pg.screenshot(path=os.path.join(OUT, 'P3-talk-%s.png' % lang))
                pg.evaluate("""() => { const b = document.querySelector('#m-overlay.on [data-act="advclose"]') ||
                  document.querySelector('#m-overlay.on [data-act="advstart"]') || document.querySelector('#m-overlay.on [data-act="subclose"]') ||
                  document.querySelector('#m-overlay.on [data-act="halftime2"]'); if (b) b.click(); }""")
                pg.wait_for_timeout(500)
                pg.evaluate("() => { try { DS.Match.setSpeed(4); } catch (e) {} }")
                continue
            if pg.evaluate("() => !!document.querySelector('#modal.on[data-report=\"1\"]')"):
                break
        print('[%s] 하프타임' % lang, safe(seen.get('half', {}).get('txt', ''))[:900], flush=True)
        print('[%s] 토크 선택 후' % lang, safe(seen.get('talk', ''))[:500], flush=True)
        pg.screenshot(path=os.path.join(OUT, 'P3-result-%s.png' % lang))
        rep = pg.evaluate("""() => { const m = document.querySelector('#modal.on[data-report="1"]');
          return { open: !!m, txt: m ? (m.innerText || '').replace(/\\n/g, ' | ') : '' }; }""")
        print('[%s] 결과서' % lang, safe(rep['txt'])[:1400], flush=True)
        print('[%s] 엔진 res' % lang, safe(pg.evaluate("""() => { const S = DS.game.state();
          const lr = S.lastResult || {}; return { xg: lr.xg, cards: lr.cards, v196: lr.v196 || null,
            v106: (DS.Match.secState ? 'yes' : 'no') }; }""")), flush=True)
        print('[%s] 콘솔' % lang, errs[:4], flush=True)
        ctx.close()
        br.close()


if __name__ == '__main__':
    run(sys.argv[1] if len(sys.argv) > 1 else 'en')
