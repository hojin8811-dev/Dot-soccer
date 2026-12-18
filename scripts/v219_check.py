#!/usr/bin/env python3
"""v219 검사 — TWA(Play Billing) 결제 흐름 · 상점 토스트 z-index · 버전/쿼리 정리 (844×390).

  ① 정적: index.html 쿼리 ?v=219&b=250 (347곳, v=218v=218 중복 0) · manifest start_url · sw CACHE ·
     iap.js TWA 결제/consume/restore · .toast z-index > 상점(240)
  ② 웹(브리지 없음): 상점 모달 위로 토스트가 보인다 · 지급 0
  ③ TWA 모의(navigator.getDigitalGoodsService + PaymentRequest mock):
     금화·패스·비서 구매(consume 여부) · 취소/실패/불가 · 구매 복원(소모성 1회 지급 + consume 재시도)
  ④ WebView 모의: 기존 AndroidBilling 경로 회귀 없음

  python3 scripts/v219_check.py
  (Playwright 라이브러리 경로가 필요하면 LD_LIBRARY_PATH 를 셸에서 지정)
"""
import os, re, json, functools, http.server, socketserver, threading, urllib.request, urllib.parse

os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp-libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs-chromium/usr/lib/x86_64-linux-gnu:/workspace/.chromelibs/root/usr/lib/x86_64-linux-gnu:/workspace/.chromedeps/root/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9721'))
OUT = os.environ.get('OUT', '/workspace/downloads/v219-local')
CACHE = os.environ.get('DS_ASSET_CACHE', '/workspace/tmp-work/.v219-assets')
FALLBACK = os.environ.get('DS_FALLBACK', '/workspace/work/dot-soccer')
STATE_FILE = os.environ.get('STATE', '/workspace/.tmp/eleven-qa/state.json')
LIVE = 'https://hojin8811-dev.github.io/Dot-soccer/'
os.makedirs(OUT, exist_ok=True); os.makedirs(CACHE, exist_ok=True)

PASS, FAIL = [], []
def ck(ok, name, detail=''):
    (PASS if ok else FAIL).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(detail) if detail != '' else ''), flush=True)


# ───────────────────────── ① 정적 ─────────────────────────
idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
mfs = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
iap = open(os.path.join(REPO, 'js/iap.js'), encoding='utf-8').read()
css = open(os.path.join(REPO, 'css/style.css'), encoding='utf-8').read()

q219 = idx.count('?v=219&b=250'); qold = idx.count('v=218v=218'); qdup = idx.count('v=219v=219')
ck(q219 >= 300 and qold == 0 and qdup == 0, 'S1 index.html 쿼리 ?v=219&b=250 일괄(중복 v=219v=219 0)', 'v219=%d old=%d dup=%d' % (q219, qold, qdup))
ck('"start_url": "./index.html?v=219&b=250"' in mfs and 'v=219v=219' not in mfs, 'S2 manifest start_url 중복 v= 제거 · v219', [l for l in mfs.splitlines() if 'start_url' in l][0].strip())
ck("dot-soccer-v219-20261218-1" in sw, 'S3 sw.js CACHE v219', [l for l in sw.splitlines() if 'var CACHE' in l][0].strip())
ck('var IAP_PUBLIC = true;' in iap and 'var IAP_TEST = false;' in iap and 'AD_ON = false' in iap, 'S4 IAP_PUBLIC=true · IAP_TEST=false · AD_ON=false 유지')
ck("var TWA_STORE = 'https://play.google.com/billing';" in iap and "supportedMethods: TWA_STORE, data: { sku: id }" in iap and 'req.show()' in iap,
   'S5 iap.js TWA PaymentRequest + Digital Goods 결제 경로')
cons = re.search(r'var TWA_CONSUME = \{([^}]*)\}', iap)
cons_txt = cons.group(1) if cons else ''
want_cons = ['gold_1200', 'gold_3300', 'gold_5500', 'gold_9900', 'personality_ticket', 'pass_30d']
ck(all(x in cons_txt for x in want_cons) and 'sec_' not in cons_txt and 'starter' not in cons_txt and 'skin' not in cons_txt and 'slot' not in cons_txt and 'owner_pack' not in cons_txt,
   'S6 TWA consume 대상 = 금화 4종 · 성향 변경권 · pass_30d 뿐(영구 상품 제외)', ' '.join(cons_txt.split()))
