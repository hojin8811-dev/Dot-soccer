import os, sys, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9787'))
OUT = os.environ.get('OUT', '/workspace/downloads/v197-ui'); os.makedirs(OUT, exist_ok=True)
STATE = '/workspace/downloads/v189/state-2r.json'
Q = os.environ.get('Q', '?v=197&b=228')
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT
langs = (os.environ.get('LANGS') or 'en').split(',')
with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--disable-dev-shm-usage'])
    for lang in langs:
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, storage_state=STATE, service_workers='block')
        pg = ctx.new_page()
        errs = []
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        pg.goto(BASE + 'index.html' + Q + '&lang=' + lang + '&unlock=1', wait_until='load')
        pg.wait_for_timeout(700)
        pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
        pg.wait_for_timeout(1200)
        pg.evaluate("() => { const b = document.querySelector('.iad-skip'); if (b) b.click(); }""")
        pg.wait_for_timeout(600)
        pg.evaluate("() => { const b = document.querySelector('#op-skip'); if (b) b.click(); }")
        pg.wait_for_timeout(1400)
        for _ in range(6):
            st = pg.evaluate("""() => { const e = document.querySelector('#modal.on'); if (!e) { return ''; } const c = e.querySelector('[data-act=\"closemodal\"], .st-next, .sheet-x, [data-act=\"fdcountry\"]'); if (c) { c.click(); return 'x'; } e.classList.remove('on'); return 'n'; }""")
            pg.wait_for_timeout(220)
            if not st: break
        tabs = pg.evaluate("() => Array.from(document.querySelectorAll('[data-act]')).map(e => e.getAttribute('data-act') + ':' + (e.getAttribute('data-tab')||'') + ':' + (e.textContent||'').trim().slice(0,20))")
        print(lang, 'acts sample', tabs[:40])
        print(' skipinfo', pg.evaluate("""() => { const out = []; document.querySelectorAll('*').forEach(e => { if (e.children.length === 0 && /Skip/.test(e.textContent)) out.push({ tag: e.tagName, cls: e.className, id: e.id, parent: e.parentNode ? e.parentNode.id + '.' + e.parentNode.className : '' }); }); return out.slice(0, 6); }"""))
        print(' overlays', pg.evaluate("""() => Array.from(document.querySelectorAll('[id]')).filter(e => { const st = getComputedStyle(e); return st.position === 'fixed' && st.display !== 'none' && e.getBoundingClientRect().height > 300; }).map(e => e.id + ':' + e.className + ':' + Math.round(e.getBoundingClientRect().height))"""))
        print(' startbtn', pg.evaluate("""() => { const all = Array.from(document.querySelectorAll('button,div,span')).filter(e => /Start in Korea|Start in/.test((e.textContent||'').trim()) && e.children.length <= 2); const b = all[all.length-1]; if (!b) return 'none'; const e2 = document.querySelector('#modal.on'); return { tag: b.tagName, cls: b.className, act: b.getAttribute('data-act'), id: b.id, modalOn: !!e2, modalCls: e2 ? e2.className + '|' + (e2.getAttribute('data-fd')||'') : '', top: document.elementFromPoint(422, 360) ? (document.elementFromPoint(422,360).closest('[id]')||{}).id : '' }; }"""))
        print(' modal acts', pg.evaluate("""() => { const md = document.querySelector('#modal.on'); if (!md) return 'none'; return Array.from(md.querySelectorAll('[data-act]')).slice(0,12).map(x => x.getAttribute('data-act') + '|' + x.tagName + '|' + x.textContent.trim().slice(0,24)); }"""))
        for _ in range(3):
            if not pg.evaluate("() => !!document.querySelector('#m-sec.st-btn, #m-sec .st-btn')"):
                break
            pg.evaluate("() => { const b = document.querySelector('#m-sec .st-btn'); if (b) b.click(); }")
            pg.wait_for_timeout(900)
        pg.wait_for_timeout(500)
        for _ in range(4):
            st = pg.evaluate("""() => { const e = document.querySelector('#modal.on'); if (!e) { return ''; } const c = e.querySelector('[data-act=\"closemodal\"], .st-next, .sheet-x'); if (c) { c.click(); return 'x'; } e.classList.remove('on'); return 'n'; }""")
            pg.wait_for_timeout(220)
            if not st: break
        pg.evaluate("() => { const b = document.querySelector('[data-tab=\"squad\"]') || document.querySelector('[data-act=\"tab\"][data-tab=\"squad\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(900)
        pg.evaluate("""() => { ['#opening','#op','.op-wrap','#op-card','#iad','.iad-wrap','#title','#screen-title'].forEach(s => { document.querySelectorAll(s).forEach(e => { e.style.setProperty('display','none','important'); }); }); const sec = document.querySelector('#m-sec'); if (sec) { sec.classList.remove('on'); sec.style.setProperty('display','none','important'); } }""")
        pg.wait_for_timeout(400)
        pg.screenshot(path=OUT + '/probe-%s-squad.png' % lang)
        info = pg.evaluate("""() => {
          const q = (s) => Array.from(document.querySelectorAll(s));
          const out = {};
          out.tabs = q('.tabbar [data-act], nav [data-act]').map(e => e.getAttribute('data-tab') || e.textContent.trim().slice(0,16));
          const btn = q('.mgr-strip-btn, .mgr-go')[0];
          if (btn) { const r = btn.getBoundingClientRect(); out.btn = { t: btn.textContent.trim(), w: Math.round(r.width), sw: btn.scrollWidth, cw: btn.clientWidth, h: Math.round(r.height), ov: getComputedStyle(btn).overflow, fs: getComputedStyle(btn).fontSize }; }
          const ln = q('.mgr-line.mini, .mgr-line')[0];
          if (ln) { const r = ln.getBoundingClientRect(); out.line = { t: ln.textContent.trim(), w: Math.round(r.width), sw: ln.scrollWidth, cw: ln.clientWidth, ov: getComputedStyle(ln).overflow, fs: getComputedStyle(ln).fontSize, ws: getComputedStyle(ln).whiteSpace, to: getComputedStyle(ln).textOverflow }; }
          const sub = q('.mgr-sub')[0];
          if (sub) { out.sub = { t: sub.textContent.trim(), sw: sub.scrollWidth, cw: sub.clientWidth }; }
          const wrap = q('.mgr-wrap')[0];
          if (wrap) { out.wrap = { w: Math.round(wrap.getBoundingClientRect().width), h: Math.round(wrap.getBoundingClientRect().height) }; }
          return out;
        }""")
        print(lang, json.dumps(info, ensure_ascii=False))
        print(' gamdok', pg.evaluate("""() => { const out = []; document.querySelectorAll('body *').forEach(e => { if (e.children.length === 0 && /Gamdok|Deobeul|Sun Bal|순발|두식/.test(e.textContent || '')) { const r = e.getBoundingClientRect(); out.push({ cls: e.className, id: e.parentNode ? (e.parentNode.id + '.' + e.parentNode.className) : '', t: e.textContent.trim().slice(0, 90), top: Math.round(r.top), left: Math.round(r.left), w: Math.round(r.width) }); } }); return out.slice(0, 5); }"""))
        print(' hint', pg.evaluate("""() => { const out = []; document.querySelectorAll('#screen-squad *').forEach(e => { const t = (e.textContent || '').trim(); if (e.children.length === 0 && t.length > 12 && e.getBoundingClientRect().top < 120 && e.getBoundingClientRect().left > 300) out.push({ cls: e.className, t: t.slice(0, 90), top: Math.round(e.getBoundingClientRect().top), left: Math.round(e.getBoundingClientRect().left) }); }); return out.slice(0, 6); }"""))
        print(' mgrtext', pg.evaluate("""() => { const w = document.querySelector('.mgr-wrap'); return w ? w.innerText.split(String.fromCharCode(10)).join(' | ') : ''; }"""))
        print(' mgrtop', pg.evaluate("""() => { const w = document.querySelector('.mgr-top'); return w ? Array.from(w.children).map(c => ({ t: c.textContent.trim().slice(0, 40), w: Math.round(c.getBoundingClientRect().width), sw: c.scrollWidth, fs: getComputedStyle(c).fontSize })) : []; }"""))
        print(' rects', pg.evaluate("""() => { const o = {}; const g = (sel) => { const e = document.querySelector(sel); if (!e) return null; const r = e.getBoundingClientRect(); const cs = getComputedStyle(e); return { w: Math.round(r.width), h: Math.round(r.height), sw: e.scrollWidth, fs: cs.fontSize, lh: cs.lineHeight }; }; ['#screen-squad .mgr-wrap','#screen-squad .mgr-art','#screen-squad .mgr-main','#screen-squad .mgr-top','#screen-squad .mgr-top b','#screen-squad .mgr-rar','#screen-squad .mgr-sub','#screen-squad .mgr-line','#screen-squad .mgr-strip-btn','#screen-squad .sq-right'].forEach(k => o[k] = g(k)); return o; }"""))
        print(' over', pg.evaluate("""() => { const out = []; document.querySelectorAll('#screen-squad *').forEach(e => { if (e.scrollWidth > e.clientWidth + 1 && e.clientWidth > 0 && getComputedStyle(e).overflow !== 'visible') out.push((e.className||e.tagName) + '|' + e.textContent.trim().slice(0, 30) + '|' + e.scrollWidth + '/' + e.clientWidth); }); return out.slice(0, 14); }"""))
        if errs: print(' errs', errs[:3])
        ctx.close()
    br.close()
