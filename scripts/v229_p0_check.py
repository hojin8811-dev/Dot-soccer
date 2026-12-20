#!/usr/bin/env python3
"""v229 P0/P1 검증 — 특별 자리 로테이션 롤백 · 보드 FA컵 목표 · 상점 첫 탭/금화 팩 · 스폰서 알림.
사용: python3 scripts/v229_p0_check.py"""
import os, functools, http.server, socketserver, threading, json
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9795'))

class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def handle_error(self, *a): pass

socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
errs, fails = [], []

def chk(name, ok, extra=''):
    print(('PASS ' if ok else 'FAIL ') + name + (('  ' + str(extra)[:300]) if extra else ''))
    if not ok: fails.append(name)

def click_text(pg, texts):
    return pg.evaluate("""(texts)=>{const els=[...document.querySelectorAll('button,[data-act]')].filter(b=>b.offsetParent!==null);
      for(const t of texts){const b=els.find(b=>(b.textContent||'').includes(t)); if(b){b.click();return (b.textContent||'').trim().slice(0,40);}} return null;}""", texts)

with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
    ctx = br.new_context(viewport={'width': 844, 'height': 390})
    ctx.add_init_script("let s=20261221; Math.random=()=>{s=(s*1103515245+12345)%2147483648; return s/2147483648;};")
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html?v=229&b=260&lang=ko', wait_until='load')
    pg.wait_for_timeout(2500)
    for i in range(25):
        click_text(pg, ['한국으로 시작', '창단 완료', '감독 선택', '뽑기 끝내기', '이대로 시작', '브리핑', '게임 시작', '시작하기', '확인'])
        pg.wait_for_timeout(600)
        pg.evaluate("""()=>{const c=[...document.querySelectorAll('[data-act="fddflip"]')].filter(b=>b.offsetParent!==null&&!b.classList.contains('on')); if(c[0])c[0].click();}""")
        pg.wait_for_timeout(300)
        st = pg.evaluate("()=>{try{const S=DS.game.state();return S?{lineup:(S.lineup||[]).length}:null}catch(e){return null}}")
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"kickoff\"]')") and st and st['lineup'] >= 11:
            break

    # P0-1 특별 자리(openLegend, S.bench 밖) + 체력 30 선발 → 로테이션 롤백 없어야 한다
    setup = pg.evaluate("""()=>{
      const S=DS.game.state(); const byId=id=>S.squad.find(p=>p.id===id);
      const xi=S.lineup.map(byId).filter(Boolean), bench=S.bench.map(byId).filter(Boolean);
      let target=null, special=null;
      for(const p of xi){ if(p.pos==='GK')continue; const b=bench.find(q=>q.pos===p.pos); if(b){target=p;special=b;break;} }
      if(!target){ target=xi.find(p=>p.pos!=='GK'); special=bench[0]; special.pos=target.pos; }
      S.squad.forEach(p=>{p.cond=90;}); target.cond=30; special.cond=95; special.openLegend=true;
      S.bench=S.bench.filter(id=>id!==special.id);
      S.bench.map(byId).filter(Boolean).forEach(p=>{p.cond=20;});
      return {target:target.name, special:special.name, inBench:S.bench.includes(special.id)};
    }""")
    rot = pg.evaluate("()=>DS.game.v207.rot(45)")
    chk('P0-1 특별 자리 로테이션 교체 성공', rot['n'] >= 1 and rot['guard'] == 0, {'setup': setup, 'n': rot['n'], 'done': rot['done'], 'guard': rot['guard']})

    # P0-2 보드 목표: 8강 진출(best=2)이면 100% 달성
    board = pg.evaluate("""()=>{
      const S=DS.game.state();
      S.boardGoals=[{k:'cup',target:3,label:'FA컵 8강 진출',reward:{money:1700,fans:90}}];
      S.cup=S.cup||{}; S.cup.best=2;
      // 옛 세이브 마이그레이션은 로드 경로에서만 일어나므로, 여기서는 목표값 자체를 확인용으로 되돌린다
      return {target:S.boardGoals[0].target};
    }""")
    # 마이그레이션 검증: 저장 후 새로고침
    pg.evaluate("()=>{const S=DS.game.state(); localStorage.setItem('dot-soccer-v3-save', JSON.stringify(S));}")
    pg.reload(wait_until='load'); pg.wait_for_timeout(2500)
    click_text(pg, ['게임 시작', '계속', '확인']); pg.wait_for_timeout(800)
    board2 = pg.evaluate("""()=>{const S=DS.game.state(); const g=(S.boardGoals||[]).find(x=>x.k==='cup');
      return g?{target:g.target,label:g.label,best:S.cup&&S.cup.best}:null;}""")
    chk('P0-2 옛 세이브 보드 목표 target 3→2 마이그레이션', bool(board2) and board2['target'] == 2, board2)
    pct = pg.evaluate("""()=>{const S=DS.game.state(); S.cup=S.cup||{}; S.cup.best=2;
      S.boardGoals=[{k:'cup',target:2,label:'FA컵 8강 진출',reward:{money:1700,fans:90}}];
      return DS.game.qaV229().board;} """)
    chk('P0-2 8강 진출(best=2) 시 보드 목표 100% 달성', bool(pct) and pct[0]['pct'] == 100 and pct[0]['done'], pct)

    # P1-1 + 금화 팩: 상점 첫 탭 금화, 9,900 팩 55,000 표시
    shop = pg.evaluate("""()=>{
      const ok = DS.IAP && DS.IAP.open ? DS.IAP.open() : false;
      const body=document.getElementById('iap-body');
      const txt=body?body.innerText:'';
      const on=document.querySelector('.iap-tab.on');
      return {ok:ok, tab:on?on.getAttribute('data-tab'):null,
              has55000:txt.includes('55,000'), has75000:txt.includes('75,000'),
              hasStarter:txt.includes('입문')||txt.includes('900'),
              packs:DS.IAP.goldPacks?DS.IAP.goldPacks():null};
    }""")
    chk('P1-1 상점 첫 탭 금화 충전', shop['tab'] == 'gold', shop)
    chk('금화 팩 9,900원=55,000 표시', shop['has55000'] and not shop['has75000'], shop.get('packs'))
    pg.evaluate("()=>{if(DS.IAP&&DS.IAP.close)DS.IAP.close();}")

    # P1-4 스폰서 미계약 알림이 보고 목록에 남는가
    deal = pg.evaluate("""()=>{
      const S=DS.game.state(); if(S.v42&&S.v42.deal){S.v42.deal={season:0,key:null};}
      return DS.game.qaV229().notices;
    }""")
    chk('P1-4 스폰서 미계약 알림', isinstance(deal, list) and 'deal' in deal, deal)

    print('PAGEERRORS', len(errs), errs[:3])
    chk('페이지 에러 0', len(errs) == 0)
    br.close()
print('RESULT', 'FAIL ' + ','.join(fails) if fails else 'ALL PASS')
raise SystemExit(1 if fails else 0)
