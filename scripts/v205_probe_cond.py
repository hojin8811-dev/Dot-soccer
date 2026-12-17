#!/usr/bin/env python3
"""v205 탐침 — 회복(컨디션) 시트 본문 마지막 줄 · 하단 고정 바 관계 실측.

  python3 scripts/v205_probe_cond.py
"""
import os, sys, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9873'))
OUT = os.environ.get('OUT', '/workspace/downloads/v205-probe')
os.makedirs(OUT, exist_ok=True)
STATE = '/workspace/downloads/v189/state-2r.json'
Q = os.environ.get('Q', '?v=205&b=236')
LANGS = (os.environ.get('LANGS') or 'ko').split(',')


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT

MEAS = """() => {
  const m = document.getElementById('modal');
  const sh = m ? m.querySelector('.sheet') : null;
  if (!sh) { return null; }
  const body = sh.querySelector('.sheet-body'), foot = sh.querySelector('.sheet-foot');
  const R = (e) => { const r = e.getBoundingClientRect(); return { top: Math.round(r.top), bottom: Math.round(r.bottom), h: Math.round(r.height), w: Math.round(r.width) }; };
  const leaf = body ? Array.from(body.querySelectorAll('*')).filter(e => e.children.length === 0 && (e.innerText || '').trim()) : [];
  const last = leaf.length ? leaf[leaf.length - 1] : null;
  const csB = body ? getComputedStyle(body) : null;
  const out = {
    modal: R(m), sheet: R(sh), body: R(body), foot: foot ? R(foot) : null,
    modalScroll: { st: m.scrollTop, sh: m.scrollHeight, ch: m.clientHeight },
    sheetScroll: { st: sh.scrollTop, sh: sh.scrollHeight, ch: sh.clientHeight },
    bodyScroll: body ? { st: body.scrollTop, sh: body.scrollHeight, ch: body.clientHeight } : null,
    bodyPad: csB ? { pt: csB.paddingTop, pb: csB.paddingBottom, ov: csB.overflowY } : null,
    bodyKids: body ? body.children.length : 0,
    kids: body ? Array.from(body.querySelectorAll('.condbox > *')).map(e => { const r = e.getBoundingClientRect(); const tx = (e.innerText || '').trim().split(String.fromCharCode(10)).join(' / '); return { c: String(e.className).slice(0, 34) || e.tagName, top: Math.round(r.top), bottom: Math.round(r.bottom), h: Math.round(r.height), t: tx.slice(0, 44) }; }) : null,
    last: last ? Object.assign(R(last), { t: (last.innerText || '').trim().slice(0, 90), cls: String(last.className) }) : null
  };
  if (last && body) {
    const lr = last.getBoundingClientRect(), br = body.getBoundingClientRect();
    out.visInBody = Math.round(Math.min(lr.bottom, br.bottom) - Math.max(lr.top, br.top));
    out.hiddenByBody = Math.round(Math.max(0, lr.bottom - br.bottom));
    if (foot) { const fr = foot.getBoundingClientRect(); out.hiddenByFoot = Math.round(Math.max(0, lr.bottom - fr.top)); }
    const probe = document.elementFromPoint(Math.round(lr.left + Math.min(lr.width, 60) / 2), Math.round(Math.min(lr.bottom - 2, br.bottom - 2)));
    out.hitAtLast = probe ? (probe === last || last.contains(probe) || probe.contains(last)) ? 'last' : (probe.className || probe.tagName) : null;
  }
  return out;
}"""

with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--disable-dev-shm-usage'])
    for lang in LANGS:
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                             storage_state=STATE, service_workers='block')
        pg = ctx.new_page()
        errs = []
        pg.on('console', lambda m: errs.append(m.text[:160]) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:160]))
        pg.goto(BASE + 'index.html' + Q + '&lang=' + lang + '&unlock=1', wait_until='load')
        pg.wait_for_timeout(900)
        pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
        pg.wait_for_timeout(1400)
        for sel in ('.iad-skip', '#op-skip', '#op-skip2'):
            pg.evaluate("(s) => { const b = document.querySelector(s); if (b) b.click(); }", sel)
            pg.wait_for_timeout(350)
        for _ in range(6):
            st = pg.evaluate("""() => { const e = document.querySelector('#modal.on'); if (!e) { return ''; }
              const c = e.querySelector('[data-act="closemodal"], .st-next, .sheet-x'); if (c) { c.click(); return 'x'; }
              e.classList.remove('on'); return 'n'; }""")
            pg.wait_for_timeout(220)
            if not st:
                break
        pg.evaluate("""() => { ['#opening','#op','.op-wrap','#op-card','#iad','.iad-wrap','#title','#screen-title'].forEach(s => {
            document.querySelectorAll(s).forEach(e => e.style.setProperty('display','none','important')); });
          const sec = document.querySelector('#m-sec'); if (sec) { sec.classList.remove('on'); sec.style.setProperty('display','none','important'); } }""")
        pg.wait_for_timeout(300)
        # 컨디션 25 → 킥오프 시 회복 시트
        pg.evaluate("""() => { const S = DS.game.state(); S.squad.forEach(p => { p.cond = 25; });
          S.lineup.forEach(id => { const p = S.squad.find(q => q.id === id); if (p) { p.cond = 25; } });
          if (S.squad[0]) { S.squad[0].cond = 12; }
          DS.game.renderAll(); }""")
        pg.wait_for_timeout(500)
        pg.evaluate("() => { try { DS.game.act('kickoff'); } catch (e) {} }")
        pg.wait_for_timeout(1200)
        d = pg.evaluate(MEAS)
        print('\n=== %s (초기) ===' % lang, flush=True)
        print(json.dumps(d, ensure_ascii=False, indent=1) if d else '  시트 없음', flush=True)
        pg.screenshot(path=OUT + '/cond-%s-top.png' % lang)
        # 끝까지 스크롤
        pg.evaluate("""() => { const b = document.querySelector('#modal .sheet-body'); if (b) { b.scrollTop = b.scrollHeight; }
          const s = document.querySelector('#modal .sheet'); if (s) { s.scrollTop = s.scrollHeight; } }""")
        pg.wait_for_timeout(500)
        d2 = pg.evaluate(MEAS)
        print('=== %s (끝 스크롤) ===' % lang, flush=True)
        print(json.dumps(d2, ensure_ascii=False, indent=1) if d2 else '  시트 없음', flush=True)
        pg.screenshot(path=OUT + '/cond-%s-bottom.png' % lang)
        if errs:
            print(' errs', errs[:3], flush=True)
        ctx.close()
    br.close()
