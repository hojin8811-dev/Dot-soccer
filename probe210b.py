#!/usr/bin/env python3
"""v210 탐침 B4 — 시즌 종료·다음 시즌 진입 경로 실측 (퀵심)."""
import os, sys, json, functools, http.server, socketserver, threading, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = '/workspace/ds-v210-work'
PORT = 9922
Q = '?v=210&b=241&lang=ko&noopening=1&notitle=1'

class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT

CLEAN = r"""() => {
  const m = document.getElementById('m-sec'); if (m) { while (m.firstChild) m.removeChild(m.firstChild); m.className = ''; }
  document.body.classList.remove('sec-open');
  const md = document.getElementById('modal'); if (md) { md.classList.remove('on'); md.innerHTML = ''; }
  document.querySelectorAll('.tut').forEach(e => e.remove());
  localStorage.clear(); DS.game.defaultState();
  const S = DS.game.state(); S.totals.matches = Math.max(3, S.totals.matches || 0);
  S.tut = { done: true, step: 0, runs: 1 }; S.secretary.tut.done = true; S.secretary.found = true;
  S.guide = { done: {}, open: false, hidden: true };
  DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
}"""

ST = r"""() => { const S = DS.game.state();
  const m = document.querySelector('#modal.on'); const ms = document.querySelector('#m-sec.on');
  return { season: S.season, round: S.round, div: S.division, money: S.money, seasonOver: !!S.seasonOver,
    modal: m ? ((m.getAttribute('data-report') ? 'report' : '') + '|' + (m.className) + '|' + (m.innerText||'').replace(/\s+/g,' ').slice(0,70)) : '',
    msec: ms ? (ms.className + '|' + (ms.innerText||'').replace(/\s+/g,' ').slice(0,50)) : '',
    tab: (document.querySelector('.screen.on')||{}).id || '',
    inmatch: document.body.classList.contains('in-match') }; }"""

def w(pg, ms): pg.wait_for_timeout(ms)

with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--no-sandbox'])
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=1, service_workers='block')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console.' + m.type + ': ' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:300]))
    pg.goto(BASE + 'index.html' + Q, wait_until='load')
    w(pg, 1500)
    pg.evaluate(CLEAN)
    pg.evaluate('''() => { const k='dot-soccer-iap-v1'; let d={v:1,owns:{},ad:{n:0,shown:0,last:-1},log:[],tk:{personality:0},rw:{day:'',gold:0,cond:0,scout:0,skip:0}}; try{ d=JSON.parse(localStorage.getItem(k))||d; }catch(e){} d.owns=d.owns||{}; d.owns.pass_30d={until: Date.now()+86400000*30}; localStorage.setItem(k, JSON.stringify(d)); }''')
    pg.reload(wait_until='load')
    w(pg, 1500)
    pg.evaluate(CLEAN)
    w(pg, 300)
    # 37라운드까지 시뮬 훅으로 채우고, 38R만 퀵심으로 실제 finishMatch 경로
    r = pg.evaluate("""() => { const S = DS.game.state();
      for (let i = 0; i < 37; i++) { try { DS.game.simRound(); } catch (e) { return 'err ' + e; } }
      S.skip = S.skip || {}; S.skip.n = 99; S.skip.day = '';
      if (S.cup) { S.cup.out = true; S.cup.r = 5; S.cup.champion = 'x'; }
      DS.game.save(); DS.game.renderAll();
      return { round: S.round, seasonOver: S.seasonOver, skip: S.skip };
    }""")
    print('setup', r)
    # quicksim 버튼이 있는지
    print('quick btn', pg.evaluate("() => { const b = document.querySelector('[data-act=\"quicksim\"]'); return b ? (b.innerText||'').replace(/\\s+/g,' ').trim() : null; }"))
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"quicksim\"]'); if (b) b.click(); }")
    w(pg, 2500)
    print('after quicksim', json.dumps(pg.evaluate(ST), ensure_ascii=False))
    pg.screenshot(path='/workspace/ds-v210-work/probe-b4-1.png')
    # 1) 결과서 닫기 ✕
    pg.evaluate("() => { const b = document.querySelector('#modal.on[data-report=\"1\"] .x'); if (b) b.click(); }")
    w(pg, 600)
    print('after result ✕', json.dumps(pg.evaluate(ST), ensure_ascii=False))
    pg.screenshot(path='/workspace/ds-v210-work/probe-b4-2.png')
    # 2) 시상식 ✕ (결산 보기 대신 닫기)
    pg.evaluate("() => { const b = document.querySelector('#modal.on .x'); if (b) b.click(); }")
    w(pg, 700)
    print('after award ✕', json.dumps(pg.evaluate(ST), ensure_ascii=False))
    pg.screenshot(path='/workspace/ds-v210-work/probe-b4-3.png')
    # 3) 로비의 새 시즌 시작 버튼
    print('lobby hero btn', pg.evaluate("() => { const b = document.querySelector('#screen-home .lb-kickbtn'); return b ? b.getAttribute('data-act') + '|' + b.innerText : null; }"))
    pg.evaluate("() => { const b = document.querySelector('#screen-home .lb-kickbtn'); if (b) b.click(); }")
    w(pg, 1500)
    print('after newseason', json.dumps(pg.evaluate(ST), ensure_ascii=False))
    pg.screenshot(path='/workspace/ds-v210-work/probe-b4-4.png')
    # 닫을 수 있는 모달 정리
    for k in range(8):
        d = pg.evaluate("""() => { const m = document.querySelector('#modal.on'); const ms = document.querySelector('#m-sec.on');
          if (ms) { const b = ms.querySelector('[data-act]'); if (b) { const a = b.getAttribute('data-act'); b.click(); return 'msec:' + a; } }
          if (!m) return '';
          const c = m.querySelector('[data-act="closemodal"], [data-act="ygrad"][data-k="keep"], [data-act="ok"], [data-act="retireno"], [data-act="sectnext"]');
          if (c) { const a = c.getAttribute('data-act'); c.click(); return a; } return 'none:' + (m.innerText||'').slice(0,50); }""")
        print('  close', k, d)
        w(pg, 700)
        if not d: break
    print('final', json.dumps(pg.evaluate(ST), ensure_ascii=False))
    print('errs', errs[:6])
    ctx.close(); br.close()
