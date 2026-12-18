#!/usr/bin/env python3
"""v219 라이브 검증 — https://hojin8811-dev.github.io/Dot-soccer/ (844×390).

  ① 라이브 파일 6종 md5 = 로컬(main) · DS.VER 219/250
  ② 웹(브리지 없음): 상점 모달 위로 토스트 · 지급 0 · 오류 0 · 스크린샷
  ③ TWA 모의(PaymentRequest · DigitalGoodsService mock): 금화 consume +5,000 · 비서는 consume 안 함 ·
     30일 패스 consume · 복원(영구+미소비 소모성) · 스크린샷
  ④ DS.IAP.skuTable() 34행 덤프 → OUT/sku-table.json

  python3 scripts/v219_live.py
"""
import os, json, hashlib, urllib.request

os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp-libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs-chromium/usr/lib/x86_64-linux-gnu:/workspace/.chromelibs/root/usr/lib/x86_64-linux-gnu:/workspace/.chromedeps/root/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/'
OUT = os.environ.get('OUT', '/workspace/downloads/qa-2026-12-18/eleven-iap-fix')
STATE = os.environ.get('STATE', '/workspace/.tmp/eleven-qa/state.json')
os.makedirs(OUT, exist_ok=True)
PASS, FAIL = [], []
def ck(ok, name, detail=''):
    (PASS if ok else FAIL).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(detail) if detail != '' else ''), flush=True)


def md5_local(rel):
    return hashlib.md5(open(os.path.join(REPO, rel), 'rb').read()).hexdigest()


def md5_remote(rel):
    for _ in range(4):
        try:
            with urllib.request.urlopen(BASE + rel + '?cb=' + str(os.getpid()) + str(_), timeout=25) as r:
                return hashlib.md5(r.read()).hexdigest()
        except Exception:
            pass
    return 'ERR'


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

TOAST_JS = """() => {
  const t = document.getElementById('toast'); if (!t) return null;
  const r = t.getBoundingClientRect(); const cs = getComputedStyle(t);
  const m = document.getElementById('m-iap'); const mcs = m ? getComputedStyle(m) : null;
  const cx = Math.round(r.left + r.width / 2), cy = Math.round(r.top + r.height / 2);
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
  return { iap: DS.IAP.state(), gold: (DS.game && DS.game.iap && DS.game.iap.goldNow) ? DS.game.iap.goldNow() : null,
    ticket: DS.IAP.ticketCount ? DS.IAP.ticketCount('personality') : null,
    owns: st && st.owns ? Object.keys(st.owns) : [], log: st && st.log ? st.log.length : 0,
    logTok: st && st.log ? st.log.map(function (x) { return x.token || ''; }) : [], raw: raw };
}"""


def add_err_listeners(pg, errs):
    pg.on('console', lambda m: errs.append('console.' + m.type + ': ' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:200]))
    pg.on('response', lambda r: errs.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None)
    pg.on('requestfailed', lambda r: errs.append('reqfail %s %s' % (r.url, r.failure)))


def goto_lobby(pg):
    pg.goto(BASE + 'index.html?v=219&b=250&noopening=1&lang=ko', wait_until='load')
    pg.wait_for_timeout(2600)
    pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
    pg.wait_for_timeout(1700)
    for sel in ('.iad-skip', '#op-skip', '#op-skip2'):
        pg.evaluate("(s) => { const b = document.querySelector(s); if (b) b.click(); }", sel)
        pg.wait_for_timeout(280)
    for _ in range(8):
        closed = pg.evaluate("""() => { const m = document.querySelector('#modal.on'); if (!m) return false;
            const b = m.querySelector('.x, [data-act="closemodal"], .sheet-foot .btn'); if (b) { b.click(); return true; } return false; }""")
        if not closed: break
        pg.wait_for_timeout(400)


def toast_ok_above_modal(t, expect_text='스토어 앱(Google Play) 정식 결제 연동 중입니다'):
    return (t and t['on'] and expect_text in t['text'] and t['iapOpen'] and t['zi'] > t['iapZi'] and t['opacity'] > 0.9
            and t['topIsToast'] and t['inView'] and not t['confirmOn'] and not t['clipped'])


