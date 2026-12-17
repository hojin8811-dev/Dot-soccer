#!/usr/bin/env python3
"""v208 라이브 검증 — 실제 GitHub Pages 에서 관리자 잠금 · 상점 공개 · 결제 가드 · 다국어 · md5.

  python3 scripts/v208_live.py
"""
import os, sys, json, hashlib, urllib.request, re
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.get('OUT', '/workspace/downloads/v208-live')
STATE = os.environ.get('STATE', '/workspace/downloads/v189/state-2r.json')
os.makedirs(OUT, exist_ok=True)
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/'
PASS, FAIL = [], []
FILES = ['index.html', 'sw.js', 'manifest.webmanifest', 'js/game.js', 'js/iap.js',
         'css/v208.css', 'js/i18n/v208-tags.js']
INT = re.compile(r'테스트|관리자|개발자')


def ck(ok, name, detail=''):
    (PASS if ok else FAIL).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(detail) if detail != '' else ''), flush=True)


def md5_local(rel):
    return hashlib.md5(open(os.path.join(REPO, rel), 'rb').read()).hexdigest()


def md5_remote(rel):
    for _ in range(4):
        try:
            with urllib.request.urlopen(BASE + rel + '?cb=' + str(os.getpid()), timeout=25) as r:
                return hashlib.md5(r.read()).hexdigest()
        except Exception:
            pass
    return 'ERR'


def boot(pg, extra='', lang='ko'):
    pg.goto(BASE + 'index.html?v=208&b=239&noopening=1&lang=' + lang + extra, wait_until='load')
    pg.wait_for_timeout(2600)
    pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
    pg.wait_for_timeout(2000)
    for sel in ('.iad-skip', '#op-skip', '#op-skip2'):
        pg.evaluate("(s) => { const b = document.querySelector(s); if (b) b.click(); }", sel)
        pg.wait_for_timeout(340)
    for _ in range(6):
        if not pg.evaluate("() => !!document.querySelector('#m-sec .st-btn')"):
            break
        pg.evaluate("() => { const b = document.querySelector('#m-sec .st-btn'); if (b) b.click(); }")
        pg.wait_for_timeout(620)
    for _ in range(4):
        if not pg.evaluate("() => !!document.querySelector('#modal.on')"):
            break
        pg.evaluate("""() => { const m = document.querySelector('#modal.on');
          const b = m.querySelector('.x, [data-act="closemodal"], .sheet-foot .btn'); if (b) b.click(); }""")
        pg.wait_for_timeout(450)
    pg.evaluate("""() => { ['#opening','#op','.op-wrap','#iad','.iad-wrap','#title','#screen-title'].forEach(s => {
        document.querySelectorAll(s).forEach(e => e.style.setProperty('display','none','important')); });
      document.querySelectorAll('#modal.on').forEach(m => m.classList.remove('on')); }""")
    pg.wait_for_timeout(320)


def click(pg, sel):
    return pg.evaluate("""(s) => { const b = document.querySelector(s); if (!b) { return false; }
      const r = b.getBoundingClientRect();
      b.dispatchEvent(new MouseEvent('click', {bubbles: true, clientX: r.x + r.width/2, clientY: r.y + r.height/2}));
      return true; }""", sel)


