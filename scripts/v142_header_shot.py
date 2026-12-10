import os, functools, http.server, socketserver, threading
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH','/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH','/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
REPO=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT=9401
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',PORT),functools.partial(H,directory=REPO))
threading.Thread(target=srv.serve_forever,daemon=True).start()
BOOT=open(os.path.join(REPO,'scripts','v141e_check.py'),encoding='utf-8').read().split('BOOT = """')[1].split('"""')[0]
OUT='/workspace/downloads/v142'
LIVE=os.environ.get('DS_LIVE','')=='1'
BASE='https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/'%PORT
with sync_playwright() as pw:
    br=pw.chromium.launch()
    for w,h in [(844,390),(740,360)]:
        pg=br.new_page(viewport={'width':w,'height':h},device_scale_factor=2)
        pg.goto(BASE+'index.html?v=142&b=162&notitle=1&noopening=1&lang=ko')
        pg.wait_for_timeout(2600)
        pg.evaluate(BOOT); pg.wait_for_timeout(500)
        pg.evaluate("()=>{try{DS.game.closeModal();}catch(e){} }")
        pg.wait_for_timeout(2600)
        # 배지가 보이도록 오픈 선물 미수령 + 공지 미읽음 상태
        pg.evaluate("()=>{ const Sx=DS.game.state(); Sx.openLegend={got:1,seen:1,name:'강태양',pic:2,pos:'CB'}; Sx.mail=null; DS.game.save(); DS.game.renderAll(); try{DS.game.closeModal();}catch(e){} }")
        pg.wait_for_timeout(700)
        sfx='-live' if LIVE else ''
        full=os.path.join(OUT,'v142-home-%dx%d%s.png'%(w,h,sfx))
        pg.screenshot(path=full)
        try:
            from PIL import Image
            im=Image.open(full); box=pg.evaluate("()=>{const r=document.getElementById('topbar').getBoundingClientRect();return [0,0,Math.round(r.width),Math.round(r.height)+2];}")
            k=2  # device_scale_factor
            im.crop((0,0,box[2]*k,box[3]*k)).save(os.path.join(OUT,'v142-header-%dx%d%s.png'%(w,h,sfx)))
        except Exception as e:
            print('crop fail', e)
        # 칩 확대
        try:
            from PIL import Image
            im=Image.open(full); c=pg.evaluate("()=>{const c=document.querySelector('.tb-mail').getBoundingClientRect();return [c.left-10,c.top-10,c.right+10,c.bottom+10];}")
            im.crop((max(0,int(c[0]*2)),0,int(c[2]*2),int(c[3]*2+10))).save(os.path.join(OUT,'v142-chip-%dx%d%s.png'%(w,h,sfx)))
        except Exception as e:
            print('chip fail', e)
        pg.close()
    br.close()
print('ok')
