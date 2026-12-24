#!/usr/bin/env python3
"""v250 — 감사 M1(뒤로가기 가드 빈틈)·M2(경기 중단 손실 방지) 검증.

M1: 창단식/브리핑/보고(#m-sec)·상점(#m-iap)·언어 시트·오프닝·경기 나가기 확인(#m-exit)·
    기존 모달을 실제 history.back()(popstate)으로 하나씩 닫거나 소비하는지.
M2: S매치 킥오프 마커+이용권 차감 → 새로고침(중단) 시 환급+안내, 자발적 나가기는 무환급,
    환급 단위(광장/부스트/스킵권/이중 환급 방지), 구세이브(마커 없음) 중립.
"""
import os, json, functools, http.server, socketserver, threading
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9850')); BASE = 'http://127.0.0.1:%d/' % PORT
KEY = 'dot-soccer-v3-save'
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
        def page(seed=None, vp=(844, 390)):
            ctx = br.new_context(viewport={'width': vp[0], 'height': vp[1]})
            pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
            if seed is not None:
                pg.add_init_script("try{var s=%s;for(var k in s)localStorage.setItem(k,s[k]);}catch(e){}" % json.dumps(seed))
            pg.goto(BASE + '?lang=ko&notitle=1&noopening=1', wait_until='load')
            pg.wait_for_timeout(2200)
            return ctx, pg
        def back(pg, wait=350):
            pg.evaluate("history.back()"); pg.wait_for_timeout(wait)

        # ── M1 ──
        ctx, pg = page()
        res['ver'] = pg.evaluate("document.getElementById('ds-ver').textContent")
        tpl = pg.evaluate("localStorage.getItem('%s')" % KEY)
        assert tpl, 'fresh boot save missing'
        # 창단식(신규 부팅 시 #m-sec sec--f)이 떠 있으면 뒤로가기는 소비만
        st = pg.evaluate("""() => { var o=document.getElementById('m-sec');
          return {on:o.classList.contains('on'), cls:(o.querySelector('.sec-stage')||{}).className||''}; }""")
        res['founding'] = st
        if st['on']:
            back(pg)
            res['foundingAfterBack'] = pg.evaluate("document.getElementById('m-sec').classList.contains('on')")
            assert res['foundingAfterBack'], 'founding stage closed by back'
        # 브리핑: step1 -> back -> step0 -> back -> 소비(닫히지 않음)
        pg.evaluate("DS.game.v250.secOpen('a')"); pg.wait_for_timeout(200)
        back(pg)
        r = pg.evaluate("""() => ({on:document.getElementById('m-sec').classList.contains('on'),
          step:DS.game.state().sec ? null : null,
          txt:(document.querySelector('#m-sec .st-step em')||{}).textContent||''})""")
        res['briefBack1'] = r; assert r['on'] and '1 /' in r['txt'], r
        back(pg)
        assert pg.evaluate("document.getElementById('m-sec').classList.contains('on')"), 'briefing closed at step0'
        # 보고(sec--b): back -> 닫힘(퇴장 애니메이션 뒤)
        pg.evaluate("DS.game.v250.secOpen('b')"); pg.wait_for_timeout(200)
        back(pg, 700)
        res['briefBClosed'] = not pg.evaluate("document.getElementById('m-sec').classList.contains('on')")
        assert res['briefBClosed']
        # 상점 시트
        assert pg.evaluate("DS.IAP.open('gold')")
        pg.wait_for_timeout(200); back(pg)
        res['iapClosed'] = not pg.evaluate("DS.IAP.isOpen()")
        assert res['iapClosed']
        # 언어 시트
        pg.evaluate("DS.I18N.openPicker()"); pg.wait_for_timeout(150); back(pg)
        res['langClosed'] = pg.evaluate("!document.getElementById('ia-pick')")
        assert res['langClosed']
        # 오프닝
        pg.evaluate("window.__DS_OPENING_SHOW()"); pg.wait_for_timeout(200)
        assert pg.evaluate("document.getElementById('opening').classList.contains('on')")
        back(pg)
        res['openingClosed'] = not pg.evaluate("document.getElementById('opening').classList.contains('on')")
        assert res['openingClosed']
        # 경기 나가기 확인: back = 계속하기(닫힘)
        pg.evaluate("DS.game.v250.exitConfirm()"); pg.wait_for_timeout(150)
        assert pg.evaluate("document.getElementById('m-exit').classList.contains('on')")
        back(pg)
        res['exitStay'] = not pg.evaluate("document.getElementById('m-exit').classList.contains('on')")
        assert res['exitStay']
        # 기존 모달 회귀
        pg.evaluate("var m=document.getElementById('modal'); m.className='on'; m.innerHTML='<div class=sheet>x</div>';")
        back(pg)
        res['modalClosed'] = not pg.evaluate("document.getElementById('modal').classList.contains('on')")
        assert res['modalClosed']
        ctx.close()

        # ── M2 단위: 환급 4종 + 이중 환급 방지 ──
        ctx, pg = page()
        u = pg.evaluate("""() => { var d={smatchTickets:2, skip:{n:1}, mpBoost:{armed:0},
            v107:{plaza:{used:3}}, log:[],
            matchPend250:{kind:'smatch',ticket:1,plaza:1,boost:1,skip:1}};
          var m1=DS.game.v250.refund(d); var m2=DS.game.v250.refund(d);
          return {m1:!!m1, m2:m2, tickets:d.smatchTickets, plaza:d.v107.plaza.used,
                  armed:d.mpBoost.armed, skip:d.skip.n, pend:d.matchPend250}; }""")
        res['unit'] = u
        assert u == {'m1': True, 'm2': None, 'tickets': 3, 'plaza': 2, 'armed': 1, 'skip': 2, 'pend': None}, u
        ctx.close()

        # ── M2 통합: S매치 킥오프 -> 새로고침(중단) -> 환급 / 자발적 나가기 -> 무환급 ──
        d = json.loads(tpl)
        d['smatchTickets'] = 3; d['condition'] = 100
        for p in d.get('squad', []): p['cond'] = 100
        d.pop('matchPend250', None)
        ctx, pg = page()
        pg.evaluate("localStorage.setItem('%s', %s)" % (KEY, json.dumps(json.dumps(d))))
        pg.reload(wait_until='load'); pg.wait_for_timeout(2200)
        pg.evaluate("DS.game.v124.startMatch('smatch')"); pg.wait_for_timeout(1200)
        k = pg.evaluate("""() => ({pend:DS.game.v250.pend(), tickets:DS.game.state().smatchTickets,
          running:!!(DS.Match&&DS.Match.running)})""")
        res['kickoff'] = k
        assert k['pend'] and k['pend']['kind'] == 'smatch' and k['pend']['ticket'] == 1, k
        assert k['tickets'] == 2 and k['running'], k
        # 경기 중 뒤로가기 -> 나가기 확인, 다시 뒤로가기 -> 계속하기(경기 유지)
        res['preBack'] = pg.evaluate("""() => ['m-sec','modal','m-overlay','m-exit','opening','m-iap'].map(function(id){
          var e=document.getElementById(id); return id+':'+(e?e.className:'none');}).join(' | ')""")
        back(pg)
        res['postBack'] = pg.evaluate("""() => ['m-sec','modal','m-overlay','m-exit','opening','m-iap'].map(function(id){
          var e=document.getElementById(id); return id+':'+(e?e.className:'none');}).join(' | ')""")
        assert pg.evaluate("!!document.getElementById('m-exit') && document.getElementById('m-exit').classList.contains('on')"), 'exit confirm not shown '+str(res)
        back(pg)
        res['matchKept'] = pg.evaluate("""() => ({exit:document.getElementById('m-exit').classList.contains('on'),
          running:!!(DS.Match&&DS.Match.running), paused:!!(DS.Match&&DS.Match.paused)})""")
        assert not res['matchKept']['exit'] and res['matchKept']['running'] and not res['matchKept']['paused'], res['matchKept']
        # 중단(새로고침)
        pg.reload(wait_until='load'); pg.wait_for_timeout(2600)
        r = pg.evaluate("""() => ({tickets:DS.game.state().smatchTickets, pend:DS.game.v250.pend(),
          toast:(document.getElementById('toast')||{}).textContent||''})""")
        res['afterInterrupt'] = r
        assert r['tickets'] == 3 and r['pend'] is None, r
        # 자발적 나가기: 환급 없음
        pg.evaluate("DS.game.v124.startMatch('smatch')"); pg.wait_for_timeout(1200)
        assert pg.evaluate("DS.game.state().smatchTickets") == 2
        pg.evaluate("DS.game.v250.exitConfirm()"); pg.wait_for_timeout(200)
        pg.click("[data-act='mexitgo']"); pg.wait_for_timeout(500)
        v = pg.evaluate("""() => ({tickets:DS.game.state().smatchTickets, pend:DS.game.v250.pend()})""")
        res['voluntaryLeave'] = v
        assert v['tickets'] == 2 and v['pend'] is None, v
        pg.reload(wait_until='load'); pg.wait_for_timeout(2400)
        assert pg.evaluate("DS.game.state().smatchTickets") == 2, 'voluntary leave refunded after reload'
        ctx.close()

        # ── 구세이브(마커 없음) 중립 + 세로 스모크 ──
        d2 = json.loads(tpl); d2['smatchTickets'] = 2; d2.pop('matchPend250', None)
        ctx, pg = page(seed={KEY: json.dumps(d2)}, vp=(390, 844))
        res['oldSave'] = pg.evaluate("""() => ({tickets:DS.game.state().smatchTickets,
          pend:DS.game.v250.pend(), ver:document.getElementById('ds-ver').textContent})""")
        assert res['oldSave']['tickets'] == 2 and res['oldSave']['pend'] is None
        ctx.close()

        print(json.dumps(res, ensure_ascii=False, indent=1))
        print('pageerrors', errs)
        assert res['ver'] == 'v250' and not errs
        print('PASS v250')
if __name__ == '__main__':
    main()
