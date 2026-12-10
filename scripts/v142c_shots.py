import os, functools, http.server, socketserver, threading
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH','/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH','/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
REPO='/workspace/ds-v142c'; PORT=9451
OUT='/workspace/downloads/v142c'; os.makedirs(OUT, exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
    def handle(self):
        try: http.server.SimpleHTTPRequestHandler.handle(self)
        except (BrokenPipeError, ConnectionResetError): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',PORT), functools.partial(H,directory=REPO))
threading.Thread(target=srv.serve_forever,daemon=True).start()
U='http://127.0.0.1:%d/index.html?v=142&b=164&notitle=1&noopening=1&lang=%s'

def boot(pg, lang='ko', admin=False):
    pg.goto(U%(PORT,lang)); pg.wait_for_timeout(600)
    pg.evaluate("()=>localStorage.clear()"); pg.goto(U%(PORT,lang)); pg.wait_for_timeout(800)
    pg.evaluate("()=>{try{DS.I18N.setLang('ko')}catch(e){}}")
    pg.evaluate("()=>{try{const b=document.querySelector('[data-act=\"fdcountry\"]'); if(b)b.click()}catch(e){}}"); pg.wait_for_timeout(500)
    pg.evaluate("()=>{try{const i=document.getElementById('fdw-name'); if(i&&!i.value)i.value='꼬마일레븐'}catch(e){}}")
    pg.evaluate("()=>{try{const b=document.querySelector('[data-act=\"fddone\"]'); if(b)b.click()}catch(e){}}"); pg.wait_for_timeout(600)
    pg.evaluate("()=>{try{const b=document.querySelector('[data-act=\"fdmpick\"]'); if(b)b.click()}catch(e){}}"); pg.wait_for_timeout(600)
    pg.evaluate("()=>{[].slice.call(document.querySelectorAll('[data-act=\"fddflip\"]')).forEach(b=>b.click())}"); pg.wait_for_timeout(400)
    pg.evaluate("()=>{try{const b=document.querySelector('[data-act=\"fddraftdone\"]'); if(b)b.click()}catch(e){}}"); pg.wait_for_timeout(600)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fdbrief\"]'); if(b)b.click()}"); pg.wait_for_timeout(550)
    for _ in range(16):
        if not pg.evaluate("()=>{const b=document.querySelector('#m-sec [data-act=\"sectnext\"]'); if(!b)return false; b.click(); return true}"): break
        pg.wait_for_timeout(330)
    for _ in range(8):
        if not pg.evaluate("()=>(document.getElementById('modal').className||'').indexOf('on')>=0"): break
        pg.evaluate("()=>{try{DS.game.closeModal()}catch(e){}}"); pg.wait_for_timeout(250)
    # 실제 사용자 경로처럼 언어를 정한 뒤 새로고침 — 그래야 첫 렌더부터 그 언어로 그려진다
    pg.goto(U%(PORT,lang)); pg.wait_for_timeout(2000)
    for _ in range(4):
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"sectskip\"]'); if(b)b.click()}"); pg.wait_for_timeout(180)
        pg.evaluate("()=>{try{DS.game.closeModal()}catch(e){}}"); pg.wait_for_timeout(180)
    pg.wait_for_timeout(600)

def skip_tut(pg):
    for _ in range(3):
        if not pg.evaluate("()=>{const b=document.querySelector('[data-act=\"sectskip\"]'); if(!b)return false; const r=b.getBoundingClientRect(); if(r.width<4)return false; b.click(); return true}"):
            return
        pg.wait_for_timeout(300)

def tab(pg,n):
    pg.evaluate("()=>{try{DS.game.closeModal()}catch(e){}}"); pg.wait_for_timeout(200)
    pg.evaluate("(t)=>{const b=document.querySelector('.tabbar button[data-tab=\"'+t+'\"]'); if(b)b.click()}", n)
    pg.wait_for_timeout(600)

def hub(pg, zone, key):
    tab(pg, zone)
    for _ in range(3):
        if pg.evaluate("(h)=>{const b=document.querySelector('[data-hub=\"'+h+'\"]'); if(!b)return false; b.click(); return true}", zone+':'+key):
            pg.wait_for_timeout(600)
            return
        pg.wait_for_timeout(200)

with sync_playwright() as pw:
    br=pw.chromium.launch()
    ctx=br.new_context(viewport={'width':844,'height':390}, device_scale_factor=2, is_mobile=True, has_touch=True)
    pg=ctx.new_page()
    # 감독실 주력 포메이션 (스크롤해서 버튼까지)
    boot(pg,'ko'); hub(pg,'club','tactics'); skip_tut(pg)
    pg.evaluate("()=>{const b=document.querySelector('#modal [data-act=\"mgrform\"]'); if(b) b.scrollIntoView({block:'center'});}")
    pg.wait_for_timeout(500)
    pg.screenshot(path=os.path.join(OUT,'v142c-mgr-form-scrolled-844x390.png'))
    print('opacity', pg.evaluate("()=>{const b=document.querySelector('#modal [data-act=\"mgrform\"]'); return b? getComputedStyle(b).opacity+' '+b.className : '-'}"))
    # 언어별 홈
    for lang in ['en','ja','zh-TW','vi','es','pt']:
        boot(pg, lang); tab(pg,'home'); skip_tut(pg)
        pg.screenshot(path=os.path.join(OUT,'v142c-home-%s-844x390.png'%lang))
    # 영어 백과(성장·잠재) · 마이팀
    boot(pg,'en'); tab(pg,'squad'); skip_tut(pg)
    pg.screenshot(path=os.path.join(OUT,'v142c-squad-en-844x390.png'))
    pg.evaluate("()=>{const b=document.querySelector('#app [data-act=\"guidesheet\"]'); if(b)b.click()}"); pg.wait_for_timeout(400)
    pg.evaluate("()=>{const b=document.querySelector('#modal [data-act=\"guidebook\"]'); if(b)b.click()}"); pg.wait_for_timeout(450)
    pg.evaluate("()=>{const b=document.querySelector('#modal [data-act=\"gbtab\"][data-t=\"grow\"]'); if(b)b.click()}"); pg.wait_for_timeout(400)
    pg.screenshot(path=os.path.join(OUT,'v142c-book-grow-en-844x390.png'))
    # 영어 클럽 사무국
    boot(pg,'en'); hub(pg,'club','office'); skip_tut(pg)
    pg.screenshot(path=os.path.join(OUT,'v142c-office-en-844x390.png'))
    br.close()
print('done')
