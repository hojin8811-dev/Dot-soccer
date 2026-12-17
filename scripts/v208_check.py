#!/usr/bin/env python3
"""v208 검증 — 오픈 준비: 관리자 모드 완전 잠금 + 상점 공개(IAP_PUBLIC=true) + 결제 안전장치.

  python3 scripts/v208_check.py            # 전체 (A~G)
  python3 scripts/v208_check.py A C        # 섹션 지정

A 정적 — index ?v=208&b=239 · sw CACHE · manifest · v208.css · v208-tags.js · 코드 앵커
B 관리자 잠금 — ?admin=1 · ?unlock=1 · 로고 5연타 · DS.game.admin.set(true) · 옛 세이브 S.admin.on
             모두 adminOn() false · 관리자 UI 0건 · 관리자 스킵 무동작
C 상점 공개 — 일반 신규 유저 헤더 [상점] → 상점 열림 · '정식 오픈' 배지 · 테스트/관리자 문구 0
D 결제 가드 — 브리지 없음: 유료 클릭 → 안내만, 지급 0(금화·보유·해금 불변) · 직접 호출도 차단
             가짜 AndroidBilling: 결제 확인 → 지급(실결제 경로 정상)
E 5개 탭 · 7개 언어 — 잘림 0px · 로마자/한글 잔재 0 · 탭 이름·비서 이름·직함 번역
F 유저 화면 문구 — 로비·상점·경기 화면에 '테스트/관리자/개발자' 0건 · ⏭스킵/🔧관리자 0건
G 실경기 — 844×390 리그 1라운드 완주 · 결과서 · 콘솔 0 · 404 0
"""
import os, sys, json, re, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9878'))
OUT = os.environ.get('OUT', '/workspace/downloads/v208-live')
Q = '?v=208&b=239&noopening=1&lang=ko'
STATE = '/workspace/downloads/v189/state-2r.json'
os.makedirs(OUT, exist_ok=True)
PASS, FAIL = [], []
SECTIONS = [s.upper() for s in sys.argv[1:]] or ['A', 'B', 'C', 'D', 'E', 'F', 'G']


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


def boot(pg, extra=''):
    pg.goto(BASE + 'index.html' + Q + extra, wait_until='load')
    pg.wait_for_timeout(1500)
    pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
    pg.wait_for_timeout(1300)
    for sel in ('.iad-skip', '#op-skip', '#op-skip2'):
        pg.evaluate("(s) => { const b = document.querySelector(s); if (b) b.click(); }", sel)
        pg.wait_for_timeout(260)
    for _ in range(8):
        if not pg.evaluate("() => !!document.querySelector('#m-sec .st-btn')"):
            break
        pg.evaluate("() => { const b = document.querySelector('#m-sec .st-btn'); if (b) b.click(); }")
        pg.wait_for_timeout(430)
    for _ in range(4):
        if not pg.evaluate("() => !!document.querySelector('#modal.on')"):
            break
        pg.evaluate("""() => { const m = document.querySelector('#modal.on');
          const b = m.querySelector('.x, [data-act="closemodal"], .sheet-foot .btn'); if (b) b.click(); }""")
        pg.wait_for_timeout(380)
    pg.evaluate("""() => { ['#opening','#op','.op-wrap','#iad','.iad-wrap','#title','#screen-title'].forEach(s => {
        document.querySelectorAll(s).forEach(e => e.style.setProperty('display','none','important')); });
      document.querySelectorAll('#modal.on').forEach(m => m.classList.remove('on')); }""")
    pg.wait_for_timeout(250)


def new_page(br, w=844, h=390, state=True, extra='', init=None):
    errs, herr = [], []
    ctx = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2,
                         storage_state=STATE if (state and os.path.exists(STATE)) else None, service_workers='block')
    if init:
        ctx.add_init_script(init)
    pg = ctx.new_page()
    wire(pg, errs, herr)
    boot(pg, extra)
    return ctx, pg, errs, herr


def click(pg, sel):
    return pg.evaluate("""(s) => { const b = document.querySelector(s); if (!b) { return false; }
      const r = b.getBoundingClientRect();
      b.dispatchEvent(new MouseEvent('click', {bubbles: true, clientX: r.x + r.width/2, clientY: r.y + r.height/2}));
      return true; }""", sel)


def toast_text(pg):
    return pg.evaluate("() => { const t = document.getElementById('toast'); return t ? (t.innerText || '') : ''; }")


