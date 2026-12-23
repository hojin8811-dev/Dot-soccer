#!/usr/bin/env python3
"""v246 — 시즌 운영 철학(후반 경제 A안) 검증.
선택/시즌중 변경 불가/미선택 중립/승리 수당·상한/육성 지급/안정 주급 가산/
미납 정지·복구/finishMatch 통합/구세이브 호환 + 844x390 시트 캡처.
"""
import os, json, functools, http.server, socketserver, threading
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9846')); BASE = 'http://127.0.0.1:%d/' % PORT
KEY = 'dot-soccer-v3-save'
SHOT = os.path.expanduser('~/workspace/projects/dot-soccer-v246-philosophy.png')
class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
def main():
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(HX, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    errs = []; res = {}
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path='/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome',
                                args=['--no-sandbox', '--disable-dev-shm-usage'])
        def page(seed=None):
            ctx = br.new_context(viewport={'width': 844, 'height': 390})
            pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
            if seed is not None:
                pg.add_init_script("try{var s=%s;for(var k in s)localStorage.setItem(k,s[k]);}catch(e){}" % json.dumps(seed))
            pg.goto(BASE + '?lang=ko&notitle=1&noopening=1', wait_until='load')
            pg.wait_for_timeout(2200)
            return ctx, pg
        ctx, pg = page()
        tpl = pg.evaluate("localStorage.getItem('%s')" % KEY)
        assert tpl, 'fresh boot save missing'
        # A 미선택 중립 + 선택 + 시즌 중 변경 불가 + 승리 수당/상한
        res['A'] = pg.evaluate("""() => {
          var S = DS.game.state(), out = {};
          out.neutral = DS.game.v246.state();
          out.choose = DS.game.v246.choose('win');
          out.rechoose = DS.game.v246.choose('youth');
          S.money = 50000;
          out.settleWin = DS.game.v246.settle(true, 'league');
          out.moneyAfterWin = S.money;
          out.settleLoss = DS.game.v246.settle(false, 'league');
          out.settleSmatch = DS.game.v246.settle(true, 'smatch');
          S.phil246.spent = 23800;
          out.settleCap = DS.game.v246.settle(true, 'cup');
          out.settleCapped = DS.game.v246.settle(true, 'league');
          out.condDelta = DS.game.v246.state().condDelta;
          return out;
        }""")
        # 시트 캡처 (선택 상태 카드/시트 렌더 확인)
        pg.evaluate("DS.game.v246.open()")
        pg.wait_for_timeout(600)
        pg.screenshot(path=SHOT)
        res['shot'] = SHOT
        ctx.close()
        # B 미납 정지 → 복구
        ctx, pg = page({KEY: tpl})
        res['B'] = pg.evaluate("""() => {
          var S = DS.game.state(), out = {};
          out.choose = DS.game.v246.choose('win');
          S.money = 100;
          out.miss = DS.game.v246.settle(true, 'league');
          out.stateMiss = DS.game.v246.state();
          S.money = 5000;
          out.recover = DS.game.v246.settle(true, 'league');
          out.stateRecover = DS.game.v246.state();
          return out;
        }""")
        ctx.close()
        # C 육성: U23 선발 지급 + 베테랑 주급 가산 / U23 없으면 무지급
        ctx, pg = page({KEY: tpl})
        res['C'] = pg.evaluate("""() => {
          var S = DS.game.state(), out = {};
          out.choose = DS.game.v246.choose('youth');
          S.money = 50000;
          S.squad.forEach(function(p){ p.age = 31; });
          var first = S.squad.find(function(p){ return p.id === S.lineup[0]; });
          first.age = 20;
          out.wageExtra = DS.game.v246.state().wageExtra;
          out.settle = DS.game.v246.settle(false, 'league');
          first.age = 31;
          out.settleNoU23 = DS.game.v246.settle(false, 'league');
          return out;
        }""")
        ctx.close()
        # D 안정: 주급 +8% · 컨디션 -1 · 보드 +10%
        ctx, pg = page({KEY: tpl})
        res['D'] = pg.evaluate("""() => {
          var out = {};
          out.billBefore = DS.game.v246.state().wageBill;
          out.choose = DS.game.v246.choose('stable');
          var st = DS.game.v246.state();
          out.billAfter = st.wageBill; out.extra = st.wageExtra;
          out.condDelta = st.condDelta; out.boardK = st.boardK;
          out.expectExtra = Math.round(out.billBefore * 0.08);
          return out;
        }""")
        ctx.close()
        # E 시즌 중(라운드>0) 선택 불가
        ctx, pg = page({KEY: tpl})
        res['E'] = pg.evaluate("""() => {
          DS.game.state().round = 3;
          return DS.game.v246.choose('win');
        }""")
        ctx.close()
        # F finishMatch 통합: 리그 승리 시 성과급 800이 결과서 wage.philPay에 찍힌다
        ctx, pg = page({KEY: tpl})
        res['F'] = pg.evaluate("""() => {
          var S = DS.game.state();
          DS.game.v246.choose('win');
          S.money = 50000;
          var opp = DS.TEAMS.find(function(t){ return t.id !== 'me'; }) || DS.TEAMS[0];
          var ratings = S.lineup.map(function(id){ return {id:id, rating:7.0}; });
          var minutes = {}; S.lineup.forEach(function(id){ minutes[id] = 90; });
          var resm = {homeScore:2, awayScore:0, ratings:ratings, minutes:minutes, goals:[],
            cautions:[], shots:[0,0], passes:[0,0], tackles:[0,0], possession:[50,50], xg:[0,0], cards:0, mvpRating:7.0};
          DS.game.finishMatch(resm, opp, opp.id, 'league', true, {venueHome:true});
          var r = S.lastReport || {};
          return {spent: S.phil246.spent, philPay: r.wage && r.wage.philPay,
                  expN: (r.expGain || []).length, money: S.money, round: S.round};
        }""")
        pg.wait_for_timeout(500)
        ctx.close()
        # G 구세이브 호환: phil246 제거본
        old = json.loads(tpl); old['money'] = 5555; old.pop('phil246', None)
        ctx, pg = page({KEY: json.dumps(old)})
        res['G'] = pg.evaluate("""() => ({money: DS.game.state().money,
          kind: DS.game.v246.state().kind, wageExtra: DS.game.v246.state().wageExtra,
          corrupt: localStorage.getItem('%s.corrupt')})""" % KEY)
        ctx.close()
        # H 시즌 연동: S10 단가·상한·주급 가산율 상승, S1 기본값 유지
        ctx, pg = page({KEY: tpl})
        res['H'] = pg.evaluate("""() => {
          var S = DS.game.state(), out = {};
          out.s1 = DS.game.v246.state();
          S.season = 10;
          out.s10 = DS.game.v246.state();
          out.choose = DS.game.v246.choose('win');
          S.money = 500000;
          out.settle10 = DS.game.v246.settle(true, 'league');
          S.season = 30;
          out.s30 = DS.game.v246.state();
          var base = JSON.parse(JSON.stringify(S.squad[0]));
          out.wageByRarity = {};
          ['dong','eun','geum','legend'].forEach(function(r){ var q = JSON.parse(JSON.stringify(base)); q.rarity = r; delete q.openLegend; out.wageByRarity[r] = DS.wageOf(q); });
          out.mgrBefore = DS.game.v246.state();
          S.mgrPromo = S.mgrPromo || {}; S.mgrPromo[S.manager] = {rarity:'geum', season:1};
          out.mgrAfter = DS.game.v246.state();
          return out;
        }""")
        ctx.close()
        br.close()
    print(json.dumps(res, ensure_ascii=False, indent=1))
    A, B, C, D, E, F, G, H = res['A'], res['B'], res['C'], res['D'], res['E'], res['F'], res['G'], res['H']
    ok = (A['neutral']['kind'] is None and A['neutral']['wageExtra'] == 0 and A['neutral']['condDelta'] == 0
        and A['choose']['ok'] and not A['rechoose']['ok']
        and A['settleWin']['paid'] == 800 and A['moneyAfterWin'] == 49200
        and A['settleLoss']['due'] == 0 and A['settleSmatch'] is None
        and A['settleCap']['paid'] == 200 and A['settleCapped']['due'] == 0 and A['condDelta'] == 1
        and B['miss']['paid'] == 0 and B['stateMiss']['unpaid'] and not B['stateMiss']['active']
        and B['recover']['paid'] == 800 and not B['stateRecover']['unpaid'] and B['stateRecover']['active']
        and C['choose']['ok'] and C['wageExtra'] > 0 and C['settle']['paid'] == 400
        and C['settleNoU23']['due'] == 0
        and D['choose']['ok'] and D['extra'] == D['expectExtra'] and D['billAfter'] == D['billBefore'] + D['extra']
        and D['condDelta'] == -1 and abs(D['boardK'] - 1.10) < 1e-9
        and not E['ok']
        and F['spent'] == 800 and F['philPay'] and F['philPay']['paid'] == 800 and F['expN'] > 0
        and G['money'] == 5555 and G['kind'] is None and G['wageExtra'] == 0 and not G['corrupt']
        and H['s1']['scale'] == 1 and H['s1']['unitWin'] == 800 and H['s1']['capWin'] == 24000
        and abs(H['s10']['scale'] - 2.75) < 1e-9 and H['s10']['unitWin'] == 2200 and H['s10']['capWin'] == 66000
        and H['settle10']['paid'] == 2200 and H['s30']['scale'] == 3 and H['s30']['wageScale'] == 2
        and H['wageByRarity']['geum'] > H['wageByRarity']['dong']
        and H['wageByRarity']['legend'] > H['wageByRarity']['geum']
        and H['mgrAfter']['mgrTier'] == 'geum' and H['mgrAfter']['mgrWage'] == 150
        and H['mgrAfter']['wageBill'] - H['mgrBefore']['wageBill'] == 150
        and not errs)
    print('pageerrors', errs)
    print('v246 PASS' if ok else 'v246 FAIL')
    raise SystemExit(0 if ok else 1)
if __name__ == '__main__':
    main()
