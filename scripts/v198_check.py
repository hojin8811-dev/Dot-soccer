#!/usr/bin/env python3
"""v198 검증 — 로테이션 인원·주급 불변 · 상대 정보 단일 출처 · P2 4건(추천서·S매치·지친 기준·MOM).

  python3 scripts/v198_check.py            # 전체
  python3 scripts/v198_check.py A B C      # 섹션 지정

A 버전·캐시·신규 파일·문법·상수(TIRED 45 · SMATCH_K 2.2 · floor 1020)
B 부팅(콘솔 0 · 404 0 · DS.VER v198 · v198 css/사전 로드)
C 로테이션 3경로 — 1군 인원·주급 불변(실클릭) + 가드 로그 0
D 상대 정보 — 로비 VS/스카우트 카드/상세 시트/경기 전 카드의 포메이션·에이스 단일 출처 · 상대 카드에 내 컨디션 문구 0 · 새로고침 3회 동일
E 하프타임 추천서 — 나가는 선수(55)보다 컨디션 낮은 벤치(46)를 추천하지 않는다(실경기)
F S매치 — 카드 표기 = 실제 지급식 · 승리 시 하한 1,020 ≥ 이용권 800 · 결과서 내역 합계 = 입금액
G MOM EXP ≥ 벤치 EXP
H 7개 언어 — 새 문구 번역·잘림 0
"""
import os, sys, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9811'))
OUT = os.environ.get('OUT', '/workspace/downloads/v198-live')
STATE_2R = os.environ.get('STATE_2R', '/workspace/downloads/v189/state-2r.json')
Q = '?v=198&b=229'
os.makedirs(OUT, exist_ok=True)
PASS, FAIL = [], []


def ck(ok, name, detail=''):
    (PASS if ok else FAIL).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(detail) if detail else ''), flush=True)


def safe(o):
    return json.dumps(o, ensure_ascii=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT
ERRS, HERR = [], []


def wire(pg):
    pg.on('console', lambda m: (ERRS.append('console.' + m.type + ': ' + m.text[:180]) if m.type == 'error' else None))
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:180]))
    pg.on('response', lambda r: (HERR.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None))


def shot(pg, name):
    try:
        pg.screenshot(path=os.path.join(OUT, 'v198-%s.png' % name))
    except Exception:
        pass


def close_modals(pg, n=4):
    for _ in range(n):
        st = pg.evaluate("""() => {
          const e = document.querySelector('#modal.on');
          if (!e) { return ''; }
          const c = e.querySelector('[data-act="closemodal"], .st-next, .sheet-x');
          if (c) { c.click(); return 'x'; }
          e.classList.remove('on'); return 'n'; }""")
        if not st:
            return
        pg.wait_for_timeout(160)


def boot(pg, lang='ko', extra='&unlock=1'):
    pg.goto(BASE + 'index.html' + Q + '&lang=' + lang + extra, wait_until='load')
    pg.wait_for_timeout(600)
    pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
    pg.wait_for_timeout(1100)
    for sel in ('.iad-skip', '#op-skip', '#op-skip2'):
        pg.evaluate("(s) => { const b = document.querySelector(s); if (b) b.click(); }", sel)
        pg.wait_for_timeout(400)
    for _ in range(3):
        if not pg.evaluate("() => !!document.querySelector('#m-sec .st-btn')"):
            break
        pg.evaluate("() => { const b = document.querySelector('#m-sec .st-btn'); if (b) b.click(); }")
        pg.wait_for_timeout(800)
    close_modals(pg, 4)
    pg.wait_for_timeout(250)


def new_ctx(br, lang='ko', state=STATE_2R, extra='&unlock=1'):
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                         storage_state=state, service_workers='block')
    pg = ctx.new_page()
    wire(pg)
    boot(pg, lang, extra)
    return ctx, pg


def open_squad(pg):
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"tab\"][data-tab=\"squad\"]') || document.querySelector('[data-tab=\"squad\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(800)