def open_shop(pg, tab='gold'):
    click(pg, '[data-act="iap"]')
    pg.wait_for_timeout(650)
    if tab != 'sec':
        pg.evaluate("(t) => DS.IAP.open(t)", tab)
        pg.wait_for_timeout(400)


ADMIN_STATE = """() => {
  const body = document.body.className || '';
  return {
    on: DS.game.admin.on(),
    save: (DS.game.state().admin || {}).on,
    bodyAdmin: /(^|\\s)admin-on(\\s|$)/.test(body),
    adminChip: document.querySelectorAll('[data-act="admintap"], .tb-chip.admin').length,
    skipBtn: document.querySelectorAll('[data-act="adminskip"], #m-skip, .m-skip, .lb-adm:not(.lb-qs)').length,
    secUnlock: document.querySelectorAll('[data-act="secunlock"]').length,
    stage: DS.game.state().onboard.stage
  };
}"""

CLIP = """() => {
  const root = document.getElementById('m-iap'); if (!root) { return null; }
  const out = [];
  root.querySelectorAll('*').forEach(e => {
    if (!e.innerText || !e.innerText.trim()) { return; }
    const cs = getComputedStyle(e);
    if (cs.overflowY === 'auto' || cs.overflowY === 'scroll') { return; }
    const dx = e.scrollWidth - e.clientWidth, dy = e.scrollHeight - e.clientHeight;
    if (dx > 1 || dy > 1) { out.push({t: e.innerText.replace(/\\s+/g, ' ').slice(0, 50), dx: dx, dy: dy}); }
  });
  return out;
}"""

INTERNAL = re.compile(r'테스트|관리자|개발자')