ck('service.consume' in iap or 'svc.consume(token)' in iap, 'S7 iap.js service.consume(token) 호출', 'svc.consume' in iap)
ck('listPurchases' in iap and 'tokenSeen' in iap, 'S8 restore: listPurchases + 토큰 중복 지급 방지(tokenSeen)')
m_toast = re.search(r'\.toast \{[^}]*z-index:\s*(\d+)', css)
m_iap = re.search(r'\.iap, \.iap-ad \{[^}]*z-index:\s*(\d+)', css)
zt = int(m_toast.group(1)) if m_toast else -1; zi = int(m_iap.group(1)) if m_iap else -1
ck(zt > 246 and zi == 240, 'S9 .toast z-index > 상점(240)·광고(245/246)', 'toast=%d iap=%d' % (zt, zi))
ck("'consumable_30d'" in iap and 'subscription_30d' not in iap, 'S10 skuTable pass_30d = consumable_30d (구독 라벨 0)')
ck('rw: { day: \'\', gold: 0, cond: 0, scout: 0, skip: 0 }' in iap, 'S11 blank() 에 rw 초기값(reset() 뒤 state() TypeError 수정)')


# ───────────────────────── 로컬 서버(없는 자산은 옛 스냅샷 → 라이브 순으로 보충) ─────────────────────────
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def translate_path(self, path):
        clean = path.split('?', 1)[0].split('#', 1)[0]
        rel = urllib.parse.unquote(clean).lstrip('/')
        if rel.startswith('Dot-soccer/'): rel = rel[len('Dot-soccer/'):]
        if rel == '': rel = 'index.html'
        for root in (REPO, FALLBACK):
            cand = os.path.join(root, rel)
            if os.path.isfile(cand): return cand
        cachep = os.path.join(CACHE, rel.replace('/', '__'))
        if not os.path.isfile(cachep):
            try:
                req = urllib.request.Request(LIVE + rel, headers={'User-Agent': 'Mozilla/5.0'})
                data = urllib.request.urlopen(req, timeout=25).read()
                open(cachep, 'wb').write(data)
            except Exception:
                return os.path.join(REPO, rel)
        return cachep

socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT


# ───────────────────────── 시드(localStorage)·모의 브리지 ─────────────────────────
def seed_items():
    if not os.path.exists(STATE_FILE): return {}
    d = json.load(open(STATE_FILE, encoding='utf-8'))
    for o in d.get('origins', []):
        if 'hojin8811-dev.github.io' in o.get('origin', ''):
            return {x['name']: x['value'] for x in o.get('localStorage', [])}
    return {}

SEED = "(function(){try{var D=%s; for (var k in D) { if (localStorage.getItem(k)==null) localStorage.setItem(k, D[k]); } }catch(e){}})();" % json.dumps(seed_items())

TWA_MOCK = r"""
(function(){
  try {
    var M = window.__twaMock = { purchases: [], consumed: [], calls: [], nextOutcome: 'ok', canPay: true, failConsume: false, n: 0, last: null };
    var svc = {
      getDetails: function(ids){ M.calls.push(['getDetails', (ids||[]).join(',')]); return Promise.resolve((ids||[]).map(function(id){ return { itemId: id, title: id, description: '', price: { currency: 'KRW', value: '0' } }; })); },
      listPurchases: function(){ M.calls.push(['listPurchases', M.purchases.length]); return Promise.resolve(M.purchases.map(function(p){ return { itemId: p.itemId, purchaseToken: p.purchaseToken }; })); },
      consume: function(token){
        M.calls.push(['consume', token]);
        if (M.failConsume) { return Promise.reject(new Error('consume_fail_mock')); }
        M.consumed.push(token);
        M.purchases = M.purchases.filter(function(p){ return p.purchaseToken !== token; });
        return Promise.resolve();
      }
    };
    Object.defineProperty(navigator, 'getDigitalGoodsService', { value: function(method){ M.calls.push(['getService', method]); return Promise.resolve(svc); }, configurable: true });
    function MockPR(methods, details) {
      this.__methods = methods; this.details = details;
      M.calls.push(['newPR', JSON.stringify(methods), JSON.stringify(details)]);
    }
    MockPR.prototype.canMakePayment = function(){ M.calls.push(['canMakePayment']); return Promise.resolve(M.canPay !== false); };
    MockPR.prototype.show = function(){
      var sku = (this.__methods && this.__methods[0] && this.__methods[0].data && this.__methods[0].data.sku) || '';
      M.calls.push(['show', sku]);
      if (M.nextOutcome === 'cancel') { var e = new Error('The payment request was aborted'); e.name = 'AbortError'; return Promise.reject(e); }
      if (M.nextOutcome === 'fail') { return Promise.reject(new Error('mock_play_billing_error')); }
      M.n += 1;
      var token = 'tok-' + sku + '-' + M.n;
      M.purchases.push({ itemId: sku, purchaseToken: token });
      M.last = { sku: sku, token: token };
      return Promise.resolve({ details: { itemId: sku, purchaseToken: token }, complete: function(r){ M.calls.push(['complete', r]); } });
    };
    window.PaymentRequest = MockPR;
  } catch (e) { window.__twaMockErr = String(e); }
})();
"""

