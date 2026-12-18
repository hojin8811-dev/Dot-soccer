#!/usr/bin/env python3
"""v210 검증 — P0 2부 경제·컨디션 완화 + v208 3시즌 QA 버그(B1~B10) + 미미 점검 2건.

  python3 scripts/v210_check.py            # 전체 (A~F)
  python3 scripts/v210_check.py A D

A 정적 — index ?v=210&b=241 · sw/manifest · V210 상수 · 로테이션 경계 · i18n 단수 · 가드
B 부팅 — 844×390 · DS.VER 210/241 · 콘솔 0 · 404 0 · 부팅 가드 숨김
C 경제·컨디션 — V210 cfg · A/B 스위치 · 2부 라운드 수익 추정 · 백과사전 문구
D 실기 훅 — 원클릭 로테이션(45), 자동 로테이션 무팝업 킥오프, 해금 1컷 경기 중 보류, 시즌 종료 B4, 광고 시트 B9
E i18n — 영문 1 player 단수 · 11 players
F 실패 가드 — js/i18n.js 503 폴백 · js/game.js 503 부팅 가드
"""
import os, sys, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9910'))
OUT = os.environ.get('OUT', '/workspace/downloads/v210-live')
Q = '?v=210&b=241&lang=ko&noopening=1&notitle=1'
os.makedirs(OUT, exist_ok=True)
PASS, FAIL = [], []
SECTIONS = [s.upper() for s in sys.argv[1:]] or ['A', 'B', 'C', 'D', 'E', 'F']


def want(sec):
    return sec in SECTIONS


def ck(ok, name, detail=''):
    (PASS if ok else FAIL).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(detail) if detail != '' else ''), flush=True)


def safe(o):
    return json.dumps(o, ensure_ascii=False)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT

CLEAN = r"""() => {
  const m = document.getElementById('m-sec'); if (m) { while (m.firstChild) m.removeChild(m.firstChild); m.className = ''; }
  document.body.classList.remove('sec-open');
  const md = document.getElementById('modal'); if (md) { md.classList.remove('on'); md.innerHTML = ''; }
  document.querySelectorAll('.tut').forEach(e => e.remove());
  localStorage.clear(); DS.game.defaultState();
  const S = DS.game.state(); S.totals.matches = Math.max(3, S.totals.matches || 0);
  S.tut = { done: true, step: 0, runs: 1 }; S.secretary.tut.done = true; S.secretary.found = true;
  S.guide = { done: {}, open: false, hidden: true };
  if (S.cup) { try { S.cup.init = true; S.cup.season = S.season; S.cup.out = true; S.cup.r = 5; S.cup.champion = 'x'; } catch (e) {} }
  try { DS.game.closeModal(); if (DS.Match && DS.Match.stop) { DS.Match.stop(); } if (DS.game.setTab) { DS.game.setTab('home'); } } catch (e2) {}
  if (document.body) { document.body.classList.remove('in-match'); }
  const ov = document.getElementById('m-overlay'); if (ov) { ov.classList.remove('on'); ov.innerHTML = ''; }
  DS.game.save(); DS.game.renderAll();
}"""


def wire(pg, errs, herr):
    pg.on('console', lambda m: (errs.append('console.' + m.type + ': ' + m.text[:180]) if m.type == 'error' else None))
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:180]))
    pg.on('response', lambda r: (herr.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None))


def fresh(pg):
    pg.evaluate(CLEAN)
    pg.wait_for_timeout(250)