def main():
    # ══════════ A 정적 ══════════
    if want('A'):
        idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
        sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
        gj = open(os.path.join(REPO, 'js/game.js'), encoding='utf-8').read()
        ia = open(os.path.join(REPO, 'js/iap.js'), encoding='utf-8').read()
        man = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
        css = open(os.path.join(REPO, 'css/v208.css'), encoding='utf-8').read()
        tags = open(os.path.join(REPO, 'js/i18n/v208-tags.js'), encoding='utf-8').read()
        ck(idx.count('v=208&b=239') >= 340, 'A1 index.html 쿼리 v=208&b=239', idx.count('v=208&b=239'))
        ck('v=207&b=238' not in idx, 'A2 옛 쿼리(v=207&b=238) 0')
        ck("dot-soccer-v208-20261217-2" in sw, 'A3 sw CACHE v208')
        ck('v=208&b=239' in man, 'A4 manifest v208')
        ck('css/v208.css?v=208&b=239' in idx and 'js/i18n/v208-tags.js?v=208&b=239' in idx, 'A5 v208.css·v208-tags.js 로드')
        ck(idx.index('v207.css') < idx.index('v208.css') and idx.index('v207-tags.js') < idx.index('v208-tags.js'),
           'A6 v208 자산이 v207 뒤(마지막 사전)')
        ck("'./css/v208.css?v=208&b=239'" in sw and "'./js/i18n/v208-tags.js?v=208&b=239'" in sw, 'A7 sw 프리캐시 2줄')
        # 관리자 잠금
        ck('var ADMIN_LOCKED = true;' in gj, 'A8 ADMIN_LOCKED = true')
        ck('function adminOn() { var a = ensureAdmin(); return ADMIN_LOCKED ? false : !!a.on; }' in gj,
           'A9 adminOn() 잠금 중 항상 false')
        ck('ADMIN_URL' not in gj and 'admin=1(?:&|$)' not in gj, 'A10 ?admin=1 URL 판정 제거')
        ck('var ONBOARD_URL_SKIP = false;' in gj, 'A11 ?unlock=1 / ?onboard=skip 잠금')
        ck(gj.count('data-act="admintap"') == 0 and gj.count('data-act="adminskip"') == 0,
           'A12 관리자 진입·스킵 마크업 제거')
        ck('id="m-skip"' not in gj, 'A13 경기 상단바 ⏭ 스킵 마크업 제거')
        # 상점 공개 + 결제 가드
        ck('var IAP_PUBLIC = true;' in ia, 'A14 IAP_PUBLIC = true')
        ck('var IAP_TEST = false;' in ia, 'A15 IAP_TEST = false(테스트 결제 폐지)')
        ck("fin({ ok: false, error: 'no_bridge' });" in ia, 'A16 브리지 없음 = 지급 실패(no_bridge)')
        ck('function payable()' in ia and 'function noticeStore()' in ia, 'A17 payable()·noticeStore() 가드')
        ck('if (!payable()) { noticeStore(); return false; }' in ia, 'A18 askBuy 가드')
        ck("if (!payable()) { UI.confirm = null; renderConfirm(); noticeStore(); return false; }" in ia, 'A19 doBuy 이중 가드')
        ck("if (r && r.error === 'no_bridge') { noticeStore(); }" in ia, 'A20 no_bridge → 안내 문구')
        ck("toast(tr('스토어 앱(Google Play) 정식 결제 연동 중입니다'))" in ia, 'A21 안내 토스트 문구')
        ck('테스트 기간 · 관리자 전용' not in ia, 'A22 관리자 전용 배지 제거')
        ck('테스트 광고 — 실제 광고가 아닙니다' not in ia, 'A23 테스트 광고 문구 제거')
        ck('(테스트 결제)' not in ia, 'A24 (테스트 결제) 토스트 제거')
        # 다국어 사전
        ck(tags.count("'zh-TW'") >= 40 and tags.count("vi:") >= 30, 'A25 v208-tags 6개 언어')
        for key in ('스토어 앱(Google Play) 정식 결제 연동 중입니다', '정식 오픈', '한하늘', '명예·시상 담당'):
            ck(key in tags, 'A26 사전 키 — ' + key[:18])
        ck('.ib-card.ksec .ib-tt' in css and '-webkit-line-clamp: 2' in css, 'A27 v208.css 잘림 보정')

    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--no-sandbox'])

        # ══════════ B 관리자 잠금 ══════════
        if want('B'):
            ctx, pg, errs, herr = new_page(br, extra='&admin=1&unlock=1')
            ver = pg.evaluate("() => DS.VER")
            ck(str(ver.get('v')) == '208' and str(ver.get('b')) == '239', 'B1 DS.VER 208 / b=239', safe(ver))
            st = pg.evaluate(ADMIN_STATE)
            ck(st['on'] is False and not st['save'] and st['bodyAdmin'] is False,
               'B2 ?admin=1 로도 관리자 OFF', safe(st))
            ck(st['stage'] == 1, 'B3 ?unlock=1 무시 — 단계는 1R 그대로', st['stage'])
            ck(st['adminChip'] == 0, 'B4 🔧 관리자 칩 0건', st['adminChip'])
            ck(st['skipBtn'] == 0, 'B5 ⏭ 스킵 버튼 0건(로비)', st['skipBtn'])
            ck(st['secUnlock'] == 0, 'B6 전체 해금 버튼 0건', st['secUnlock'])
            # 로고 5연타
            pg.evaluate("""() => { const d = document.querySelector('.tb-club');
              if (!d) { return; } for (let i = 0; i < 6; i++) {
                const r = d.getBoundingClientRect();
                d.dispatchEvent(new MouseEvent('click', {bubbles: true, clientX: r.x + 5, clientY: r.y + 5})); } }""")
            pg.wait_for_timeout(400)
            pg.evaluate("() => DS.game.admin.tap(5)")
            pg.wait_for_timeout(400)
            st2 = pg.evaluate(ADMIN_STATE)
            ck(st2['on'] is False and st2['adminChip'] == 0, 'B7 로고 5연타·tap() 무반응', safe(st2))
            pg.evaluate("() => DS.game.admin.set(true)")
            pg.wait_for_timeout(400)
            st3 = pg.evaluate(ADMIN_STATE)
            ck(st3['on'] is False and not st3['save'], 'B8 DS.game.admin.set(true) 무효', safe(st3))
            skip = pg.evaluate("() => DS.game.admin.skip()")
            ck(skip is False, 'B9 관리자 스킵 호출도 false', skip)
            # 옛 세이브에 켜져 있던 관리자 플래그는 부팅에서 회수
            pg.evaluate("""() => { const S = DS.game.state(); S.admin = {on: true, taps: 0, at: 0}; DS.game.save(); }""")
            pg.reload(wait_until='load')
            pg.wait_for_timeout(1700)
            pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
            pg.wait_for_timeout(1500)
            st4 = pg.evaluate(ADMIN_STATE)
            ck(st4['on'] is False and not st4['save'] and st4['bodyAdmin'] is False,
               'B10 옛 세이브 S.admin.on=true → 부팅에서 회수', safe(st4))
            ck(not errs and not herr, 'B11 콘솔 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')
            pg.screenshot(path=os.path.join(OUT, 'v208-B1-admin-locked.png'))
            ctx.close()

        # ══════════ C 상점 공개(신규 유저) ══════════
        if want('C'):
            ctx, pg, errs, herr = new_page(br, state=False)     # 세이브 없이 = 신규 유저
            fresh = pg.evaluate("() => ({stage: DS.game.state().onboard.stage, money: DS.game.state().money, pub: DS.IAP.state().public, vis: DS.IAP.state().visible})")
            ck(fresh['pub'] is True and fresh['vis'] is True, 'C1 신규 유저에게 상점 공개(public·visible)', safe(fresh))
            chip = pg.evaluate("""() => { const b = document.querySelector('[data-act="iap"]');
              return b ? {vis: b.offsetParent !== null, title: b.title, label: b.innerText.trim()} : null; }""")
            ck(chip and chip['vis'], 'C2 헤더 [상점] 진입 버튼 보임', safe(chip))
            click(pg, '[data-act="iap"]')
            pg.wait_for_timeout(700)
            op = pg.evaluate("() => ({open: DS.IAP.state().open, tab: DS.IAP.state().tab})")
            ck(op['open'] is True, 'C3 [상점] 실클릭 → 상점 열림', safe(op))
            gate = pg.evaluate("() => { const g = document.querySelector('#m-iap .iap-gate'); return g ? g.innerText.trim() : ''; }")
            ck(gate == '정식 오픈', 'C4 배지 = 정식 오픈', gate)
            alltext = pg.evaluate("() => (document.getElementById('m-iap').innerText || '')")
            ck(not INTERNAL.search(alltext), 'C5 상점에 테스트·관리자 문구 0건', INTERNAL.findall(alltext)[:3])
            ck('테스트 기간' not in alltext and '관리자 전용' not in alltext, 'C6 관리자 전용 배지 0건', 'ok')
            tabs = pg.evaluate("() => [...document.querySelectorAll('#m-iap .iap-tab')].map(t => t.innerText.trim())")
            ck(len(tabs) == 5, 'C7 상점 5개 탭', safe(tabs))
            pg.screenshot(path=os.path.join(OUT, 'v208-C1-shop-new-user.png'))
            click(pg, '#m-iap [data-iap="close"]')
            pg.wait_for_timeout(400)
            ck(not errs and not herr, 'C8 콘솔 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')
            ctx.close()

        # ══════════ D 결제 가드 ══════════
        if want('D'):
            # ① 브리지 없음(일반 웹)
            ctx, pg, errs, herr = new_page(br)
            open_shop(pg, 'gold')
            before = pg.evaluate("() => ({gold: DS.game.state().money, owns: DS.IAP.state().owns.length, pass: DS.IAP.state().pass.active})")
            hit = click(pg, '#iap-body [data-iap="buy"]')
            pg.wait_for_timeout(900)
            mid = pg.evaluate("""() => ({confirm: !!document.querySelector('#iap-confirm.on'),
              toast: (document.getElementById('toast') || {}).innerText || '',
              gold: DS.game.state().money, owns: DS.IAP.state().owns.length})""")
            ck(hit, 'D1 금화 상품 버튼 실클릭', hit)
            ck(mid['confirm'] is False, 'D2 결제 확인 시트 없음(브리지 없음)', mid['confirm'])
            ck('스토어 앱(Google Play) 정식 결제 연동 중입니다' in mid['toast'], 'D3 안내 토스트 노출', mid['toast'])
            ck(mid['gold'] == before['gold'] and mid['owns'] == before['owns'], 'D4 공짜 지급 0(금화·보유 불변)',
               safe({'before': before, 'after': {'gold': mid['gold'], 'owns': mid['owns']}}))
            pg.screenshot(path=os.path.join(OUT, 'v208-D1-no-bridge.png'))
            # 직접 호출도 막힌다
            direct = pg.evaluate("() => ({ buy: DS.IAP.buy('gold_1200'), ask: DS.IAP.askBuy('gold_1200') })")
            pg.wait_for_timeout(900)
            after2 = pg.evaluate("() => ({gold: DS.game.state().money, owns: DS.IAP.state().owns.length, toast: (document.getElementById('toast')||{}).innerText||''})")
            ck(direct['buy'] is False and direct['ask'] is False, 'D5 DS.IAP.buy/askBuy 직접 호출 차단', safe(direct))
            ck(after2['gold'] == before['gold'] and after2['owns'] == before['owns'], 'D6 직접 호출 지급 0', safe(after2))
            # 비서·패스·스킨도 지급 0
            sec = pg.evaluate("""() => { const b = DS.IAP.buy('sec_11'); const c = DS.IAP.buy('pass_30d'); const d = DS.IAP.buy('skin_fire_gold');
              return [b, c, d]; }""")
            pg.wait_for_timeout(900)
            sec2 = pg.evaluate("() => ({owns: DS.IAP.state().owns.length, pass: DS.IAP.state().pass.active, fire: DS.game.v207 ? DS.game.v207.fire().on : null, usable: DS.game.v207 ? DS.game.v207.fire().usable : null})")
            ck(sec == [False, False, False], 'D7 비서·패스·스킨 직접 구매 차단', safe(sec))
            ck(sec2['owns'] == 0 and sec2['pass'] is False and sec2['usable'] and sec2['usable'].get('gold') is False,
               'D8 유료 상품 해금 0', safe(sec2))
            # 구매 복원도 안내만
            rest = pg.evaluate("() => DS.IAP.restore()")
            pg.wait_for_timeout(600)
            rtoast = toast_text(pg)
            ck(rest is False and '스토어 앱(Google Play)' in rtoast, 'D9 구매 복원 = 브리지 없음 안내', rtoast)
            ck(not errs and not herr, 'D10 콘솔 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')
            ctx.close()

            # ② 가짜 AndroidBilling 브리지 — 실결제 경로가 살아 있는가
            FAKE = """window.AndroidBilling = { purchase: function (sku) { return 'ok'; }, restore: function () { return '[]'; } };"""
            ctx, pg, errs, herr = new_page(br, init=FAKE)
            bridge = pg.evaluate("() => ({kind: DS.IAP.state().bridge, payable: DS.IAP.state().payable})")
            ck(bridge['kind'] == 'webview' and bridge['payable'] is True, 'D11 브리지 연결 시 payable', safe(bridge))
            open_shop(pg, 'gold')
            g0 = pg.evaluate("() => DS.game.state().money")
            click(pg, '#iap-body [data-iap="buy"]')
            pg.wait_for_timeout(500)
            conf = pg.evaluate("() => !!document.querySelector('#iap-confirm.on')")
            ck(conf, 'D12 결제 확인 시트 열림(브리지 있음)', conf)
            if conf:
                txt = pg.evaluate("() => (document.getElementById('iap-confirm') || {}).innerText || ''")
                ck('실제 결제가 진행됩니다' in txt or 'Android' in txt, 'D13 확인 시트에 실결제 안내', txt.replace('\n', ' ')[:120])
                pg.screenshot(path=os.path.join(OUT, 'v208-D2-confirm-bridge.png'))
                click(pg, '#iap-confirm [data-iap="cyes"]')
                pg.wait_for_timeout(1200)
            g1 = pg.evaluate("() => DS.game.state().money")
            ck(g1 == g0 + 5000, 'D14 브리지 결제 → 금화 5,000 지급', safe({'before': g0, 'after': g1}))
            ck(not errs and not herr, 'D15 콘솔 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')
            ctx.close()

        # ══════════ E 5개 탭 · 7개 언어 ══════════
        if want('E'):
            LANGS = ['ko', 'en', 'ja', 'zh-TW', 'vi', 'es', 'pt']
            TABS = ['gold', 'sec', 'pass', 'skin', 'club']
            bad_clip, bad_rom = [], []
            for lang in LANGS:
                ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                                     storage_state=STATE, service_workers='block')
                pg = ctx.new_page()
                errs, herr = [], []
                wire(pg, errs, herr)
                boot(pg, extra='' if lang == 'ko' else '&lang=' + lang if False else '')
                # 언어는 쿼리 대신 컨텍스트 초기화 후 재부팅으로 맞춘다
                ctx.close()
                ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                                     storage_state=STATE, service_workers='block')
                pg = ctx.new_page()
                errs, herr = [], []
                wire(pg, errs, herr)
                pg.goto(BASE + 'index.html' + Q + '&lang=' + lang, wait_until='load')
                pg.wait_for_timeout(1500)
                pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
                pg.wait_for_timeout(1200)
                for sel in ('.iad-skip', '#op-skip', '#op-skip2'):
                    pg.evaluate("(s) => { const b = document.querySelector(s); if (b) b.click(); }", sel)
                    pg.wait_for_timeout(240)
                for _ in range(8):
                    if not pg.evaluate("() => !!document.querySelector('#m-sec .st-btn')"):
                        break
                    pg.evaluate("() => { const b = document.querySelector('#m-sec .st-btn'); if (b) b.click(); }")
                    pg.wait_for_timeout(420)
                pg.evaluate("""() => { document.querySelectorAll('#modal.on').forEach(m => m.classList.remove('on'));
                  window.__ROM = {};
                  const IA = DS.I18N, orig = IA.romanizeText;
                  IA.romanizeText = function (s) { window.__ROM[s] = (window.__ROM[s] || 0) + 1; return orig.call(IA, s); }; }""")
                for tab in TABS:
                    pg.evaluate("(t) => DS.IAP.open(t)", tab)
                    pg.wait_for_timeout(600)
                    clip = pg.evaluate(CLIP)
                    if clip:
                        bad_clip.append((lang, tab, clip[:3]))
                    if lang == 'ko':
                        pg.screenshot(path=os.path.join(OUT, 'v208-E-%s-%s.png' % (lang, tab)))
                rom = pg.evaluate("() => window.__ROM")
                # 선수 이름('CM 황태호')은 이 게임의 로마자 표기 규칙 — 제외
                rom = {k: v for k, v in rom.items() if not re.match(r'^[A-Z]{1,3}\\s', k)}
                if rom:
                    bad_rom.append((lang, list(rom.items())[:4]))
                if lang in ('en', 'ja', 'es'):
                    for tab in ('gold', 'club'):
                        pg.evaluate("(t) => DS.IAP.open(t)", tab)
                        pg.wait_for_timeout(500)
                        pg.screenshot(path=os.path.join(OUT, 'v208-E-%s-%s.png' % (lang, tab)))
                if errs or herr:
                    bad_clip.append((lang, 'console', (errs + herr)[:2]))
                ctx.close()
            ck(not bad_clip, 'E1 7개 언어 × 5개 탭 잘림·콘솔 0', safe(bad_clip[:3]))
            ck(not bad_rom, 'E2 7개 언어 로마자/한글 잔재 0', safe(bad_rom[:3]))

        # ══════════ F 유저 화면 문구 ══════════
        if want('F'):
            ctx, pg, errs, herr = new_page(br)
            screens = {}
            screens['lobby'] = pg.evaluate("() => (document.body.innerText || '')")
            open_shop(pg, 'sec')
            screens['shop'] = pg.evaluate("() => (document.getElementById('m-iap') || {}).innerText || ''")
            click(pg, '#m-iap [data-iap="close"]')
            pg.wait_for_timeout(400)
            # 속도 잠금 시트(×4) — 유저가 밟는 안내 화면
            pg.evaluate("() => { const b = document.querySelector('[data-act=\"speedbuy\"]'); }")
            sheet = pg.evaluate("""() => { DS.game.lockSheet ? DS.game.lockSheet() : null;
              const m = document.querySelector('#modal.on'); return m ? m.innerText : ''; }""")
            screens['speed'] = sheet
            pg.evaluate("() => { document.querySelectorAll('#modal.on').forEach(m => m.classList.remove('on')); }")
            bad = {k: INTERNAL.findall(v) for k, v in screens.items() if INTERNAL.search(v or '')}
            ck(not bad, 'F1 로비·상점·배속 시트 테스트/관리자 문구 0건', safe(bad))
            ck('관리자 모드' not in (screens['speed'] or ''), 'F2 배속 시트에 관리자 안내 0', (screens['speed'] or '')[:0])
            ctx.close()

        # ══════════ G 실경기 ══════════
        if want('G'):
            ctx, pg, errs, herr = new_page(br)
            click(pg, '[data-act="kickoff"]')
            pg.wait_for_timeout(2200)
            # 첫 공식전 코치마크(1/4)·하프타임 추천서는 시계를 멈춘다 — 유저처럼 버튼을 눌러 지나간다
            def clear_overlays():
                for _ in range(8):
                    did = False
                    if pg.evaluate("() => !!document.querySelector('#m-overlay [data-act=\"tutnext\"]')"):
                        click(pg, '#m-overlay [data-act="tutnext"]')
                        did = True
                    elif pg.evaluate("() => !!document.querySelector('#m-overlay [data-act=\"advstart\"]')"):
                        click(pg, '#m-overlay [data-act="advstart"]')
                        did = True
                    elif pg.evaluate("() => !!document.querySelector('#m-overlay .sub-panel')"):
                        click(pg, '#m-overlay .sub-panel [data-act=\"closemodal\"], #m-overlay .sub-panel .x')
                        did = True
                    if not did:
                        return
                    pg.wait_for_timeout(450)
            clear_overlays()
            inmatch = pg.evaluate("() => document.body.classList.contains('in-match')")
            ck(inmatch, 'G1 [킥오프] → 경기 화면', inmatch)
            bar = pg.evaluate("""() => ({ skip: document.querySelectorAll('#m-skip, [data-act="adminskip"]').length,
              quick: document.querySelectorAll('[data-act="quicksim"]').length,
              tools: document.querySelectorAll('.mt-tools .tbtn').length })""")
            ck(bar['skip'] == 0, 'G2 경기 상단바 관리자 스킵 0', safe(bar))
            pg.wait_for_timeout(1500)
            # 4분 배속으로 끝까지 — 실제 유저 동작(배속 버튼)으로
            pg.evaluate("() => { const b = document.querySelector('#m-speeds [data-v=\"2\"]'); if (b) b.click(); }")
            got = False
            clock_seen = ''
            for _ in range(120):
                pg.wait_for_timeout(1200)
                st = pg.evaluate("() => ({ running: !!(DS.Match && DS.Match.running), clock: (document.getElementById('m-clock') || {}).innerText || '', report: !!document.querySelector('#modal[data-report=\"1\"]') })")
                clock_seen = st['clock']
                if st['report']:
                    got = True
                    break
                clear_overlays()
                if not st['running'] and not pg.evaluate("() => !!document.querySelector('#m-overlay.on')"):
                    pg.wait_for_timeout(1200)
                    if pg.evaluate("() => !!document.querySelector('#modal[data-report=\"1\"]')"):
                        got = True
                    break
            ck(got, 'G3 리그 1라운드 완주 → 결과서', clock_seen)
            rep = pg.evaluate("""() => { const m = document.querySelector('#modal[data-report="1"]');
              if (!m) { return null; } const t = m.innerText || '';
              return { hasClose: !!m.querySelector('.x, [data-act="closereport"], [data-act="closemodal"]'),
                score: (t.match(/(\\d+)\\s*:\\s*(\\d+)/) || [])[0] || '', txt: t.replace(/\\s+/g, ' ').slice(0, 160) }; }""")
            ck(rep and rep['hasClose'], 'G4 결과서 닫기 버튼 있음', safe(rep and rep['score']))
            if rep:
                pg.screenshot(path=os.path.join(OUT, 'v208-G1-report.png'))
                closed = pg.evaluate("""() => { const m = document.querySelector('#modal[data-report="1"]');
                  const b = m ? m.querySelector('.x') : null; if (!b) { return 'no-x'; }
                  const r = b.getBoundingClientRect();
                  const el = document.elementFromPoint(r.x + r.width/2, r.y + r.height/2);
                  const hit = !!(el && (el === b || b.contains(el)));
                  b.dispatchEvent(new MouseEvent('click', {bubbles: true, clientX: r.x + r.width/2, clientY: r.y + r.height/2}));
                  return hit; }""")
                pg.wait_for_timeout(500)
                still = pg.evaluate("() => !!document.querySelector('#modal[data-report=\"1\"]')")
                ck(closed is True and still is False, 'G5 결과서 [✕] 실클릭 닫힘', safe({'hit': closed, 'open': still}))
            ck(not errs and not herr, 'G6 실경기 콘솔 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')
            pg.screenshot(path=os.path.join(OUT, 'v208-G2-after-match.png'))
            ctx.close()

        br.close()

    print('\n' + '=' * 60)
    print('TOTAL %d PASS / %d FAIL' % (len(PASS), len(FAIL)))
    if FAIL:
        for f in FAIL:
            print('  FAIL', f)
    print('screenshots', OUT)


main()
