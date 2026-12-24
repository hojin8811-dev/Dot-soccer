#!/usr/bin/env python3
"""v254 — 명전 올스타 보상 B안(6,000+800/명, 재도전 시즌 2회) + 강제 종료 환급 시즌 2회 상한.

- 표기=입금: finishMatch 경유 올스타 승리 시 돈 증가분에서 주급 등 차감을 분리하기 어려워,
  calc money와 hofFinish money 일치 + reward 경로가 고정액(hofCalc254.money)인 것을 정적 확인.
- 재도전: 1·2회차 30%, 3회차 0(capped), 다음 시즌 리셋.
- 환급: 시즌 2회까지 반환, 3회차 무환급+안내, 다음 시즌 리셋, 구세이브(필드 없음) 중립.
"""
import os, json, functools, http.server, socketserver, threading
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9854')); BASE = 'http://127.0.0.1:%d/' % PORT
KEY = 'dot-soccer-v3-save'
class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

def static_checks():
    for f in ('index.html', 'sw.js', 'manifest.webmanifest'):
        s = open(os.path.join(REPO, f), encoding='utf-8').read()
        assert 'v=254&b=286' in s and 'v=253&b=285' not in s, f
    g = open(os.path.join(REPO, 'js/game.js'), encoding='utf-8').read()
    for needle in ('hofRewardCalc254', '6000 + mine * 800', 'HOF_RETRY_MAX254 = 2',
                   'PEND_REFUND_MAX254 = 2', 'hofCalc254.money'):
        assert needle in g, needle
    assert 'base = win ? 12000' not in g
    return 'ok'

