#!/usr/bin/env python3
"""v251 — 감사 M3(결정 텍스트 9~10px 가독성)·M4(v232~v250 신규 문구 EN 누락) 검증.

M3 전(844x390 실측, v250): 시설/철학 갈래 이득·대가·유지비 10.5px, 시트 설명 10.5px,
  시설 카드 tiny 10px, 현재 배지 9px, fac-info 10px. viewport 줌 차단이라 확대 불가.
  후: 갈래/시트 설명 12px, 카드 tiny 11.5px, 배지 10px, 확인 버튼 화면 안·가로 넘침 0.
M4 전: EN 화면 한글 노출은 title 속성 1건뿐이었으나, 사전에 없는 신규 문구가
  로마자 폴백으로 떨어졌다(misses: 운영 철학 설명·시설 노트·명전/PvP 등).
  후: 타이틀/허브/상점/시설/운영철학/명전/PvP/경기 순회에서 한글 노출 0,
  misses는 선수 이름(로마자 표기가 설계)만 남는다.
"""
import os, re, json, functools, http.server, socketserver, threading
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9851')); BASE = 'http://127.0.0.1:%d/' % PORT
KEY = 'dot-soccer-v3-save'
SHOT = os.path.expanduser('~/workspace/projects')
class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

SCAN = """(sel) => { const root=document.querySelector(sel); if(!root) return [{cls:'missing',txt:sel}];
  const out=[]; root.querySelectorAll('*').forEach(el=>{
   const r=el.getBoundingClientRect(); if(r.width<2||r.height<2) return;
   if(r.bottom<0||r.top>innerHeight||r.right<0||r.left>innerWidth) return;
   const cs=getComputedStyle(el); if(cs.display==='none'||cs.visibility==='hidden'||+cs.opacity===0) return;
   let t=''; el.childNodes.forEach(n=>{if(n.nodeType===3)t+=n.textContent}); t=t.trim();
   if(/[\\uac00-\\ud7a3]/.test(t)) out.push({cls:String(el.className).slice(0,40),txt:t.slice(0,100)});
   ['placeholder','title','aria-label'].forEach(a=>{const v=el.getAttribute&&el.getAttribute(a);
     if(v&&/[\\uac00-\\ud7a3]/.test(v)) out.push({cls:a,txt:v.slice(0,100)});});
  }); return out; }"""

MEASURE = """() => { const q=s=>[...document.querySelectorAll(s)];
  const fs=el=>el?parseFloat(getComputedStyle(el).fontSize):null;
  const sheet=document.querySelector('#modal .sheet');
  const foot=q('#modal .sheet .btn.wide, #modal .sheet-foot .btn, #modal .btn.primary.wide').pop();
  const fr=foot?foot.getBoundingClientRect():null;
  return {
    branch:q('#modal .fac-branch').map(e=>fs(e)),
    gain:q('#modal .fac-branch .fac-gain').map(e=>fs(e)),
    cost:q('#modal .fac-branch .fac-cost').map(e=>fs(e)),
    up:q('#modal .fac-branch .fac-up').map(e=>fs(e)),
    tiny:q('#modal .sheet .tiny').map(e=>fs(e)),
    cur:fs(document.querySelector('#modal .fac-cur')),
    cards:q('#modal .fac-branch').length,
    sheetW:sheet?Math.round(sheet.getBoundingClientRect().width):0,
    overflowX:document.documentElement.scrollWidth-innerWidth,
    footInView:fr?(fr.top>=0&&fr.bottom<=innerHeight+1):null,
    footTxt:foot?foot.textContent.trim().slice(0,40):null
  }; }"""

