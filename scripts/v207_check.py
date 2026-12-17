#!/usr/bin/env python3
"""v207 검증 — 로테이션 반영(P0) · 결과서 닫기 가림 · 스카우트 전술 실연동 · 김다정/차유나 조정 ·
   황금 불꽃·오로라 900원 · 쿠폰 공개목록 0 + 배포용 4종(+1시즌 만료).

  python3 scripts/v207_check.py            # 전체 (A~H)
  python3 scripts/v207_check.py C E        # 섹션 지정

A 정적 — index ?v=207&b=238 · sw CACHE · manifest · v207.css · v207-tags.js · 코드 앵커
B 부팅 — DS.VER 207/238 · 콘솔 0 · 404 0
C 로테이션 — 컨디션 시트 [🔄 벤치 로테이션] 실클릭 → 시트·로비 컨디션/선발 일치(renderAll)
D 모달 가림 — 비서 무대가 켜진 채 시트를 열고 [닫기 ✕] elementFromPoint + 실클릭
E 전술 연동 — 스카우트 ⚡ 전술 적용: 상대 약점 축 지시 + 카드 덱 편성 + ✓ 적용됨 판정
F 폭죽·문장 — 상점에 황금 불꽃·오로라 900원, 기본(basic) 무료 아님, 사무국 목록
G 쿠폰 — 공개 목록 0건 · 배포용 4종 지급 · 구단당 1회 · 1시즌 만료
H 실경기 — 844×390 리그 1라운드 완주 · 결과서 닫기 · 콘솔 0 · 404 0
"""
import os, sys, json, re, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9877'))
OUT = os.environ.get('OUT', '/workspace/downloads/v207-live')
Q = '?v=207&b=238&noopening=1&lang=ko'
STATE = '/workspace/downloads/v189/state-2r.json'
os.makedirs(OUT, exist_ok=True)
PASS, FAIL = [], []
SECTIONS = [s.upper() for s in sys.argv[1:]] or ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H']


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
ERRS, HERR = [], []


def wire(pg, errs=None, herr=None):
    errs = ERRS if errs is None else errs
    herr = HERR if herr is None else herr
    pg.on('console', lambda m: (errs.append('console.' + m.type + ': ' + m.text[:180]) if m.type == 'error' else None))
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:180]))
    pg.on('response', lambda r: (herr.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None))


def boot(pg, w=844, h=390, extra=''):
    pg.goto(BASE + 'index.html' + Q + extra, wait_until='load')
    pg.wait_for_timeout(1400)
    pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
    pg.wait_for_timeout(1500)
    for sel in ('.iad-skip', '#op-skip', '#op-skip2'):
        pg.evaluate("(s) => { const b = document.querySelector(s); if (b) b.click(); }", sel)
        pg.wait_for_timeout(280)
    for _ in range(5):
        if not pg.evaluate("() => !!document.querySelector('#m-sec .st-btn')"):
            break
        pg.evaluate("() => { const b = document.querySelector('#m-sec .st-btn'); if (b) b.click(); }")
        pg.wait_for_timeout(550)
    pg.evaluate("""() => { ['#opening','#op','.op-wrap','#iad','.iad-wrap','#title','#screen-title'].forEach(s => {
        document.querySelectorAll(s).forEach(e => e.style.setProperty('display','none','important')); });
      document.querySelectorAll('#modal.on').forEach(m => m.classList.remove('on')); }""")
    pg.wait_for_timeout(250)


def new_page(br, w=844, h=390, state=True, extra=''):
    errs, herr = [], []
    ctx = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2,
                         storage_state=STATE if (state and os.path.exists(STATE)) else None, service_workers='block')
    pg = ctx.new_page()
    wire(pg, errs, herr)
    boot(pg, w, h, extra)
    return ctx, pg, errs, herr


