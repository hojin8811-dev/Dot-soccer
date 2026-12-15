#!/usr/bin/env python3
"""승급 블록 i18n 탐침 — en 모드에서 결산 시트 승급 블록이 어떻게 렌더되는지,
사전 병합(runtime)으로 DOM 번역이 되는지 확인한다."""
import os, sys, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 9675
BASE = 'http://127.0.0.1:%d/' % PORT


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()

with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--disable-dev-shm-usage'])
    pg = br.new_page(viewport={'width': 844, 'height': 390})
    pg.on('pageerror', lambda e: print('ERR', str(e)[:200]))
    pg.goto(BASE + 'index.html?admin=1&v=180&b=211', wait_until='load')
    pg.wait_for_timeout(1800)
    # 언어 en
    try:
        pg.click('.ia-btn', timeout=4000); pg.wait_for_timeout(400)
        pg.click('[data-ialang="en"]', timeout=2500); pg.wait_for_timeout(800)
    except Exception as e:
        print('lang err', str(e)[:120])
    print('lang', pg.evaluate("()=>DS.I18N.lang"))
    # 승급이 난 결산 상태를 만든다(실제 렌더 경로를 그대로 태운다)
    out = pg.evaluate("""() => {
      const S = DS.game.state();
      S.seasonOver = true;
      S.seasonReview = S.seasonReview || {};
      const rv = S.seasonReview;
      rv.division = 2; rv.rank = 2; rv.pts = 70; rv.outcome = '승격';
      rv.awSeen = 1; rv.playoff = rv.playoff || []; rv.promoted = rv.promoted || [];
      rv.relegated = rv.relegated || []; rv.board = rv.board || []; rv.awards = rv.awards || [];
      rv.champion2 = 'Rival FC'; rv.champion1 = 'City FC'; rv.playoffWinner = 'Rival FC';
      rv.prize = 2000; rv.runnerPrize = 0; rv.rank = 2;
      rv.promo = { pending: true, to: 'eun', name: 'Kim Coach', fromName: '동', toName: '은',
                   why: '2부 승격 플레이오프 승리', cost: 12000 };
      DS.game.save && DS.game.save();
      try { DS.game.act('seasonreview'); } catch (e) { return 'act err ' + e.message; }
      return 'ok';
    }""")
    print('open', out)
    pg.wait_for_timeout(1500)
    t1 = pg.evaluate("()=>{const m=document.getElementById('modal'); return m?m.innerText.replace(/\\s+/g,' '):'';}")
    print('BEFORE:', t1[:900])
    # 사전을 런타임 병합한 뒤 다시 그리면 DOM 번역이 되는지
    pg.evaluate("""() => {
      DS.I18N.merge('en', {
        '승급 계약': 'Promotion contract',
        '감독실에서 체결': 'Sign it in the manager office',
        '전용 오라': 'Signature aura',
        '동': 'Bronze', '은': 'Silver', '금': 'Gold',
        '감독 승급': 'Manager promotion',
        '🎖 감독 승급': '🎖 Manager promotion',
        '승급 자격': 'Promotion eligible',
        '🎫 감독 승급 자격': '🎫 Eligible for promotion'
      });
      DS.game.closeModal && DS.game.closeModal();
      DS.game.act('seasonreview');
    }""")
    pg.wait_for_timeout(1500)
    t2 = pg.evaluate("()=>{const m=document.getElementById('modal'); return m?m.innerText.replace(/\\s+/g,' '):'';}")
    print('AFTER:', t2[:900])
    print('misses', pg.evaluate("()=>Object.keys(DS.I18N.misses||{}).slice(0,20)"))
    br.close()
