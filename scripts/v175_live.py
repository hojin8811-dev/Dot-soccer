#!/usr/bin/env python3
"""v175 라이브 검수 — 실제 https://hojin8811-dev.github.io/Dot-soccer/ 에서 844×390 실클릭.

  타이틀 → 창단식 → 관리자 상점 → 비서 탭 13명 2,200원 · 번들 19,900원 → 번들 결제(테스트) → 13명 해금
  → 금화 탭 입문 팩 900원 → 결제 → 금화 +5,000 · 드링크 +3 → 스크린샷 downloads/v174/v175-live-*.png
  python3 scripts/v175_live.py
"""
import os, sys, re
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

LIVE = 'https://hojin8811-dev.github.io/Dot-soccer/'
OUT = os.environ.get('OUT', '/workspace/downloads/v174')
os.makedirs(OUT, exist_ok=True)
RES, ERRS, HERR = [], [], []


def ck(ok, name, detail=''):
    RES.append((name, bool(ok), str(detail)))
    print(('PASS ' if ok else 'FAIL ') + name + (('  [' + str(detail)[:300] + ']') if detail != '' else ''), flush=True)


def shot(pg, name):
    p = os.path.join(OUT, name + '.png')
    pg.screenshot(path=p)
    return p


def dismiss(pg, w=844, h=390):
    for _ in range(6):
        if pg.evaluate("() => { const t = document.getElementById('title-splash'); return !!(t && !t.classList.contains('ts-gone') && getComputedStyle(t).display !== 'none' && t.getBoundingClientRect().height > 40); }"):
            pg.mouse.click(w // 2, int(h * 0.45)); pg.wait_for_timeout(900); continue
        if pg.evaluate("() => { const s = document.getElementById('m-sec'); return !!(s && s.classList.contains('on')); }"):
            done = False
            for sel in ('#m-sec [data-act="sectskip"]', '#m-sec [data-act="secclose"]'):
                try:
                    pg.click(sel, timeout=1800); done = True; break
                except Exception:
                    continue
            if not done:
                pg.mouse.click(w - 24, h - 15)
            pg.wait_for_timeout(800); continue
        if pg.evaluate("() => { const o = document.getElementById('opening'); return !!(o && o.classList.contains('on')); }"):
            try:
                pg.click('#op-skip', timeout=2500)
            except Exception:
                pass
            pg.wait_for_timeout(800); continue
        if pg.evaluate("() => { const m = document.getElementById('modal'); return !!(m && m.classList.contains('on')); }"):
            if pg.is_visible('#modal [data-act="closemodal"]'):
                pg.click('#modal [data-act="closemodal"]')
            else:
                pg.keyboard.press('Escape')
            pg.wait_for_timeout(650); continue
        break


with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:200]))

    def _resp(r):
        if r.status >= 400 and 'favicon' not in r.url:
            HERR.append('%s %s' % (r.status, r.url))
    pg.on('response', _resp)
    pg.on('console', lambda m: ERRS.append('console: ' + m.text[:180]) if (m.type == 'error' and 'Failed to load resource' not in m.text and 'favicon' not in m.text) else None)

    pg.goto(LIVE + 'index.html?admin=1', wait_until='load', timeout=60000)
    pg.wait_for_timeout(2200)
    q = pg.evaluate("() => [...new Set([...document.querySelectorAll('script[src],link[href]')].map(e => (e.getAttribute('src')||e.getAttribute('href')||'')).filter(s => /v=\\d+&b=\\d+/.test(s)).map(s => (s.match(/v=(\\d+)&b=(\\d+)/)||[]).slice(1).join('/')))]")
    ck(q == ['175/206'], 'L1 라이브 자산 버전 ?v=175&b=206', q)
    shot(pg, 'v175-live-01-title')

    # 타이틀 한 번 눌러 시작 — 창단식(국가 선택)은 그 뒤에 열린다. dismiss() 는 창단식을 닫아 버리므로 여기서는 쓰지 않는다.
    try:
        pg.click('#title-start', timeout=3000)
    except Exception:
        pg.mouse.click(422, 180)
    pg.wait_for_timeout(1400)
    pg.click('[data-act="fdcountry"][data-c="KR"]', timeout=15000); pg.wait_for_timeout(1200)
    pg.click('[data-act="fddone"]', timeout=15000); pg.wait_for_timeout(1000)
    pg.click('[data-act="fdmpick"]', timeout=15000); pg.wait_for_timeout(1000)
    for _ in range(5):
        try:
            pg.click('[data-act="fddflip"]:not(.on)', timeout=4000)
        except Exception:
            break
        pg.wait_for_timeout(400)
    pg.click('[data-act="fddraftdone"]', timeout=10000); pg.wait_for_timeout(800)
    pg.click('[data-act="fddcommit"]', timeout=10000); pg.wait_for_timeout(1400)
    dismiss(pg)
    ck(pg.is_visible('[data-act="iap"]'), 'L2 라이브 창단 → 로비 · 상점 칩')
    shot(pg, 'v175-live-02-lobby')

    pg.click('[data-act="iap"]', timeout=10000); pg.wait_for_timeout(900)
    ck(pg.is_visible('#m-iap.on'), 'L3 라이브 상점 열림(비서 탭)')
    cards = pg.evaluate("() => [...document.querySelectorAll('#iap-body .ib-card.ksec .ib-buy')].map(b => b.innerText.trim())")
    ck(len(cards) == 13 and all(x == '2,200원' for x in cards), 'L4 라이브 비서 13명 2,200원', sorted(set(cards)))
    bundle = pg.evaluate("() => { const c = document.querySelector('#iap-body [data-pid=\"sec_bundle\"]'); return c ? c.querySelector('.ib-buy').innerText.trim() : null; }")
    ck(bundle == '19,900원', 'L5 라이브 번들 19,900원', bundle)
    txt = pg.evaluate("() => document.querySelector('#iap-body').innerText")
    ck('1,900원' not in txt and '2,500원' not in txt, 'L6 라이브 상점에 옛 비서 가격 0')
    shot(pg, 'v175-live-03-shop-sec')
    pg.evaluate("() => { const b = document.querySelector('#iap-body'); b.scrollTop = b.scrollHeight; }")
    pg.wait_for_timeout(400)
    shot(pg, 'v175-live-04-shop-sec-bottom')

    s0 = pg.evaluate("() => ({ money: DS.game.state().money, drinks: DS.game.state().drinks })")
    pg.evaluate("() => { document.querySelector('#iap-body').scrollTop = 0; }")
    pg.click('#iap-body [data-pid="sec_bundle"] .ib-buy'); pg.wait_for_timeout(700)
    conf = pg.evaluate("() => (document.querySelector('#iap-confirm.on')||{}).innerText || ''")
    ck('19,900원 결제' in conf, 'L7 라이브 번들 확인창 19,900원', conf.replace('\n', ' | ')[:120])
    shot(pg, 'v175-live-05-confirm-bundle')
    pg.click('#iap-confirm .ic-yes'); pg.wait_for_timeout(1800)
    prem = pg.evaluate("() => DS.SECRETARIES.filter(s => s.premium === true).map(s => s.id)")
    st = pg.evaluate("() => ({ owns: DS.IAP.state().owns, unlocked: DS.game.secretary.state().unlocked })")
    ck(all(x in st['owns'] for x in prem) and all(x in st['unlocked'] for x in prem), 'L8 라이브 번들 → 13명 owns·해금', len(st['unlocked']))
    after = pg.evaluate("() => { const c = document.querySelector('#iap-body [data-pid=\"sec_bundle\"]'); return c.querySelector('.ib-buy').innerText.trim(); }")
    ck('보유 완료' in after, 'L9 라이브 번들 카드 보유 완료', after)
    shot(pg, 'v175-live-06-after-bundle')

    pg.click('.iap-tab[data-tab="gold"]'); pg.wait_for_timeout(600)
    sp = pg.evaluate("() => { const c = document.querySelector('#iap-body [data-pid=\"starter_900\"]'); return c ? c.querySelector('.ib-buy').innerText.trim() : null; }")
    ck(sp == '900원', 'L10 라이브 입문 팩 900원', sp)
    shot(pg, 'v175-live-07-shop-gold')
    pg.click('#iap-body [data-pid="starter_900"] .ib-buy'); pg.wait_for_timeout(700)
    c2 = pg.evaluate("() => (document.querySelector('#iap-confirm.on')||{}).innerText || ''")
    ck('900원 결제' in c2, 'L11 라이브 입문 팩 확인창 900원', c2.replace('\n', ' | ')[:110])
    pg.click('#iap-confirm .ic-yes'); pg.wait_for_timeout(1800)
    s1 = pg.evaluate("() => ({ money: DS.game.state().money, drinks: DS.game.state().drinks, starter: DS.game.iap.starterDone() })")
    ck(s1['money'] == s0['money'] + 5000, 'L12 라이브 금화 +5,000', (s0['money'], s1['money']))
    ck(s1['drinks'] == s0['drinks'] + 3 and s1['starter'] is True, 'L13 라이브 드링크 +3 · 입문 팩 기록', (s0['drinks'], s1['drinks']))
    pin = pg.evaluate("() => { const c = document.querySelector('#iap-body [data-pid=\"starter_900\"]'); return c.querySelector('.ib-buy').innerText.trim() + ' / ' + c.querySelector('.ib-buy').disabled; }")
    ck('보유 완료' in pin and 'true' in pin, 'L14 라이브 입문 팩 보유 완료 비활성', pin)
    shot(pg, 'v175-live-08-after-starter')

    # 새로고침 뒤 중복 지급 0
    pg.reload(wait_until='load'); pg.wait_for_timeout(2500)
    dismiss(pg)
    s2 = pg.evaluate("() => ({ money: DS.game.state().money, drinks: DS.game.state().drinks })")
    ck(s2['money'] == s1['money'] and s2['drinks'] == s1['drinks'], 'L15 라이브 새로고침 중복 지급 0', (s1['money'], s2['money'], s1['drinks'], s2['drinks']))

    ck(len(ERRS) == 0, 'L16 라이브 콘솔 오류 0', ERRS[:3])
    ck(len(HERR) == 0, 'L17 라이브 HTTP 404 0', HERR[:3])
    b.close()

n = sum(1 for _, ok, _ in RES if ok)
print('\n==== LIVE %d PASS / %d FAIL ====' % (n, len(RES) - n))
sys.exit(0 if n == len(RES) else 1)