def main():
    # ══════════ A 정적 ══════════
    if want('A'):
        idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
        sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
        gj = open(os.path.join(REPO, 'js/game.js'), encoding='utf-8').read()
        v107 = open(os.path.join(REPO, 'js/v107.js'), encoding='utf-8').read()
        man = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
        css = open(os.path.join(REPO, 'css/v207.css'), encoding='utf-8').read()
        tags = open(os.path.join(REPO, 'js/i18n/v207-tags.js'), encoding='utf-8').read()
        ck(idx.count('v=207&b=238') >= 300, 'A1 index.html 쿼리 v=207&b=238', idx.count('v=207&b=238'))
        ck('v=206&b=237' not in idx, 'A2 옛 쿼리(v=206&b=237) 0')
        ck("dot-soccer-v207-20261217-1" in sw, 'A3 sw CACHE v207')
        ck('v=207&b=238' in man, 'A4 manifest v207')
        ck('css/v207.css?v=207&b=238' in idx, 'A5 v207.css 로드')
        ck('js/i18n/v207-tags.js?v=207&b=238' in idx, 'A6 v207-tags.js 로드')
        ck(idx.index('v206.css') < idx.index('v207.css'), 'A7 v207.css 가 v206.css 뒤')
        ck('./css/v207.css?v=207&b=238' in sw and './js/i18n/v207-tags.js?v=207&b=238' in sw, 'A8 sw 프리캐시 2줄')
        # ① 로테이션
        ck('var rot = rotateLineup();' in gj and gj.count('renderAll();\n      openConditionModal') >= 1, 'A9 condrotate 에서 renderAll() 뒤 시트')
        ck("try { syncTeamCond(); } catch (eSCr)" in gj, 'A10 squadRestore 가 syncTeamCond 재계산')
        ck('S.bench[bIdx] = done[i].out.id;' in gj, 'A11 로테이션은 벤치 자리 1:1 스왑(재편성 없음)')
        ck("if (!squadVerify(snap, 'rot' + limit)) { return []; }" in gj, 'A12 롤백이면 교체 0 반환')
        ck("S.bench = autoBench(S.squad, S.lineup);\n    syncTeamCond();" not in gj, 'A13 로테이션에서 autoBench 재편성 제거')
        # ② 모달 z
        ck('function secModalLayerWatch' in gj and 'sec-modal' in gj, 'A14 모달 열림 감시(sec-modal)')
        ck('body.sec-modal #modal { z-index: 60; }' in css and 'body.sec-modal #m-sec { z-index: 36; }' in css,
           'A15 v207.css 모달 > 비서 무대')
        # ③ 전술
        ck('V195_AXIS_TAC' in gj and "space:         { line: 75, press: 75, wide: 50, m: 'attacking',  card: 'linebreak' }" in gj,
           'A16 상대 약점 축 → 지시·카드 표')
        ck('function v195DeckCard' in gj and "S.deck.push(r.card)" in gj, 'A17 보유 카드 덱 자동 편성')
        ck('if (r.card && cardUnlocked(r.card) && (S.deck || []).indexOf(r.card) < 0) { return false; }' in gj,
           'A18 ✓ 적용됨 판정에 덱 포함')
        # ④ 김다정·차유나
        ck("sp_11: { own: { k: 'train', v: 0.08, label: '훈련 성장 +8%' } }" in v107, 'A19 김다정 = 훈련 성장 +8%')
        ck("sp_12: { own: { k: 'fans', v: 0.12, label: '팬 획득 +12%' } }" in v107, 'A20 차유나 = 팬 획득 +12%')
        ck("sp_11: { common:" not in v107 and "own2: { k: 'train'" not in v107, 'A21 +8% 공통줄·개성 2줄 폐기')
        ck("fx: { rest: 2 }" not in open(os.path.join(REPO, 'js/data.js'), encoding='utf-8').read(), 'A22 data.js 김다정 fx.rest 제거')
        # ⑤ 폭죽
        ck("basic: { key: 'basic', name: '기본', price: 0, iap: 0" in v107, 'A23 기본 폭죽 무료 신설')
        ck("gold: { key: 'gold', name: '황금 불꽃', price: 0, iap: 900" in v107, 'A24 황금 불꽃 900원')
        ck("aurora: { key: 'aurora', name: '오로라', price: 0, iap: 900" in v107, 'A25 오로라 900원')
        mj = open(os.path.join(REPO, 'js/match.js'), encoding='utf-8').read()
        ck("basic: {\n        key: 'basic', name: '기본'" in mj and "skin: 'basic'" in mj, 'A26 match.js 기본 폭죽 연출')
        ck('function fireUsable' in gj and 'function firePassRollover' in gj, 'A27 체험권 판정·만료 로직')
        # ⑥ 쿠폰
        for code in ('GOLDFIRE1', 'DRINKPACK3', 'GOLDBOOST1000', 'STYLECARD1'):
            ck("code: '%s'" % code in gj, 'A28 쿠폰 %s 구현' % code)
        ck('ELEVENOPEN' not in gj and 'COACHSTYLE' not in gj and 'MANGOCLUB' not in gj and 'WELCOMEFAN' not in gj,
           'A29 공개 쿠폰 4종 코드 제거')
        ck('couponChipHTML' not in gj and "cpn-list" not in gj, 'A30 쿠폰 모달 공개 목록 마크업 제거')
        ck("esc(T('배포된 쿠폰 코드를 입력하세요'))" in gj, 'A31 안내 문구 교체')
        ck(tags.count("'배포된 쿠폰 코드를 입력하세요'") == 1 and tags.count("'zh-TW'") >= 10, 'A32 6개 언어 사전')
        # ⑦ QA 훅
        ck('    v207: {' in gj and 'rot: function (n)' in gj and 'tac: function ()' in gj and 'fire: function ()' in gj,
           'A33 DS.game.v207 훅')

    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--no-sandbox'])

        # ══════════ B 부팅 ══════════
        if want('B'):
            ctx, pg, errs, herr = new_page(br)
            ver = pg.evaluate("() => DS.VER")
            ck(str(ver.get('v')) == '207' and str(ver.get('b')) == '238', 'B1 DS.VER 207 / b=238', safe(ver))
            ck(not errs and not herr, 'B2 부팅 콘솔 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')
            fire = pg.evaluate("() => DS.game.v207.fire()")
            ck(fire['on'] == 'basic' and fire['usable']['basic'] and not fire['usable']['gold'] and not fire['usable']['aurora'],
               'B3 기본 폭죽만 무료(황금 불꽃·오로라 미보유)', safe(fire['usable']))
            shapes = pg.evaluate("() => (DS.Match && DS.Match.qaV105) ? DS.Match.qaV105().shapes : null")
            ck(shapes is not None and 'basic' in shapes, 'B4 경기 엔진 폭죽 스킨에 basic 포함', safe(shapes))
            # 옛 세이브가 무료로 들고 있던 '황금 불꽃'은 부팅에서 내려간다
            pg.evaluate("""() => { const S = DS.game.state(); const v = DS.V107.ensure(S);
              v.fire.owned = ['gold']; v.fire.on = 'gold'; DS.game.save(); }""")
            pg.reload(wait_until='load')
            pg.wait_for_timeout(1600)
            pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
            pg.wait_for_timeout(1500)
            after = pg.evaluate("() => DS.game.v207.fire()")
            ck(after['on'] == 'basic' and after['owned'] == ['basic'], 'B5 옛 세이브의 무료 황금 불꽃 → 기본으로 정리', safe(after))
            pg.screenshot(path=os.path.join(OUT, 'v207-B1-lobby.png'))
            ctx.close()

        # ══════════ C 로테이션 ══════════
        if want('C'):
            ctx, pg, errs, herr = new_page(br)
            # 지친 선발 4명 · 벤치 건강
            pg.evaluate("""() => { const S = DS.game.state();
              S.lineup.forEach((id, i) => { const p = S.squad.find(q => q.id === id); if (p) p.cond = (i < 4 ? 20 + i * 3 : 88); });
              (S.bench || []).forEach((id, i) => { const p = S.squad.find(q => q.id === id); if (p) p.cond = 92 - i; });
              DS.game.renderAll(); }""")
            pg.wait_for_timeout(300)
            LOB = """() => { const S = DS.game.state();
              const els = [...document.querySelectorAll('#screen-home .lc-sub')];
              const t = els.length ? els[0].innerText : '';
              const m = /(\\d+)/.exec(t);
              return { cond: S.condition, lobbyCond: m ? +m[1] : null, txt: t };
            }"""
            before = pg.evaluate(LOB)
            pg.evaluate("() => DS.game.openCondModal('league')")
            pg.wait_for_timeout(500)
            pg.screenshot(path=os.path.join(OUT, 'v207-C1-cond-sheet.png'))
            has = pg.evaluate("() => !!document.querySelector('#modal.on [data-act=\\\"condrotate\\\"]')")
            ck(has, 'C1 컨디션 시트에 [🔄 벤치 로테이션] 버튼', has)
            clicked = pg.evaluate("""() => { const b = document.querySelector('#modal.on [data-act="condrotate"]');
              if (!b) { return false; } const r = b.getBoundingClientRect();
              b.dispatchEvent(new MouseEvent('click', {bubbles: true, clientX: r.x + r.width/2, clientY: r.y + r.height/2}));
              return true; }""")
            pg.wait_for_timeout(700)
            after = pg.evaluate("""() => { const S = DS.game.state();
              const els = [...document.querySelectorAll('#screen-home .lc-sub')];
              const t = els.length ? els[0].innerText : '';
              const m = /(\\d+)/.exec(t);
              const title = (document.querySelector('#modal.on .sheet-head b') || {}).innerText || '';
              const xi = S.lineup.slice(), bx = S.bench.slice();
              const st2 = xi.map(id => S.squad.find(q => q.id === id)).filter(Boolean);
              const avg = Math.round(st2.reduce((a, p) => a + p.cond, 0) / Math.max(1, st2.length));
              return { cond: S.condition, lobbyCond: m ? +m[1] : null, title: title, txt: t,
                avgXI: avg, xiN: xi.length, benchN: bx.length, squadN: S.squad.length,
                overlap: xi.filter(id => bx.indexOf(id) >= 0).length,
                tiredXI: st2.filter(p => p.cond <= 40).length }; }""")
            ck(clicked, 'C2 [🔄 벤치 로테이션] 실클릭', clicked)
            ck(after['cond'] == after['avgXI'], 'C3 S.condition = 선발 평균(모순 없음)',
               safe({'cond': after['cond'], 'avgXI': after['avgXI']}))
            ck(after['lobbyCond'] == after['cond'] and after['lobbyCond'] != before['lobbyCond'],
               'C4 로비 컨디션 표기가 로테이션 값으로 갱신(renderAll)', safe({'before': before['lobbyCond'], 'after': after['lobbyCond'], 'cond': after['cond']}))
            ck(('컨디션 %d' % after['cond']) in after['title'], 'C5 시트 제목이 새 평균', after['title'])
            ck(after['xiN'] == 11 and after['squadN'] == 18 and after['overlap'] == 0, 'C6 선발 11 · 1군 18 · 선발/벤치 중복 0',
               safe({k: after[k] for k in ('xiN', 'squadN', 'overlap')}))
            ck(after['tiredXI'] <= 1, 'C7 지친(40 이하) 선발 0~1명', after['tiredXI'])
            pg.screenshot(path=os.path.join(OUT, 'v207-C2-cond-sheet-after.png'))
            # 닫고 로비 확인
            pg.evaluate("() => { const b = document.querySelector('#modal.on .sheet-head .x'); if (b) b.click(); }")
            pg.wait_for_timeout(500)
            lobby = pg.evaluate("""() => { const els = [...document.querySelectorAll('#screen-home .lc-sub')];
              const t = els.length ? els[0].innerText : ''; const m = /(\\d+)/.exec(t);
              const S = DS.game.state(); const st = S.lineup.map(id => S.squad.find(q => q.id === id)).filter(Boolean);
              const avgs = Math.round(st.reduce((a,p)=>a+p.cond,0)/Math.max(1,st.length));
              return { lobbyCond: m ? +m[1] : null, cond: S.condition, avg: avgs, txt: t,
                title: (document.querySelector('#modal.on') ? 'open' : 'closed') }; }""")
            ck(lobby['title'] == 'closed' and lobby['lobbyCond'] == lobby['avg'] == lobby['cond'],
               'C8 닫은 뒤 로비 컨디션 = 선발 평균', safe(lobby))
            pg.screenshot(path=os.path.join(OUT, 'v207-C3-lobby-after.png'))
            ck(not errs and not herr, 'C9 로테이션 콘솔 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')
            ctx.close()

        # ══════════ D 모달 가림(✕ 터치) ══════════
        if want('D'):
            ctx, pg, errs, herr = new_page(br)
            # 비서 무대를 켠 상태(경기 후 보고 무대가 남아 있는 상황 재현) + 경기 결과 시트
            r = pg.evaluate("""() => { const ov = document.getElementById('m-sec');
              if (!ov.querySelector('.sec-stage')) {
                ov.innerHTML = '<div class="sec-stage sec--b"><div class="sec-scrim"></div><div class="sec-panel"></div></div>';
              }
              ov.classList.add('on');
              document.body.classList.add('sec-open');
              const m = document.getElementById('modal');
              m.setAttribute('data-report', '1');
              m.className = 'on';
              m.innerHTML = '<div class="sheet"><div class="sheet-head"><b>경기 결과</b><button class="x" data-act="closemodal">닫기 ✕</button></div><div class="sheet-body">결과 본문</div></div>';
              return new Promise(res => setTimeout(() => {
                const x = document.querySelector('#modal.on .sheet-head .x');
                const b = x.getBoundingClientRect();
                const cx = b.x + b.width / 2, cy = b.y + b.height / 2;
                const top = document.elementFromPoint(cx, cy);
                res({ z: DS.game.v207.layers(), hit: top ? (top.className || top.tagName) : null,
                  hitIsX: !!(top && (top === x || x.contains(top))), xbox: {x: Math.round(b.x), y: Math.round(b.y), w: Math.round(b.width), h: Math.round(b.height)},
                  secZ: getComputedStyle(document.getElementById('m-sec')).zIndex, modalZ: getComputedStyle(m).zIndex });
              }, 160)); }""")
            ck(r['z']['modalOn'] and r['z']['secOn'] and r['z']['bodySecModal'], 'D1 모달 + 비서 무대 동시 표시(재현 상태)', safe(r['z']))
            ck(int(r['modalZ']) > int(r['secZ']), 'D2 모달 z > 비서 무대 z', safe({'modal': r['modalZ'], 'sec': r['secZ']}))
            ck(r['hitIsX'], 'D3 [닫기 ✕] 중심 elementFromPoint = 닫기 버튼', safe({'hit': r['hit'], 'box': r['xbox']}))
            pg.screenshot(path=os.path.join(OUT, 'v207-D1-report-over-secretary.png'))
            pg.evaluate("""() => { const x = document.querySelector('#modal.on .sheet-head .x');
              const b = x.getBoundingClientRect(); return {x: b.x + b.width/2, y: b.y + b.height/2}; }""")
            bb = pg.evaluate("""() => { const x = document.querySelector('#modal.on .sheet-head .x');
              const b = x.getBoundingClientRect(); return [b.x + b.width/2, b.y + b.height/2]; }""")
            pg.mouse.click(bb[0], bb[1])
            pg.wait_for_timeout(600)
            closed = pg.evaluate("() => ({ modalOn: !!document.querySelector('#modal.on'), secOn: !!(document.getElementById('m-sec')||{}).classList && document.getElementById('m-sec').classList.contains('on'), body: document.body.classList.contains('sec-modal') })")
            ck(not closed['modalOn'] and closed['secOn'] and not closed['body'], 'D4 실클릭으로 결과서 닫힘 · 비서 무대 복귀', safe(closed))
            pg.screenshot(path=os.path.join(OUT, 'v207-D2-after-close.png'))
            ck(not errs and not herr, 'D5 모달 가림 콘솔 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')
            ctx.close()

        # ══════════ E 전술 연동 ══════════
        if want('E'):
            ctx, pg, errs, herr = new_page(br)
            # 실제 플레이와 같은 상태로: 감독이 4-2-3-1 을 쓸 수 있게 맞춘다(테스트 세이브에는 감독이 없다)
            setup = pg.evaluate("""() => { const S = DS.game.state();
              const mid = (DS.MANAGERS || []).filter(m => (DS.managerFormations(m) || []).indexOf('4-2-3-1') >= 0)[0];
              if (mid) { S.manager = mid.id; }
              S.formation = '4-2-3-1';
              S.ctac = { line: 25, press: 25, wide: 25 };
              S.touch = S.touch || {}; S.touch.mentality = 'defensive';
              DS.game.renderAll();
              return { mgr: mid ? mid.id : null, formation: DS.game.state().formation }; }""")
            ck(bool(setup['mgr']) and setup['formation'] == '4-2-3-1', 'E0 감독이 쓰는 4-2-3-1 상태', safe(setup))
            t0 = pg.evaluate("() => DS.game.v207.tac()")
            ck(t0['rec'] is not None, 'E1 추천 계산', safe(t0['rec']))
            ck(t0['rec']['axis'] is not None and t0['rec']['card'], 'E2 추천이 상대 약점 축에서 나온다', safe({'axis': t0['rec']['axis'], 'card': t0['rec']['card']}))
            ck(t0['same'] is False, 'E3 지시가 그대로면 ✓ 적용됨 아님(가짜 적용 0)', safe(t0['now']))
            # 카드 미보유 상태 — 지시만 반영
            r1 = pg.evaluate("""() => { const b = document.querySelector('[data-act="v195tac"]');
              if (!b) { return { noChip: true }; }
              b.click(); return {}; }""")
            pg.wait_for_timeout(600)
            t1 = pg.evaluate("() => DS.game.v207.tac()")
            fm1 = pg.evaluate("() => DS.game.state().formation")
            ck(fm1 == '4-2-3-1', 'E4a 적용 뒤에도 대형 그대로', fm1)
            ck(t1['now']['line'] == t1['rec']['line'] and t1['now']['press'] == t1['rec']['press'] and
               t1['now']['wide'] == t1['rec']['wide'] and t1['now']['m'] == t1['rec']['m'],
               'E4 클릭 → 지시 4축이 추천값으로 실제 세팅', safe({'now': t1['now'], 'rec': t1['rec']}))
            ck(bool(t1['card']) and t1['card']['owned'] is False and t1['card']['inDeck'] is False, 'E5 미보유 카드는 덱에 넣지 않는다(지시만)', safe(t1['card']))
            ck(t1['same'] is True, 'E6 미보유 카드일 때는 ✓ 적용됨(지시 기준)', t1['same'])
            # 카드 해금 후 — 덱 자동 편성
            pg.evaluate("""() => { const S = DS.game.state(); S.cards = (S.cards || []).concat(['linebreak']); S.deck = ['bpress','bguard','bpass']; DS.game.v207 && 0; }""")
            pg.evaluate("() => { const S = DS.game.state(); S.ctac = { line: 50, press: 50, wide: 50 }; S.touch = S.touch || {}; S.touch.mentality = 'balanced'; }")
            pg.evaluate("() => DS.game.renderAll()")
            pg.wait_for_timeout(300)
            t2 = pg.evaluate("() => DS.game.v207.tac()")
            ck(t2['card']['owned'] is True and t2['card']['inDeck'] is False and t2['same'] is False,
               'E7 카드 보유·덱 미편성이면 ✓ 적용됨 아님', safe(t2['card']))
            pg.evaluate("""() => { const b = document.querySelector('[data-act="v195tac"]'); if (b) b.click(); }""")
            pg.wait_for_timeout(700)
            t3 = pg.evaluate("() => DS.game.v207.tac()")
            ck(t3['card']['inDeck'] is True, 'E8 클릭 → 보유 카드가 덱에 편성', safe(t3['card']))
            ck(t3['same'] is True, 'E9 지시 + 카드 덱 → ✓ 적용됨', t3['same'])
            chip = pg.evaluate("() => { const b = document.querySelector('[data-act=\\\"v195tac\\\"]'); return b ? b.innerText : null; }")
            ck(chip is not None and '적용됨' in chip, 'E10 칩 문구 ✓ 적용됨', chip)
            pg.screenshot(path=os.path.join(OUT, 'v207-E1-scout-chip.png'))
            ck(not errs and not herr, 'E11 전술 콘솔 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')
            ctx.close()

        # ══════════ F 폭죽 · 문장 상점 ══════════
        if want('F'):
            ctx, pg, errs, herr = new_page(br, extra='&admin=1')
            prods = pg.evaluate("() => (DS.IAP.productsOf ? DS.IAP.productsOf('skin') : []).map(p => ({ id: p.id, name: p.name, price: p.price }))")
            names = {p['id']: p for p in prods}
            ck('skin_fire_gold' in names and names['skin_fire_gold']['price'] == 900, 'F1 상점에 황금 불꽃 900원', safe(names.get('skin_fire_gold')))
            ck('skin_fire_aurora' in names and names['skin_fire_aurora']['price'] == 900, 'F2 상점에 오로라 900원', safe(names.get('skin_fire_aurora')))
            ck('skin_fire_basic' not in names, 'F3 기본 폭죽은 상품이 아니다(무료)')
            ck(names.get('skin_emb_classic', {}).get('price', None) is None, 'F4 클래식 엠블럼도 무료 유지')
            pg.evaluate("() => DS.IAP.open('skin')")
            pg.wait_for_timeout(700)
            txt = pg.evaluate("() => { const m = document.getElementById('m-iap'); return m ? m.innerText : ''; }")
            ck('황금 불꽃' in txt and '오로라' in txt and '₩900' in txt or '900원' in txt,
               'F5 상점 [폭죽 · 문장] 탭에 두 상품 표시', txt[:120].replace('\n', ' | '))
            pg.screenshot(path=os.path.join(OUT, 'v207-F1-shop-skins.png'))
            pg.evaluate("() => { try { DS.IAP.close && DS.IAP.close(); } catch (e) {} document.querySelectorAll('#m-iap.on').forEach(m => m.classList.remove('on')); }")
            pg.wait_for_timeout(400)
            # 구단 사무국 — 미보유 유료 폭죽은 목록에 없다
            pg.evaluate("() => { const S = DS.game.state(); S.round = 9; DS.game.renderAll(); }")
            pg.wait_for_timeout(400)
            pg.evaluate("() => { const t = document.querySelector('[data-act=\\\"tab\\\"][data-tab=\\\"club\\\"]'); if (t) t.click(); }")
            pg.wait_for_timeout(800)
            opened = pg.evaluate("""() => { const b = document.querySelector('[data-hub="club:office"]'); if (!b) { return false; }
              b.scrollIntoView({block:'center'}); b.click(); return true; }""")
            pg.wait_for_timeout(900)
            ck(opened, 'F6 구단 사무국 열기', opened)
            sk = pg.evaluate("""() => { const m = document.querySelector('#modal.on'); if (!m) { return null; }
              const chips = [...m.querySelectorAll('[data-act="v107fire"]')].map(b => ({ k: b.getAttribute('data-k'), t: b.innerText.replace(/\\n/g, ' ') }));
              return { n: chips.length, chips, body: m.innerText }; }""")
            ck(sk is not None and sk['n'] == 1 and sk['chips'][0]['k'] == 'basic',
               'F7 사무국 폭죽 목록 = 기본 1종(미보유 유료 0)', safe(sk and sk['chips']))
            pg.screenshot(path=os.path.join(OUT, 'v207-F2-office-skins.png'))
            ck(not errs and not herr, 'F8 폭죽 콘솔 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')
            ctx.close()

        # ══════════ G 쿠폰 ══════════
        if want('G'):
            ctx, pg, errs, herr = new_page(br)
            pg.evaluate("() => DS.game.v207.couponSheet()")
            pg.wait_for_timeout(500)
            dom = pg.evaluate("""() => { const m = document.querySelector('#modal.on'); if (!m) { return null; }
              return { cards: m.querySelectorAll('.cpn-card').length, list: m.querySelectorAll('.cpn-list').length,
                codes: (m.innerText.match(/GOLDFIRE1|DRINKPACK3|GOLDBOOST1000|STYLECARD1|ELEVENOPEN|COACHSTYLE|MANGOCLUB|WELCOMEFAN/g) || []),
                lead: (m.querySelector('.cpn-lead') || {}).innerText || '', input: !!m.querySelector('#cp-input'), foot: (m.querySelector('.cpn-foot') || {}).innerText || '' }; }""")
            ck(dom is not None, 'G1 쿠폰 시트 열림')
            ck(dom['cards'] == 0 and dom['list'] == 0, 'G2 공개 쿠폰 카드 목록 0건', safe({'cards': dom['cards'], 'list': dom['list']}))
            ck(dom['codes'] == [], 'G3 화면에 코드 노출 0건', safe(dom['codes']))
            ck(dom['input'] and '배포된 쿠폰 코드를 입력하세요' in dom['lead'], 'G4 코드 직접 입력창 + 안내 문구', safe(dom['lead']))
            pg.screenshot(path=os.path.join(OUT, 'v207-G1-coupon-sheet.png'))
            # 4종 실제 입력(입력창 + [사용] 버튼)
            results = []
            for code in ('GOLDFIRE1', 'DRINKPACK3', 'GOLDBOOST1000', 'STYLECARD1'):
                pg.evaluate("() => { const b = document.querySelector('#modal.on .sheet-head .x'); if (b) b.click(); }")
                pg.wait_for_timeout(250)
                pg.evaluate("() => { const b = document.querySelector('[data-act=\\\"couponsheet\\\"]'); if (b) b.click(); }")
                pg.wait_for_timeout(450)
                before = pg.evaluate("() => { const S = DS.game.state(); return { money: S.money, drinks: S.drinks }; }")
                pg.evaluate("(c) => { const i = document.querySelector('#cp-input'); i.value = c; }", code)
                pg.evaluate("() => { const b = document.querySelector('#modal.on [data-act=\\\"couponuse\\\"]'); if (b) b.click(); }")
                pg.wait_for_timeout(550)
                after = pg.evaluate("() => { const S = DS.game.state(); const f = DS.game.v207.fire(); return { money: S.money, drinks: S.drinks, fire: f, used: DS.game.v207.couponUsed() }; }")
                results.append((code, before, after))
            ck(results[0][2]['fire']['usable']['gold'] and results[0][2]['fire']['on'] == 'gold',
               'G5 GOLDFIRE1 → 황금 불꽃 1시즌 체험 + 장착', safe(results[0][2]['fire']))
            ck(results[1][2]['drinks'] == results[1][1]['drinks'] + 3, 'G6 DRINKPACK3 → 드링크 +3',
               safe({'before': results[1][1]['drinks'], 'after': results[1][2]['drinks']}))
            ck(results[2][2]['money'] == results[2][1]['money'] + 1000, 'G7 GOLDBOOST1000 → 금화 +1,000',
               safe({'before': results[2][1]['money'], 'after': results[2][2]['money']}))
            ck(len(results[3][2]['used']) == 4, 'G8 STYLECARD1 사용 기록 4건', safe(results[3][2]['used']))
            pg.screenshot(path=os.path.join(OUT, 'v207-G2-coupon-done.png'))
            # 같은 코드 두 번 → 거절
            again = pg.evaluate("() => DS.game.v207.coupon('GOLDBOOST1000')")
            ck(again['ok'] is False and again['error'] == 'used', 'G9 같은 구단에서 같은 코드 두 번 불가', safe(again))
            # 시즌 전환 → 체험권 만료·기본 복귀
            pg.evaluate("() => { const S = DS.game.state(); S.season = S.season + 1; DS.game.renderAll(); }")
            pg.wait_for_timeout(500)
            f2 = pg.evaluate("() => DS.game.v207.fire()")
            ck(f2['on'] == 'basic' and f2['pass'] is None and not f2['usable']['gold'],
               'G10 다음 시즌 → 황금 불꽃 체험 만료 · 기본 폭죽 복귀', safe(f2))
            ck(not errs and not herr, 'G11 쿠폰 콘솔 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')
            ctx.close()

        # ══════════ H 실경기 ══════════
        if want('H'):
            errs, herr = [], []
            ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, service_workers='block')
            pg = ctx.new_page()
            wire(pg, errs, herr)
            pg.goto(BASE + 'index.html' + Q, wait_until='load')
            pg.wait_for_timeout(1400)
            pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
            pg.wait_for_timeout(1600)
            for sel in ('.iad-skip', '#op-skip'):
                pg.evaluate("(s) => { const b = document.querySelector(s); if (b) b.click(); }", sel)
                pg.wait_for_timeout(380)
            for _ in range(8):
                st = pg.evaluate("""() => { const e = document.querySelector('#modal.on'); if (!e) { return ''; }
                  const c = e.querySelector('[data-act="closemodal"], .st-next, .sheet-x'); if (c) { c.click(); return 'x'; }
                  e.classList.remove('on'); return 'n'; }""")
                pg.wait_for_timeout(200)
                if not st:
                    break
            pg.evaluate("""() => { ['#opening','#op','.op-wrap','#op-card','#iad','.iad-wrap','#title','#screen-title'].forEach(s => {
                document.querySelectorAll(s).forEach(e => e.style.setProperty('display','none','important')); });
              const sec = document.querySelector('#m-sec'); if (sec) { sec.classList.remove('on'); sec.style.setProperty('display','none','important'); } }""")
            kb = pg.query_selector('[data-act="kickoff"]')
            if kb:
                bx = kb.bounding_box()
                pg.mouse.click(bx['x'] + bx['width'] / 2, bx['y'] + bx['height'] / 2)
            pg.wait_for_timeout(1500)
            for _ in range(30):
                g = pg.query_selector('.tut-card [data-act="tutskip"]')
                if g:
                    bb = g.bounding_box()
                    if bb:
                        pg.mouse.click(bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2)
                    pg.wait_for_timeout(450)
                if not pg.evaluate("() => !!document.querySelector('.tut-card')"):
                    break
            for _ in range(6):
                if not pg.evaluate("() => !!document.querySelector('#modal.on .cf-go, #modal.on [data-act=\\\"condrotate\\\"]')"):
                    break
                pg.evaluate("""() => { const r = document.querySelector('#modal.on [data-act="condrotate"]'); if (r) { r.click(); } }""")
                pg.wait_for_timeout(550)
                pg.evaluate("""() => { const g = document.querySelector('#modal.on .cf-go'); if (g && !g.disabled) { g.click(); } }""")
                pg.wait_for_timeout(750)
            started = pg.evaluate("() => !!(DS.Match && DS.Match.running)")
            pg.evaluate("() => { try { DS.Match.setSpeed && DS.Match.setSpeed(4); } catch (e) {} }")
            played, mid = False, 0
            for i in range(70):
                pg.wait_for_timeout(1200)
                r = pg.evaluate("""() => { const M = DS.Match, S = DS.game.state();
                  return { running: !!(M && M.running), clock: (M && M.clock) || 0, rep: !!(S && S.lastReport), half: !!(M && M.halftime) }; }""")
                if r['running'] and mid < 2 and (r['clock'] or 0) > 20 + mid * 30:
                    mid += 1
                    pg.screenshot(path=os.path.join(OUT, 'v207-H1-pitch-%d.png' % mid))
                if r['half']:
                    adv = pg.query_selector('.adv-start, [data-act="advstart"], [data-act="halftime2"], [data-act="wktalkskip"]')
                    if adv:
                        bb = adv.bounding_box()
                        if bb:
                            pg.mouse.click(bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2)
                if r['rep']:
                    played = True
                    break
            rep = pg.evaluate("""() => { const S = DS.game.state(); const r = S.lastReport;
              return r ? { shots: r.shots, score: [r.homeScore, r.awayScore], round: r.roundLabel || r.round || null } : null; }""")
            ck(started, 'H1 리그 1라운드 킥오프(회복 시트 통과)', started)
            ck(played and bool(rep), 'H2 844×390 리그 1라운드 완주', safe(rep))
            pg.screenshot(path=os.path.join(OUT, 'v207-H2-report.png'))
            # 결과서 닫기 ✕ — 실제 [닫기] 버튼 터치
            hit = pg.evaluate("""() => { const m = document.querySelector('#modal.on'); if (!m) { return null; }
              const x = m.querySelector('.sheet-head .x'); if (!x) { return { noX: true }; }
              const b = x.getBoundingClientRect(); const cx = b.x + b.width/2, cy = b.y + b.height/2;
              const top = document.elementFromPoint(cx, cy);
              return { hitIsX: !!(top && (top === x || x.contains(top))), cx: cx, cy: cy, label: x.innerText }; }""")
            ck(hit is not None and hit.get('hitIsX'), 'H3 결과서 [닫기 ✕] 도달 가능(elementFromPoint)', safe(hit))
            if hit and hit.get('hitIsX'):
                pg.mouse.click(hit['cx'], hit['cy'])
                pg.wait_for_timeout(900)
            closed = pg.evaluate("() => !document.querySelector('#modal.on')")
            ck(closed, 'H4 결과서 닫기 실클릭 → 모달 닫힘', closed)
            pg.screenshot(path=os.path.join(OUT, 'v207-H3-lobby-after-match.png'))
            ck(not errs and not herr, 'H5 실경기 콘솔 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')
            ctx.close()

        br.close()


main()
print('\n=== v207 %d PASS / %d FAIL ===' % (len(PASS), len(FAIL)), flush=True)
if FAIL:
    for f in FAIL:
        print('  FAIL', f, flush=True)
