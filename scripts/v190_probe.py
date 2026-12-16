#!/usr/bin/env python3
"""v190 레이아웃 탐침 — 844×390 실경기 화면에서 상단바·사이드 패널 잘림/공백 측정."""
import os, sys, json, time, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9793'))
OUT = os.environ.get('OUT', '/workspace/downloads/v190')
STATE = os.environ.get('STATE', '/workspace/downloads/v189/state-2r.json')
LANG = os.environ.get('LANG_', 'ko')
TAG = os.environ.get('TAG', 'probe')
Q = os.environ.get('Q', '?v=189&b=220')
os.makedirs(OUT, exist_ok=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT
ERRS = []

JS_GEO = """()=>{
  const R=(e)=>{const r=e.getBoundingClientRect(); return {x:Math.round(r.x),y:Math.round(r.y),w:Math.round(r.width),h:Math.round(r.height),r:Math.round(r.right),b:Math.round(r.bottom)};};
  const out={vw:innerWidth,vh:innerHeight,top:[],tools:[],side:[],act:[]};
  const top=document.querySelector('.m-top');
  if(top){ out.topRect=R(top); Array.from(top.children).forEach(function(c){ const o=R(c); o.cls=c.className; o.txt=(c.innerText||'').replace(/\\n/g,' ').slice(0,40); o.sw=c.scrollWidth; o.cw=c.clientWidth; out.top.push(o); }); }
  var tools=document.querySelector('.mt-tools');
  if(tools){ Array.from(tools.children).forEach(function(c){ const o=R(c); o.cls=c.className; o.txt=(c.innerText||'').replace(/\\n/g,' ').slice(0,24); o.sw=c.scrollWidth; o.cw=c.clientWidth; out.tools.push(o); }); }
  var side=document.querySelector('.m-side');
  if(side){ out.sideEl=Object.assign(R(side),{sw:side.scrollWidth,cw:side.clientWidth,sh:side.scrollHeight,ch:side.clientHeight}); Array.from(side.children).forEach(function(c){ const o=R(c); o.cls=c.className; o.txt=(c.innerText||'').replace(/\\n/g,' ').slice(0,50); o.sw=c.scrollWidth; o.cw=c.clientWidth; o.sh=c.scrollHeight; o.ch=c.clientHeight; out.side.push(o); }); }
  var act=document.querySelector('.m-actrow');
  if(act){ Array.from(act.children).forEach(function(c){ const o=R(c); o.cls=c.className; o.sw=c.scrollWidth; o.cw=c.clientWidth; o.txt=(c.innerText||'').replace(/\\n/g,' ').slice(0,40); out.act.push(o);
      Array.from(c.children).forEach(function(d){ const q=R(d); q.cls=d.className; q.txt=(d.innerText||'').replace(/\\n/g,' ').slice(0,30); q.sw=d.scrollWidth; q.cw=d.clientWidth; out.act.push(q); }); }); }
  var sc=document.querySelector('.mt-score');
  if(sc){ Array.from(sc.children).forEach(function(c){ const o=R(c); o.cls=c.tagName+'.'+c.className; o.txt=c.textContent; o.fs=getComputedStyle(c).fontSize; o.lh=getComputedStyle(c).lineHeight; o.fam=getComputedStyle(c).fontFamily.slice(0,20); out.act.push(Object.assign({score:1},o)); }); }
  out.body=document.body.className;
  return out;
}"""


def main():
    with sync_playwright() as p:
        br = p.chromium.launch(args=['--use-gl=swiftshader', '--enable-webgl'])
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, storage_state=STATE)
        pg = ctx.new_page()
        pg.on('console', lambda m: ERRS.append(m.type + ': ' + m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)))
        pg.goto(BASE + 'index.html' + Q + '&lang=' + LANG, wait_until='load')
        pg.wait_for_timeout(2200)
        if pg.evaluate("()=>!!document.querySelector('#title-start')"):
            box = pg.evaluate("()=>{const r=document.querySelector('#title-start').getBoundingClientRect(); return {x:r.x+r.width/2,y:r.y+r.height/2};}")
            pg.mouse.click(box['x'], box['y'])
            pg.wait_for_timeout(1800)
        for _ in range(8):
            did = pg.evaluate("""()=>{const m=document.getElementById('modal'); if(m&&m.classList.contains('on')){const c=m.querySelector('[data-act="closemodal"],.sheet-x,.modal-x'); if(c){c.click(); return 1;}} return 0;}""")
            if not did:
                break
            pg.wait_for_timeout(350)
        box = pg.evaluate("()=>{const b=document.querySelector('[data-act=\"kickoff\"]'); if(!b) return null; const r=b.getBoundingClientRect(); return {x:r.x+r.width/2,y:r.y+r.height/2};}")
        print('kickoff box', box, flush=True)
        if box:
            pg.mouse.click(box['x'], box['y'])
            pg.wait_for_timeout(1800)
        for _ in range(8):
            pg.evaluate("""()=>{const t=document.querySelector('[data-act="tutskip"]'); if(t)t.click();}""")
            did = pg.evaluate("""()=>{const m=document.getElementById('modal'); if(m&&m.classList.contains('on')){const c=m.querySelector('[data-act="closemodal"],.sheet-x,.modal-x'); if(c){c.click(); return 1;}} return 0;}""")
            if not did:
                pg.wait_for_timeout(400)
            else:
                pg.wait_for_timeout(300)
        if os.environ.get('INJECT'):
            pg.evaluate("""()=>{const t=document.querySelector('.mt-tools'); if(!t||document.getElementById('m-qs')) return;
              const b=document.createElement('button'); b.className='tbtn m-qs zero'; b.id='m-qs'; b.textContent='⏭ 빠른 진행 · 스킵권 0';
              const ex=t.querySelector('[data-act=\"exitmatch\"]'); t.insertBefore(b, ex);}""")
            pg.wait_for_timeout(500)
        pg.wait_for_timeout(1000)
        pg.screenshot(path=os.path.join(OUT, TAG + '-match.png'))
        geo = pg.evaluate(JS_GEO)
        print(json.dumps(geo, ensure_ascii=False, indent=1))
        ov = pg.evaluate("()=>({ovf:document.documentElement.scrollWidth-innerWidth, top:document.querySelector('.m-top').scrollWidth})")
        print('OVERFLOW', json.dumps(ov))
        print('ERRS', ERRS[:5])
        br.close()


main()
