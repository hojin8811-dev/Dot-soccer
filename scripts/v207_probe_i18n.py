import os, sys, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 9895
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT

def boot(pg, q):
    pg.goto(BASE + 'index.html' + q, wait_until='load'); pg.wait_for_timeout(1400)
    pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }"); pg.wait_for_timeout(1500)
    for sel in ('.iad-skip', '#op-skip', '#op-skip2'):
        pg.evaluate("(s) => { const b = document.querySelector(s); if (b) b.click(); }", sel); pg.wait_for_timeout(280)
    for _ in range(5):
        if not pg.evaluate("() => !!document.querySelector('#m-sec .st-btn')"): break
        pg.evaluate("() => { const b = document.querySelector('#m-sec .st-btn'); if (b) b.click(); }"); pg.wait_for_timeout(500)
    pg.evaluate("""() => { ['#opening','#op','.op-wrap','#iad','.iad-wrap','#title','#screen-title'].forEach(s => {
        document.querySelectorAll(s).forEach(e => e.style.setProperty('display','none','important')); });
      document.querySelectorAll('#modal.on').forEach(m => m.classList.remove('on')); }""")
    pg.wait_for_timeout(300)

with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--no-sandbox'])
    for lang in ('en', 'ja', 'vi'):
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, service_workers='block')
        pg = ctx.new_page()
        boot(pg, '?v=207&b=238&noopening=1&lang=' + lang)
        pg.evaluate("() => DS.game.v207.couponSheet()")
        pg.wait_for_timeout(600)
        lead = pg.evaluate("() => { const m = document.querySelector('#modal.on'); return { lead: (m.querySelector('.cpn-lead')||{}).innerText, foot: (m.querySelector('.cpn-foot')||{}).innerText, body: m.innerText.slice(0,200).replace(/\\n/g,' | ') }; }")
        print(lang, 'COUPON', json.dumps(lead, ensure_ascii=False))
        pg.evaluate("() => { const b = document.querySelector('#modal.on .sheet-head .x'); if (b) b.click(); }")
        pg.wait_for_timeout(300)
        # 비서실 → 김다정·차유나 줄
        r = pg.evaluate("""() => { DS.game.openSecretary ? DS.game.openSecretary() : null; return null; }""")
        sec = pg.evaluate("""() => { try { DS.game.iap && DS.game.iap.secSheet && DS.game.iap.secSheet(); } catch(e) {}
          const lines = (DS.V107 && DS.V107.secLines) ? { sp11: DS.V107.secLines('sp_11').map(x=>x.label), sp12: DS.V107.secLines('sp_12').map(x=>x.label) } : null;
          const t = lines ? { sp11: lines.sp11.map(x=>DS.I18N.t(x)), sp12: lines.sp12.map(x=>DS.I18N.t(x)) } : null;
          return t; }""")
        print(lang, 'SEC', json.dumps(sec, ensure_ascii=False))
        sk = pg.evaluate("""() => ({ basic: DS.I18N.t('기본 지급 — 은은한 흰 스파크'), gold: DS.I18N.t('금빛 스파크가 골망을 수놓는다'),
           note: DS.I18N.t('체험권 · S{n} 종료까지', { n: 3 }), pass: DS.I18N.t('황금 불꽃 {n}시즌 체험권', { n: 1 }),
           end: DS.I18N.t('🎆 {n} 체험권이 끝나 기본 폭죽으로 돌아왔습니다', { n: '황금 불꽃' }) })""")
        print(lang, 'SKIN', json.dumps(sk, ensure_ascii=False))
        ctx.close()
    br.close()