# ───────── ① 라이브 파일 = 로컬 main ─────────
FILES = ['index.html', 'js/iap.js', 'js/game.js', 'css/style.css', 'css/v121.css', 'manifest.webmanifest', 'sw.js']
same = {rel: (md5_local(rel) == md5_remote(rel)) for rel in FILES}
ck(all(same.values()), 'L1 라이브 파일 7종 md5 = 로컬 main', json.dumps({k: ('SAME' if v else 'DIFF') for k, v in same.items()}))
with urllib.request.urlopen(BASE + 'index.html?cb=v219live', timeout=25) as r:
    live_idx = r.read().decode('utf-8', 'replace')
with urllib.request.urlopen(BASE + 'manifest.webmanifest?cb=v219live', timeout=25) as r:
    live_mfs = r.read().decode('utf-8', 'replace')
with urllib.request.urlopen(BASE + 'js/iap.js?cb=v219live', timeout=25) as r:
    live_iap = r.read().decode('utf-8', 'replace')
ck('?v=219&b=250' in live_idx and live_idx.count('v=218v=218') == 0 and live_idx.count('v=219v=219') == 0, 'L2 라이브 index.html ?v=219&b=250 · 중복 v= 0')
ck('"start_url": "./index.html?v=219&b=250"' in live_mfs, 'L3 라이브 manifest start_url 중복 제거', [l for l in live_mfs.splitlines() if 'start_url' in l][0].strip())
ck('var TWA_STORE' in live_iap and 'twa_confirm_needed' in live_iap and 'twaPay(id, fin)' in live_iap, 'L4 라이브 iap.js = TWA 결제 코드')

