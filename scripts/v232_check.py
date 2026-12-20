# v232 verification: EN romanization leftovers — dict misses resolved, canvas nameplate translated
import os,functools,http.server,socketserver,threading,importlib.util
from playwright.sync_api import sync_playwright
REPO=os.path.expanduser('~/workspace/projects/Dot-soccer');PORT=9789
def load(n,p):
    s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
V97=load('v97p',os.path.join(REPO,'scripts/v97_check.py'))
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
    def handle_error(self,*a):pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.ThreadingTCPServer(('127.0.0.1',PORT),functools.partial(H,directory=REPO))
threading.Thread(target=srv.serve_forever,daemon=True).start()
errs=[]
SHOT=os.path.expanduser('~/workspace/projects')
with sync_playwright() as pw:
    br=pw.chromium.launch(executable_path='/home/hatch/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome',args=['--no-sandbox','--disable-dev-shm-usage'])
    pg=br.new_page(viewport={'width':844,'height':390})
    pg.on('pageerror',lambda e:errs.append(str(e)[:160]))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html?lang=en&notitle=1&noopening=1',wait_until='load')
    pg.wait_for_timeout(2000);pg.evaluate(V97.CLEAN);pg.wait_for_timeout(600)
    # 번역 샘플: 누락 문구 + 명패 조합
    samples=pg.evaluate("""()=>{const T=s=>DS.I18N.t(s);return {
      sponsor:T('스폰서 계약 없음 — 새 계약 선택'), privacy:T('개인정보처리방침'), log:T('로그'),
      plate:T('오태양 · 인버티드 · 속72'), plate2:T('안태호 · 레지스타 · 패70'),
      gk:T('류하준 · 스위퍼 · 일66'), items:T('2건'), boot:T('다시 불러오기'),
      cup:T('컵 경기는 리그 라운드를 소모하지 않습니다.')}}""")
    print('samples',samples)
    assert samples['sponsor'].startswith('No sponsor'), samples
    assert samples['privacy']=='Privacy Policy' and samples['log']=='Log'
    assert samples['plate']=='Oh Taeyang · Inverted · SPD 72', samples
    assert samples['plate2']=='Ahn Taeho · Regista · PAS 70', samples
    assert 'Sweeper' in samples['gk'] and '1v1 66' in samples['gk'], samples
    assert samples['items']=='2 items' and samples['boot']=='Reload'
    # 주요 화면 한글 노출 0 + misses에 비(非)이름 문구 없음
    def scan(label):
        hangul=pg.evaluate("""()=>{const out=[];const tw=document.createTreeWalker(document.body,4);let n;
          while(n=tw.nextNode()){const t=n.nodeValue.trim();if(t&&/[\\uac00-\\ud7a3]/.test(t)){
            const el=n.parentNode;let vis=false;try{const r=el.getBoundingClientRect();const cs=getComputedStyle(el);
            vis=r.width>0&&r.height>0&&cs.display!=='none'&&cs.visibility!=='hidden';}catch(e){}
            if(vis)out.push(t.slice(0,80));}}return [...new Set(out)];}""")
        print(label,'hangul_visible',hangul)
        assert not hangul,(label,hangul)
    scan('main'); pg.screenshot(path=f'{SHOT}/dot-soccer-v232-en-main.png')
    for act in ['guidesheet','wageinfo','cupbracket','adcond']:
        pg.evaluate("""(a)=>{const e=document.querySelector('[data-act="'+a+'"]');if(e)e.click();}""",act)
        pg.wait_for_timeout(500); scan(act)
        pg.evaluate("()=>{if(DS.game.closeModal)DS.game.closeModal();}"); pg.wait_for_timeout(200)
    pg.evaluate("()=>{if(DS.IAP&&DS.IAP.open)DS.IAP.open();}"); pg.wait_for_timeout(700)
    scan('shop'); pg.screenshot(path=f'{SHOT}/dot-soccer-v232-en-shop.png')
    misses=pg.evaluate("()=>Object.keys(DS.I18N.misses||{})")
    print('misses',misses)
    bad=[m for m in misses if len(m.replace(' ',''))>4]  # 선수 이름(2~4자) 제외
    assert not bad,bad
    print('pageerrors',len(errs),errs[:3]); assert not errs
    br.close()
print('v232_check PASS')
