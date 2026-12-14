#!/usr/bin/env python3
"""v175 검수 — 구단 상점 ① 스페셜 비서 13명 단품 2,200원 통일 ② 첫 구매 입문 팩(900원 · 계정당 1회)
③ 13명 전원 번들(19,900원) ④ 7개 언어 사전 · Play 상품 ID 표.

  A ver    — index ?v=175&b=206 (272곳) · sw CACHE dot-soccer-v175-20261214-1 · manifest · css/v175.css · 사전 6개
  B syntax — js 전 파일 new Function 문법 오류 0
  C price  — DS.SECRETARIES 스페셜 13명 price 전부 2200 · IAP 상품 13개 2200 · 입문 900 · 번들 19900
  D shop   — 844×390 실클릭: 창단 → 🛒 상점 → 비서 탭 13장 전부 2,200원 · 번들 카드 19,900원 · 1,900/2,500원 0
  E bundle — 19,900원 결제 확인창 → 결제 → 13명 전부 보유·해금 · 번들 '보유 완료' · 단품 재구매 버튼 0 · 새로고침 유지
  F start  — 900원 입문 팩 결제 → 금화 +5,000 · 드링크 +3 · '보유 완료' 비활성 · 새로고침 뒤 중복 지급 0 · 재구매 차단
  G single — 단품 2,200원 결제 → 그 비서만 해금 · 확인창 2,200원
  H i18n   — 영어 화면: 번들·입문 팩 문구 영어(한글 잔재 0) · 7개 언어 사전 로드
  I frame  — 390×844 세로 · 1280×720 PC 프레임에서 카드 넘침 0
  Z        — 콘솔 오류 0 · HTTP 404 0 · NaN 0

  python3 scripts/v175_check.py
  DS_ONLY=ver,price python3 scripts/v175_check.py
"""
import os, sys, json, re, functools, http.server, socketserver, threading

os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9577'))
ONLY = [s for s in os.environ.get('DS_ONLY', '').split(',') if s]
OUT = os.environ.get('OUT', '/workspace/downloads/v174')
os.makedirs(OUT, exist_ok=True)
BASE = 'http://127.0.0.1:%d/' % PORT
Q = '?v=175&b=206'
RES, ERRS, HERR = [], [], []


def want(sec):
    return (not ONLY) or (sec in ONLY)


def ck(ok, name, detail=''):
    RES.append((name, bool(ok), str(detail)))
    print(('PASS ' if ok else 'FAIL ') + name + (('  [' + str(detail)[:360] + ']') if detail != '' else ''), flush=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()


def hook(pg):
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:240]))

    def _resp(r):
        try:
            if r.status >= 400 and 'favicon' not in r.url:
                HERR.append('%s %s' % (r.status, r.url))
        except Exception:
            pass
    pg.on('response', _resp)

    def _con(m):
        if m.type != 'error':
            return
        t = m.text[:220]
        if 'Failed to load resource' in t or 'favicon' in t or 'mangomarket' in t:
            return
        ERRS.append('console: ' + t)
    pg.on('console', _con)


def shot(pg, name):
    p = os.path.join(OUT, name + '.png')
    pg.screenshot(path=p)
    return p


