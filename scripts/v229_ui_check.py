#!/usr/bin/env python3
"""v229 UI 검증 — 타이틀 가림막 pointer-events, 개인정보 링크, 방출 확인 모달,
하프타임 추천서 '다시 보지 않기', i18n lazy load(ko/en 부팅·언어 전환)."""
import os, functools, http.server, socketserver, threading
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9772'))

class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def handle_error(self, *a): pass

socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
errs = []

def click_text(pg, texts):
    return pg.evaluate("""(texts) => { const els=[...document.querySelectorAll('button,[data-act],a')].filter(b=>b.offsetParent!==null);
      for (const t of texts) { const b=els.find(b=>(b.textContent||'').includes(t)); if (b) { b.click(); return (b.textContent||'').trim().slice(0,40); } }
      return null; }""", texts)

with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
    ctx = br.new_context(viewport={'width': 844, 'height': 390})
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    reqs = []
    pg.on('request', lambda r: reqs.append(r.url))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html?v=229&b=260&lang=ko', wait_until='load')
    pg.wait_for_timeout(3000)
    i18n_ko = [u for u in reqs if '/js/i18n/' in u]
    print('I18N-KO files', len(i18n_ko), 'loadedLang', pg.evaluate("() => window.__DS_I18N_LOADED"))
    # 타이틀 가림막: 사라진 뒤 pointer-events 해제 여부
    splash = pg.evaluate("""() => { const el=document.querySelector('#title-splash');
      if(!el) return 'none'; const cs=getComputedStyle(el);
      return {cls:el.className, display:cs.display, pe:cs.pointerEvents, op:cs.opacity}; }""")
    print('SPLASH', splash)
    pg.mouse.click(422, 195); pg.wait_for_timeout(1200)
    splash_after = pg.evaluate("""() => { const el=document.querySelector('#title-splash');
      if(!el) return 'none'; const cs=getComputedStyle(el);
      return {cls:el.className, display:cs.display, pe:cs.pointerEvents, op:cs.opacity}; }""")
    print('SPLASH-AFTER-CLICK', splash_after)
    # 창단 흐름
    for i in range(20):
        click_text(pg, ['한국으로 시작', '창단 완료', '감독 선택', '드래프트', '뽑기 끝내기', '이대로 시작', '브리핑', '게임 시작', '시작하기', '확인'])
        pg.wait_for_timeout(700)
        pg.evaluate("""() => { const c=[...document.querySelectorAll('[data-act]')].filter(b=>b.offsetParent!==null && /draft|card|pick/i.test(b.dataset.act||'')); if(c[0]) c[0].click(); }""")
        pg.wait_for_timeout(400)
        if pg.evaluate("() => !!document.querySelector('[data-act=\"quicksim\"],[data-act=\"kickoff\"]')"):
            break
    pg.wait_for_timeout(1000)
    # 창단 직후 정원 창이 킥오프를 가리는가: 킥오프/빠른진행 버튼 중심점 elementFromPoint
    cover = pg.evaluate("""() => { const b=document.querySelector('[data-act="kickoff"],[data-act="quicksim"]');
      if(!b) return 'no-button'; const r=b.getBoundingClientRect();
      const el=document.elementFromPoint(r.left+r.width/2, r.top+r.height/2);
      return {btn:b.dataset.act, hit: el===b || b.contains(el), hitTag: el?el.tagName+'.'+(el.className||'').toString().slice(0,60):null,
      chain: (()=>{let a=[],e=el;while(e&&a.length<6){a.push(e.tagName+(e.id?'#'+e.id:'')+'.'+(e.className||'').toString().slice(0,40));e=e.parentElement;}return a;})(),
      canvasPE: el?getComputedStyle(el).pointerEvents:null, canvasZ: el?getComputedStyle(el).zIndex:null}; }""")
    print('KICKOFF-COVER', cover)
    rect = pg.evaluate("""() => { const b=document.querySelector('[data-act="kickoff"]'); if(!b) return null;
      const r=b.getBoundingClientRect(); return {x:r.left+r.width/2, y:r.top+r.height/2}; }""")
    if rect:
        pg.mouse.click(rect['x'], rect['y']); pg.wait_for_timeout(1500)
        print('KICKOFF-REALCLICK', pg.evaluate("() => document.body.innerText.slice(0,120).replace(/\\n/g,' | ')"))
    # 개인정보 링크 (가이드 시트)
    click_text(pg, ['가이드', '도움말']); pg.wait_for_timeout(800)
    priv = pg.evaluate("""() => { const a=[...document.querySelectorAll('a')].find(a=>(a.getAttribute('href')||'').includes('privacy.html'));
      return a ? {href:a.getAttribute('href'), visible:a.offsetParent!==null, text:a.textContent.trim()} : null; }""")
    print('PRIVACY-LINK', priv)
    click_text(pg, ['닫기', '확인']); pg.wait_for_timeout(500)
    # 방출 확인 모달: 이적시장 진입 시도
    before = pg.evaluate("() => { const S=DS.game.state(); return {money:S.money, n:S.squad.length}; }")
    click_text(pg, ['이적시장', '이적']); pg.wait_for_timeout(1000)
    sell = pg.evaluate("""() => { const b=[...document.querySelectorAll('[data-act]')].find(b=>/sell|release/.test(b.dataset.act||'') && b.offsetParent!==null);
      if(b){ b.click(); return b.dataset.act; } return null; }""")
    pg.wait_for_timeout(800)
    modal = pg.evaluate("""() => document.body.innerText.includes('방출') && !!document.querySelector('.modal, [class*=modal]')""")
    after_click = pg.evaluate("() => { const S=DS.game.state(); return {money:S.money, n:S.squad.length}; }")
    print('SELL', 'btn', sell, 'modalShown', modal, 'before', before, 'afterClickOnly', after_click)
    click_text(pg, ['취소']); pg.wait_for_timeout(600)
    # 하프타임 추천서 다시 보지 않기: advhide 핸들러 직접 클릭 경로 확인 (버튼 존재 시)
    adv = pg.evaluate("""() => { const S=DS.game.state(); return {advHide:S.advHide||0}; }""")
    print('ADVHIDE-STATE', adv)
    # 새로고침 후 세이브 로드 + 가림막
    pg.reload(wait_until='load'); pg.wait_for_timeout(3000)
    click_text(pg, ['게임 시작', '계속', '확인']); pg.wait_for_timeout(1000)
    loaded = pg.evaluate("() => { const S=DS.game.state(); return S?{season:S.season, money:S.money, n:S.squad.length}:null; }")
    splash2 = pg.evaluate("""() => { const el=document.querySelector('#title-splash');
      if(!el) return 'none'; const cs=getComputedStyle(el); return {cls:el.className, display:cs.display, pe:cs.pointerEvents}; }""")
    print('RELOAD-LOAD', loaded, 'SPLASH2', splash2)
    # EN lazy boot
    ctx2 = br.new_context(viewport={'width': 844, 'height': 390})
    pg2 = ctx2.new_page(); reqs2 = []
    pg2.on('pageerror', lambda e: errs.append('EN:' + str(e)[:200]))
    pg2.on('request', lambda r: reqs2.append(r.url))
    pg2.goto(f'http://127.0.0.1:{PORT}/index.html?v=229&b=260&lang=en', wait_until='load')
    pg2.wait_for_timeout(3000)
    i18n_en = [u.split('/')[-1].split('?')[0] for u in reqs2 if '/js/i18n/' in u]
    print('I18N-EN files', len(i18n_en), 'loadedLang', pg2.evaluate("() => window.__DS_I18N_LOADED"),
          'nonEn', [f for f in i18n_en if any(x in f for x in ['-ja', '-vi', '-es', '-pt', '-zhtw'])][:5])
    print('PAGEERRORS', len(errs), errs[:3])
    br.close()