def hide_overlays(pg):
    pg.evaluate("""() => { ['#opening','#op','.op-wrap','#iad','.iad-wrap','#title','#screen-title'].forEach(s => {
        document.querySelectorAll(s).forEach(e => e.style.setProperty('display','none','important')); });
      const sec = document.querySelector('#m-sec'); if (sec) { sec.classList.remove('on'); sec.style.setProperty('display','none','important'); } }""")
    pg.wait_for_timeout(150)


def enter_match(pg, speed=4):
    for _ in range(12):
        if pg.evaluate("() => !!document.querySelector('[data-act=\"kickoff\"]')"):
            break
        pg.wait_for_timeout(250)
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"kickoff\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(900)
    if pg.evaluate("() => !!document.querySelector('#modal.on[data-lowxi=\"1\"]')"):
        pg.evaluate("() => { const b = document.querySelector('#modal.on [data-act=\"lowxigo\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(1200)
    for _ in range(10):
        pg.wait_for_timeout(200)
        pg.evaluate("() => { const b = document.querySelector('[data-act=\"tutskip\"]'); if (b) b.click(); }")
        close_modals(pg, 1)
    ok = pg.evaluate("() => document.body.classList.contains('in-match')")
    if ok and speed:
        pg.evaluate("(s) => { try { DS.Match.setSpeed(s); } catch (e) {} }", speed)
    return ok


def play_to_end(pg, max_loops=200, on_half=None):
    ended = False
    for i in range(max_loops):
        pg.wait_for_timeout(300)
        st = pg.evaluate("""() => {
          const t = document.querySelector('[data-act="tutskip"]'); if (t) t.click();
          const pk = document.querySelector('[data-pk="auto"], .pk-auto'); if (pk) { pk.click(); return 'pk'; }
          const rep = document.querySelector('#modal.on[data-report="1"]');
          if (rep && rep.querySelector('.rs')) { return 'end'; }
          const adv = document.querySelector('#m-overlay.on .adv-panel, #m-overlay.on .sub-head');
          if (adv) { return 'half'; }
          return ''; }""")
        if st == 'pk':
            pg.wait_for_timeout(400)
            continue
        if st == 'end':
            ended = True
            break
        if st == 'half':
            if on_half:
                on_half(pg)
                on_half = None
            pg.evaluate("""() => { const b = document.querySelector('#m-overlay.on [data-act="advstart"]') ||
              document.querySelector('#m-overlay.on [data-act="advclose"]') ||
              document.querySelector('#m-overlay.on [data-act="subclose"]') || document.querySelector('#m-overlay.on [data-act="halftime2"]');
              if (b) b.click(); }""")
            pg.wait_for_timeout(450)
            pg.evaluate("() => { try { DS.Match.setSpeed(4); } catch (e) {} }")
    return ended


def warp_conds(pg, xi=55, bench=46):
    """선발 55 · 벤치 46 — QA 제보의 '55→46' 상황을 실경기 전에 만든다."""
    pg.evaluate("(v) => DS.game.v198.setCondAll(v)", xi)
    ids = pg.evaluate("() => DS.game.v198.snap().bench")
    for pid in ids:
        pg.evaluate("([id, v]) => DS.game.v193.setCond(id, v)", [pid, bench])
    pg.wait_for_timeout(300)
    return pg.evaluate("() => ({ xi: DS.game.v193.ledger(), cond: (JSON.parse(localStorage.getItem('dot-soccer-v3-save')) || {}).condition })")


def squad_state(pg):
    return pg.evaluate("""() => {
      const s = JSON.parse(localStorage.getItem('dot-soccer-v3-save') || '{}');
      const lbl = document.querySelector('.sqb-lbl');
      const w = document.querySelector('.sq-wage');
      return { squad: (s.squad || []).length, lineup: (s.lineup || []).length, bench: (s.bench || []).length,
        label: lbl ? lbl.innerText : '', wage: w ? w.getAttribute('data-wage') : null,
        guard: (DS.game.v198.guardLog() || []).length }; }""")


# ───────────────────────── A
def sec_A(br):
    idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    n = idx.count('v=198&b=229')
    ck(n >= 330, 'A1 index.html 쿼리 ?v=198&b=229', '%d곳' % n)
    ck('v=197&b=228' not in idx, 'A2 옛 쿼리(v=197&b=228) 0', '0')
    ck("dot-soccer-v198-20261217-2" in sw, 'A3 sw.js CACHE dot-soccer-v198-20261217-2', 'ok')
    ck('v=198&b=229' in sw, 'A4 sw.js 프리캐시 쿼리', 'ok')
    ck(os.path.exists(os.path.join(REPO, 'css/v198.css')), 'A5 css/v198.css 존재', 'ok')
    ck(os.path.exists(os.path.join(REPO, 'js/i18n/v198-tags.js')), 'A6 js/i18n/v198-tags.js 존재', 'ok')
    ck('css/v198.css' in idx and 'js/i18n/v198-tags.js' in idx, 'A7 index 에 v198 css·사전 연결', 'ok')
    ck('css/v197.css' in idx and 'js/i18n/v197-tags.js' in idx, 'A8 v197 css·사전 보존', 'ok')
    g = open(os.path.join(REPO, 'js/game.js'), encoding='utf-8').read()
    ck('var TIRED_AT = (DS.V106 && DS.V106.tiredAt) || 45' in g, 'A9 지친 기준 단일 상수(TIRED_AT)', 'ok')
    ck('var ROTATE_AT = TIRED_AT' in g and 'var LOW_XI = TIRED_AT' in g and 'benchCondMin: TIRED_AT' in g,
       'A10 로테이션·로비경고·추천서가 같은 기준', 'ok')
    ck('var SMATCH_K = 2.2' in g and 'SMATCH_WIN_FLOOR = 1020' in g, 'A11 S매치 배율·승리 하한', 'ok')
    ck('function matchBaseOf(kind, gf, ga, meta)' in g and 'var base = matchBaseOf(kind, gf, ga, meta);' in g,
       'A12 보상 표기·지급 단일 출처(matchBaseOf)', 'ok')
    ck('squadVerify(snap' in g and 'function squadSnap()' in g and 'function squadAudit()' in g,
       'A13 로테이션 정합성 가드', 'ok')
    ck('MOM_EXP_K = 1.3' in g and 'momTop' in g, 'A14 MOM 보너스·벤치 하한', 'ok')
    import esprima
    bad = []
    for f in ['js/game.js', 'js/i18n/v198-tags.js', 'sw.js']:
        try:
            esprima.parseScript(open(os.path.join(REPO, f), encoding='utf-8').read())
        except Exception as e:
            bad.append('%s: %s' % (f, e))
    ck(not bad, 'A15 js 문법 0(esprima)', '; '.join(bad)[:200] or '0')


# ───────────────────────── B
def sec_B(br):
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br)
    pg.wait_for_timeout(600)
    ver = pg.evaluate("() => (DS.VER || {}).label")
    ck(ver == 'v198', 'B1 DS.VER v198', str(ver))
    css = pg.evaluate("""() => Array.prototype.some.call(document.styleSheets, s => (s.href || '').indexOf('v198.css') >= 0)""")
    ck(bool(css), 'B2 v198.css 적용', str(css))
    consts = pg.evaluate("() => DS.game.v198.tired()")
    ck(consts['tiredAt'] == 45 and consts['lowXI'] == 45 and consts['benchMin'] == 45 and consts['rotateAt'] == 45 and consts['condHot'] == 45,
       'B3 지친 기준 45 하나(로비·추천서·로테이션)', safe(consts))
    tr = pg.evaluate("""() => { const d = DS.I18N.DICT.en || {}; return { a: d['나가는 선수보다 컨디션이 낮은 벤치는 추천하지 않습니다'],
        b: d['지친 기준 {n}'], c: d['MOM +30%'] }; }""")
    ck(bool(tr['a']) and bool(tr['b']), 'B4 v198 사전 병합(7개 언어)', safe(tr)[:180])
    shot(pg, 'B-lobby-ko')
    ck(not ERRS and not HERR, 'B5 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


# ───────────────────────── C (로테이션 3경로)
def sec_C(br):
    ERRS.clear(); HERR.clear()
    # C1 원클릭 최적 로테이션 (컨디션 30 → 킥오프 → [원클릭 최적 로테이션])
    ctx, pg = new_ctx(br)
    open_squad(pg)
    hide_overlays(pg)
    pg.evaluate("() => DS.game.v198.setCondAll(30)")
    pg.wait_for_timeout(400)
    before = squad_state(pg)
    shot(pg, 'C1-before')
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"kickoff\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(900)
    sheet = pg.evaluate("() => !!document.querySelector('#modal.on[data-lowxi=\"1\"]')")
    ck(sheet, 'C1 지친 선발 11명 → 점검 시트', str(sheet))
    pg.evaluate("() => { const b = document.querySelector('#modal.on [data-act=\"lowxirot\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(900)
    after = squad_state(pg)
    shot(pg, 'C1-after')
    ck(before['squad'] == after['squad'] == 18, 'C1 [원클릭 최적 로테이션] 1군 18 === 18', '%s→%s' % (before['squad'], after['squad']))
    ck(before['wage'] == after['wage'], 'C1 주급 변동 0 (원클릭)', '%s→%s' % (before['wage'], after['wage']))
    ck(before['lineup'] == after['lineup'] == 11 and before['bench'] == after['bench'] == 7, 'C1 선발 11 · 벤치 7 유지', '%s/%s→%s/%s' % (before['lineup'], before['bench'], after['lineup'], after['bench']))
    ck(after['guard'] == 0, 'C1 정합성 가드 발동 0', str(after['guard']))
    ck(not ERRS and not HERR, 'C1-Z 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()

    # C2 자동 로테이션 ON → 킥오프(실클릭) — 인원·주급 불변
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br)
    open_squad(pg)
    hide_overlays(pg)
    pg.evaluate("() => DS.game.v198.setCondAll(30)")
    pg.wait_for_timeout(300)
    pg.evaluate("() => { const b = document.querySelector('[data-tab=\"home\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(600)
    before = squad_state(pg)
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"autorot\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(500)
    on = pg.evaluate("() => { const b = document.querySelector('[data-act=\"autorot\"]'); return b ? b.innerText.replace(/\\n/g,' ') : ''; }")
    ck('ON' in on, 'C2 자동 로테이션 토글 ON', on[:60])
    shot(pg, 'C2-toggle-on')
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"kickoff\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(800)
    if pg.evaluate("() => !!document.querySelector('#modal.on[data-lowxi=\"1\"]')"):
        pg.evaluate("() => { const b = document.querySelector('#modal.on [data-act=\"lowxigo\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(1400)
    inm = pg.evaluate("() => document.body.classList.contains('in-match')")
    ck(inm, 'C2 자동 로테이션 ON 킥오프(경기 진입)', str(inm))
    toast = pg.evaluate("() => { const t = document.querySelector('#toast'); return t ? t.innerText : ''; }")
    after = squad_state(pg)
    print('   toast:', toast[:120], flush=True)
    ck(before['squad'] == after['squad'] == 18, 'C2 자동 로테이션 1군 18 === 18', '%s→%s' % (before['squad'], after['squad']))
    ck(before['wage'] == after['wage'], 'C2 주급 변동 0 (자동)', '%s→%s' % (before['wage'], after['wage']))
    ck(after['guard'] == 0, 'C2 정합성 가드 발동 0', str(after['guard']))
    shot(pg, 'C2-match')
    ck(not ERRS and not HERR, 'C2-Z 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()

    # C3 함수 레벨 — 컨디션 게이트 [벤치 로테이션]과 같은 rotateLineup() 을 8회 반복
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br)
    open_squad(pg)
    hide_overlays(pg)
    res = []
    for k in range(8):
        pg.evaluate("() => DS.game.v198.setCondAll(20 + %d)" % (k % 3))
        pg.wait_for_timeout(120)
        res.append(pg.evaluate("() => DS.game.v198.rot()"))
    okc = all(x['same']['squad'] and x['same']['bill'] and x['same']['xiN'] and x['same']['members'] for x in res)
    ck(okc, 'C3 rotateLineup 8회 반복 — 인원·주급·구성원 불변', safe([x['same'] for x in res])[:260])
    ck(all(x['guard'] == 0 for x in res), 'C3 가드 발동 0(8회)', safe([x['guard'] for x in res]))
    led = pg.evaluate("() => DS.game.v193.ledger()")
    ck(led['squad'] == 18 and led['xi'] == 11 and led['bench'] == 7 and led['outside'] == 0, 'C3 최종 장부 11+7=18 · 초과 0', safe(led)[:160])
    shot(pg, 'C3-after8')
    ck(not ERRS and not HERR, 'C3-Z 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


# ───────────────────────── D (상대 정보)
def sec_D(br):
    ERRS.clear(); HERR.clear()
    for lang in ('ko', 'en'):
        ctx, pg = new_ctx(br, lang)
        pg.wait_for_timeout(500)
        o = pg.evaluate("() => DS.game.v198.opp()")
        shot(pg, 'D-%s-lobby' % lang)
        form = o['formation']
        ck(form in o['heroVS'], 'D-%s 로비 VS = 상대 포메이션(%s)' % (lang, form), o['heroVS'][:60])
        ck(form in o['cardForm'], 'D-%s 스카우트 카드 포메이션 일치' % lang, o['cardForm'][:60])
        ck(form in o['detailHead'], 'D-%s 상세 시트 포메이션 일치' % lang, o['detailHead'][:80])
        ace = o['ace'] or {}
        ck(('OVR %s' % ace.get('ovr')) in o['cardAce'], 'D-%s 에이스 OVR 카드=스카우트(%s)' % (lang, ace.get('ovr')), o['cardAce'][:60])
        ck(o['awayHasMyCond'] == 0, 'D-%s 상대 카드에 내 컨디션 문구 0' % lang, str(o['awayHasMyCond']))
        ck('컨디션' not in o['awayText'] and '실전' not in o['awayText'], 'D-%s 상대 카드 텍스트에 내 팀 지표 0' % lang, o['awayText'][:40])
        ck(not ERRS and not HERR, 'D-%s 콘솔 0 · 404 0' % lang, '; '.join((ERRS + HERR)[:3]) or '0')
        ctx.close()

    # 새로고침 3회 — 에이스·포메이션 동일
    ERRS.clear(); HERR.clear()
    seen = []
    ctx, pg = new_ctx(br)
    for _ in range(3):
        pg.reload(wait_until='load')
        pg.wait_for_timeout(800)
        pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
        pg.wait_for_timeout(700)
        close_modals(pg, 3)
        o = pg.evaluate("() => { const a = DS.game.v198.opp(); return { f: a['formation'], n: (a['ace'] || {}).name, ovr: (a['ace'] || {}).ovr }; }")
        seen.append(o)
    same = len({(x['f'], x['n'], x['ovr']) for x in seen}) == 1
    ck(same, 'D-Z 새로고침 3회 — 포메이션·에이스 동일', safe(seen)[:200])
    ck(not ERRS and not HERR, 'D-Z 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


# ───────────────────────── E (하프타임 추천서)
def sec_E(br):
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br)
    st = warp_conds(pg, 55, 46)
    print('   conds:', safe(st)[:200], flush=True)
    lowxi = pg.evaluate("() => DS.game.v193.lowXi()")
    ck(lowxi['n'] == 0, 'E0 선발 55 → 지친(45) 선발 0(경고 없음)', safe(lowxi)[:120])
    ok = enter_match(pg, 4)
    ck(ok, 'E1 킥오프', str(ok))
    half = {}

    def on_half(p):
        half['info'] = p.evaluate("() => DS.game.v198.tired()")
        half['txt'] = p.evaluate("() => { const o = document.querySelector('#m-overlay.on .adv-panel'); return o ? o.innerText.replace(/\\n/g, ' | ') : ''; }")
        shot(p, 'E-half-adv')

    ended = play_to_end(pg, on_half=on_half)
    ck(ended, 'E2 풀타임 완주(하프타임 통과)', str(ended))
    info = half.get('info') or {}
    rows = info.get('advRows') or []
    ck(bool(half.get('info')) is not None and 'tiredAt' in (info or {}), 'E3 하프타임 추천서 열림', safe(info)[:160])
    badrows = [r for r in rows if not r['ok']]
    ck(not badrows, 'E4 추천서: 투입 컨디션 ≥ 나가는 선수 컨디션 0건 위반', safe(badrows)[:200] or ('rows %d · wet %s' % (len(rows), info.get('wet'))))
    txt = half.get('txt') or ''
    if not rows:
        ck(('낮은 벤치' in txt) or ('추천하지 않습니다' in txt) or ('넣지 않았습니다' in txt), 'E5 빈 추천 이유 문구 표시', txt[:160])
    print('   하프타임:', (txt or '')[:200], flush=True)
    ck(not ERRS and not HERR, 'E6 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


# ───────────────────────── F (S매치) / G (MOM)
def sec_F(br):
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br)
    pre = pg.evaluate("() => DS.game.v198.smatch()")
    ck(pre['floor'] == 1020 and pre['k'] == 2.2, 'F1 S매치 하한·배율', safe(pre)[:160])
    ck(all(x['reward'] >= 800 for x in pre['list']), 'F2 S1~S4 표기 보상 ≥ 이용권 800', safe(pre['list']))
    pg.evaluate("() => { const b = document.querySelector('[data-tab=\"smatch\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(800)
    pg.evaluate("() => { const b = document.querySelector('#screen-smatch [data-hub=\"smatch:stadium\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(700)
    txt = pg.evaluate("() => { const m = document.querySelector('#modal.on'); return m ? m.innerText.replace(/\\n/g, ' | ') : ''; }")
    shot(pg, 'F-card')
    shown = [x for x in pre['list'] if x['key'] in ('s1', 's2', 's3')][0]['reward']
    als = pg.evaluate("() => { const m = document.querySelector('#modal.on'); return m ? Array.from(m.querySelectorAll('.match-card')).map(c => c.innerText.replace(/\\n/g,' ')) : []; }")
    ck(any(str(shown) in a or '{:,}'.format(shown) in a for a in als), 'F3 카드 표기 = 계산된 승리 기본액', '%s / %s' % (shown, safe(als)[:160]))
    ck('1:0' in txt and '800' in txt, 'F4 카드에 1:0 기준·이용권 800 명시', txt[:120])
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"smatch\"][data-k=\"s1\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(1300)
    for sel in ('[data-act="lowxigo"]', '[data-act="condgo"]'):
        if pg.evaluate("(s) => !!document.querySelector('#modal.on ' + s)", sel):
            pg.evaluate("(s) => { const b = document.querySelector('#modal.on ' + s); if (b) b.click(); }", sel)
            pg.wait_for_timeout(1100)
    for _ in range(8):
        pg.evaluate("() => { const b = document.querySelector('[data-act=\"tutskip\"]'); if (b) b.click(); }")
        close_modals(pg, 1)
        pg.wait_for_timeout(150)
    inm = pg.evaluate("() => document.body.classList.contains('in-match')")
    ck(inm, 'F5 S매치 진입', str(inm))
    if inm:
        pg.evaluate("() => { try { DS.Match.setSpeed(4); } catch (e) {} }")
        ended = play_to_end(pg)
        ck(ended, 'F6 S매치 풀타임', str(ended))
        last = pg.evaluate("""() => { const s = JSON.parse(localStorage.getItem('dot-soccer-v3-save')); const r = s.lastReport || {}; const lr = s.lastResult || {};
            return { kind: r.kind, gf: lr.gf, ga: lr.ga, reward: r.reward, cond: (r.cond || {}).total }; }""")
        print('   S매치 결과:', safe(last)[:200], flush=True)
        shot(pg, 'F-report')
        win = (last.get('gf') or 0) > (last.get('ga') or 0)
        if win:
            ck((last.get('reward') or 0) >= 1020, 'F7 승리 지급 ≥ 하한 1,020 ≥ 이용권 800', safe(last)[:160])
        else:
            ck(True, 'F7 무승부/패 — 하한 미적용(정상)', safe(last)[:160])
        econ = pg.evaluate("() => { try { return DS.game.v194.econ(); } catch (e) { return null; } }")
        if econ and econ.get('income'):
            ck(econ['incSum'] == last.get('reward'), 'F8 결과서 수입 내역 합계 = 입금액', '%s / %s' % (econ['incSum'], last.get('reward')))
        # G MOM
        mom = pg.evaluate("() => DS.game.v198.mom()")
        print('   MOM:', safe(mom)[:220], flush=True)
        if mom and mom.get('mom'):
            ck(mom['ok'] and mom['mom']['exp'] >= mom['benchMax'], 'G1 MOM EXP ≥ 벤치 최대 EXP', safe(mom)[:220])
        else:
            ck(False, 'G1 결과서 MOM 행', safe(mom)[:200])
    ck(not ERRS and not HERR, 'F-Z 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


# ───────────────────────── H (7개 언어)
def sec_H(br):
    ERRS.clear(); HERR.clear()
    for lang in ('en', 'ja', 'zh-TW', 'vi', 'es', 'pt'):
        ctx, pg = new_ctx(br, lang)
        pg.evaluate("() => { const b = document.querySelector('[data-tab=\"smatch\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(700)
        pg.evaluate("() => { const b = document.querySelector('#screen-smatch [data-hub=\"smatch:stadium\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(600)
        card = pg.evaluate("() => { const m = document.querySelector('#modal.on'); return m ? m.innerText.replace(/\\n/g, ' ') : ''; }")
        shot(pg, 'H-%s-smatch' % lang)
        ko = ['승리 시', '이용권', '전력대별', '연습 경기']
        hits = [k for k in ko if k in card]
        ck(not hits, 'H-%s S매치 카드 한글 0' % lang, str(hits))
        close_modals(pg, 2)
        o = pg.evaluate("() => DS.game.v198.opp()")
        bad = [k for k in ('전술 스타일', '에이스', '전력') if k in (o['cardForm'] + o['cardAce'])]
        ck(not bad, 'H-%s 스카우트 카드 한글 0' % lang, str(bad))
        ctx.close()
    ck(not ERRS and not HERR, 'H-Z 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')


SECS = {'A': sec_A, 'B': sec_B, 'C': sec_C, 'D': sec_D, 'E': sec_E, 'F': sec_F, 'H': sec_H}


def main():
    want = [a for a in sys.argv[1:] if a in SECS] or list(SECS.keys())
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--disable-dev-shm-usage'])
        for k in want:
            print('\n=== %s ===' % k, flush=True)
            try:
                SECS[k](br)
            except Exception as e:
                ck(False, '%s 예외' % k, str(e)[:240])
        br.close()
    print('\n===== v198 검증: PASS %d / FAIL %d =====' % (len(PASS), len(FAIL)), flush=True)
    for f in FAIL:
        print('  FAIL', f, flush=True)
    return 0 if not FAIL else 1


if __name__ == '__main__':
    sys.exit(main())
