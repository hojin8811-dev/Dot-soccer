#!/usr/bin/env python3
"""v210 탐침 D — 해금 1컷 보류 · 1 player 단수 · i18n 503 가드 · B4 시즌 종료."""
import os, sys, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = '/workspace/ds-v210-work'
PORT = 9924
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

with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--no-sandbox'])
    # ── 1) 해금 1컷 보류 + i18n 단수 + 기타
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=1, service_workers='block')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console.' + m.type + ': ' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:300]))
    pg.goto(BASE + 'index.html' + Q, wait_until='load')
    pg.wait_for_timeout(1400)
    pg.evaluate(CLEAN)
    pg.wait_for_timeout(300)

    # 해금 1컷: 1R 완료 상태(round=1 → 2R 해금 대기)로 만들고, 경기 중 가정
    r = pg.evaluate("""() => { const S = DS.game.state(); S.round = 1; S.onboard.stage = 2; S.onboard.cut = 1;
      DS.game.save(); DS.game.renderAll();
      document.body.classList.add('in-match');
      const a = DS.game.v210.cutTry();   // 경기 중 호출 → 보류되어야 함
      const g1 = DS.game.v210.gate();
      return { opened: a, deferred: g1.cutDeferred, cutPending: g1.cutPending, msecOn: document.getElementById('m-sec').classList.contains('on') }; }""")
    print('cut during match:', r)
    pg.wait_for_timeout(500)
    print('  after 0.5s msec on?', pg.evaluate("() => document.getElementById('m-sec').classList.contains('on')"))
    # 로비 복귀 → renderHome → 1컷 떠야 함
    r2 = pg.evaluate("""() => { document.body.classList.remove('in-match');
      DS.game.renderAll();  // renderHome 포함
      return { deferred: DS.game.v210.gate().cutDeferred }; }""")
    pg.wait_for_timeout(900)
    r3 = pg.evaluate("""() => { const m = document.getElementById('m-sec');
      return { on: m.classList.contains('on'), txt: (m.innerText||'').replace(/\\s+/g,' ').slice(0, 60), cut: DS.game.state().onboard.cut,
        deferred: DS.game.v210.gate().cutDeferred }; }""")
    print('after lobby return:', r2, r3)
    pg.screenshot(path='/workspace/ds-v210-work/probe-cut-lobby.png')
    # 확인 버튼
    pg.evaluate("() => { const b = document.querySelector('#m-sec [data-act=\"onboardcutok\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(700)
    print('after cut ok:', pg.evaluate("() => ({ msec: document.getElementById('m-sec').classList.contains('on'), cut: DS.game.state().onboard.cut })"))

    # 영문 1 player
    en = pg.evaluate("""() => { try { DS.I18N.setLang('en'); return DS.I18N.t('지친 선수 1명'); } catch (e) { return 'ERR ' + e; } }""")
    en11 = pg.evaluate("""() => { try { return DS.I18N.t('지친 선수 11명'); } catch (e) { return 'ERR ' + e; } }""")
    print('i18n en singular:', en, '| plural:', en11)
    pg.evaluate("() => { DS.I18N.setLang('ko'); }")

    # 백과사전 문구 · cfg
    print('book income:', pg.evaluate("() => DS.game.v204.bookIncome()"))
    print('cfg:', json.dumps(pg.evaluate("() => DS.game.v210.cfg()"), ensure_ascii=False))
    print('errs', errs[:5])
    ctx.close()

    # ── 2) i18n.js 503 가드 — i18n.js 요청만 중단
    ctx2 = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=1, service_workers='block')
    pg2 = ctx2.new_page()
    errs2 = []
    pg2.on('console', lambda m: errs2.append('console.' + m.type + ': ' + m.text[:150]) if m.type == 'error' else None)
    pg2.on('pageerror', lambda e: errs2.append('pageerror: ' + str(e)[:200]))
    pg2.route('**/js/i18n.js*', lambda route: route.fulfill(status=503, body=''))
    pg2.goto(BASE + 'index.html' + Q, wait_until='load')
    pg2.wait_for_timeout(2200)
    st = pg2.evaluate("""() => ({ game: !!(window.DS && DS.game && DS.game.state && DS.game.state()), i18n: !!(window.DS && DS.I18N),
      guard: getComputedStyle(document.getElementById('ds-boot-guard')).display,
      lobby: !!document.querySelector('#screen-home'), hasKick: !!document.querySelector('[data-act="kickoff"], .lb-kickbtn') })""")
    print('i18n 503 →', st)
    # 킥오프가 실제로 먹히는지
    pg2.evaluate("() => { const S = DS.game.state(); S.tut.done = true; S.guide = { done: {}, open: false, hidden: true }; S.totals.matches = 3; DS.game.save(); DS.game.renderAll(); }")
    pg2.evaluate("() => { const b = document.querySelector('[data-act=\"kickoff\"]'); if (b) b.click(); }")
    pg2.wait_for_timeout(600)
    print('  kickoff in-match?', pg2.evaluate("() => document.body.classList.contains('in-match') || !!document.querySelector('#modal.on')"))
    print('  errs2', errs2[:5])
    ctx2.close()

    # ── 3) game.js가 아예 안 실리면(중요 스크립트 실패) → 가드 표시?
    ctx3 = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=1, service_workers='block')
    pg3 = ctx3.new_page()
    reloads = []
    pg3.on('framenavigated', lambda f: reloads.append(f.url))
    pg3.route('**/js/game.js*', lambda route: route.fulfill(status=503, body=''))
    pg3.goto(BASE + 'index.html' + Q, wait_until='load')
    pg3.wait_for_timeout(2600)
    st3 = pg3.evaluate("""() => ({ guard: getComputedStyle(document.getElementById('ds-boot-guard')).display,
      txt: (document.getElementById('ds-boot-guard').innerText||'').replace(/\\s+/g,' ').slice(0,60) })""")
    print('game.js 503 →', st3, 'navigations', len(reloads))
    ctx3.close()
    br.close()