def main():
    errs, herr = [], []
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--no-sandbox'])
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                             storage_state=STATE if os.path.exists(STATE) else None, service_workers='block')
        pg = ctx.new_page()
        pg.on('console', lambda m: errs.append('console.' + m.type + ': ' + m.text[:160]) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:160]))
        pg.on('response', lambda r: herr.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None)

        # L1 버전
        boot(pg, extra='&admin=1&unlock=1')
        ver = pg.evaluate("() => DS.VER")
        ck(str(ver.get('v')) == '208' and str(ver.get('b')) == '239', 'L1 라이브: DS.VER 208 / b=239', json.dumps(ver))
        css = pg.evaluate("() => [...document.styleSheets].some(s => (s.href || '').indexOf('css/v208.css') >= 0)")
        tag = pg.evaluate("() => typeof (window.DS.I18N.DICT.en || {})['정식 오픈'] === 'string'")
        ck(css and tag, 'L2 라이브: v208.css · v208-tags.js 로드', json.dumps({'css': css, 'tags': tag}))

        # L3 관리자 잠금
        adm = pg.evaluate("""() => ({ on: DS.game.admin.on(), save: (DS.game.state().admin || {}).on,
          chip: document.querySelectorAll('[data-act="admintap"], .tb-chip.admin').length,
          skip: document.querySelectorAll('[data-act="adminskip"], #m-skip, .m-skip, .lb-adm:not(.lb-qs)').length,
          stage: DS.game.state().onboard.stage })""")
        ck(adm['on'] is False and not adm['save'] and adm['chip'] == 0 and adm['skip'] == 0 and adm['stage'] == 1,
           'L3 라이브: ?admin=1·?unlock=1 무시 · 관리자 UI 0 · 단계 1R', json.dumps(adm, ensure_ascii=False))
        pg.evaluate("""() => { const d = document.querySelector('.tb-club');
          if (d) { for (let i = 0; i < 6; i++) { const r = d.getBoundingClientRect();
            d.dispatchEvent(new MouseEvent('click', {bubbles: true, clientX: r.x + 5, clientY: r.y + 5})); } }
          DS.game.admin.tap(5); DS.game.admin.set(true); }""")
        pg.wait_for_timeout(500)
        adm2 = pg.evaluate("() => ({on: DS.game.admin.on(), chip: document.querySelectorAll('.tb-chip.admin').length})")
        ck(adm2['on'] is False and adm2['chip'] == 0, 'L4 라이브: 로고 5연타·tap·set 모두 무효', json.dumps(adm2))

        # L5 상점 공개
        chip = pg.evaluate("() => { const b = document.querySelector('[data-act=\"iap\"]'); return b ? b.title : null; }")
        click(pg, '[data-act="iap"]')
        pg.wait_for_timeout(900)
        shop = pg.evaluate("""() => { const r = document.getElementById('m-iap');
          return { open: DS.IAP.state().open, public: DS.IAP.state().public, bridge: DS.IAP.state().bridge,
            payable: DS.IAP.state().payable, gate: (r.querySelector('.iap-gate') || {}).innerText || '',
            tabs: [...r.querySelectorAll('.iap-tab')].map(t => t.innerText.trim()),
            txt: r.innerText || '' }; }""")
        ck(shop['open'] and shop['public'] is True and len(shop['tabs']) == 5, 'L5 라이브: 일반 유저 상점 열림 5탭',
           json.dumps({k: shop[k] for k in ('open', 'public', 'tabs')}, ensure_ascii=False))
        ck(shop['gate'] == '정식 오픈' and not INT.search(shop['txt']), 'L6 라이브: 배지 정식 오픈 · 테스트/관리자 문구 0',
           json.dumps({'gate': shop['gate'], 'hit': INT.findall(shop['txt'])[:3]}, ensure_ascii=False))
        pg.screenshot(path=os.path.join(OUT, 'v208-L1-live-shop.png'))

        # L7 결제 가드
        g0 = pg.evaluate("() => DS.game.state().money")
        pg.evaluate("() => DS.IAP.open('gold')")
        pg.wait_for_timeout(700)
        click(pg, '#iap-body [data-iap="buy"]')
        pg.wait_for_timeout(1100)
        gd = pg.evaluate("""() => ({ confirm: !!document.querySelector('#iap-confirm.on'),
          toast: (document.getElementById('toast') || {}).innerText || '',
          gold: DS.game.state().money, owns: DS.IAP.state().owns.length,
          direct: [DS.IAP.buy('gold_1200'), DS.IAP.askBuy('pass_30d')] })""")
        pg.wait_for_timeout(900)
        gd2 = pg.evaluate("() => ({ gold: DS.game.state().money, owns: DS.IAP.state().owns.length })")
        ck(gd['confirm'] is False and '스토어 앱(Google Play) 정식 결제 연동 중입니다' in gd['toast'],
           'L7 라이브: 브리지 없음 → 안내 토스트만', gd['toast'])
        ck(gd2['gold'] == g0 and gd2['owns'] == 0 and gd['direct'] == [False, False],
           'L8 라이브: 공짜 지급 0(직접 호출 포함)', json.dumps({'before': g0, 'after': gd2, 'direct': gd['direct']}, ensure_ascii=False))
        pg.screenshot(path=os.path.join(OUT, 'v208-L2-live-no-bridge.png'))
        click(pg, '#m-iap [data-iap="close"]')
        pg.wait_for_timeout(400)

        # L9 다국어(영어) 상점 — 로마자/한글 잔재 0
        pg.evaluate("""() => { window.__ROM = {}; const IA = DS.I18N, orig = IA.romanizeText;
          IA.romanizeText = function (s) { window.__ROM[s] = 1; return orig.call(IA, s); }; }""")
        for tab in ('gold', 'sec', 'pass', 'skin', 'club'):
            pg.evaluate("(t) => DS.IAP.open(t)", tab)
            pg.wait_for_timeout(500)
        rom = pg.evaluate("() => Object.keys(window.__ROM).filter(k => !/^[A-Z]{1,3}\\s/.test(k))")
        ck(not rom, 'L9 라이브(ko): 상점 문구 로마자 없음', json.dumps(rom[:3], ensure_ascii=False))
        click(pg, '#m-iap [data-iap="close"]')
        pg.wait_for_timeout(300)
        ck(not errs and not herr, 'L10 라이브 콘솔 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')
        ctx.close()

        # L11 영어 상점 실측
        errs2, herr2 = [], []
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                             storage_state=STATE if os.path.exists(STATE) else None, service_workers='block')
        pg = ctx.new_page()
        pg.on('console', lambda m: errs2.append(m.text[:160]) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs2.append('pageerror: ' + str(e)[:160]))
        pg.on('response', lambda r: herr2.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None)
        boot(pg, lang='en')
        pg.evaluate("""() => { window.__ROM = {}; const IA = DS.I18N, orig = IA.romanizeText;
          IA.romanizeText = function (s) { window.__ROM[s] = 1; return orig.call(IA, s); }; }""")
        click(pg, '[data-act="iap"]')
        pg.wait_for_timeout(900)
        for tab in ('gold', 'sec', 'pass', 'skin', 'club'):
            pg.evaluate("(t) => DS.IAP.open(t)", tab)
            pg.wait_for_timeout(500)
        pg.evaluate("() => DS.IAP.open('gold')")
        pg.wait_for_timeout(600)
        en = pg.evaluate("""() => { const r = document.getElementById('m-iap');
          return { tabs: [...r.querySelectorAll('.iap-tab')].map(t => t.innerText.trim()),
            head: (r.querySelector('.iap-gate') || {}).innerText || '',
            gold: (document.querySelector('.ib-card.kgold .ib-tt b') || {}).innerText || '',
            note: (document.querySelector('.gold-note') || {}).innerText || '',
            rom: Object.keys(window.__ROM).filter(k => !/^[A-Z]{1,3}\\s/.test(k)) }; }""")
        ck(en['rom'] == [], 'L11 라이브(en): 상점 로마자 잔재 0', json.dumps(en['rom'][:3], ensure_ascii=False))
        ck(en['gold'].endswith('gold') and len(en['note']) > 60, 'L12 라이브(en): 금화 카드·안내문 영어',
           json.dumps({'gold': en['gold'], 'note': en['note'][:70]}, ensure_ascii=False))
        pg.screenshot(path=os.path.join(OUT, 'v208-L3-live-shop-en.png'))
        ck(not errs2 and not herr2, 'L13 라이브(en) 콘솔 0 · 404 0', '; '.join((errs2 + herr2)[:3]) or '0')
        ctx.close()

        # md5 — 라이브 = 로컬
        bad = []
        for rel in FILES:
            a, b = md5_local(rel), md5_remote(rel)
            if a != b:
                bad.append((rel, a[:8], b[:8]))
        ck(not bad, 'L14 md5 라이브 = 로컬 (%d파일)' % len(FILES), json.dumps(bad, ensure_ascii=False) if bad else 'ok')
        br.close()


main()
print('\n=== v208 live %d PASS / %d FAIL ===' % (len(PASS), len(FAIL)), flush=True)
if FAIL:
    for f in FAIL:
        print('  FAIL', f, flush=True)