WEBVIEW_MOCK = r"""
(function(){
  window.__wvCalls = [];
  window.AndroidBilling = {
    purchase: function(sku){ window.__wvCalls.push(['purchase', sku]); return 'ok'; },
    restore: function(){ window.__wvCalls.push(['restore']); return JSON.stringify([{ sku: 'sec_yerin', token: 'wvR1' }]); }
  };
})();
"""


def goto_lobby(pg):
    pg.goto(BASE + 'index.html?v=219&b=250&noopening=1&lang=ko', wait_until='load')
    pg.wait_for_timeout(2400)
    pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
    pg.wait_for_timeout(1600)
    for sel in ('.iad-skip', '#op-skip', '#op-skip2'):
        pg.evaluate("(s) => { const b = document.querySelector(s); if (b) b.click(); }", sel)
        pg.wait_for_timeout(260)
    for _ in range(8):
        closed = pg.evaluate("""() => { const m = document.querySelector('#modal.on'); if (!m) return false;
            const b = m.querySelector('.x, [data-act="closemodal"], .sheet-foot .btn'); if (b) { b.click(); return true; } return false; }""")
        if not closed: break
        pg.wait_for_timeout(380)


TOAST_JS = """() => {
  const t = document.getElementById('toast'); if (!t) return null;
  const r = t.getBoundingClientRect(); const cs = getComputedStyle(t);
  const m = document.getElementById('m-iap'); const mcs = m ? getComputedStyle(m) : null;
  const cx = Math.round(r.left + r.width / 2), cy = Math.round(r.top + r.height / 2);
  /* .toast 는 pointer-events:none 이라 elementFromPoint 가 건너뛴다 — 잠시 auto 로 바꿔 그 자리의 맨 위 요소를 확인 */
  const prevPE = t.style.pointerEvents; t.style.pointerEvents = 'auto';
  const top = (cx >= 0 && cy >= 0 && cx < innerWidth && cy < innerHeight) ? document.elementFromPoint(cx, cy) : null;
  t.style.pointerEvents = prevPE;
  return { on: t.classList.contains('on'), text: t.textContent, zi: parseInt(cs.zIndex, 10) || 0, opacity: parseFloat(cs.opacity),
    iapOpen: !!(m && m.classList.contains('on')), iapZi: mcs ? (parseInt(mcs.zIndex, 10) || 0) : null,
    rect: [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)],
    topIsToast: !!(top && (top === t || t.contains(top) || top.contains(t))), topTag: top ? (top.id || ('' + top.className) || top.tagName) : null,
    confirmOn: !!document.querySelector('#iap-confirm.on'),
    inView: r.top >= 0 && r.bottom <= innerHeight && r.left >= 0 && r.right <= innerWidth,
    clipped: t.scrollHeight > t.clientHeight + 1 || t.scrollWidth > t.clientWidth + 1 };
}"""

SNAP_JS = """() => {
  let raw = null; try { raw = localStorage.getItem('dot-soccer-iap-v1'); } catch (e) {}
  let st = null; try { st = JSON.parse(raw || 'null'); } catch (e) {}
  return { iap: DS.IAP.state(), gold: (DS.IAP.state() && DS.game && DS.game.iap && DS.game.iap.goldNow) ? DS.game.iap.goldNow() : null,
    ticket: DS.IAP.ticketCount ? DS.IAP.ticketCount('personality') : null,
    owns: st && st.owns ? Object.keys(st.owns) : [], log: st && st.log ? st.log.length : 0,
    logTok: st && st.log ? st.log.map(function (x) { return x.token || ''; }) : [], raw: raw };
}"""


def add_err_listeners(pg, errs):
    pg.on('console', lambda m: errs.append('console.' + m.type + ': ' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:200]))
    pg.on('response', lambda r: errs.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None)


