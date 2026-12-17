#!/usr/bin/env python3
"""v207 프로브 — 로테이션 · 모달 z · 추천 전술 · 폭죽 · 쿠폰."""
import os, sys, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9891'))
Q = '?v=207&b=238&noopening=1&lang=ko'
STATE = '/workspace/downloads/v189/state-2r.json'


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT


def boot(pg):
    pg.goto(BASE + 'index.html' + Q, wait_until='load')
    pg.wait_for_timeout(1500)
    pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
    pg.wait_for_timeout(1600)
    for sel in ('.iad-skip', '#op-skip', '#op-skip2'):
        pg.evaluate("(s) => { const b = document.querySelector(s); if (b) b.click(); }", sel)
        pg.wait_for_timeout(300)
    for _ in range(5):
        if not pg.evaluate("() => !!document.querySelector('#m-sec .st-btn')"):
            break
        pg.evaluate("() => { const b = document.querySelector('#m-sec .st-btn'); if (b) b.click(); }")
        pg.wait_for_timeout(600)
    pg.evaluate("""() => { ['#opening','#op','.op-wrap','#iad','.iad-wrap','#title','#screen-title'].forEach(s => {
        document.querySelectorAll(s).forEach(e => e.style.setProperty('display','none','important')); });
      document.querySelectorAll('#modal.on').forEach(m => m.classList.remove('on')); }""")
    pg.wait_for_timeout(300)


def main():
    errs, herr = [], []
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--no-sandbox'])
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                             storage_state=STATE if os.path.exists(STATE) else None, service_workers='block')
        pg = ctx.new_page()
        pg.on('console', lambda m: (errs.append('console.' + m.type + ': ' + m.text[:300]) if m.type == 'error' else None))
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:300]))
        pg.on('response', lambda r: (herr.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None))
        boot(pg)
        st = pg.evaluate("() => { const S = DS.game.state(); return { season: S.season, round: S.round, cond: S.condition, xi: S.lineup.length, bench: S.bench.length, squad: S.squad.length }; }")
        print('STATE', json.dumps(st, ensure_ascii=False))

        # ① 로테이션 — 지친 선발 3명 만들고 회전
        rot = pg.evaluate("""() => { const S = DS.game.state();
          const slots = (DS.FORMATIONS[S.formation]||DS.FORMATIONS['4-4-2']).slots;
          const ids = S.lineup.slice();
          for (let i = 0; i < 3 && i < ids.length; i++) { const p = S.squad.find(q => q.id === ids[i]); if (p) p.cond = 22 + i * 4; }
          (S.bench||[]).forEach((id,i)=>{ const p=S.squad.find(q=>q.id===id); if(p) p.cond = 90 - i; });
          DS.game.renderAll();
          return DS.game.v207.rot(45); }""")
        print('ROT', json.dumps(rot, ensure_ascii=False)[:1200])

        # ② 로테이션 버튼 실클릭 경로 — 컨디션 시트 열고 condrotate
        pg.evaluate("() => { const S = DS.game.state(); S.lineup.forEach((id,i)=>{ const p=S.squad.find(q=>q.id===id); if(p) p.cond = 20 + (i%3)*5; }); DS.game.renderAll(); }")
        pg.wait_for_timeout(200)
        before = pg.evaluate("() => { const S=DS.game.state(); return {cond:S.condition, xi:S.lineup.slice()}; }")
        pg.evaluate("() => DS.game.v207.couponSheet && document.querySelectorAll('#modal.on').forEach(m=>m.classList.remove('on'))")
        pg.evaluate("() => { const b = document.querySelector('[data-act=\\\"condrotate\\\"]'); if (!b) { DS.game.v207 && DS.game.openCondition && DS.game.openCondition(); } }")
        has_btn = pg.evaluate("() => !!document.querySelector('[data-act=\\\"condrotate\\\"]')")
        print('HAS condrotate btn', has_btn)

        # ③ 모달 z 순서 — 결과서를 비서 무대 위에서 열기
        layer = pg.evaluate("""() => { const ov = document.getElementById('m-sec'); ov.classList.add('on');
          const st = ov.querySelector('.sec-stage'); if (st) st.className = 'sec-stage sec--b';
          DS.game.openCoupon ? null : null;
          const m = document.getElementById('modal'); m.className='on';
          m.innerHTML = '<div class="sheet"><div class="sheet-head"><b>경기 결과</b><button class="x" data-act="closemodal">닫기 ✕</button></div><div class="sheet-body">x</div></div>';
          return new Promise(r => setTimeout(() => r(DS.game.v207.layers()), 120)); }""")
        print('LAYERS', json.dumps(layer, ensure_ascii=False))
        pg.wait_for_timeout(200)
        print('LAYERS2', json.dumps(pg.evaluate("() => DS.game.v207.layers()"), ensure_ascii=False))

        # ④ 추천 전술
        tac = pg.evaluate("() => DS.game.v207.tac()")
        print('TAC', json.dumps(tac, ensure_ascii=False)[:800])

        # ⑤ 폭죽 · 쿠폰
        print('FIRE0', json.dumps(pg.evaluate("() => DS.game.v207.fire()"), ensure_ascii=False))
        c1 = pg.evaluate("() => DS.game.v207.coupon('GOLDFIRE1')")
        print('CPN GOLDFIRE1', json.dumps(c1, ensure_ascii=False))
        print('FIRE1', json.dumps(pg.evaluate("() => DS.game.v207.fire()"), ensure_ascii=False))
        c2 = pg.evaluate("() => DS.game.v207.coupon('DRINKPACK3')")
        print('CPN DRINK', json.dumps(c2, ensure_ascii=False))
        c3 = pg.evaluate("() => DS.game.v207.coupon('DRINKPACK3')")
        print('CPN DRINK again', json.dumps(c3, ensure_ascii=False))
        pg.evaluate("() => { const S=DS.game.state(); S.season = S.season + 1; DS.game.renderAll(); }")
        pg.wait_for_timeout(300)
        print('FIRE2 after season', json.dumps(pg.evaluate("() => DS.game.v207.fire()"), ensure_ascii=False))

        print('ERRS', json.dumps(errs[:8], ensure_ascii=False))
        print('HERR', json.dumps(herr[:8], ensure_ascii=False))
        ctx.close()
        br.close()


main()