with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])

    # ───────── ② 웹(브리지 없음) ─────────
    errs = []
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, storage_state=STATE if os.path.exists(STATE) else None,
                         service_workers='block', is_mobile=True, has_touch=True, locale='ko-KR')
    pg = ctx.new_page(); add_err_listeners(pg, errs)
    goto_lobby(pg)
    ver = pg.evaluate('() => DS.VER')
    ck(str(ver.get('v')) == '219' and str(ver.get('b')) == '250', 'L5 라이브 DS.VER 219/250', json.dumps(ver, ensure_ascii=False))
    st = pg.evaluate('() => DS.IAP.state()')
    ck(st['bridge'] == 'test' and st['payable'] is False and st['visible'] is True and st['public'] is True, 'L6 라이브 웹: 브리지 없음(payable=false) · 상점 공개', json.dumps({k: st[k] for k in ('bridge', 'payable', 'public', 'visible')}))
    pg.click('[data-act="iap"]'); pg.wait_for_timeout(600)
    pg.click('#m-iap .iap-tab[data-tab="gold"]'); pg.wait_for_timeout(400)
    s0 = pg.evaluate(SNAP_JS)
    pg.screenshot(path=os.path.join(OUT, '01_live_web_shop_gold.png'))
    pg.click('#iap-body [data-iap="buy"][data-id="gold_1200"]'); pg.wait_for_timeout(450)
    t1 = pg.evaluate(TOAST_JS)
    pg.screenshot(path=os.path.join(OUT, '02_live_web_buy_toast_above_modal.png'))
    s1 = pg.evaluate(SNAP_JS)
    ck(toast_ok_above_modal(t1), 'L7 라이브 웹: 금화 구매 클릭 → 토스트가 상점 모달 위로(문구·z-index·최상단·잘림 없음)', json.dumps({k: t1[k] for k in ('text', 'zi', 'iapZi', 'topIsToast', 'inView', 'clipped')}, ensure_ascii=False))
    ck(s1['gold'] == s0['gold'] and s1['owns'] == s0['owns'] and s1['log'] == s0['log'] and s1['raw'] == s0['raw'], 'L8 라이브 웹: 금화·보유·이력 변동 0', 'gold %s→%s' % (s0['gold'], s1['gold']))
    pg.click('#m-iap [data-iap="restore"]'); pg.wait_for_timeout(450)
    t2 = pg.evaluate(TOAST_JS)
    pg.screenshot(path=os.path.join(OUT, '03_live_web_restore_toast_above_modal.png'))
    s2 = pg.evaluate(SNAP_JS)
    ck(toast_ok_above_modal(t2) and s2['owns'] == s0['owns'] and s2['log'] == s0['log'], 'L9 라이브 웹: 구매 복원 클릭 → 토스트 모달 위 · 변동 0', json.dumps({'text': t2['text'], 'top': t2['topIsToast'], 'zi': t2['zi']}, ensure_ascii=False))
    sku = pg.evaluate('() => DS.IAP.skuTable()')
    with open(os.path.join(OUT, 'sku-table.json'), 'w', encoding='utf-8') as f:
        json.dump(sku, f, ensure_ascii=False, indent=1)
    pass_t = [x for x in sku if x['sku'] == 'pass_30d']
    ck(len(sku) == 35 and pass_t and pass_t[0]['type'] == 'consumable_30d' and not any('subscription' in x['type'] for x in sku),
       'L10 DS.IAP.skuTable() 35행 · pass_30d type=consumable_30d(구독 아님) · 구독 라벨 0', 'n=%d pass=%s' % (len(sku), pass_t[0]['type'] if pass_t else 'NONE'))
    ck(len(errs) == 0, 'L11 라이브 웹: console.error 0 · pageerror 0 · 4xx/5xx 0 · reqfail 0', '; '.join(errs[:4]) or '0')
    ctx.close()

    # ───────── ③ TWA 모의(라이브) ─────────
    errs2 = []
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, storage_state=STATE if os.path.exists(STATE) else None,
                         service_workers='block', is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.add_init_script(TWA_MOCK)
    pg = ctx.new_page(); add_err_listeners(pg, errs2)
    goto_lobby(pg)
    stt = pg.evaluate('() => DS.IAP.state()')
    ck(stt['bridge'] == 'twa' and stt['payable'] is True, 'L12 라이브 TWA 모의: bridge=twa · payable=true', json.dumps({k: stt[k] for k in ('bridge', 'payable')}))
    pg.click('[data-act="iap"]'); pg.wait_for_timeout(600)
    pg.click('#m-iap .iap-tab[data-tab="gold"]'); pg.wait_for_timeout(400)
    s0 = pg.evaluate(SNAP_JS)
    pg.click('#iap-body [data-iap="buy"][data-id="gold_1200"]'); pg.wait_for_timeout(400)
    c0 = pg.evaluate("() => ({ on: !!document.querySelector('#iap-confirm.on'), text: (document.getElementById('iap-confirm')||{}).innerText || '' })")
    pg.screenshot(path=os.path.join(OUT, '04_live_twa_confirm_sheet.png'))
    ck(c0['on'] and 'Play 스토어 결제' in c0['text'] and '1,200원' in c0['text'], 'L13 라이브 TWA: 확인 시트(Play 스토어 결제 · 1,200원)', c0['text'].replace('\n', ' | ')[:120])
    pg.click('#iap-confirm .ic-yes'); pg.wait_for_timeout(700)
    calls = pg.evaluate('() => window.__twaMock.calls')
    s1 = pg.evaluate(SNAP_JS); t1 = pg.evaluate(TOAST_JS)
    pg.screenshot(path=os.path.join(OUT, '05_live_twa_gold_done.png'))
    newpr = [c for c in calls if c[0] == 'newPR']
    consc = [c[1] for c in calls if c[0] == 'consume']
    ck(bool(newpr) and '"sku":"gold_1200"' in newpr[0][1] and '"value":"1200"' in newpr[0][2] and ['show', 'gold_1200'] in calls and ['complete', 'success'] in calls,
       'L14 라이브 TWA: PaymentRequest(billing · gold_1200 · KRW 1200) → show → complete(success)', (newpr[0][1] + ' / ' + newpr[0][2]) if newpr else 'none')
    ck(consc == ['tok-gold_1200-1'] and s1['gold'] == s0['gold'] + 5000 and pg.evaluate('() => window.__DS_IAP_CONSUME_LAST') == 'ok',
       'L15 라이브 TWA: consume(tok-gold_1200-1) · 금화 +5,000', 'gold %s→%s consume=%s' % (s0['gold'], s1['gold'], consc))
    ck('✅ 금화 5,000 충전 완료' in t1['text'] and t1['zi'] > t1['iapZi'] and t1['topIsToast'] and not t1['clipped'], 'L16 라이브 TWA: 완료 토스트가 모달 위로', json.dumps({'text': t1['text'], 'zi': t1['zi'], 'top': t1['topIsToast']}, ensure_ascii=False))
    # 30일 패스 → consume
    pg.click('#m-iap .iap-tab[data-tab="pass"]'); pg.wait_for_timeout(400)
    pg.click('#iap-body [data-pid="pass_30d"] [data-iap="buy"]'); pg.wait_for_timeout(350)
    pg.click('#iap-confirm .ic-yes'); pg.wait_for_timeout(700)
    calls = pg.evaluate('() => window.__twaMock.calls'); s2 = pg.evaluate(SNAP_JS)
    ck(['show', 'pass_30d'] in calls and 'tok-pass_30d-2' in [c[1] for c in calls if c[0] == 'consume'] and s2['iap']['pass']['active'] is True and 'pass_30d' in s2['owns'],
       'L17 라이브 TWA: 30일 패스 → consume(token) · owns[pass_30d] D-%s' % (s2['iap']['pass']['daysLeft'] if s2['iap']['pass'] else 0), 'consume=%s' % [c[1] for c in calls if c[0] == 'consume'])
    # 비서 → consume 안 함
    pg.click('#m-iap .iap-tab[data-tab="sec"]'); pg.wait_for_timeout(400)
    pg.locator('#iap-body [data-pid="sec_haneul"] [data-iap="buy"]').scroll_into_view_if_needed(); pg.wait_for_timeout(150)
    pg.locator('#iap-body [data-pid="sec_haneul"] [data-iap="buy"]').click(); pg.wait_for_timeout(350)
    pg.click('#iap-confirm .ic-yes'); pg.wait_for_timeout(700)
    calls = pg.evaluate('() => window.__twaMock.calls'); s3 = pg.evaluate(SNAP_JS)
    hcons = [c[1] for c in calls if c[0] == 'consume' and 'sec_haneul' in c[1]]
    hleft = [p['itemId'] + ':' + p['purchaseToken'] for p in pg.evaluate('() => window.__twaMock.purchases') if p['itemId'] == 'sec_haneul']
    ck(not hcons and hleft == ['sec_haneul:tok-sec_haneul-3'] and 'sec_haneul' in s3['owns'], 'L18 라이브 TWA: 비서 단품은 consume 하지 않는다(acknowledge 는 셸)', 'left=%s owns=%s' % (hleft, s3['owns']))
    # 복원 — 영구 + 미소비 소모성
    pg.evaluate("() => { DS.IAP.reset(); }"); pg.wait_for_timeout(150)
    g0 = pg.evaluate('() => (DS.game && DS.game.iap && DS.game.iap.goldNow) ? DS.game.iap.goldNow() : 0')
    pg.evaluate("""() => { const M = window.__twaMock; M.calls.length = 0; M.failConsume = true;
      M.purchases = [ {itemId:'sec_yerin', purchaseToken:'tokR1'}, {itemId:'gold_3300', purchaseToken:'tokR3'} ]; }""")
    pg.click('#m-iap [data-iap="restore"]'); pg.wait_for_timeout(700)
    r1 = pg.evaluate(SNAP_JS); rt1 = pg.evaluate(TOAST_JS)
    pg.screenshot(path=os.path.join(OUT, '06_live_twa_restore.png'))
    rc1 = [c[1] for c in pg.evaluate('() => window.__twaMock.calls') if c[0] == 'consume']
    ck('sec_yerin' in r1['owns'] and r1['gold'] == g0 + 17500 and rc1 == ['tokR3'], 'L19 라이브 TWA 복원: 영구 상품 1 + 미소비 금화(+17,500) 1회 지급 · consume 시도', 'owns=%s gold %s→%s' % (r1['owns'], g0, r1['gold']))
    pg.click('#m-iap [data-iap="restore"]'); pg.wait_for_timeout(650)
    r2 = pg.evaluate(SNAP_JS)
    ck(r2['gold'] == r1['gold'] and r2['owns'] == r1['owns'], 'L20 라이브 TWA 복원 반복: 같은 토큰 재지급 0', 'gold=%s' % r2['gold'])
    pg.evaluate("() => { window.__twaMock.failConsume = false; }")
    pg.click('#m-iap [data-iap="restore"]'); pg.wait_for_timeout(700)
    left = pg.evaluate('() => window.__twaMock.purchases.map(function (p) { return p.itemId; }).sort()')
    ck(left == ['sec_yerin'], 'L21 라이브 TWA 복원: consume 성공 뒤 Play 보유 = 영구 상품만', json.dumps(left))
    ck(len(errs2) == 0, 'L22 라이브 TWA 모의: 오류 0', '; '.join(errs2[:4]) or '0')
    ctx.close()
    br.close()

with open(os.path.join(OUT, 'v219-live.json'), 'w', encoding='utf-8') as f:
    json.dump({'pass': PASS, 'fail': FAIL, 'sku': sku}, f, ensure_ascii=False, indent=1)
print('\nTOTAL %d PASS / %d FAIL' % (len(PASS), len(FAIL)))
for x in FAIL: print(' FAIL', x)