def main():
    res = {'static': static_checks()}
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(HX, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    errs = []
    with sync_playwright() as pw:
        br = pw.chromium.launch(
            executable_path='/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome',
            args=['--no-sandbox', '--disable-dev-shm-usage'])
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
        pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
        pg.goto(BASE + '?lang=ko&notitle=1&noopening=1', wait_until='load')
        pg.wait_for_timeout(2200)
        res['ver'] = pg.evaluate("document.getElementById('ds-ver').textContent")
        assert 'v254' in res['ver'], res['ver']

        # ── (a) calc 단위: mine 0/3/8/11, 무/패 비율, 명성 ──
        calc = pg.evaluate("""() => {
          var S = DS.game.state(); S.v78.hof.lastSeason = 0; S.v78.hof.retrySeason = 0; S.v78.hof.retryN = 0;
          var q = DS.game.v254.hofCalc;
          return { w0:q(1,0,0), w3:q(1,0,3), w8:q(1,0,8), w11:q(1,0,11),
                   d8:q(0,1,8), l8:q(0,0,8), note:DS.game.v254.hofNote() }; }""")
        res['calc'] = calc
        assert calc['w0']['money'] == 6000 and calc['w0']['rep'] == 40, calc
        assert calc['w3']['money'] == 8400 and calc['w8']['money'] == 12400, calc
        assert calc['w11']['money'] == 14800 and calc['w11']['rep'] == 84, calc
        assert calc['d8']['money'] == 6200 and calc['l8']['money'] == 3100, calc

        # ── (a) 정산 흐름: 첫 도전 -> 재도전 2회 30% -> 3회차 0 -> 다음 시즌 리셋 ──
        flow = pg.evaluate("""() => {
          var S = DS.game.state(), h = S.v78.hof;
          h.lastSeason = 0; h.retrySeason = 0; h.retryN = 0; h.plays = 0; h.wins = 0; h.badge = 0;
          var mine = DS.game.v78.hofPlan().mine;
          var out = { mine: mine, seq: [] };
          for (var i = 0; i < 4; i++) {
            var r = DS.game.v78.hofFinish(2, 0, true, false);
            out.seq.push({ first:r.first, capped:r.capped, money:r.money, rep:r.rep, retryLeft:r.retryLeft });
          }
          out.retryN = h.retryN; out.badge = h.badge;
          S.season += 1;
          var r5 = DS.game.v78.hofFinish(2, 0, true, false);
          out.nextSeason = { first:r5.first, money:r5.money };
          S.season -= 1;
          return out; }""")
        res['flow'] = flow
        win_money = 6000 + flow['mine'] * 800
        assert flow['seq'][0]['first'] and flow['seq'][0]['money'] == win_money, flow
        assert flow['seq'][1]['money'] == round(win_money * 0.3) and flow['seq'][1]['retryLeft'] == 1, flow
        assert flow['seq'][2]['money'] == round(win_money * 0.3) and flow['seq'][2]['retryLeft'] == 0, flow
        assert flow['seq'][3]['capped'] and flow['seq'][3]['money'] == 0 and flow['seq'][3]['rep'] == 0, flow
        assert flow['retryN'] == 2 and flow['badge'] == 1, flow
        assert flow['nextSeason']['first'] and flow['nextSeason']['money'] == win_money, flow

        # ── (b) 환급 상한 단위 ──
        ref = pg.evaluate("""() => {
          function mk(season) { return { season: season, smatchTickets: 2, skip:{n:0}, mpBoost:{armed:0},
            v107:{plaza:{used:0}}, log:[], matchPend250:{kind:'smatch',ticket:1,season:season} }; }
          var d = mk(3), seq = [];
          for (var i = 0; i < 3; i++) {
            d.matchPend250 = {kind:'smatch',ticket:1,season:3};
            DS.game.v250.refund(d);
            seq.push({ tickets:d.smatchTickets, n:d.pendRefund254.n, msg:window.__DS_MATCH_PEND_MSG });
          }
          var d2 = mk(4); d2.pendRefund254 = {season:3, n:2};
          DS.game.v250.refund(d2);
          return { seq: seq, nextSeason: { tickets:d2.smatchTickets, n:d2.pendRefund254.n, season:d2.pendRefund254.season } };
        }""")
        res['refund'] = ref
        assert [x['tickets'] for x in ref['seq']] == [3, 4, 4], ref
        assert [x['n'] for x in ref['seq']] == [1, 2, 2], ref
        assert '상한' in ref['seq'][2]['msg'], ref
        assert ref['nextSeason'] == {'tickets': 3, 'n': 1, 'season': 4}, ref

        # ── 통합: 실제 올스타전 빠른 진행 -> 입금(reward) = 표기(hof.money) ──
        pg.evaluate("""() => { var S = DS.game.state();
          S.v78.hof.lastSeason = 0; S.v78.hof.retrySeason = 0; S.v78.hof.retryN = 0;
          S.condition = 100; S.squad.forEach(function(p){ p.cond = 100; }); }""")
        pg.evaluate("DS.game.v124.startMatch('hof')")
        pg.wait_for_timeout(1500)
        pg.evaluate("DS.Match.skipToEnd()")
        pg.wait_for_timeout(4000)
        integ = pg.evaluate("""() => { var S = DS.game.state();
          return { kind: S.lastReport && S.lastReport.kind,
                   reward: S.lastResult && S.lastResult.reward,
                   hof: S.lastReport && S.lastReport.hof }; }""")
        res['integ'] = integ
        assert integ['kind'] == 'hof' and integ['hof'], integ
        assert integ['reward'] == integ['hof']['money'], integ

        # ── 구세이브 중립: 신규 필드 제거본 로드, 돈 무변화 ──
        tpl = pg.evaluate("localStorage.getItem('%s')" % KEY)
        d = json.loads(tpl); money0 = d['money']
        d.pop('pendRefund254', None); d.pop('matchPend250', None)
        if isinstance(d.get('v78'), dict) and isinstance(d['v78'].get('hof'), dict):
            d['v78']['hof'].pop('retrySeason', None); d['v78']['hof'].pop('retryN', None)
        ctx2 = br.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
        pg2 = ctx2.new_page(); pg2.on('pageerror', lambda e: errs.append(str(e)[:160]))
        pg2.add_init_script("try{localStorage.setItem('%s', %s);}catch(e){}" % (KEY, json.dumps(json.dumps(d))))
        pg2.goto(BASE + '?lang=ko&notitle=1&noopening=1', wait_until='load')
        pg2.wait_for_timeout(2200)
        old = pg2.evaluate("() => ({ money: DS.game.state().money, hof: DS.game.v78.hofRecord() })")
        res['oldSave'] = old
        assert old['money'] == money0, old
        assert old['hof']['retryN'] == 0 and old['hof']['retrySeason'] == 0, old
        ctx2.close(); ctx.close(); br.close()
    res['pageerrors'] = errs
    assert not errs, errs
    print(json.dumps(res, ensure_ascii=False, indent=1))
    print('v254_check PASS')

if __name__ == '__main__':
    main()