def toast_ok_above_modal(t, expect_text='스토어 앱(Google Play) 정식 결제 연동 중입니다'):
    return (t and t['on'] and expect_text in t['text'] and t['iapOpen'] and t['zi'] > t['iapZi'] and t['opacity'] > 0.9
            and t['topIsToast'] and t['inView'] and not t['confirmOn'])


with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])

    # ═════════════ ② 웹(브리지 없음) ═════════════
    errs = []
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=1, service_workers='block', is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.add_init_script(SEED)
    pg = ctx.new_page(); add_err_listeners(pg, errs)
    goto_lobby(pg)
    ver = pg.evaluate('() => DS.VER')
    ck(str(ver.get('v')) == '219' and str(ver.get('b')) == '250', 'W1 로컬 부팅 DS.VER 219/250', json.dumps(ver, ensure_ascii=False))
    st0 = pg.evaluate('() => DS.IAP.state()')
    ck(st0['bridge'] == 'test' and st0['payable'] is False and st0['public'] is True and st0['visible'] is True, 'W2 웹 브리지 없음: payable=false · 상점 공개', json.dumps({k: st0[k] for k in ('bridge', 'payable', 'public', 'visible')}))
    ck(pg.evaluate("() => !!document.querySelector('[data-act=\"iap\"]')"), 'W3 로비 상점 버튼(🛒) 존재')

    # 상점 열기 → 금화 탭
    pg.click('[data-act="iap"]'); pg.wait_for_timeout(500)
    pg.click('#m-iap .iap-tab[data-tab="gold"]'); pg.wait_for_timeout(350)
    shot0 = os.path.join(OUT, 'w-01-shop-gold.png'); pg.screenshot(path=shot0)
    snap0 = pg.evaluate(SNAP_JS)
    # 금화 1,200원 누르기
    pg.click('#iap-body [data-iap="buy"][data-id="gold_1200"]'); pg.wait_for_timeout(420)
    t1 = pg.evaluate(TOAST_JS)
    pg.screenshot(path=os.path.join(OUT, 'w-02-gold-toast.png'))
    ck(toast_ok_above_modal(t1), 'W4 금화 구매 클릭 → 토스트가 상점 모달 위로 보인다', json.dumps(t1, ensure_ascii=False))
    snap1 = pg.evaluate(SNAP_JS)
    ck(snap1['gold'] == snap0['gold'] and snap1['owns'] == snap0['owns'] and snap1['log'] == snap0['log'] and snap0['raw'] == snap1['raw'],
       'W5 웹: 금화·보유·이력 변동 0 (공짜 지급 없음)', 'gold %s→%s log %s→%s' % (snap0['gold'], snap1['gold'], snap0['log'], snap1['log']))

    # 구매 복원
    pg.click('#m-iap [data-iap="restore"]'); pg.wait_for_timeout(420)
    t2 = pg.evaluate(TOAST_JS)
    pg.screenshot(path=os.path.join(OUT, 'w-03-restore-toast.png'))
    snap2 = pg.evaluate(SNAP_JS)
    ck(toast_ok_above_modal(t2) and snap2['owns'] == snap0['owns'] and snap2['log'] == snap0['log'], 'W6 구매 복원 클릭 → 토스트가 모달 위로 보인다 · 변동 0', json.dumps({'toast': t2['text'], 'top': t2['topIsToast'], 'zi': t2['zi']}, ensure_ascii=False))

    # 패스 탭 · 30일 패스 / 성향 변경권
    pg.click('#m-iap .iap-tab[data-tab="pass"]'); pg.wait_for_timeout(350)
    pg.click('#iap-body [data-iap="buy"][data-id="pass_30d"]'); pg.wait_for_timeout(420)
    t3 = pg.evaluate(TOAST_JS)
    ck(toast_ok_above_modal(t3), 'W7 30일 패스 클릭 → 토스트 모달 위', json.dumps(t3, ensure_ascii=False))
    pg.click('#iap-body [data-iap="buy"][data-id="personality_ticket"]') if pg.locator('#iap-body [data-iap="buy"][data-id="personality_ticket"]').count() else None
    pg.wait_for_timeout(400)
    # 비서 탭
    pg.click('#m-iap .iap-tab[data-tab="sec"]'); pg.wait_for_timeout(350)
    pg.click('#iap-body [data-pid="sec_haneul"] [data-iap="buy"]'); pg.wait_for_timeout(420)
    t4 = pg.evaluate(TOAST_JS)
    ck(toast_ok_above_modal(t4), 'W8 비서 단품 클릭 → 토스트 모달 위 · 확인 시트 안 뜸', json.dumps({'text': t4['text'], 'top': t4['topIsToast'], 'confirm': t4['confirmOn']}, ensure_ascii=False))
    snap3 = pg.evaluate(SNAP_JS)
    ck(snap3['owns'] == snap0['owns'] and snap3['log'] == snap0['log'] and snap3['gold'] == snap0['gold'] and snap3['ticket'] == snap0['ticket'], 'W9 웹: 비서·패스·변경권도 지급 0', 'owns=%s log=%s' % (snap3['owns'], snap3['log']))
    ck(not pg.evaluate("() => DS.IAP.askBuy('gold_1200')") and not pg.evaluate("() => DS.IAP.buy('gold_1200')"), 'W10 askBuy/buy 직접 호출도 웹에서는 false')
    ck(len(errs) == 0, 'W11 웹: console.error 0 · pageerror 0 · HTTP 4xx/5xx 0', '; '.join(errs[:4]) or '0')
    ctx.close()

    # ═════════════ ③ TWA 모의 ═════════════
    errs2 = []
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=1, service_workers='block', is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.add_init_script(SEED); ctx.add_init_script(TWA_MOCK)
    pg = ctx.new_page(); add_err_listeners(pg, errs2)
    goto_lobby(pg)
    ck(not pg.evaluate('() => !!window.__twaMockErr'), 'T0 TWA 모의 주입 성공', pg.evaluate('() => window.__twaMockErr || ""'))
    st = pg.evaluate('() => DS.IAP.state()')
    ck(st['bridge'] == 'twa' and st['payable'] is True, 'T1 TWA 감지: bridge=twa · payable=true', json.dumps({k: st[k] for k in ('bridge', 'payable')}))
    ck(pg.evaluate('() => DS.IAP.twaConsumables().join(",")') == ','.join(want_cons), 'T2 DS.IAP.twaConsumables() = 소모성 6종', pg.evaluate('() => DS.IAP.twaConsumables().join(",")'))

    pg.click('[data-act="iap"]'); pg.wait_for_timeout(500)
    pg.click('#m-iap .iap-tab[data-tab="gold"]'); pg.wait_for_timeout(350)
    s0 = pg.evaluate(SNAP_JS)
    pg.click('#iap-body [data-iap="buy"][data-id="gold_1200"]'); pg.wait_for_timeout(350)
    c0 = pg.evaluate("() => ({ on: !!document.querySelector('#iap-confirm.on'), text: (document.getElementById('iap-confirm')||{}).innerText || '' })")
    pg.screenshot(path=os.path.join(OUT, 't-01-confirm-gold.png'))
    ck(c0['on'] and 'Play 스토어 결제' in c0['text'] and '실제 결제가 진행됩니다' in c0['text'] and '1,200원' in c0['text'], 'T3 금화 구매 → 확인 시트(Play 스토어 결제 · 1,200원)', c0['text'].replace('\n', ' | ')[:160])
    pg.click('#iap-confirm .ic-yes'); pg.wait_for_timeout(650)
    calls = pg.evaluate('() => window.__twaMock.calls')
    s1 = pg.evaluate(SNAP_JS)
    t1 = pg.evaluate(TOAST_JS)
    pg.screenshot(path=os.path.join(OUT, 't-02-gold-done.png'))
    newpr = [c for c in calls if c[0] == 'newPR']
    showc = [c for c in calls if c[0] == 'show']
    consc = [c for c in calls if c[0] == 'consume']
    compc = [c for c in calls if c[0] == 'complete']
    meth_ok = bool(newpr) and '"supportedMethods":"https://play.google.com/billing"' in newpr[0][1] and '"sku":"gold_1200"' in newpr[0][1] and '"currency":"KRW"' in newpr[0][2] and '"value":"1200"' in newpr[0][2]
    ck(meth_ok and showc == [['show', 'gold_1200']], 'T4 PaymentRequest: play.google.com/billing · data.sku=gold_1200 · KRW 1200', (newpr[0][1] + ' / ' + newpr[0][2]) if newpr else 'none')
    ck(compc == [['complete', 'success']], 'T5 PaymentResponse.complete(success)', json.dumps(compc))
    ck(len(consc) == 1 and consc[0][1] == 'tok-gold_1200-1', 'T6 소모성 금화 → service.consume(token) 1회', json.dumps(consc))
    ck(s1['gold'] == s0['gold'] + 5000 and 'gold_1200' not in s1['owns'] and 'tok-gold_1200-1' in s1['logTok'],
       'T7 금화 +5,000 지급 · owns 아님 · 이력에 토큰 기록', 'gold %s→%s logTok=%s' % (s0['gold'], s1['gold'], s1['logTok'][-1]))
    ck('✅ 금화 5,000 충전 완료' in t1['text'] and t1['on'] and t1['iapOpen'] and t1['zi'] > t1['iapZi'] and t1['topIsToast'],
       'T8 완료 토스트가 상점 모달 위로 보인다', json.dumps({'text': t1['text'], 'zi': t1['zi'], 'top': t1['topIsToast']}, ensure_ascii=False))
    ck(pg.evaluate('() => window.__twaMock.purchases.length') == 0 and pg.evaluate('() => window.__DS_IAP_CONSUME_LAST') == 'ok',
       'T9 consume 성공: Play 보유 목록에서 사라짐(재구매 가능) · __DS_IAP_CONSUME_LAST=ok', pg.evaluate('() => window.__DS_IAP_CONSUME_LAST'))

    # 30일 패스 — consume 대상
    pg.click('#m-iap .iap-tab[data-tab="pass"]'); pg.wait_for_timeout(350)
    pg.click('#iap-body [data-pid="pass_30d"] [data-iap="buy"]'); pg.wait_for_timeout(300)
    pg.click('#iap-confirm .ic-yes'); pg.wait_for_timeout(650)
    calls = pg.evaluate('() => window.__twaMock.calls')
    s2 = pg.evaluate(SNAP_JS)
    t2 = pg.evaluate(TOAST_JS)
    pshow = [c[1] for c in calls if c[0] == 'show' and c[1] == 'pass_30d']
    pcons = [c[1] for c in calls if c[0] == 'consume']
    days = (s2['iap']['pass']['daysLeft'] if s2['iap']['pass'] else 0)
    ck(pshow == ['pass_30d'] and 'tok-pass_30d-2' in pcons, 'T10 30일 패스 → 결제 후 consume(token)', 'consume=%s' % pcons)
    ck(s2['iap']['pass']['active'] is True and 29 <= days <= 30 and 'pass_30d' in s2['owns'], 'T11 30일 패스 지급: owns[pass_30d] · active · D-%s' % days, json.dumps(s2['iap']['pass']))
    ck('30일 감독 패스 시작' in t2['text'], 'T12 패스 완료 토스트', t2['text'])

    # 비서 단품 — consume 금지
    pg.click('#m-iap .iap-tab[data-tab="sec"]'); pg.wait_for_timeout(350)
    pg.locator('#iap-body [data-pid="sec_haneul"] [data-iap="buy"]').scroll_into_view_if_needed(); pg.wait_for_timeout(150)
    pg.locator('#iap-body [data-pid="sec_haneul"] [data-iap="buy"]').click(); pg.wait_for_timeout(300)
    pg.click('#iap-confirm .ic-yes'); pg.wait_for_timeout(650)
    calls = pg.evaluate('() => window.__twaMock.calls')
    s3 = pg.evaluate(SNAP_JS)
    t3 = pg.evaluate(TOAST_JS)
    hcons = [c[1] for c in calls if c[0] == 'consume' and 'sec_haneul' in c[1]]
    hshow = [c[1] for c in calls if c[0] == 'show' and c[1] == 'sec_haneul']
    hleft = [p['purchaseToken'] for p in pg.evaluate('() => window.__twaMock.purchases') if p['itemId'] == 'sec_haneul']
    hnew = [c for c in calls if c[0] == 'newPR' and 'sec_haneul' in c[1]]
    ck(hshow == ['sec_haneul'] and not hcons and hleft == ['tok-sec_haneul-3'] and '"value":"2200"' in hnew[-1][2],
       'T13 비서 단품 → 영구 상품: consume 안 함(Play 보유 유지 · 셸 acknowledge)', 'consume=%s left=%s' % (hcons, hleft))
    ck('sec_haneul' in s3['owns'] and '해금 완료' in t3['text'], 'T14 비서 해금 지급 · 토스트', t3['text'])

    # 취소
    pg.evaluate("() => { window.__twaMock.nextOutcome = 'cancel'; }")
    pg.click('#m-iap .iap-tab[data-tab="gold"]'); pg.wait_for_timeout(350)
    g_before = pg.evaluate(SNAP_JS)
    pg.click('#iap-body [data-iap="buy"][data-id="gold_3300"]'); pg.wait_for_timeout(300)
    pg.click('#iap-confirm .ic-yes'); pg.wait_for_timeout(550)
    t4 = pg.evaluate(TOAST_JS); g_after = pg.evaluate(SNAP_JS)
    ck(t4['on'] and '결제를 취소했습니다' in t4['text'] and g_after['gold'] == g_before['gold'] and g_after['log'] == g_before['log'],
       'T15 결제 취소(AbortError) → "결제를 취소했습니다" · 지급 0', json.dumps({'text': t4['text'], 'gold': g_after['gold']}, ensure_ascii=False))

    # 실패 · 결제 불가
    pg.evaluate("() => { window.__twaMock.nextOutcome = 'fail'; }")
    pg.click('#iap-body [data-iap="buy"][data-id="gold_3300"]'); pg.wait_for_timeout(300)
    pg.click('#iap-confirm .ic-yes'); pg.wait_for_timeout(550)
    t5 = pg.evaluate(TOAST_JS)
    ck(t5['on'] and '결제를 마치지 못했습니다' in t5['text'] and 'mock_play_billing_error' in t5['text'], 'T16 결제 실패 → 오류 토스트 · 지급 0', t5['text'])
    pg.evaluate("() => { window.__twaMock.nextOutcome = 'ok'; window.__twaMock.canPay = false; }")
    pg.click('#iap-body [data-iap="buy"][data-id="gold_3300"]'); pg.wait_for_timeout(300)
    pg.click('#iap-confirm .ic-yes'); pg.wait_for_timeout(550)
    t6 = pg.evaluate(TOAST_JS)
    ck(t6['on'] and 'Play 스토어 결제를 시작할 수 없습니다' in t6['text'], 'T17 결제 불가(canMakePayment=false) → 안내 토스트', t6['text'])
    pg.evaluate("() => { window.__twaMock.nextOutcome = 'ok'; window.__twaMock.canPay = true; }")

    # 구매 복원 — 미소비 소모성 + 영구 상품 + 패스
    pg.evaluate("() => { DS.IAP.reset(); }")
    pg.wait_for_timeout(200)
    g_reset = pg.evaluate('() => (DS.game && DS.game.iap && DS.game.iap.goldNow) ? DS.game.iap.goldNow() : 0')
    pg.evaluate("""() => { const M = window.__twaMock; M.calls.length = 0; M.consumed.length = 0; M.failConsume = true;
      M.purchases = [ {itemId:'sec_yerin', purchaseToken:'tokR1'}, {itemId:'pass_30d', purchaseToken:'tokR2'},
                      {itemId:'gold_5500', purchaseToken:'tokR3'}, {itemId:'skin_fire_ember', purchaseToken:'tokR4'},
                      {itemId:'personality_ticket', purchaseToken:'tokR5'} ]; }""")
    pg.click('#m-iap [data-iap="restore"]'); pg.wait_for_timeout(700)
    r1 = pg.evaluate(SNAP_JS); rt1 = pg.evaluate(TOAST_JS)
    rc1 = [c[1] for c in pg.evaluate('() => window.__twaMock.calls') if c[0] == 'consume']
    ck(set(['sec_yerin', 'pass_30d', 'skin_fire_ember']) <= set(r1['owns']) and r1['gold'] == g_reset + 35000 and r1['ticket'] == 1,
       'T18 구매 복원: 영구 상품 2 + 패스 + 미소비 소모성(금화 +35,000 · 변경권 1장) 지급', 'owns=%s gold %s→%s ticket=%s' % (r1['owns'], g_reset, r1['gold'], r1['ticket']))
    ck(sorted(rc1) == sorted(['tokR2', 'tokR3', 'tokR5']), 'T19 복원: 소모성·패스 토큰만 consume 시도(영구 상품 토큰 제외)', json.dumps(rc1))
    ck('구매 복원 — 5개 상품' in rt1['text'], 'T20 복원 토스트', rt1['text'])
    # consume 실패 상태에서 한 번 더 복원 → 같은 토큰 두 번 지급 금지 + consume 재시도
    pg.evaluate("() => { window.__twaMock.calls.length = 0; }")
    pg.click('#m-iap [data-iap="restore"]'); pg.wait_for_timeout(650)
    r2 = pg.evaluate(SNAP_JS); rt2 = pg.evaluate(TOAST_JS)
    rc2 = [c[1] for c in pg.evaluate('() => window.__twaMock.calls') if c[0] == 'consume']
    ck(r2['gold'] == r1['gold'] and r2['ticket'] == r1['ticket'] and r2['owns'] == r1['owns'] and sorted(rc2) == sorted(['tokR2', 'tokR3', 'tokR5']),
       'T21 복원 반복: 같은 토큰 재지급 0(금화·변경권 불변) · consume 만 재시도', 'gold=%s ticket=%s consume=%s' % (r2['gold'], r2['ticket'], rc2))
    ck('이미 모두 복원되어 있습니다' in rt2['text'], 'T22 반복 복원 토스트', rt2['text'])
    # consume 이 다시 성공하면 Play 보유 목록에서 소모성·패스가 사라진다
    pg.evaluate("() => { window.__twaMock.failConsume = false; window.__twaMock.calls.length = 0; }")
    pg.click('#m-iap [data-iap="restore"]'); pg.wait_for_timeout(700)
    left = pg.evaluate('() => window.__twaMock.purchases.map(function (p) { return p.itemId; }).sort()')
    ck(left == ['sec_yerin', 'skin_fire_ember'], 'T23 consume 성공 후 Play 보유 = 영구 상품 2종만', json.dumps(left))
    # 새 기기(로컬 권한 없음) → 영구 상품·패스 복원
    pg.evaluate("() => { DS.IAP.reset(); }")
    pg.wait_for_timeout(200)
    pg.click('#m-iap [data-iap="restore"]'); pg.wait_for_timeout(700)
    r3 = pg.evaluate(SNAP_JS); rt3 = pg.evaluate(TOAST_JS)
    ck(set(['sec_yerin', 'skin_fire_ember']) == set(r3['owns']) and '구매 복원 — 2개 상품' in rt3['text'],
       'T24 새 권한 상태에서 복원 → 영구 상품 2종 복원', 'owns=%s toast=%s' % (r3['owns'], rt3['text']))
    ck(len(errs2) == 0, 'T25 TWA 모의: console.error 0 · pageerror 0 · HTTP 4xx/5xx 0', '; '.join(errs2[:4]) or '0')
    ctx.close()

    # ═════════════ ④ WebView 모의(회귀) ═════════════
    errs3 = []
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=1, service_workers='block', is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.add_init_script(SEED); ctx.add_init_script(WEBVIEW_MOCK)
    pg = ctx.new_page(); add_err_listeners(pg, errs3)
    goto_lobby(pg)
    stw = pg.evaluate('() => DS.IAP.state()')
    ck(stw['bridge'] == 'webview' and stw['payable'] is True, 'V1 WebView 브리지 감지 · payable=true', json.dumps({k: stw[k] for k in ('bridge', 'payable')}))
    pg.click('[data-act="iap"]'); pg.wait_for_timeout(450)
    pg.click('#m-iap .iap-tab[data-tab="gold"]'); pg.wait_for_timeout(350)
    ws0 = pg.evaluate(SNAP_JS)
    pg.click('#iap-body [data-iap="buy"][data-id="gold_1200"]'); pg.wait_for_timeout(300)
    pg.click('#iap-confirm .ic-yes'); pg.wait_for_timeout(600)
    ws1 = pg.evaluate(SNAP_JS)
    ck(ws1['gold'] == ws0['gold'] + 5000 and pg.evaluate("() => window.__wvCalls.filter(function (c) { return c[0] === 'purchase' && c[1] === 'gold_1200'; }).length") == 1,
       'V2 WebView 금화 구매 → AndroidBilling.purchase(gold_1200) · 금화 +5,000', 'gold %s→%s' % (ws0['gold'], ws1['gold']))
    pg.click('#m-iap [data-iap="restore"]'); pg.wait_for_timeout(500)
    ws2 = pg.evaluate(SNAP_JS)
    ck('sec_yerin' in ws2['owns'], 'V3 WebView 복원 → AndroidBilling.restore 목록 지급', json.dumps(ws2['owns']))
    ck(len(errs3) == 0, 'V4 WebView 모의: 오류 0', '; '.join(errs3[:4]) or '0')
    ctx.close()

    br.close()

with open(os.path.join(OUT, 'v219-check.json'), 'w', encoding='utf-8') as f:
    json.dump({'pass': PASS, 'fail': FAIL}, f, ensure_ascii=False, indent=1)
print('\nTOTAL %d PASS / %d FAIL' % (len(PASS), len(FAIL)))
for x in FAIL: print(' FAIL', x)