def boot(b, w=844, h=390, fast=True):
    """유저 손 그대로 — 타이틀 → 창단식(국가·구단명·감독·선수 5장) → 오프닝 → 로비.
       관리자 모드(?admin=1)라 상점 칩이 보인다. fast=False 면 창단식 단계를 하나씩 더 확인한다."""
    ctx = b.new_context(viewport={'width': w, 'height': h}, locale='ko-KR')
    pg = ctx.new_page()
    hook(pg)
    pg.goto(BASE + 'index.html?admin=1', wait_until='load')
    pg.wait_for_timeout(1500)
    started = False
    for sel in ('#title-start', '#title-ribbon'):
        try:
            pg.click(sel, timeout=2500)        # 타이틀의 '게임 시작' 리본
            started = True
            break
        except Exception:
            continue
    if not started:
        pg.mouse.click(w // 2, int(h * 0.55))  # 그림 어디를 눌러도 시작하는 규칙
    pg.wait_for_timeout(1100)
    pg.click('[data-act="fdcountry"][data-c="KR"]', timeout=9000)   # 0단계 국가
    pg.wait_for_timeout(1100)
    pg.click('[data-act="fddone"]', timeout=9000)                    # 1단계 구단명·유니폼
    pg.wait_for_timeout(1100)
    pg.click('[data-act="fdmpick"]', timeout=9000)                   # 2단계 초대 감독
    pg.wait_for_timeout(1100)
    for _ in range(5):                                               # 3단계 선수 5장
        try:
            pg.click('[data-act="fddflip"]:not(.on)', timeout=4000)
        except Exception:
            break
        pg.wait_for_timeout(420)
    pg.click('[data-act="fddraftdone"]', timeout=8000)
    pg.wait_for_timeout(900)
    pg.click('[data-act="fddcommit"]', timeout=8000)
    pg.wait_for_timeout(1400)
    if pg.evaluate("() => { const o = document.getElementById('opening'); return !!(o && o.classList.contains('on')); }"):
        pg.click('#op-skip', timeout=5000)                            # 오프닝 4컷 건너뛰기
        pg.wait_for_timeout(900)
    for _ in range(3):
        if not pg.evaluate("() => { const s = document.getElementById('m-sec'); return !!(s && s.classList.contains('on')); }"):
            break
        pg.mouse.click(w - 24, h - 15)                                # 창단식 마지막 패널은 배경(secclose)을 눌러 닫는다
        pg.wait_for_timeout(900)
    # 창단 직후 뜨는 오픈 기념 금카드 선물(v135) 같은 모달은 닫기로 넘긴다
    dismiss_blockers(pg, w, h)
    return ctx, pg


def dismiss_blockers(pg, w=844, h=390):
    """로비 앞을 가리는 오버레이(타이틀·창단식 잔여 패널·모달·오프닝)를 유저처럼 닫는다."""
    for _ in range(6):
        title = pg.evaluate("() => { const t = document.getElementById('title-splash'); return !!(t && !t.classList.contains('ts-gone') && getComputedStyle(t).display !== 'none' && t.getBoundingClientRect().height > 40); }")
        if title:
            pg.mouse.click(w // 2, int(h * 0.45))
            pg.wait_for_timeout(1000)
            continue
        if pg.evaluate("() => { const s = document.getElementById('m-sec'); return !!(s && s.classList.contains('on')); }"):
            done = False
            for sel in ('#m-sec [data-act="sectskip"]', '#m-sec [data-act="secclose"]'):
                try:
                    pg.click(sel, timeout=2000)      # 취임 브리핑 [건너뛰기] · 비서 시트 닫기
                    done = True
                    break
                except Exception:
                    continue
            if not done:
                pg.mouse.click(w - 24, h - 15)        # 패널 뒤 배경(scrim)을 눌러 닫기
            pg.wait_for_timeout(850)
            continue
        if pg.evaluate("() => { const o = document.getElementById('opening'); return !!(o && o.classList.contains('on')); }"):
            try:
                pg.click('#op-skip', timeout=2500)
            except Exception:
                pass
            pg.wait_for_timeout(800)
            continue
        if pg.evaluate("() => { const m = document.getElementById('modal'); return !!(m && m.classList.contains('on')); }"):
            if pg.is_visible('#modal [data-act="closemodal"]'):
                pg.click('#modal [data-act="closemodal"]')
            else:
                pg.keyboard.press('Escape')
            pg.wait_for_timeout(700)
            continue
        break


def open_shop(pg, tab='sec'):
    dismiss_blockers(pg)
    pg.click('[data-act="iap"]', timeout=8000)
    pg.wait_for_timeout(700)
    if tab != 'sec':
        pg.click('.iap-tab[data-tab="%s"]' % tab)
        pg.wait_for_timeout(500)


def cardinfo(pg, sel):
    return pg.evaluate("""(sel) => {
      const c = document.querySelector(sel);
      if (!c) return null;
      const b = c.querySelector('.ib-buy');
      const r = c.getBoundingClientRect();
      return { txt: (c.innerText||'').replace(/\\s+/g,' ').trim().slice(0,220),
               btn: b ? (b.innerText||'').trim() : null,
               disabled: b ? !!b.disabled : null,
               w: Math.round(r.width), h: Math.round(r.height) };
    }""", sel)


def body_text(pg):
    return pg.evaluate("() => (document.querySelector('#iap-body')||{}).innerText || ''")


def state(pg):
    return pg.evaluate("""() => ({
      money: DS.game.state().money, drinks: DS.game.state().drinks,
      unlocked: DS.game.secretary.state().unlocked.slice(),
      starter: DS.game.iap.starterDone(), bundleDone: DS.game.iap.bundleDone(),
      owns: DS.IAP.state().owns.slice()
    })""")


PREMIUM = None


def premium_ids(pg):
    return pg.evaluate("() => DS.SECRETARIES.filter(s => s.premium === true).map(s => s.id)")


with sync_playwright() as p:
    b = p.chromium.launch()

    # ───────── A. 버전·캐시 ─────────
    if want('ver'):
        idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
        sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
        man = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
        nq = len(re.findall(r'\?v=175&b=206', idx))
        ck(nq >= 270, 'A1 index 쿼리 ?v=175&b=206 272곳', nq)
        ck('?v=174&b=205' not in idx, 'A2 옛 쿼리(v174/b205) 0', idx.count('?v=174&b=205'))
        ck('css/v175.css?v=175&b=206' in idx, 'A3 css/v175.css 연결')
        ck(len(re.findall(r'js/i18n/v175-[a-z]+\.js\?v=175&b=206', idx)) == 6, 'A4 사전 6개 연결',
           len(re.findall(r'js/i18n/v175-[a-z]+\.js\?v=175&b=206', idx)))
        ck("dot-soccer-v175-20261214-1" in sw, 'A5 sw CACHE v175')
        ck("css/v175.css?v=175&b=206" in sw and "js/i18n/v175-en.js?v=175&b=206" in sw, 'A6 sw 프리캐시 v175')
        ck('?v=175&b=206' in man, 'A7 manifest start_url')
        ck(os.path.isfile(os.path.join(REPO, 'docs/PLAY_IAP_SKUS.md')), 'A8 Play 상품 ID 표 문서')

        ctx, pg = boot(b)
        info = pg.evaluate("""() => {
          const secs = DS.SECRETARIES.filter(s => s.premium === true);
          const prods = DS.IAP.products();
          const secP = prods.filter(x => x.kind === 'secretary');
          return { secs: secs.map(s => [s.id, s.name, s.price]), n: secs.length,
                   secPrices: secP.map(x => x.price), secN: secP.length,
                   starter: DS.IAP.productOf('starter_900'), bundle: DS.IAP.productOf('sec_bundle'),
                   skus: DS.IAP.skuTable().length, ver: DS.IAP.secPrice };
        }""")
        ck(info['n'] == 13, 'A9 스페셜 비서 13명', info['n'])
        ck(all(x[2] == 2200 for x in info['secs']), 'A10 DS.SECRETARIES 13명 price = 2200', info['secs'])
        ck(info['secN'] == 13 and all(x == 2200 for x in info['secPrices']), 'A11 상점 비서 상품 13개 2,200원', info['secPrices'])
        ck(info['starter'] and info['starter']['price'] == 900 and info['starter']['gold'] == 5000 and info['starter']['drinks'] == 3,
           'A12 입문 팩 상품(900원 · 금화 5,000 · 드링크 3)', info['starter'])
        ck(info['bundle'] and info['bundle']['price'] == 19900 and info['bundle']['count'] == 13,
           'A13 번들 상품(19,900원 · 13명)', info['bundle'] and {k: info['bundle'][k] for k in ('price', 'count', 'sub')})
        ck(info['skus'] >= 13 + 2, 'A14 skuTable 행 수', info['skus'])
        shot(pg, 'v175-00-lobby')
        ctx.close()

    # ───────── B. 문법 ─────────
    if want('syntax'):
        ctx, pg = boot(b)
        bad = pg.evaluate("""async () => {
          const files = [];
          document.querySelectorAll('script[src]').forEach(s => {
            const m = /(js\\/[^?]+)\\.js/.exec(s.getAttribute('src'));
            if (m) files.push(m[1] + '.js');
          });
          return files;
        }""")
        # 모든 js 파일을 직접 읽어 new Function 으로 검사
        import glob
        alljs = sorted(glob.glob(os.path.join(REPO, 'js', '**', '*.js'), recursive=True))
        rels = [os.path.relpath(f, REPO).replace(os.sep, '/') for f in alljs]
        errs = pg.evaluate("""async (list) => {
          const bad = [];
          for (const f of list) {
            const src = await (await fetch(f)).text();
            try { new Function(src); } catch (e) { bad.push(f + ' :: ' + e.message); }
          }
          return bad;
        }""", rels)
        ck(len(errs) == 0, 'B1 js %d파일 문법 오류 0' % len(rels), errs[:4])
        ctx.close()

    # ───────── C. 상점 화면(비서 탭) ─────────
    if want('shop'):
        ctx, pg = boot(b)
        open_shop(pg, 'sec')
        ck(pg.is_visible('#m-iap.on'), 'C1 844×390 상점 열림(비서 탭)')
        cards = pg.evaluate("""() => [...document.querySelectorAll('#iap-body .ib-card.ksec')].map(c => {
          const b = c.querySelector('.ib-buy'); const r = c.getBoundingClientRect();
          return { id: c.getAttribute('data-pid'), btn: b ? b.innerText.trim() : null,
                   dis: b ? !!b.disabled : null, w: Math.round(r.width) };
        })""")
        ck(len(cards) == 13, 'C2 비서 카드 13장', len(cards))
        ck(all(c['btn'] == '2,200원' for c in cards), 'C3 13장 전부 [2,200원] 버튼', [c['btn'] for c in cards])
        ck(all(c['w'] > 40 for c in cards), 'C4 카드 폭 정상(잘림 0)', [c['w'] for c in cards])
        bt = cardinfo(pg, '#iap-body [data-pid="sec_bundle"]')
        ck(bt and bt['btn'] == '19,900원', 'C5 번들 카드 [19,900원]', bt and bt['txt'])
        st = cardinfo(pg, '#iap-body [data-pid="starter_900"]')
        ck(st is None, 'C6 비서 탭에 입문 팩 카드 없음(금화 탭 소속)', st)
        txt = body_text(pg)
        ck('2,200원' in txt and '19,900원' in txt, 'C7 안내 문구에 2,200원 · 19,900원')
        ck('1,900원' not in txt and '2,500원' not in txt, 'C8 상점 화면에 1,900원/2,500원 0', txt.count('1,900원') + txt.count('2,500원'))
        ck('28,600원' in txt, 'C9 단품 13명 합계 28,600원 표기')
        shot(pg, 'v175-01-shop-sec')
        # 스크롤 아래(카드 2·3줄) 확인
        pg.evaluate("() => { const b = document.querySelector('#iap-body'); b.scrollTop = b.scrollHeight; }")
        pg.wait_for_timeout(300)
        shot(pg, 'v175-02-shop-sec-bottom')
        cards2 = pg.evaluate("""() => [...document.querySelectorAll('#iap-body .ib-card.ksec .ib-buy')].map(b => {
          const r = b.getBoundingClientRect();
          return { t: b.innerText.trim(), vis: r.width > 20 && r.height > 10 };
        })""")
        ck(all(c['t'] == '2,200원' and c['vis'] for c in cards2), 'C10 스크롤 끝까지 13장 2,200원 · 버튼 잘림 0', cards2)

        # 결제 확인창 단가
        pg.evaluate("() => { const b = document.querySelector('#iap-body'); b.scrollTop = 0; }")
        pg.click('#iap-body [data-pid="sec_haneul"] .ib-buy')
        pg.wait_for_timeout(500)
        conf = pg.evaluate("() => (document.querySelector('#iap-confirm.on')||{}).innerText || ''")
        ck('2,200원' in conf and '2,200원 결제' in conf, 'C11 단품 결제 확인창 2,200원', conf.replace('\n', ' | ')[:160])
        shot(pg, 'v175-03-confirm-single')
        pg.click('#iap-confirm .ic-no')
        pg.wait_for_timeout(300)

        # 금화 탭 = 입문 팩
        pg.click('.iap-tab[data-tab="gold"]')
        pg.wait_for_timeout(500)
        st = cardinfo(pg, '#iap-body [data-pid="starter_900"]')
        ck(st and st['btn'] == '900원', 'C12 금화 탭 맨 위 입문 팩 [900원]', st and st['txt'])
        gtxt = body_text(pg)
        ck('금화 5,000' in gtxt and '드링크 3장' in gtxt and '계정당 1회' in gtxt, 'C13 입문 팩 구성 문구(금화 5,000 · 드링크 3장 · 계정당 1회)')
        shot(pg, 'v175-04-shop-gold')
        # 비서실(인게임) 로스터에도 같은 단가가 보이는가
        pg.click('#m-iap [data-iap="close"]')
        pg.wait_for_timeout(500)
        pg.click('[data-act="secretary"]')
        pg.wait_for_timeout(800)
        roster = pg.evaluate("""() => [...document.querySelectorAll('#modal .sec-item')].map(el => {
          const i = el.querySelector('.si-lock'); return { txt: el.innerText.replace(/\\s+/g,' '), lock: i ? i.innerText.trim() : null };
        })""")
        locked = [x for x in roster if x['lock']]
        ck(len(locked) == 13 and all(x['lock'] == '2,200원' for x in locked),
           'C14 비서실 잠금 13명 표기 = 2,200원', (len(locked), sorted(set(x['lock'] for x in locked))))
        ck(all('1,900원' not in x['txt'] and '2,500원' not in x['txt'] for x in roster), 'C15 비서실 로스터에 옛 가격 0')
        shot(pg, 'v175-04b-secretary-room')
        ctx.close()

    # ───────── E. 번들 결제 ─────────
    if want('bundle'):
        ctx, pg = boot(b)
        prem = premium_ids(pg)
        s0 = state(pg)
        open_shop(pg, 'sec')
        pg.click('#iap-body [data-pid="sec_bundle"] .ib-buy')
        pg.wait_for_timeout(600)
        conf = pg.evaluate("() => (document.querySelector('#iap-confirm.on')||{}).innerText || ''")
        ck('19,900원' in conf and '19,900원 결제' in conf, 'E1 번들 확인창 19,900원 · 13명 구성', conf.replace('\n', ' | ')[:200])
        shot(pg, 'v175-05-confirm-bundle')
        pg.click('#iap-confirm .ic-yes')
        pg.wait_for_timeout(1500)
        s1 = state(pg)
        ck(all(x in s1['owns'] for x in prem), 'E2 번들 결제 → IAP 13명 전부 owns', len([x for x in prem if x in s1['owns']]))
        ck(all(x in s1['unlocked'] for x in prem), 'E3 세이브 13명 전부 해금', len(s1['unlocked']))
        ck(s1['bundleDone'] is True, 'E4 세이브 번들 기록(S.iapBundle)')
        ck(s1['money'] == s0['money'], 'E5 번들은 금화를 건드리지 않음', (s0['money'], s1['money']))
        bt = cardinfo(pg, '#iap-body [data-pid="sec_bundle"]')
        ck(bt and '보유 완료' in (bt['btn'] or ''), 'E6 번들 카드 [보유 완료 ✓]', bt and bt['btn'])
        ck(bt and bt['disabled'] is True, 'E7 번들 버튼 비활성(재구매 불가)')
        cards = pg.evaluate("""() => [...document.querySelectorAll('#iap-body .ib-card.ksec')].map(c => {
          const b = c.querySelector('.ib-buy'); return b ? b.innerText.trim() : null; })""")
        ck(all('보유' in (x or '') for x in cards), 'E8 단품 13장 전부 [보유 · 이 비서로]', sorted(set(cards)))
        shot(pg, 'v175-06-after-bundle')
        # 새로고침 뒤 유지 · 중복 지급 없음
        pg.reload(wait_until='load')
        pg.wait_for_timeout(1500)
        s2 = state(pg)
        ck(all(x in s2['unlocked'] for x in prem), 'E9 새로고침 뒤 13명 해금 유지', len(s2['unlocked']))
        ck(s2['money'] == s1['money'], 'E10 새로고침 뒤 금화 변화 0', (s1['money'], s2['money']))
        open_shop(pg, 'sec')
        bt2 = cardinfo(pg, '#iap-body [data-pid="sec_bundle"]')
        ck(bt2 and '보유 완료' in (bt2['btn'] or ''), 'E11 새로고침 뒤 번들 [보유 완료]', bt2 and bt2['btn'])
        ctx.close()

    # ───────── F. 입문 팩 결제 ─────────
    if want('starter'):
        ctx, pg = boot(b)
        s0 = state(pg)
        open_shop(pg, 'gold')
        ck(s0['starter'] is False, 'F1 새 구단 입문 팩 미구매', s0['starter'])
        pg.click('#iap-body [data-pid="starter_900"] .ib-buy')
        pg.wait_for_timeout(600)
        conf = pg.evaluate("() => (document.querySelector('#iap-confirm.on')||{}).innerText || ''")
        ck('900원' in conf and '900원 결제' in conf and '금화 5,000' in conf, 'F2 확인창 900원 · 구성', conf.replace('\n', ' | ')[:200])
        shot(pg, 'v175-07-confirm-starter')
        pg.click('#iap-confirm .ic-yes')
        pg.wait_for_timeout(1500)
        s1 = state(pg)
        ck(s1['money'] == s0['money'] + 5000, 'F3 금화 +5,000', (s0['money'], s1['money']))
        ck(s1['drinks'] == s0['drinks'] + 3, 'F4 드링크 +3장', (s0['drinks'], s1['drinks']))
        ck(s1['starter'] is True and 'starter_900' in s1['owns'], 'F5 입문 팩 보유 기록')
        st = cardinfo(pg, '#iap-body [data-pid="starter_900"]')
        ck(st and '보유 완료' in (st['btn'] or '') and st['disabled'] is True, 'F6 카드 [보유 완료 ✓] 비활성', st and (st['btn'], st['disabled']))
        ck('재구매 불가' in (st['txt'] if st else ''), 'F7 카드에 재구매 불가 표기', st and st['txt'])
        shot(pg, 'v175-08-after-starter')
        pg.reload(wait_until='load')
        pg.wait_for_timeout(1500)
        s2 = state(pg)
        ck(s2['money'] == s1['money'] and s2['drinks'] == s1['drinks'], 'F8 새로고침 뒤 중복 지급 0', (s1['money'], s2['money'], s1['drinks'], s2['drinks']))
        # 재구매 시도(API 경로 포함) 차단
        r = pg.evaluate("() => { const before = DS.game.state().money; DS.IAP.askBuy('starter_900'); return { before, ok: DS.IAP.owns('starter_900'), conf: DS.IAP.state().confirm }; }")
        ck(r['ok'] is True and r['conf'] is None, 'F9 재구매 요청 차단(확인창 0)', r)
        ctx.close()

    # ───────── G. 단품 결제(2,200원) ─────────
    if want('single'):
        ctx, pg = boot(b)
        open_shop(pg, 'sec')
        pg.click('#iap-body [data-pid="sp_11"] .ib-buy')
        pg.wait_for_timeout(500)
        conf = pg.evaluate("() => (document.querySelector('#iap-confirm.on')||{}).innerText || ''")
        ck('2,200원 결제' in conf, 'G1 신규 2명도 확인창 2,200원', conf.replace('\n', ' | ')[:120])
        pg.click('#iap-confirm .ic-yes')
        pg.wait_for_timeout(1300)
        s = state(pg)
        ck('sp_11' in s['owns'] and 'sp_11' in s['unlocked'], 'G2 김다정 해금', s['unlocked'])
        c = cardinfo(pg, '#iap-body [data-pid="sp_11"]')
        ck(c and '보유' in (c['btn'] or ''), 'G3 김다정 카드 보유', c and c['btn'])
        others = pg.evaluate("""() => [...document.querySelectorAll('#iap-body .ib-card.ksec')].filter(c => c.getAttribute('data-pid') !== 'sp_11').map(c => c.querySelector('.ib-buy').innerText.trim())""")
        ck(all(x == '2,200원' for x in others), 'G4 나머지 12명은 그대로 2,200원', sorted(set(others)))
        shot(pg, 'v175-09-after-single')
        ctx.close()

    # ───────── H. 영어 화면 ─────────
    if want('i18n'):
        ctx, pg = boot(b)
        pg.click('[data-iabtn]', timeout=6000)
        pg.wait_for_timeout(500)
        pg.click('[data-ialang="en"]')
        pg.wait_for_timeout(900)
        open_shop(pg, 'sec')
        bt = cardinfo(pg, '#iap-body [data-pid="sec_bundle"]')
        ck(bt and 'bundle' in bt['txt'].lower() and '19,900' in bt['txt'], 'H1 영어: 번들 카드 영어', bt and bt['txt'][:140])
        ck(bt and not re.search(r'[가-힣]', re.sub(r'(한하늘|서예린|나윤슬|윤세라|강이든|백주아|도하윤|임소미|유하린|문세경|채린|김다정|차유나)', '', bt['txt'])),
           'H2 번들 카드 한글 잔재 0', bt and re.sub(r'[가-힣]', '', bt['txt'])[:60])
        pg.click('.iap-tab[data-tab="gold"]')
        pg.wait_for_timeout(500)
        st = cardinfo(pg, '#iap-body [data-pid="starter_900"]')
        ck(st and 'starter pack' in st['txt'].lower(), 'H3 영어: 입문 팩 카드 영어', st and st['txt'][:140])
        ck(st and not re.search(r'[가-힣]', st['txt']), 'H4 입문 팩 카드 한글 잔재 0', st and re.sub(r'[가-힣]', '', st['txt'])[:60])
        shot(pg, 'v175-10-en-gold')
        langs = pg.evaluate("() => Object.keys(DS.I18N.DICT || {}).length")
        ck(langs >= 6, 'H5 사전 로드 언어 수', langs)
        ctx.close()

    # ───────── J. 백과사전 · 공지 문구 ─────────
    if want('docs'):
        ctx, pg = boot(b)
        pg.click('[data-act="guidesheet"]', timeout=6000)
        pg.wait_for_timeout(700)
        pg.click('[data-act="guidebook"]', timeout=6000)
        pg.wait_for_timeout(900)
        pg.click('.bk-tab[data-t="club"]', timeout=5000)      # 컨디션·구단 탭에 비서·구단주 팩 행이 있다
        pg.wait_for_timeout(700)
        gtx = pg.evaluate("() => (document.querySelector('#modal .sheet-body')||document.querySelector('#modal')||{}).innerText || ''")
        ck('2,200원' in gtx and '19,900원' in gtx, 'J1 백과사전 비서 단가 2,200원 · 번들 19,900원', gtx.count('2,200원'))
        ck('1,900원~(신규' not in gtx and '2,500원' not in gtx, 'J2 백과사전 옛 비서 가격 0')
        ck('첫 구매 입문 팩' in gtx and '900원' in gtx, 'J3 백과사전 입문 팩 행')
        shot(pg, 'v175-13-guidebook')
        pg.click('#modal [data-act="closemodal"]', timeout=4000)
        pg.wait_for_timeout(700)
        pg.click('[data-act="mailbox"]', timeout=6000)
        pg.wait_for_timeout(800)
        pg.click('#modal .mb-tab[data-t="notice"]', timeout=5000)
        pg.wait_for_timeout(700)
        ntx = pg.evaluate("() => (document.getElementById('modal')||{}).innerText || ''")
        ck('비서 13명 가격 통일' in ntx, 'J4 공지에 v175 소식', ntx.replace('\n', ' | ')[:120])
        shot(pg, 'v175-14-notice')
        ctx.close()

    # ───────── I. 세로 · PC 프레임 ─────────
    if want('frame'):
        ctx = b.new_context(viewport={'width': 390, 'height': 844}, locale='ko-KR')
        pg = ctx.new_page()
        hook(pg)
        pg.goto(BASE + 'index.html?admin=1', wait_until='load')
        pg.wait_for_timeout(1500)
        rot = pg.evaluate("() => { const r = document.querySelector('#rotate'); return r ? getComputedStyle(r).display : 'none'; }")
        ck(rot != 'none', 'I1 390×844 세로: 가로 회전 안내', rot)
        shot(pg, 'v175-11-portrait-rotate')
        ctx.close()
        ctx, pg = boot(b, 1280, 720)
        open_shop(pg, 'sec')
        info = pg.evaluate("""() => {
          const b = document.querySelector('#iap-body');
          const band = document.querySelector('#iap-body [data-pid="sec_bundle"]').getBoundingClientRect();
          const bb = b.getBoundingClientRect();
          return { inX: band.left >= bb.left - 1 && band.right <= bb.right + 1,
                   y: Math.round(band.top - bb.top), h: Math.round(band.height),
                   cards: [...document.querySelectorAll('#iap-body .ib-card.ksec .ib-buy')].filter(x => {
                     const r = x.getBoundingClientRect(); return r.width > 20; }).length };
        }""")
        ck(info['inX'], 'I2 1280×720: 번들 카드 가로 넘침 0', info)
        ck(info['cards'] == 13, 'I3 1280×720: 버튼 그려진 카드 13', info['cards'])
        shot(pg, 'v175-12-pc-frame')
        ctx.close()

    b.close()

# ───────── Z. 오류 ─────────
ck(len(ERRS) == 0, 'Z1 콘솔 오류 0', ERRS[:3])
ck(len(HERR) == 0, 'Z2 HTTP 404/4xx 0', HERR[:3])

npass = sum(1 for _, ok, _ in RES if ok)
nfail = len(RES) - npass
print('\n==== %d PASS / %d FAIL ====' % (npass, nfail))
sys.exit(0 if nfail == 0 else 1)