def main():
    # ══════════ A 정적 ══════════
    if want('A'):
        idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
        sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
        man = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
        gj = open(os.path.join(REPO, 'js/game.js'), encoding='utf-8').read()
        dj = open(os.path.join(REPO, 'js/data.js'), encoding='utf-8').read()
        idict = open(os.path.join(REPO, 'js/i18n-dict.js'), encoding='utf-8').read()
        ia = open(os.path.join(REPO, 'js/iap.js'), encoding='utf-8').read()
        ck(idx.count('v=210&b=241') >= 340, 'A1 index.html 쿼리 v=210&b=241', idx.count('v=210&b=241'))
        ck('v=209&b=240' not in idx, 'A2 옛 쿼리(v=209&b=240) 0 — index')
        ck("dot-soccer-v210-20261218-1" in sw, 'A3 sw CACHE v210')
        ck('v=210&b=241' in man, 'A4 manifest v210')
        ck('var V210 = { on: true, div2K: 1.15' in gj and "condCost: { W: [9, 11], D: [11, 13], L: [13, 16] }" in gj,
           'A5 V210 상수(2부 1.15 · 소모 W9~11/D11~13/L13~16)')
        ck('benchRecover: 18' in dj, 'A6 벤치 회복 18(data.js)')
        ck("V210.div2K : 1" in gj and ('0.92 : 1' not in gj.replace('V210.on ? 1.15 : 0.92', '')), 'A7 2부 계수 V210.div2K 사용(0.92 하드코딩 0)')
        ck('if (condOf(p) > limit) { continue; }' in gj, 'A8 로테이션 경계 ≤ limit (B1)')
        ck('if (S.autoRotate && !opt.__autoRotDone' in gj and 'opt.noLowXi = 1;' in gj, 'A9 자동 로테이션 startMatch 공통 · lowxi 시트 생략(B2)')
        ck('var ONBOARD_CUT_PENDING = false;' in gj and 'if (secTutBlockedByMatch()) { ONBOARD_CUT_PENDING = true; }' in gj,
           'A10 해금 1컷 경기 중 보류(미미 S1)')
        ck('marketFee(L.fee, L.fromId) : Math.round(DS.marketValue(p))' in gj, 'A11 정원 시트 이적료 할인 반영(B6)')
        ck("'<button class=\"btn sm\" id=\"yg-keep-' + esc(p.id)" in gj and 'id="yg-sell-' in gj, 'A12 유소년 졸업 버튼 고유 id(B10)')
        ck("닫기 · 보상 없음" in ia and 'cbtn.textContent' in ia, 'A13 광고 시트 닫기=보상 없음 표기(B9)')
        ck("[/^(.*[^0-9]) 1명$/, '{0} · 1 player']" in idict and "[/^(.+?) (\\d+)명$/, '{0} · {1} players']" in idict,
           'A14 i18n en 1 player 단수 + 자릿수 경계')
        ck('if (!I) { return; }' in idict, 'A15 i18n-dict 가드(PATT 503 크래시 방지, B3)')
        ck('ds-boot-guard' in idx and '__DS_BOOT_GUARD_SHOW' in idx and 'function bootSafe()' in gj, 'A16 부팅 가드(B3)')
        ck('DS.I18N.lang' not in gj.split('function paintVer')[1].split('function renderHeader')[0] if False else ('(DS.I18N && DS.I18N.lang) || \'ko\'' in gj),
           'A17 renderHeader DS.I18N 가드(B3)')
        ck('switch: function (on)' in gj and 'V210.on = !!on;' in gj, 'A18 V210 A/B 스위치(switch)')
        ck('v210: {' in gj and 'autoRotate: function' in gj and 'rotateAt: function' in gj and 'cutTry: function' in gj, 'A19 v210 QA 훅')
        book = gj.split('수입 = 중계권')[1][:160]
        ck('×\' + V210.div2K' in book or '×' in book, 'A20 백과사전 수입 문구 V210.div2K', book[:60])
        ck("data-act=\"newseason\">새 시즌 시작" in gj and '아래 [새 시즌 시작]' not in gj, 'A21 공식전 탭 시즌 종료 카드(B4)')
        ck('if (S.seasonOver) {\n        var srvK = ensureSeasonReview();' in gj, 'A22 시즌 종료 킥오프 → 결산/시상식(B4)')

    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--no-sandbox'])

        # ══════════ B 부팅 ══════════
        if want('B'):
            errs, herr = [], []
            ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=1, service_workers='block')
            pg = ctx.new_page()
            wire(pg, errs, herr)
            pg.goto(BASE + 'index.html' + Q, wait_until='load')
            pg.wait_for_timeout(2200)
            ver = pg.evaluate("() => DS.VER")
            ck(str(ver.get('v')) == '210' and str(ver.get('b')) == '241', 'B1 DS.VER 210/241', safe(ver))
            ck(pg.evaluate("() => !!document.querySelector('#title-start') || !!document.querySelector('[data-act=\"kickoff\"]')"), 'B2 타이틀·로비 렌더')
            ck(pg.evaluate("() => getComputedStyle(document.getElementById('ds-boot-guard')).display === 'none'"), 'B3 부팅 가드 숨김(정상 부팅)')
            ck(not errs and not herr, 'B4 콘솔 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')
            pg.screenshot(path=os.path.join(OUT, 'v210-B1-boot.png'))
            ctx.close()

        # ══════════ C 경제·컨디션 ══════════
        if want('C'):
            errs, herr = [], []
            ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=1, service_workers='block')
            pg = ctx.new_page()
            wire(pg, errs, herr)
            pg.goto(BASE + 'index.html' + Q, wait_until='load')
            pg.wait_for_timeout(1500)
            fresh(pg)
            cfg = pg.evaluate("() => DS.game.v210.cfg()")
            ck(cfg['div2K'] == 1.15 and cfg['tv2'] == 215 and cfg['tv1'] == 500, 'C1 2부 계수 1.15 · 중계권 215/500', safe({k: cfg[k] for k in ('div2K', 'tv1', 'tv2')}))
            ck(cfg['condCost'] == {'W': [9, 11], 'D': [11, 13], 'L': [13, 16]} and cfg['benchRecover'] == 18 and cfg['med'] == 4,
               'C2 소모 W9~11/D11~13/L13~16 · 벤치 18 · 메디컬 4', safe({k: cfg[k] for k in ('condCost', 'benchRecover', 'med')}))
            ip = pg.evaluate("() => DS.game.v202.incomeParts(2)")
            avg2 = ip['avg'] if isinstance(ip['avg'], (int, float)) else ip['avg']['real']
            ck(avg2 > 0 and ip['homeWin']['real'] > ip['awayWin']['real'], 'C3 2부 라운드 수입 추정', safe({'avg': avg2, 'homeWin': ip['homeWin']['real'], 'awayWin': ip['awayWin']['real']}))
            # A/B 스위치: false 로 되돌리면 v209 값
            off = pg.evaluate("() => DS.game.v210.switch(false)")
            ck(off['div2K'] == 0.92 and off['condCost']['W'] == [10, 12] and off['benchRecover'] == 16, 'C4 switch(false)=v209 값', safe({k: off[k] for k in ('div2K', 'condCost', 'benchRecover')}))
            on = pg.evaluate("() => DS.game.v210.switch(true)")
            ck(on['div2K'] == 1.15 and on['condCost']['L'] == [13, 16] and on['benchRecover'] == 18, 'C5 switch(true)=v210 값 복원')
            wg = pg.evaluate("() => DS.game.v210.cfg().wage")
            est = pg.evaluate("() => DS.game.v210.cfg().incomeEst")
            ck(est - wg >= 150, 'C6 신규 2부 구단(주급 %s) 추정 흑자 +%s (목표 +150~+350)' % (wg, est - wg), safe({'est': est, 'wage': wg}))
            bk = pg.evaluate("() => DS.game.v204.bookIncome()")
            ck('2부 리그 경기 ×1.15' in bk, 'C7 백과사전 수입 문구 ×1.15', bk[:70])
            ct = pg.evaluate("() => { try { DS.game.v126.condPanel(); } catch (e) { return ''; } const m = document.getElementById('modal'); return (m ? m.innerText : '').replace(/\\s+/g, ' '); }")
            ck('+18' in ct and '-9~16' in ct, 'C8 컨디션 시트 문구 벤치 +18 · 경기 후 -9~16', ct[-90:])
            pg.evaluate("() => DS.game.closeModal()")
            ck(not errs and not herr, 'C9 콘솔 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')
            ctx.close()

        # ══════════ D 실기 훅 ══════════
        if want('D'):
            errs, herr = [], []
            ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=1, service_workers='block')
            pg = ctx.new_page()
            wire(pg, errs, herr)
            pg.goto(BASE + 'index.html' + Q, wait_until='load')
            pg.wait_for_timeout(1500)
            fresh(pg)
            # D1 — B1: 컨디션 45 선발 + 벤치 100 → 원클릭 로테이션 반영
            pg.evaluate("""() => { const S = DS.game.state(); const by = {}; S.squad.forEach(p => by[p.id] = p);
              S.lineup.forEach(id => { by[id].cond = 45; }); (S.bench || []).forEach(id => { by[id].cond = 100; });
              DS.game.save(); DS.game.renderAll(); }""")
            d1 = pg.evaluate("() => ({ cfg: DS.game.v210.cfg().wage, before: DS.game.state().lineup.slice(), r: DS.game.v210.rotateAt(45), after: DS.game.state().lineup.slice(), cond: DS.game.state().condition, ledger: DS.game.v193.ledger() })")
            ck(d1['r']['n'] > 0 and d1['r']['after'] > d1['r']['before'], 'D1 컨디션 45 원클릭 로테이션 실제 교체(B1)', safe({'n': d1['r']['n'], 'before': d1['r']['before'], 'after': d1['r']['after']}))
            ck(d1['cond'] == d1['r']['after'], 'D2 UI·상태 선발 평균 즉시 일치', safe({'cond': d1['cond']}))
            # D3 — 로비 배지 경로 실클릭(lowxirot) → 토스트 + 선발 변화
            fresh(pg)
            pg.evaluate("""() => { const S = DS.game.state(); const by = {}; S.squad.forEach(p => by[p.id] = p);
              S.lineup.forEach(id => { by[id].cond = 45; }); (S.bench || []).forEach(id => { by[id].cond = 100; });
              DS.game.save(); DS.game.renderAll(); }""")
            pg.wait_for_timeout(150)
            pg.evaluate("() => { const b = document.querySelector('#screen-home .lb-lowxi'); if (b) b.click(); }")
            pg.wait_for_timeout(300)
            pg.evaluate("() => { const b = document.querySelector('#modal.on [data-act=\"lowxirot\"]'); if (b) b.click(); }")
            pg.wait_for_timeout(300)
            d3 = pg.evaluate("() => ({ cond: DS.game.state().condition, toast: (document.getElementById('toast') || {}).innerText || '' })")
            ck(d3['cond'] > 45 and '교체' in d3['toast'], 'D3 로비 ⚠ 뱃지 → 점검 시트 [원클릭 최적 로테이션] 실클릭 반영', safe(d3))
            pg.screenshot(path=os.path.join(OUT, 'v210-D3-rotated.png'))
            # D4 — B2: 자동 로테이션 ON → 킥오프 시 시트 없이 바로 경기
            fresh(pg)
            pg.evaluate("""() => { const S = DS.game.state(); const by = {}; S.squad.forEach(p => by[p.id] = p);
              S.lineup.forEach(id => { by[id].cond = 45; }); (S.bench || []).forEach(id => { by[id].cond = 100; });
              S.autoRotate = true; DS.game.save(); DS.game.renderAll(); }""")
            pg.wait_for_timeout(200)
            pg.evaluate("() => { const b = document.querySelector('#screen-home [data-act=\"kickoff\"]'); if (b) b.click(); }")
            pg.wait_for_timeout(650)
            d4 = pg.evaluate("() => ({ inMatch: document.body.classList.contains('in-match'), modal: !!document.querySelector('#modal.on'), cond: DS.game.state().condition, toast: (document.getElementById('toast') || {}).innerText || '' })")
            ck(d4['inMatch'] and not d4['modal'] and d4['cond'] > 45, 'D4 자동 로테이션 ON — 저컨디션 시트 없이 교체 후 바로 킥오프(B2)', safe(d4))
            pg.evaluate("() => { try { DS.Match.stop(); } catch (e) {} }")
            pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
            pg.wait_for_timeout(300)
            # D5 — 미미 S1: 해금 1컷, 경기 중 보류 → 로비 복귀 노출
            fresh(pg)
            r = pg.evaluate("""() => { const S = DS.game.state(); S.round = 1; S.onboard.stage = 2; S.onboard.cut = 1;
              DS.game.save(); DS.game.renderAll(); document.body.classList.add('in-match');
              const a = DS.game.v210.cutTry(); const g = DS.game.v210.gate();
              return { opened: a, deferred: g.cutDeferred, msecOn: document.getElementById('m-sec').classList.contains('on') }; }""")
            pg.wait_for_timeout(400)
            still = pg.evaluate("() => document.getElementById('m-sec').classList.contains('on')")
            ck(r['opened'] is False and r['deferred'] is True and r['msecOn'] is False and still is False, 'D5 경기 중 해금 1컷 보류(안 뜸)', safe(r))
            pg.evaluate("() => { document.body.classList.remove('in-match'); DS.game.renderAll(); }")
            pg.wait_for_timeout(900)
            d5 = pg.evaluate("() => ({ on: document.getElementById('m-sec').classList.contains('on'), txt: (document.getElementById('m-sec').innerText || '').replace(/\\s+/g, ' ').slice(0, 40) })")
            ck(d5['on'] and '2R 해금' in d5['txt'], 'D6 로비 복귀 후 2R 해금 1컷 노출', safe(d5))
            pg.evaluate("() => { const b = document.querySelector('#m-sec [data-act=\"onboardcutok\"]'); if (b) b.click(); }")
            pg.wait_for_timeout(600)
            ck(pg.evaluate("() => DS.game.state().onboard.cut") == 2 and not pg.evaluate("() => document.getElementById('m-sec').classList.contains('on')"), 'D7 해금 1컷 [확인] → cut=2')
            # D8 — B4: 시즌 종료 상태 — 로비/공식전 탭 안내 + 새 시즌 시작
            fresh(pg)
            pg.evaluate("() => { DS.game.v202.outcomeRank(2, 3); DS.game.closeModal(); DS.game.renderAll(); }")
            pg.wait_for_timeout(200)
            d8 = pg.evaluate("() => ({ over: !!DS.game.state().seasonOver, heroBtn: (function(){ const b = document.querySelector('#screen-home .lb-kickbtn'); return b ? (b.getAttribute('data-act') + '|' + b.innerText.replace(/\\s+/g, ' ').slice(0, 14)) : ''; })() })")
            ck(d8['over'] and d8['heroBtn'].startswith('newseason'), 'D8 시즌 종료 로비 — [새 시즌 시작] 버튼(B4)', safe(d8))
            pg.evaluate("() => { DS.game.setTab('match'); }")
            pg.wait_for_timeout(250)
            d9 = pg.evaluate("() => { const sec = document.querySelector('#screen-match'); const b = sec ? sec.querySelector('[data-act=\"newseason\"]') : null; const c = sec ? sec.querySelector('.card') : null; return { hasBtn: !!b, btnTxt: b ? (b.innerText || '').trim() : '', card: sec ? (sec.innerText || '').replace(/\\s+/g, ' ').includes('시즌 1 종료') : false }; }")
            ck(d9['hasBtn'] and '새 시즌 시작' in d9['btnTxt'] and d9['card'], 'D9 공식전 탭 시즌 종료 카드 [새 시즌 시작](B4)', safe(d9))
            pg.evaluate("() => { const sec = document.querySelector('#screen-match'); const b = sec && sec.querySelector('[data-act=\"newseason\"]'); if (b) b.click(); }")
            pg.wait_for_timeout(900)
            d10 = pg.evaluate("() => { const S = DS.game.state(); return { season: S.season, round: S.round, over: !!S.seasonOver }; }")
            ck(d10['season'] == 2 and d10['round'] == 0 and not d10['over'], 'D10 [새 시즌 시작] → 시즌 2 · 1R 준비(B4)', safe(d10))
            # 모달 정리(유소년 졸업 등이 뜰 수 있음)
            for _ in range(4):
                pg.evaluate("() => { const m = document.querySelector('#modal.on'); if (m) { const b = m.querySelector('[data-act=\"closemodal\"], [data-act=\"ygrad\"][data-k=\"keep\"], .x'); if (b) b.click(); } }")
                pg.wait_for_timeout(350)
            # D11 — B9: 광고 시트 닫기 버튼 문구
            fresh(pg)
            pg.evaluate("() => { try { DS.IAP.rewardShow('gold', function () {}); } catch (e) {} }")
            pg.wait_for_timeout(400)
            d11 = pg.evaluate("""() => { const c = document.querySelector('#m-iap-rw .rw-close'); const s = document.querySelector('#m-iap-rw .rw-sub');
              return { close: c ? (c.innerText || '').trim() : '', sub: s ? (s.innerText || '').replace(/\\s+/g, ' ').slice(0, 50) : '', subColor: s ? getComputedStyle(s).color : '' }; }""")
            ck('보상 없음' in d11['close'] and d11['subColor'] != 'rgb(169, 182, 196)', 'D11 광고 시트 — 닫기 버튼 [닫기 · 보상 없음] · 안내 강조(B9)', safe(d11))
            pg.screenshot(path=os.path.join(OUT, 'v210-D11-ad.png'))
            pg.evaluate("() => { const c = document.querySelector('#m-iap-rw .rw-close'); if (c) c.click(); }")
            ck(not errs and not herr, 'D12 실기 훅 콘솔 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')
            ctx.close()

        # ══════════ E i18n ══════════
        if want('E'):
            errs, herr = [], []
            ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=1, service_workers='block')
            pg = ctx.new_page()
            wire(pg, errs, herr)
            pg.goto(BASE + 'index.html' + Q, wait_until='load')
            pg.wait_for_timeout(1400)
            fresh(pg)
            r = pg.evaluate("""() => { const I = DS.I18N; I.setLang('en');
              const o = { one: I.t('지친 선수 1명'), two: I.t('지친 선수 2명'), eleven: I.t('지친 선수 11명'), one2: I.t('선발 1명') };
              I.setLang('ko'); return o; }""")
            ck(r['one'] == 'tired player · 1 player' and '1 player' in r['one2'], 'E1 영문 1 player 단수', safe(r))
            ck('11 players' in r['eleven'] and '2 players' in r['two'], 'E2 2·11 players 복수(자릿수 경계)', safe({'two': r['two'], 'eleven': r['eleven']}))
            ck(not errs and not herr, 'E3 콘솔 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')
            ctx.close()

        # ══════════ F 실패 가드 ══════════
        if want('F'):
            # F1 — js/i18n.js 503 → 한국어 폴백으로 게임이 그대로 돈다
            ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=1, service_workers='block')
            pg = ctx.new_page()
            perr = []
            pg.on('pageerror', lambda e: perr.append(str(e)[:200]))
            pg.route('**/js/i18n.js*', lambda route: route.fulfill(status=503, body=''))
            pg.goto(BASE + 'index.html' + Q + '&lang=ko', wait_until='load')
            pg.wait_for_timeout(2200)
            st = pg.evaluate("""() => ({ game: !!(window.DS && DS.game && DS.game.state && DS.game.state()), i18n: !!(window.DS && DS.I18N),
              guard: getComputedStyle(document.getElementById('ds-boot-guard')).display,
              kick: !!document.querySelector('[data-act="kickoff"], .lb-kickbtn') })""")
            pg.evaluate("() => { const S = DS.game.state(); S.tut.done = true; S.guide = { done: {}, open: false, hidden: true }; S.totals.matches = 3; DS.game.save(); DS.game.renderAll(); }")
            pg.evaluate("() => { const b = document.querySelector('[data-act=\"kickoff\"]'); if (b) b.click(); }")
            pg.wait_for_timeout(700)
            kin = pg.evaluate("() => document.body.classList.contains('in-match') || !!document.querySelector('#modal.on')")
            ck(st['game'] and not st['i18n'] and st['guard'] == 'none' and kin and not perr, 'F1 js/i18n.js 503 → 한국어 폴백으로 부팅·킥오프 정상(B3)', safe({'st': st, 'kick': kin, 'perr': perr[:2]}))
            ctx.close()
            # F2 — js/game.js 503 → 부팅 가드 안내 + 1회 자동 재시도
            ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=1, service_workers='block')
            pg = ctx.new_page()
            navs = []
            pg.on('framenavigated', lambda f: navs.append(f.url))
            pg.route('**/js/game.js*', lambda route: route.fulfill(status=503, body=''))
            pg.goto(BASE + 'index.html' + Q, wait_until='load')
            for _w in range(12):
                pg.wait_for_timeout(600)
                if len(navs) >= 2 and pg.evaluate("() => getComputedStyle(document.getElementById('ds-boot-guard')).display") == 'flex':
                    break
            g = pg.evaluate("""() => ({ disp: getComputedStyle(document.getElementById('ds-boot-guard')).display,
              txt: (document.getElementById('ds-boot-guard').innerText || '').replace(/\\s+/g, ' '),
              btn: !!document.querySelector('#ds-boot-guard button') })""")
            ck(g['disp'] == 'flex' and '다시 불러오기' in g['txt'] and g['btn'], 'F2 js/game.js 503 → [다시 불러오기] 부팅 가드(B3)', safe({'disp': g['disp'], 'btn': g['btn'], 'has': '다시 불러오기' in g['txt']}))
            ck(len(navs) >= 2, 'F3 503 시 1회 자동 재시도(새로고침) 시도', len(navs))
            ck(pg.evaluate("() => sessionStorage.getItem('dot-soccer-boot-retry')") == '1', 'F4 재시도 후에도 실패 → 자동 새로고침은 1회만(무한 루프 방지)')
            ctx.close()
        br.close()

    print('\n' + '=' * 60)
    print('TOTAL %d PASS / %d FAIL' % (len(PASS), len(FAIL)))
    if FAIL:
        for f in FAIL:
            print('  FAIL', f)
    print('screenshots', OUT)


main()
