#!/usr/bin/env python3
"""v210 탐침 — B1(원클릭 로테이션) · 컨디션 거동 실측."""
import os, sys, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = '/workspace/ds-v210-work'
PORT = 9921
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

state = r"""() => { const S = DS.game.state(); const by = {}; S.squad.forEach(p => by[p.id] = p);
  return { cond: S.condition, money: S.money, round: S.round, autorot: S.autoRotate,
    xi: S.lineup.map(id => { const p = by[id]; return p ? (p.name + ':' + p.pos + ':' + p.cond) : '?'; }),
    bench: (S.bench || []).map(id => { const p = by[id]; return p ? (p.name + ':' + p.pos + ':' + p.cond) : '?'; }),
    toast: (document.getElementById('toast') || {}).innerText || '',
    modal: (document.querySelector('#modal.on') ? (document.querySelector('#modal.on').getAttribute('data-lowxi') || document.querySelector('#modal.on').getAttribute('data-act') || document.querySelector('#modal.on').className) : ''),
  }; }"""

with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--no-sandbox'])
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=1, service_workers='block')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console.' + m.type + ': ' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:300]))
    pg.goto(BASE + 'index.html' + Q, wait_until='load')
    pg.wait_for_timeout(1500)
    pg.evaluate(CLEAN)
    pg.wait_for_timeout(300)
    print('initial', json.dumps(pg.evaluate(state), ensure_ascii=False))

    # 선발 전원 45, 벤치 100
    pg.evaluate("""() => { const S = DS.game.state(); const by = {}; S.squad.forEach(p => by[p.id] = p);
      S.lineup.forEach(id => { by[id].cond = 45; });
      (S.bench || []).forEach(id => { by[id].cond = 100; });
      DS.game.syncTeamCond ? DS.game.syncTeamCond() : null; DS.game.save(); DS.game.renderAll(); }""")
    pg.wait_for_timeout(200)
    print('set45', json.dumps(pg.evaluate(state), ensure_ascii=False))
    # 로비 배지
    badge = pg.evaluate("() => { const b = document.querySelector('#screen-home .lb-lowxi'); return b ? (b.innerText + ' | ' + b.getAttribute('data-act')) : null; }")
    print('badge', badge)
    pg.evaluate("() => { const b = document.querySelector('#screen-home .lb-lowxi'); if (b) b.click(); }")
    pg.wait_for_timeout(400)
    print('after badge click modal=', pg.evaluate("() => { const m = document.querySelector('#modal.on'); return m ? (m.getAttribute('data-lowxi') + ' | ' + (m.innerText||'').replace(/\\s+/g,' ').slice(0,260)) : null; }"))
    # lowxirot 버튼 실측
    info = pg.evaluate("""() => { const m = document.querySelector('#modal.on'); if (!m) return null;
      const b = m.querySelector('[data-act="lowxirot"]'); if (!b) return { no: true };
      const r = b.getBoundingClientRect(); const el = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2);
      return { text: b.innerText, dis: !!b.disabled, rect: [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)],
        hit: !!(el && (el === b || b.contains(el))), hitTag: el ? (el.tagName + '.' + el.className) : '' }; }""")
    print('lowxirot btn', json.dumps(info, ensure_ascii=False))
    if info and not info.get('no'):
        pg.evaluate("""() => { const b = document.querySelector('#modal.on [data-act="lowxirot"]'); b.click(); }""")
        pg.wait_for_timeout(500)
        print('after lowxirot', json.dumps(pg.evaluate(state), ensure_ascii=False))
        print('errs', errs[:5])

    # condrotate 경로: 컨디션 게이트 시트 열고
    pg.evaluate("() => { try { DS.game.closeModal(); } catch(e) {} }")
    pg.evaluate("""() => { const S = DS.game.state(); const by = {}; S.squad.forEach(p => by[p.id] = p);
      S.lineup.forEach(id => { by[id].cond = 45; });
      (S.bench || []).forEach(id => { by[id].cond = 100; });
      DS.game.save(); DS.game.renderAll(); }""")
    pg.evaluate("() => { try { DS.game.act('condgo'); } catch(e) {} }")
    pg.evaluate("() => { try { DS.game.openCondModal ? DS.game.openCondModal('league') : null; } catch (e) {} }")
    pg.wait_for_timeout(300)
    print('cond modal', pg.evaluate("() => { const m = document.querySelector('#modal.on'); return m ? (m.className + ' | ' + (m.innerText||'').replace(/\\s+/g,' ').slice(0,160)) : null; }"))
    pg.evaluate("() => { const b = document.querySelector('#modal.on [data-act=\"condrotate\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(500)
    print('after condrotate', json.dumps(pg.evaluate(state), ensure_ascii=False))
    print('errs2', errs[:5])
    ctx.close(); br.close()
