#!/usr/bin/env python3
"""v229 경제·밸런스 검증 — 창단 후 3시즌 빠른 진행, 자금/주급/컨디션/OVR/순위 기록.
사용: python3 scripts/v229_check.py [seed]
QA 전용으로 감독 패스를 주입해 빠른 진행을 쓴다(무과금 제약은 별도 평가)."""
import os, sys, json, functools, http.server, socketserver, threading
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9771')); SEED = int(sys.argv[1]) if len(sys.argv) > 1 else 20261221

class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def handle_error(self, *a): pass

socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
errs = []

SNAP = """() => { const S = DS.game.state(); const xi = S.lineup.map(id => S.squad.find(p => p.id === id)).filter(Boolean);
  const ovr = a => a.length ? Math.round(a.reduce((s,p)=>s+DS.ratingOf(p),0)/a.length*10)/10 : 0;
  const wage = DS.game.qaV229().wage;
  return {season:S.season, round:S.round, div:S.division, money:S.money, cond:S.condition,
    wage:wage, wagePct:S.money?Math.round(wage/S.money*1000)/10:0, xiOvr:ovr(xi), squadOvr:ovr(S.squad),
    topOvr:Math.max(...S.squad.map(p=>DS.ratingOf(p))), rank:(()=>{const t=[...(S.table||[])].sort((a,b)=>(b.pts-a.pts)||((b.gf-b.ga)-(a.gf-a.ga))||(b.gf-a.gf));const i=t.findIndex(r=>r.id==='me');return i<0?null:i+1;})(),
    over:!!S.seasonOver, cupOut:!!(S.cup&&S.cup.out)}; }"""

def click_text(pg, texts):
    return pg.evaluate("""(texts) => { const els=[...document.querySelectorAll('button,[data-act]')].filter(b=>b.offsetParent!==null);
      for (const t of texts) { const b=els.find(b=>(b.textContent||'').includes(t)); if (b) { b.click(); return (b.textContent||'').trim().slice(0,40); } }
      return null; }""", texts)

with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
    ctx = br.new_context(viewport={'width': 844, 'height': 390})
    ctx.add_init_script(f"""let s={SEED}; Math.random=()=>{{s=(s*1103515245+12345)%2147483648; return s/2147483648;}};""")
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html?v=229&b=260&lang=ko', wait_until='load')
    pg.wait_for_timeout(2500)
    # 창단 흐름 (텍스트 클릭, 최대 20단계)
    for i in range(20):
        st = pg.evaluate("() => { try { const S=DS.game.state(); return S ? {season:S.season, round:S.round, squad:(S.squad||[]).length} : null; } catch(e){ return null; } }")
        clicked = click_text(pg, ['한국으로 시작', '창단 완료', '감독 선택', '드래프트', '뽑기 끝내기', '이대로 시작', '브리핑', '게임 시작', '시작하기', '확인'])
        pg.wait_for_timeout(700)
        # 드래프트 카드 뒤집기: 클릭 가능한 카드가 있으면 눌러준다
        pg.evaluate("""() => { const c=[...document.querySelectorAll('[data-act]')].filter(b=>b.offsetParent!==null && /draft|card|pick/i.test(b.dataset.act||'')); if(c[0]) c[0].click(); }""")
        pg.wait_for_timeout(400)
        has_kick = pg.evaluate("() => !!document.querySelector('[data-act=\"quicksim\"],[data-act=\"kickoff\"]')")
        if has_kick and st and st['squad'] >= 11:
            break
    print('FOUNDING', pg.evaluate(SNAP))
    # QA 패스 주입 + 자동 로테이션
    pg.evaluate("""() => { const k='dot-soccer-iap-v1'; let d={}; try{d=JSON.parse(localStorage.getItem(k)||'{}')}catch(e){}
      d.owns=d.owns||{}; d.owns['pass_30d']={until:Date.now()+30*86400000}; localStorage.setItem(k,JSON.stringify(d));
      const S=DS.game.state(); S.autoRotate=true; }""")
    pg.reload(wait_until='load'); pg.wait_for_timeout(2500)
    click_text(pg, ['게임 시작', '계속', '확인']); pg.wait_for_timeout(800)
    print('START', pg.evaluate(SNAP), 'qa229', pg.evaluate("() => DS.game.qaV229()"))
    conds = {1: [], 2: [], 3: []}; income = {1: 0, 2: 0, 3: 0}; wages = {1: 0, 2: 0, 3: 0}
    for season in (1, 2, 3):
        guard = 0
        while guard < 220:
            guard += 1
            st = pg.evaluate(SNAP)
            if st['over'] or st['season'] > season:
                break
            if st['cond'] < 62:
                pg.evaluate("() => { try { DS.game.restTeam(); } catch(e){} }")
                pg.wait_for_timeout(200)
            before = pg.evaluate("() => { const S=DS.game.state(); return {money:S.money, round:S.round, season:S.season}; }")
            clicked = pg.evaluate("""() => { const b=document.querySelector('[data-act="quicksim"]'); if(b){b.click(); return true;} return false; }""")
            if not clicked:
                # 컵/모달 등: 확인류 버튼 시도
                c = click_text(pg, ['확인', '계속', '닫기', '다음'])
                pg.wait_for_timeout(600)
                if not c:
                    print('STUCK', season, st); break
                continue
            pg.wait_for_timeout(900)
            # 결과 모달 닫기
            for _ in range(4):
                c = click_text(pg, ['확인', '계속', '닫기'])
                if not c: break
                pg.wait_for_timeout(400)
            after = pg.evaluate(SNAP)
            if after['round'] != before['round'] or after['season'] != before['season']:
                conds[season].append(after['cond'])
                # 수입/주급은 결과서에서 읽는다
                rep = pg.evaluate("""() => { const S=DS.game.state(); const r=S.lastReport||{};
                  return {reward:r.reward||0, wage:(r.wage&&r.wage.bill)||0}; }""")
                income[season] += rep['reward']; wages[season] += rep['wage']
        end = pg.evaluate(SNAP)
        cs = conds[season]
        print(f"SEASON{season}-END", end, 'condAvg', round(sum(cs)/len(cs), 1) if cs else None,
              'condMin', min(cs) if cs else None, 'income', income[season], 'wages', wages[season])
        if season < 3:
            c = None
            for _try in range(8):
                c = pg.evaluate("""() => { const b=document.querySelector('[data-act="newseason"]'); if(b){b.click(); return 'newseason';} return null; }""")
                pg.wait_for_timeout(1200)
                if pg.evaluate(SNAP)['season'] > season:
                    break
                click_text(pg, ['확인', '계속', '닫기', '다음'])
                pg.wait_for_timeout(600)
            print('NEWSEASON', c, pg.evaluate(SNAP))
    print('PAGEERRORS', len(errs), errs[:3])
    br.close()