def main():
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(HX, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    errs = []; res = {}
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path='/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome',
                                args=['--no-sandbox', '--disable-dev-shm-usage'])
        def page(lang='ko', vp=(844, 390), title=False, seed=None, clean=True):
            ctx = br.new_context(viewport={'width': vp[0], 'height': vp[1]})
            pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
            if seed is not None:
                pg.add_init_script("try{var s=%s;for(var k in s)localStorage.setItem(k,s[k]);}catch(e){}" % json.dumps(seed))
            pg.goto(BASE + '?lang=' + lang + ('' if title else '&notitle=1&noopening=1'), wait_until='load')
            pg.wait_for_timeout(2200)
            if clean and not title:
                pg.evaluate("""() => { const m=document.getElementById('m-sec');
                  if(m){while(m.firstChild)m.removeChild(m.firstChild); m.className='';}
                  document.body.classList.remove('sec-open');
                  document.querySelectorAll('.tut').forEach(e=>e.remove());
                  const S=DS.game.state(); S.totals.matches=Math.max(3,S.totals.matches||0);
                  if(S.tut)S.tut.done=true; if(S.secretary){S.secretary.found=true;
                    if(S.secretary.tut)S.secretary.tut.done=true;}
                  S.guide={done:{},open:false,hidden:true};
                  DS.game.save(); DS.game.renderAll(); DS.game.closeModal(); }""")
                pg.wait_for_timeout(400)
            else:
                pg.evaluate("var m=document.getElementById('m-sec'); if(m) m.classList.remove('on')")
            return ctx, pg

        # ── M3: KO 결정 화면 실측 (844x390 + 390x844) ──
        ctx, pg = page('ko')
        res['ver'] = pg.evaluate("document.getElementById('ds-ver').textContent")
        assert res['ver'] == 'v251', res['ver']
        tpl = pg.evaluate("localStorage.getItem('%s')" % KEY)
        assert tpl, 'fresh boot save missing'
        for name, js in [('fac', "DS.game.v235.open('training')"), ('phil', "DS.game.v246.open()")]:
            pg.evaluate(js); pg.wait_for_timeout(450)
            m = pg.evaluate(MEASURE); res['ko_' + name] = m
            assert m['cards'] == 3, m
            assert min(m['branch'] + m['gain'] + m['cost']) >= 12, m
            assert not m['tiny'] or min(m['tiny']) >= 12, m
            assert m['overflowX'] <= 0 and m['footInView'], m
            pg.screenshot(path=os.path.join(SHOT, 'dot-soccer-v251-%s.png' % name))
            pg.evaluate("DS.game.closeModal()"); pg.wait_for_timeout(300)
        # 시설 카드(허브) tiny/state/버튼
        pg.evaluate("DS.Hub.open('club','training')"); pg.wait_for_timeout(700)
        card = pg.evaluate("""() => { const c=document.querySelector('[data-fac="training"]');
          if(!c) return null; const fs=s=>{const e=c.querySelector(s);return e?parseFloat(getComputedStyle(e).fontSize):null};
          return {tiny:fs('.tiny'), state:fs('.fac-state'), btn:fs('.btn.sm')}; }""")
        res['ko_card'] = card
        assert card and card['tiny'] >= 11.5 and card['state'] >= 12, card
        ctx.close()
        ctx, pg = page('ko', vp=(390, 844))
        pg.evaluate("DS.game.v235.open('training')"); pg.wait_for_timeout(450)
        m = pg.evaluate(MEASURE); res['ko_fac_portrait'] = m
        assert m['cards'] == 3 and min(m['branch']) >= 12 and m['overflowX'] <= 0, m
        ctx.close()

        # ── M4: EN 순회 ──
        ctx, pg = page('en', title=True)
        h = pg.evaluate(SCAN, '#title-splash'); res['en_title'] = h; assert not h, h
        ctx.close()
        ctx, pg = page('en')
        tour = []
        def scan(name, sel):
            h = pg.evaluate(SCAN, sel); tour.append((name, h))
            assert not h, (name, h)
        scan('hub-home', '#screen-home'); scan('topbar', '#topbar'); scan('tabbar', '#tabbar')
        pg.evaluate("DS.IAP.open('gold')"); pg.wait_for_timeout(600); scan('shop-iap', '#m-iap')
        pg.evaluate("DS.IAP.close()"); pg.wait_for_timeout(300)
        for key in ['training', 'scout', 'academy', 'medical', 'stadium']:
            pg.evaluate("DS.game.v235.open('%s')" % key); pg.wait_for_timeout(450)
            scan('facility-' + key, '#modal')
            if key == 'training':
                pg.screenshot(path=os.path.join(SHOT, 'dot-soccer-v251-en-fac.png'))
            pg.evaluate("DS.game.closeModal()"); pg.wait_for_timeout(250)
        pg.evaluate("DS.game.v246.open()"); pg.wait_for_timeout(450); scan('phil-sheet', '#modal')
        pg.evaluate("DS.game.closeModal()"); pg.wait_for_timeout(250)
        # 허브 클럽(시설·철학 카드) 스크롤 순회
        pg.evaluate("DS.Hub.open('club','training')"); pg.wait_for_timeout(700)
        for i in range(5):
            scan('hub-club-%d' % i, '#modal')
            pg.evaluate("var sh=document.querySelector('#modal .sheet')||document.getElementById('modal'); sh.scrollBy(0,350)"); pg.wait_for_timeout(350)
        # PvP(S매치) + 명전 시트 + 코드 내보내기
        pg.evaluate("DS.Hub.open('smatch','arena')"); pg.wait_for_timeout(800)
        for i in range(3):
            scan('smatch-%d' % i, '#modal')
            pg.evaluate("var sh=document.querySelector('#modal .sheet')||document.getElementById('modal'); sh.scrollBy(0,350)"); pg.wait_for_timeout(350)
        clicked = pg.evaluate("""() => { const b=document.querySelector('[data-act=\"hofopen\"]');
          if(b){b.scrollIntoView(); b.click(); return true;} return false; }""")
        pg.wait_for_timeout(600)
        res['hof_clicked'] = clicked; assert clicked, 'hof entry button not found'
        if clicked:
            scan('hof-sheet', '#modal')
            c2 = pg.evaluate("""() => { const b=document.querySelector('#modal [data-act=\"hofpvpcode\"]');
              if(b){b.scrollIntoView(); b.click(); return true;} return false; }""")
            pg.wait_for_timeout(600); res['hof_code_clicked'] = c2
            if c2: scan('hof-code', '#modal')
            pg.evaluate("DS.game.closeModal()"); pg.wait_for_timeout(250)
        # 이적시장 상점 화면
        pg.evaluate("DS.Hub.open('shop','nego')"); pg.wait_for_timeout(800); scan('shop-screen', '#screen-shop')
        # 경기 화면
        pg.evaluate("DS.game.v124.startMatch('smatch')"); pg.wait_for_timeout(2500)
        scan('match', '#screen-match')
        # 번역 misses: 선수 이름(로마자 설계)만 남아야 한다
        misses = pg.evaluate("Object.keys(DS.I18N.misses||{})")
        name_re = re.compile(r'^[가-힣]{2,4}( \d\.\d)?$')
        bad = [m for m in misses if not name_re.match(m)]
        res['en_misses_total'] = len(misses); res['en_misses_nonname'] = bad
        assert not bad, bad
        ctx.close()

        # ── 구세이브 호환: 신규 필드 제거본 로드 ──
        old = json.loads(tpl)
        for k in ['fac2', 'phil246', 'matchPend250']:
            old.pop(k, None)
        ctx, pg = page('ko', seed={KEY: json.dumps(old)}, clean=False)
        st = pg.evaluate("() => ({money: DS.game.state().money, season: DS.game.state().season})")
        res['old_save'] = st
        assert st['money'] == old.get('money'), (st, old.get('money'))
        ctx.close(); br.close()
    res['pageerrors'] = errs
    print(json.dumps(res, ensure_ascii=False, indent=1))
    assert not errs, errs
    print('PASS v251')

if __name__ == '__main__':
    main()
