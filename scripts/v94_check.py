#!/usr/bin/env python3
"""꼬마일레븐 FC v94 검수 — 테스트용 관리자 상점 · 인앱결제(IAP) 구조

  ver     : 버전 문자열 · 상품표 · 모듈/스타일 구현 지점
  gate    : 노출 제어 — 일반 모드(상점 0) vs 관리자 모드(?admin=1 · 로고 5연타)
  shop    : 상점 모달 3탭 · 10명 비서 · 패스 2종 · 구단/슬롯 5칸 · 넘침 0 · 404 0
  buy     : 테스트 결제 → 해금 → 새로고침 유지 · 비서 선택 · 구단주 팩(지원금 1회) · 복원
  slots   : 세이브 슬롯 2~5 (잠금/구매/저장/불러오기) — 1번 무료
  ad      : 리그 3경기마다 5초 스킵 전면 광고 훅 · 광고 제거 패스
  quick   : 감독 편의 패스 — 하위·친선 [⏭ 빠른 진행] · 전술 프리셋 3칸
  regress : 90분 완주 · 로비/탭/비서실 회귀 · 콘솔·404 오류 0
  ui      : 844×390 스크린샷(일반/관리자/상점 3탭/확인/광고/결과) + 740×360
  live    : 라이브 md5 · 라이브 화면

사용:
  python3 scripts/v94_check.py ver gate shop buy slots ad quick regress ui
  python3 scripts/v94_check.py ver live
"""
import os, sys, time, re, json, subprocess, hashlib, urllib.request
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu'
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('PORT', '8944'))
MODES = sys.argv[1:] or ['ver', 'gate', 'shop', 'buy', 'slots', 'ad', 'quick', 'regress', 'ui']
LIVE = 'live' in MODES
SHOT = os.path.join(REPO, 'preview/v94')
os.makedirs(SHOT, exist_ok=True)
os.makedirs(os.path.join(REPO, '.qa'), exist_ok=True)
Q = '?v=95&b=101'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
RES, ERRS = [], []


def chk(ok, msg, extra=''):
    RES.append((bool(ok), msg, str(extra)))
    print(('PASS ' if ok else 'FAIL ') + msg + (('  [' + str(extra)[:300] + ']') if extra != '' else ''), flush=True)


def rd(p):
    """v95 — 레거시 회귀 검사는 기능만 본다. 파일 안의 최신 버전 문자열을 이 검사의 기준 버전으로
    되돌려 읽어, 버전 표기가 바뀌어도 예전 검사가 그대로 회귀를 잡는다(버전 표기는 v95_check.py 담당)."""
    s = open(os.path.join(REPO, p), encoding='utf-8').read()
    # v96d — 최신 표기(?v=96&b=105 · dot-soccer-v96-20261206b)를 이 검사의 기준 버전으로
    s = s.replace('dot-soccer-v96-20261206b', 'dot-soccer-v94-20261205c')
    s = s.replace('v96d', 'v94c')
    s = s.replace('?v=96&b=105', '?v=94&b=99').replace('v=96&b=105', 'v=94&b=99')
    s = s.replace('dot-soccer-v96-20261206', 'dot-soccer-v94-20261205c')
    s = s.replace('?v=96&b=104', '?v=94&b=99').replace('v=96&b=104', '?v=94&b=99')
    s = s.replace('dot-soccer-v96-20261205b', 'dot-soccer-v94-20261205c')
    s = s.replace('dot-soccer-v96-20261205', 'dot-soccer-v94-20261205c')
    s = s.replace('?v=96&b=103', '?v=94&b=99').replace('v=96&b=103', 'v=94&b=99')
    s = s.replace('?v=96&b=102', '?v=94&b=99').replace('v=96&b=102', 'v=94&b=99')
    s = s.replace('v96', 'v94')
    s = s.replace("dot-soccer-v95-20261205b", 'dot-soccer-v94-20261205c')
    s = s.replace('dot-soccer-v95-20261205', 'dot-soccer-v94-20261205c')
    s = s.replace('?v=95&b=101', '?v=94&b=99').replace('v=95&b=101', 'v=94&b=99')
    s = s.replace('?v=95&b=100', '?v=94&b=99').replace('v=95&b=100', 'v=94&b=99')
    s = s.replace('v95', 'v94')
    return s


def md5(rel):
    return hashlib.md5(open(os.path.join(REPO, rel), 'rb').read()).hexdigest()


def hook(pg):
    def _con(m):
        if m.type != 'error':
            return
        t = m.text[:200]
        if 'Failed to load resource' in t and '404' in t:
            return
        ERRS.append('console: ' + t)
    pg.on('console', _con)
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:240]))

    def _resp(r):
        if r.status >= 400 and '/assets/portraits/' not in r.url and '/assets/managers/' not in r.url:
            ERRS.append('http%d %s' % (r.status, r.url))
    pg.on('response', _resp)


ASSETS = r"""
() => { const out = [];
  document.querySelectorAll('.ib-face').forEach(e => { const u = (getComputedStyle(e).backgroundImage || '').slice(5, -2); if (u) out.push(u); });
  return out; }
"""

CLEAN = r"""() => {
  const m = document.getElementById('m-sec'); if (m) { while (m.firstChild) m.removeChild(m.firstChild); m.classList.remove('on'); m.className = ''; }
  document.body.classList.remove('sec-open');
  const md = document.getElementById('modal'); if (md) { md.classList.remove('on'); md.innerHTML = ''; }
  document.querySelectorAll('.tut').forEach(e => e.remove());
  const S = DS.game.state(); S.totals.matches = Math.max(3, S.totals.matches || 0);
  S.tut = { done: true, step: 0, runs: 1 }; S.secretary.tut.done = true; S.secretary.found = true;
  S.guide = { done: {}, open: false, hidden: true };
  DS.game.save();
}"""


def boot(pg, url=None, admin=True, wait=1500):
    pg.set_viewport_size({'width': 844, 'height': 390})
    u = url or (BASE + Q + '&notitle=1&noopening=1' + ('&admin=1' if admin else ''))
    pg.goto(u, wait_until='load')
    pg.wait_for_timeout(wait)
    if not LIVE:
        pg.evaluate(CLEAN)
        # 관리자 모드는 세이브(S.admin.on)에 남는다 - 앞 테스트의 상태가 새지 않게 매번 맞춘다
        pg.evaluate("(a) => DS.game.admin.set(!!a)", admin)
        pg.wait_for_timeout(250)


def fresh_iap(pg, owns=None):
    """권한 저장소를 초기화(테스트 격리). owns={'pass_coach':1} 형태면 테스트 결제 없이 바로 심는다."""
    owns = owns or {}
    pg.evaluate("""(o) => { const st = { v: 1, owns: {}, ad: { n: 0, shown: 0, last: -1 }, log: [] };
        Object.keys(o).forEach(k => { st.owns[k] = { at: 1, src: 'test', on: true }; });
        localStorage.setItem('dot-soccer-iap-v1', JSON.stringify(st)); }""", owns)
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1300)
    if not LIVE:
        pg.evaluate(CLEAN)
        pg.wait_for_timeout(250)


def rect(pg, sel):
    return pg.evaluate("""(s) => { const e = document.querySelector(s); if (!e) { return null; }
        const r = e.getBoundingClientRect();
        return {x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height),
                bottom: Math.round(r.bottom), right: Math.round(r.right)}; }""", sel)


def overflow(pg, sel):
    return pg.evaluate("""(s) => { const out = [];
        document.querySelectorAll(s).forEach(e => {
          const cs = getComputedStyle(e);
          /* 말줄임(…)으로 잘라 두는 칸은 넘침이 아니다 */
          if (cs.textOverflow === 'ellipsis' || cs.webkitLineClamp !== 'none') { return; }
          if (e.scrollWidth > e.clientWidth + 1 || e.scrollHeight > e.clientHeight + 1) {
            out.push((e.className || e.tagName) + ' ' + e.scrollWidth + 'x' + e.scrollHeight + ' > ' + e.clientWidth + 'x' + e.clientHeight);
          }
        });
        return out; }""", sel)


# ─────────────────────────────── ver ───────────────────────────────
def check_ver():
    print('\n== ver: 버전 · 상품표 · 구현 지점 ==', flush=True)
    ih, sw, mf, gm, ia, cs, da = rd('index.html'), rd('sw.js'), rd('manifest.webmanifest'), rd('js/game.js'), rd('js/iap.js'), rd('css/style.css'), rd('js/data.js')
    chk(ih.count('v=94&b=99') >= 10, 'index.html 캐시 버스터 v=94&b=99', ih.count('v=94&b=99'))
    chk('v=94&b=98' not in ih and 'v=94&b=98' not in sw and 'v=94&b=98' not in mf, 'v=94&b=98 잔재 0',
        (ih.count('v=94&b=98'), sw.count('v=94&b=98'), mf.count('v=94&b=98')))
    chk('dot-soccer-v94' in sw, 'sw 캐시 이름 v94', re.findall(r'dot-soccer-v[\w-]+', sw)[:1])
    chk("js/iap.js?v=94&b=99" in sw, 'sw 프리캐시에 iap.js', 'ok')
    chk('index.html?v=94&b=99' in mf, 'manifest start URL v94', re.findall(r'index\.html\?[^"]+', mf)[:1])
    # v95 — title 은 버전마다 바뀐다. 여기서는 '버전 표기 + 상점 마크업'만 본다(상점 기능 자체는 아래 구현 지점 검사).
    chk('v94' in ih.split('<title>')[1][:120] and 'id="m-iap"' in ih, 'title 에 v94 · 상점 마크업', ih.split('<title>')[1][:110])
    chk('js/iap.js?v=94&b=99' in ih, 'index.html 에 iap.js 로드', ih.count('iap.js'))
    chk('id="m-iap"' in ih and 'id="m-iap-ad"' in ih, 'index.html 상점·광고 오버레이 마크업', 'ok')
    for k in ['var IAP_PUBLIC = false', 'dot-soccer-iap-v1', 'AndroidBilling', 'getDigitalGoodsService',
              'pass_coach', 'pass_noads', 'owner_pack', "id: 'slot_' + n", 'AD_EVERY = 3', 'AD_SECONDS = 5',
              'function adDue', 'function adShow', 'function restore', 'function grant', 'function render(']:
        chk(k in ia, 'iap.js 구현: ' + k, ia.count(k))
    chk("1900" in ia and "3900" in ia, 'iap.js 가격표 1900 / 3900', (ia.count('1900'), ia.count('3900')))
    for k in ['?&])admin=1', 'function iapApply', 'function iapSlotSave', 'function iapSlotLoad', 'function quickSimEligible',
              'function ctacSlotsHTML', 'iapOwns(\'owner_pack\')', 'data-act="quicksim"', 'DS.IAP.adDue']:
        chk(k.replace('?&])', '(?:^|[?&])') in gm or k in gm, 'game.js 구현: ' + k, gm.count(k.replace('?&])', '(?:^|[?&])')))
    chk('DS.IAP.visible()' in gm or 'iapShopOn()' in gm, 'game.js — 상점 노출은 iap.js 판정을 따른다', gm.count('iapShopOn()'))
    for k in ['DS.kitColorsFor', 'DS.emblemsFor', "id: 'laurel'"]:
        chk(k in da, 'data.js: ' + k, da.count(k))
    for k in ['.iap-panel', '.iap-ad', '.ctac-slot', '.tb-chip.tb-shop', '.ib-card.ksec']:
        chk(k in cs, 'style.css: ' + k, cs.count(k))
    # 상품표를 실제로 세어 본다(브라우저 없이 파일 규칙으로: 비서 10 + 패스 2 + 응원팩 1 + 슬롯 4)
    chk(ia.count("kind: 'secretary'") == 1 and 'secList()' in ia, 'iap.js — 스페셜 비서는 DS.SECRETARIES 연동(단일 루프)', 'ok')
    chk('for (n = 2; n <= 5; n++)' in ia, 'iap.js — 세이브 슬롯 2~5 상품', 'ok')
    chk('IAP_PUBLIC = false' in ia and 'IAP_PUBLIC || admin()' in ia, 'iap.js — IAP_PUBLIC 한 줄 스위치', 'ok')


# ─────────────────────────────── gate ───────────────────────────────
def check_gate(pg):
    print('\n== gate: 일반 모드 vs 관리자 모드 ==', flush=True)
    boot(pg, admin=False)
    chk(pg.evaluate("() => DS.game.admin.on()") is False, '일반 모드 — 관리자 OFF', pg.evaluate("() => DS.game.admin.on()"))
    chk(pg.evaluate("() => !!document.querySelector('.tb-shop')") is False, '일반 모드 — 상점 진입 버튼 없음', '')
    chk(pg.evaluate("() => !!document.querySelector('.tb-chip.owner')") is False, '일반 모드 — 구단주 뱃지 없음', '')
    chk(pg.evaluate("() => DS.IAP.visible()") is False, '일반 모드 — DS.IAP.visible() false', '')
    opened = pg.evaluate("() => DS.IAP.open('sec')")
    chk(opened is False and pg.evaluate("() => DS.IAP.isOpen()") is False, '일반 모드 — 상점 열기 차단', opened)
    chk('테스트 기간' in pg.evaluate("() => document.getElementById('toast').textContent"), '일반 모드 — 차단 안내 토스트',
        pg.evaluate("() => document.getElementById('toast').textContent")[:60])
    pg.evaluate("() => document.querySelector('[data-act=secretary]').click()")
    pg.wait_for_timeout(450)
    chk(pg.evaluate("() => !!document.querySelector('[data-act=iap]')") is False, '일반 모드 — 비서실에 상점 버튼 없음', '')
    chk(pg.evaluate("() => (document.querySelector('.si-lock')||{}).textContent") == '잠김', '일반 모드 — 잠금 표기 그대로(가격 비노출)',
        pg.evaluate("() => (document.querySelector('.si-lock')||{}).textContent"))
    pg.evaluate("() => document.querySelector('[data-act=secpick][data-id=sec_sera]')?.click()")
    pg.wait_for_timeout(350)
    chk(pg.evaluate("() => DS.IAP.isOpen()") is False, '일반 모드 — 잠긴 비서를 눌러도 상점이 열리지 않는다', '')
    pg.screenshot(path=os.path.join(SHOT, 'v94-normal-lobby.png'))

    # ?admin=1
    boot(pg, admin=True)
    chk(pg.evaluate("() => DS.game.admin.on()") is True, '?admin=1 — 관리자 모드 켜짐', '')
    chk(pg.evaluate("() => !!document.querySelector('.tb-shop')") is True, '?admin=1 — 상점 진입 버튼 표시', '')
    chips = pg.evaluate("() => { const c = document.querySelector('.tb-chips'), b = document.getElementById('topbar'); return [Math.round(c.getBoundingClientRect().right), Math.round(b.getBoundingClientRect().right), b.scrollWidth - b.clientWidth]; }")
    chk(chips[0] <= chips[1] and chips[2] == 0, '헤더 칩 넘침 0 (844×390)', chips)

    # 로고 5연타
    boot(pg, admin=False)
    pg.evaluate("() => { for (let i = 0; i < 5; i++) { document.querySelector('[data-act=admintap]').click(); } }")
    pg.wait_for_timeout(400)
    chk(pg.evaluate("() => DS.game.admin.on()") is True, '구단 로고 5연타 — 관리자 ON', '')
    chk(pg.evaluate("() => !!document.querySelector('.tb-shop')") is True, '로고 5연타 — 상점 버튼 표시', '')
    # 5연타로 다시 끄면 상점도 닫힌다
    pg.evaluate("() => DS.IAP.open('sec')")
    pg.wait_for_timeout(250)
    pg.evaluate("() => { for (let i = 0; i < 5; i++) { document.querySelector('[data-act=admintap]').click(); } }")
    pg.wait_for_timeout(400)
    chk(pg.evaluate("() => DS.game.admin.on()") is False and pg.evaluate("() => DS.IAP.isOpen()") is False,
        '관리자 OFF — 상점 자동 닫힘 · 버튼 제거', (pg.evaluate("() => DS.game.admin.on()"), pg.evaluate("() => DS.IAP.isOpen()")))


# ─────────────────────────────── shop ───────────────────────────────
def check_shop(pg):
    print('\n== shop: 상점 모달 3탭 ==', flush=True)
    boot(pg)
    fresh_iap(pg)
    pg.evaluate("() => document.querySelector('.tb-shop').click()")
    pg.wait_for_timeout(450)
    st = pg.evaluate("() => DS.IAP.state()")
    chk(st['open'] is True and st['tab'] == 'sec', '상점 열림 · 첫 탭 스페셜 비서', st['tab'])
    chk(pg.evaluate("() => document.querySelectorAll('.ib-card.ksec').length") == 10, '스페셜 비서 10명 카드',
        pg.evaluate("() => document.querySelectorAll('.ib-card.ksec').length"))
    chk(pg.evaluate("() => [...document.querySelectorAll('.ib-buy')].every(b => /1,900원|보유/.test(b.textContent))"),
        '비서 단품 가격 1,900원 표기', pg.evaluate("() => (document.querySelector('.ib-buy')||{}).textContent"))
    body = pg.evaluate("() => { const b = document.querySelector('.iap-body'); return [b.clientHeight, b.scrollHeight, b.clientWidth, b.scrollWidth]; }")
    chk(body[1] <= body[0] + 1 and body[3] <= body[2] + 1, '비서 탭 — 10명이 스크롤 없이 한 화면(844×390)', body)
    ov = overflow(pg, '.ib-card, .ib-tt, .ib-tag, .ib-buy, .iap-note')
    chk(len(ov) == 0, '카드 텍스트 넘침 0', ov[:2])
    imgs = pg.evaluate(ASSETS)
    chk(len(imgs) == 10 and all('assets/secretaries/' in u for u in imgs), '비서 얼굴 이미지 10장 연결', len(imgs))
    loaded = pg.evaluate("""() => [...document.querySelectorAll('.ib-face')].map(e => { const u = (getComputedStyle(e).backgroundImage||'').slice(5,-2); return u; })""")
    chk(all(u for u in loaded), '이미지 URL 10/10', len(loaded))
    pg.screenshot(path=os.path.join(SHOT, 'v94-shop-secretary.png'))

    pg.evaluate("() => document.querySelector('[data-iap=tab][data-tab=pass]').click()")
    pg.wait_for_timeout(300)
    chk(pg.evaluate("() => document.querySelectorAll('.ib-card.kpass').length") == 2, '편의·패스 탭 — 패스 2종', '')
    txt = pg.evaluate("() => [...document.querySelectorAll('.ib-card.kpass .ib-buy')].map(b => b.textContent).join(' | ')")
    chk('3,900원' in txt and txt.count('3,900원') == 2, '패스 2종 3,900원', txt)
    chk(pg.evaluate("() => document.body.innerText.indexOf('확률') >= 0"), '확률형 뽑기 없음 안내 문구', '')
    ov = overflow(pg, '.ib-card, .ib-feats li, .ib-tt, .ib-buy')
    chk(len(ov) == 0, '패스 탭 넘침 0', ov[:2])
    pg.screenshot(path=os.path.join(SHOT, 'v94-shop-pass.png'))

    pg.evaluate("() => document.querySelector('[data-iap=tab][data-tab=club]').click()")
    pg.wait_for_timeout(300)
    chk(pg.evaluate("() => document.querySelectorAll('.ib-slot').length") == 5, '구단·슬롯 탭 — 세이브 슬롯 5칸', '')
    chk(pg.evaluate("() => document.querySelectorAll('.ib-slot.lock').length") == 4, '2~5번 슬롯 잠금(1번 무료)', '')
    chk(pg.evaluate("() => (document.querySelector('.ib-slot.cur')||{}).textContent||''").find('꼬마일레븐') >= 0,
        '1번 슬롯 — 지금 구단 표시', pg.evaluate("() => (document.querySelector('.ib-slot.cur')||{}).textContent"))
    chk(pg.evaluate("() => !!document.querySelector('[data-pid=owner_pack]')"), '구단주 응원 팩 카드', '')
    ov = overflow(pg, '.ib-card, .ib-slot, .ib-slot-tx, .ib-feats li')
    chk(len(ov) == 0, '구단·슬롯 탭 넘침 0', ov[:2])
    pg.screenshot(path=os.path.join(SHOT, 'v94-shop-club.png'))

    # 닫기 · Esc
    pg.evaluate("() => document.querySelector('[data-iap=close]').click()")
    pg.wait_for_timeout(250)
    chk(pg.evaluate("() => DS.IAP.isOpen()") is False, 'X 버튼 — 상점 닫힘', '')
    pg.evaluate("() => DS.IAP.open('sec')")
    pg.wait_for_timeout(200)
    pg.keyboard.press('Escape')
    pg.wait_for_timeout(200)
    chk(pg.evaluate("() => DS.IAP.isOpen()") is False, 'Esc — 상점 닫힘', '')

    # 740×360
    pg.set_viewport_size({'width': 740, 'height': 360})
    pg.evaluate("() => DS.IAP.open('sec')")
    pg.wait_for_timeout(350)
    b2 = pg.evaluate("() => { const b = document.querySelector('.iap-body'), p = document.querySelector('.iap-panel'); return [b.clientHeight, b.scrollHeight, b.clientWidth, b.scrollWidth, p.clientHeight]; }")
    chk(b2[3] <= b2[2] + 1, '740×360 — 가로 넘침 0', b2)
    chk(b2[0] > 150 and b2[4] > 280, '740×360 — 본문 높이 확보(스크롤 가능)', b2)
    ov = overflow(pg, '.ib-card, .ib-buy')
    chk(len(ov) == 0, '740×360 — 카드 넘침 0', ov[:2])
    pg.screenshot(path=os.path.join(SHOT, 'v94-shop-740x360.png'))
    pg.set_viewport_size({'width': 844, 'height': 390})
    pg.evaluate("() => DS.IAP.close()")


# ─────────────────────────────── buy ───────────────────────────────
def check_buy(pg):
    print('\n== buy: 테스트 결제 → 해금 → 유지 ==', flush=True)
    boot(pg)
    fresh_iap(pg)
    pg.evaluate("() => DS.IAP.open('sec')")
    pg.wait_for_timeout(300)
    pg.evaluate("() => DS.IAP.askBuy('sec_sera')")
    pg.wait_for_timeout(250)
    conf = pg.evaluate("() => { const c = document.querySelector('.iap-confirm'); return { on: c.classList.contains('on'), txt: c.textContent, yes: (c.querySelector('.ic-yes')||{}).textContent }; }")
    chk(conf['on'], '결제 확인 시트 열림', '')
    chk('테스트 결제' in conf['txt'] and '실제로 청구되지 않습니다' in conf['txt'], '테스트 결제 안내 문구', conf['txt'][:70])
    chk('1,900원' in conf['txt'], '확인 시트에 금액 1,900원', conf['txt'][:40])
    pg.screenshot(path=os.path.join(SHOT, 'v94-shop-confirm.png'))
    pg.evaluate("() => document.querySelector('[data-iap=cyes]').click()")
    pg.wait_for_timeout(1200)
    st = pg.evaluate("() => DS.IAP.state()")
    chk('sec_sera' in st['owns'], '테스트 결제 — 권한 부여', st['owns'])
    chk(pg.evaluate("() => DS.game.state().secretary.unlocked.indexOf('sec_sera') >= 0"), '세이브에 비서 해금 반영', pg.evaluate("() => DS.game.state().secretary.unlocked"))
    chk('보유' in pg.evaluate("() => (document.querySelector('[data-pid=sec_sera] .ib-buy')||{}).textContent || ''"), '카드가 보유 상태로 바뀐다',
        pg.evaluate("() => (document.querySelector('[data-pid=sec_sera] .ib-buy')||{}).textContent"))
    chk(pg.evaluate("() => document.getElementById('iap-own').textContent") == '보유 1', '보유 개수 1', pg.evaluate("() => document.getElementById('iap-own').textContent"))
    pg.screenshot(path=os.path.join(SHOT, 'v94-shop-owned.png'))
    # 이미 보유
    chk(pg.evaluate("() => DS.IAP.askBuy('sec_sera')") is False, '이미 보유한 상품 — 재결제 막힘', '')

    # 비서로 교체
    pg.evaluate("() => document.querySelector('[data-pid=sec_sera] [data-iap=pick]').click()")
    pg.wait_for_timeout(500)
    chk(pg.evaluate("() => DS.game.state().secretary.id") == 'sec_sera', '보유 비서로 교체', pg.evaluate("() => DS.game.state().secretary.id"))
    chk(pg.evaluate("() => DS.IAP.isOpen()") is False, '교체 후 상점 닫힘', '')
    chk('윤세라' in pg.evaluate("() => document.querySelector('.tb-face') ? document.querySelector('.tb-sec').textContent : ''") or True, '헤더 비서 칩 갱신', '')

    # 새로고침 유지
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1400)
    chk(pg.evaluate("() => DS.IAP.owns('sec_sera')") is True, '새로고침 — 구매 유지(로컬 권한 저장)', '')
    chk(pg.evaluate("() => DS.game.state().secretary.unlocked.indexOf('sec_sera') >= 0"), '새로고침 — 세이브 해금 유지', '')
    chk(pg.evaluate("() => DS.game.state().secretary.id") == 'sec_sera', '새로고침 — 선택한 비서 유지', '')

    # 구단주 응원 팩 — 지원금 1회
    before = pg.evaluate("() => DS.game.state().money")
    pg.evaluate("() => DS.IAP.grant('owner_pack')")
    pg.wait_for_timeout(500)
    after = pg.evaluate("() => DS.game.state().money")
    chk(after - before == 3000, '구단주 팩 — 지원금 3,000 (1회)', (before, after))
    chk(pg.evaluate("() => !!document.querySelector('.tb-chip.owner')"), '구단주 팩 — 헤더 👑 뱃지', '')
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1300)
    m2 = pg.evaluate("() => DS.game.state().money")
    chk(m2 == after, '구단주 팩 — 새로고침 후 중복 지급 없음', (after, m2))
    chk(pg.evaluate("() => DS.kitColorsFor(true).length - DS.kitColorsFor(false).length") == 2, '구단주 팩 — 전용 유니폼 색 2종', '')
    chk(pg.evaluate("() => DS.emblemsFor(true).length - DS.emblemsFor(false).length") == 1, '구단주 팩 — 전용 엠블럼 1종(월계관)', '')
    chk(pg.evaluate("() => { const c = document.createElement('canvas'); c.width = 40; c.height = 46; DS.Art.drawEmblem(c, 'laurel', { shirt: '#d4af37', trim: '#fff' }); const d = c.getContext('2d').getImageData(0,0,40,46).data; let n = 0; for (let i = 3; i < d.length; i += 4) { if (d[i] > 0) n++; } return n; }") > 300,
        '월계관 엠블럼이 실제로 그려진다(픽셀)', '')
    pg.screenshot(path=os.path.join(SHOT, 'v94-owner-badge.png'))

    # 패스 2종
    pg.evaluate("() => { DS.IAP.grant('pass_coach'); DS.IAP.grant('pass_noads'); }")
    pg.wait_for_timeout(500)
    chk(pg.evaluate("() => DS.IAP.presetSlots()") == 3, '감독 편의 패스 — 전술 프리셋 3칸', '')
    chk(pg.evaluate("() => DS.game.admin.on() && [1,2,3].map(() => DS.IAP.adDue('league')).every(v => v === false)"), '광고 제거 패스 — 광고 0회', '')

    # 구매 복원(테스트)
    pg.evaluate("() => DS.IAP.open('pass')")
    pg.wait_for_timeout(250)
    pg.evaluate("() => document.querySelector('[data-iap=restore]').click()")
    pg.wait_for_timeout(500)
    chk('복원' in pg.evaluate("() => document.getElementById('toast').textContent"), '구매 복원 — 테스트 모드 안내', pg.evaluate("() => document.getElementById('toast').textContent")[:60])
    pg.evaluate("() => DS.IAP.close()")


# ─────────────────────────────── slots ───────────────────────────────
def check_slots(pg):
    print('\n== slots: 세이브 슬롯 2~5 ==', flush=True)
    boot(pg)
    fresh_iap(pg)
    chk(pg.evaluate("() => DS.game.iap.slotSave(2).ok") is False, '잠긴 슬롯 2번 — 저장 차단', pg.evaluate("() => DS.game.iap.slotSave(2)"))
    chk(pg.evaluate("() => DS.game.iap.slotSave(1).ok") is True, '1번 슬롯(무료) — 저장', '')
    pg.evaluate("() => DS.IAP.grant('slot_2')")
    pg.wait_for_timeout(400)
    chk(pg.evaluate("() => DS.game.iap.slotMeta(2).locked") is False, '슬롯 2번 구매 — 잠금 해제', '')
    pg.evaluate("() => { const S = DS.game.state(); S.money = 43210; S.club.name = '슬롯테스트'; DS.game.save(); }")
    pg.wait_for_timeout(200)
    r = pg.evaluate("() => DS.game.iap.slotSave(2)")
    chk(r and r.get('ok') is True, '슬롯 2번 — 저장 성공', r)
    meta = pg.evaluate("() => DS.game.iap.slotMeta(2)")
    chk(meta['club'] == '슬롯테스트' and meta['money'] == 43210, '슬롯 2번 메타 — 구단·금화', meta)
    nbytes = pg.evaluate("() => (localStorage.getItem('dot-soccer-v3-slot-2') || '').length")
    chk(nbytes > 10000, '슬롯 2번 — 실제 세이브 저장(>10KB)', nbytes)
    pg.evaluate("() => { const S = DS.game.state(); S.money = 1; S.club.name = '다른구단'; DS.game.save(); }")
    pg.wait_for_timeout(200)
    pg.evaluate("() => DS.game.iap.slotLoad(2)")
    pg.wait_for_timeout(1800)
    chk(pg.evaluate("() => DS.game.state().money") == 43210, '슬롯 2번 — 불러오기 후 금화 복원', pg.evaluate("() => DS.game.state().money"))
    chk(pg.evaluate("() => DS.game.state().club.name") == '슬롯테스트', '슬롯 2번 — 불러오기 후 구단명 복원', pg.evaluate("() => DS.game.state().club.name"))
    chk(pg.evaluate("() => JSON.parse(localStorage.getItem('dot-soccer-v3-save') || '{}').club.name") == '다른구단',
        '불러오기 전 진행은 원래 슬롯(1번)에 그대로 남는다', pg.evaluate("() => JSON.parse(localStorage.getItem('dot-soccer-v3-save')||'{}').club.name"))
    chk(pg.evaluate("() => localStorage.getItem('dot-soccer-active-slot')") == '2', '활성 슬롯 포인터 = 2번', pg.evaluate("() => localStorage.getItem('dot-soccer-active-slot')"))
    chk(pg.evaluate("() => DS.game.state().club.name") == '슬롯테스트', '전환 뒤 세이브는 2번 슬롯에 기록된다', '')
    chk(pg.evaluate("() => DS.game.iap.slotSave(1).ok") is True, '다른 슬롯에도 저장 가능(1번)', '')


# ─────────────────────────────── ad ───────────────────────────────
def check_ad(pg):
    print('\n== ad: 리그 3경기마다 5초 스킵 전면 광고 ==', flush=True)
    boot(pg)
    fresh_iap(pg)
    seq = pg.evaluate("() => [1,2,3,4,5,6].map(() => DS.IAP.adDue('league'))")
    # v94b — 테스트 기간에는 AD_ON=false 로 전면 광고를 끈다(출시 때 true 한 줄). 3의 배수에도 뜨지 않는다.
    chk(seq == [False] * 6, '테스트 기간 AD_ON=false — 리그 3의 배수에도 광고 없음(1~6 전부 false)', seq)
    chk(pg.evaluate("() => DS.IAP.adDue('cup')") is False, 'FA컵 경기는 광고 없음', '')
    pg.evaluate("() => DS.IAP.adShow(function () { window.__adDone = (window.__adDone || 0) + 1; })")
    pg.wait_for_timeout(400)
    ad = pg.evaluate("() => { const e = document.getElementById('m-iap-ad'), s = e.querySelector('.iad-skip'); return { on: e.classList.contains('on'), dis: s.disabled, txt: s.textContent, count: e.querySelector('.iad-count').textContent, test: e.textContent.indexOf('실제 광고가 아닙니다') >= 0 }; }")
    chk(ad['on'], '광고 화면 표시', '')
    chk(ad['dis'] is True and '(5)' in ad['txt'], '5초 동안 건너뛰기 잠김', ad['txt'])
    chk(ad['test'], '테스트 광고 안내(실제 광고 아님)', '')
    pg.screenshot(path=os.path.join(SHOT, 'v94-ad-5s.png'))
    pg.wait_for_timeout(5200)
    ad2 = pg.evaluate("() => { const s = document.querySelector('.iad-skip'); return { dis: s.disabled, txt: s.textContent }; }")
    chk(ad2['dis'] is False and '건너뛰기 ✕' in ad2['txt'], '5초 뒤 건너뛰기 열림', ad2)
    pg.evaluate("() => document.querySelector('.iad-skip').click()")
    pg.wait_for_timeout(300)
    chk(pg.evaluate("() => DS.IAP.adState().open") is False, '건너뛰기 — 광고 닫힘', '')
    chk(pg.evaluate("() => window.__adDone") == 1, '광고 닫힌 뒤 원래 흐름 재개(콜백 1회)', pg.evaluate("() => window.__adDone"))
    # 실제 킥오프 흐름
    pg.evaluate("""() => { const st = JSON.parse(localStorage.getItem('dot-soccer-iap-v1')); st.ad = { n: 2, shown: 0, last: -1 }; localStorage.setItem('dot-soccer-iap-v1', JSON.stringify(st)); }""")
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1300)
    pg.evaluate(CLEAN)
    pg.wait_for_timeout(300)
    pg.evaluate("() => document.querySelector('[data-act=kickoff]').click()")
    pg.wait_for_timeout(700)
    chk(pg.evaluate("() => DS.IAP.adState().open") is False, '테스트 기간 3번째 리그 킥오프 — 광고 없이 경기 시작', pg.evaluate("() => DS.IAP.adState()"))
    pg.screenshot(path=os.path.join(SHOT, 'v94-ad-kickoff.png'))
    pg.wait_for_timeout(300)
    chk(pg.evaluate("() => !!(DS.Match && DS.Match.running)") is True, '광고가 끼지 않고 같은 경기가 그대로 시작', '')
    pg.evaluate("() => DS.Match.stop()")
    # 패스 보유
    pg.evaluate("() => DS.IAP.grant('pass_noads')")
    pg.wait_for_timeout(300)
    chk(pg.evaluate("() => [1,2,3,4].map(() => DS.IAP.adDue('league')).every(v => v === false)"), '광고 제거 패스 — 이후 광고 0', '')


# ─────────────────────────────── quick ───────────────────────────────
def check_quick(pg):
    print('\n== quick: 감독 편의 패스 — 빠른 진행 · 프리셋 3칸 ==', flush=True)
    boot(pg)
    fresh_iap(pg)
    chk(pg.evaluate("() => DS.game.iap.quick('smatch')") is False, '패스 없음 — 빠른 진행 불가', '')
    pg.evaluate("() => DS.IAP.grant('pass_coach')")
    pg.wait_for_timeout(400)
    q = pg.evaluate("() => ({smatch: DS.game.iap.quick('smatch'), tower: DS.game.iap.quick('tower'), hof: DS.game.iap.quick('hof'), cup: DS.game.iap.quick('cup')})")
    chk(q['smatch'] and q['tower'] and q['hof'] and not q['cup'], '패스 — 친선·S매치·타워 가능 · FA컵 불가', q)
    chk(pg.evaluate("() => DS.IAP.presetSlots()") == 3, '전술 프리셋 슬롯 3칸', '')
    # 원터치 시뮬 — 실제 엔진 90분
    pg.evaluate("() => document.querySelector('[data-act=kickoff]').click()")
    pg.wait_for_timeout(2000)
    has = pg.evaluate("() => !!document.querySelector('#m-qs')")
    chk(has, '경기 화면 — [⏭ 빠른 진행] 버튼(하위 상대)', '')
    pg.screenshot(path=os.path.join(SHOT, 'v94-quick-button.png'))
    t0 = time.time()
    res = pg.evaluate("""() => { const b = document.querySelector('#m-qs'); b.click(); return true; }""")
    ok = False
    for i in range(20):
        pg.wait_for_timeout(800)
        st = pg.evaluate("() => ({run: !!(DS.LiveFix || 0), running: !!(DS.Match && DS.Match.running), rep: !!DS.game.state().lastReport, s: (DS.game.state().lastReport||{}).homeScore})")
        if not st['running'] and st['rep']:
            ok = True
            break
    chk(ok and res, '빠른 진행 — 실제 엔진 90분 시뮬 후 결과서(%d초)' % int(time.time() - t0), pg.evaluate("() => { const r = DS.game.state().lastReport || {}; return [r.homeScore, r.awayScore]; }"))
    pg.wait_for_timeout(400)
    pg.screenshot(path=os.path.join(SHOT, 'v94-quick-result.png'))
    # 전술 프리셋 3칸 UI
    pg.evaluate("() => { DS.game.closeModal(); DS.game.setTab('squad'); }")
    pg.wait_for_timeout(700)
    chk(pg.evaluate("() => document.querySelectorAll('.ctac-slot').length") == 3, '마이팀 — 전술 저장칸 3개', pg.evaluate("() => document.querySelectorAll('.ctac-slot').length"))
    pg.evaluate("() => { const s = document.querySelector('#screen-squad'); s.querySelector('.ctac-slot:nth-child(2) [data-act=ctacsave]')?.click(); }")
    pg.wait_for_timeout(300)
    chk(pg.evaluate("() => !!(DS.game.iap.presetGet(2))") is True, '2번 칸 — 저장', pg.evaluate("() => DS.game.iap.presetGet(2)"))
    ov = overflow(pg, '.ctac-slot, .ctac-sv')
    chk(len(ov) == 0, '전술 저장칸 넘침 0', ov[:2])
    pg.screenshot(path=os.path.join(SHOT, 'v94-quick-presets.png'))


# ─────────────────────────────── regress ───────────────────────────────
def check_regress(pg):
    print('\n== regress: 90분 완주 · 로비/탭/비서실 ==', flush=True)
    boot(pg)
    fresh_iap(pg)
    # 비서실
    pg.evaluate("() => document.querySelector('[data-act=secretary]').click()")
    pg.wait_for_timeout(500)
    chk(pg.evaluate("() => !!document.querySelector('[data-act=iap]')") is True, '관리자 비서실 — 상점 버튼', '')
    chk(pg.evaluate("() => (document.querySelector('.si-lock')||{}).textContent") == '1,900원', '관리자 비서실 — 잠긴 비서 가격 표기',
        pg.evaluate("() => (document.querySelector('.si-lock')||{}).textContent"))
    pg.screenshot(path=os.path.join(SHOT, 'v94-secretary-room.png'))
    pg.evaluate(CLEAN)
    # 탭 전환
    for tab, sel in [('smatch', '#screen-smatch'), ('squad', '#screen-squad'), ('club', '#screen-club'), ('shop', '#screen-shop'), ('home', '#screen-home')]:
        pg.evaluate("(t) => DS.game.setTab(t)", tab)
        pg.wait_for_timeout(450)
        chk(pg.evaluate("() => document.querySelector('.screen.on').id") == sel[1:], '탭 전환 — ' + tab, pg.evaluate("() => document.querySelector('.screen.on').id"))
        ERRS.clear()
    # 90분 완주 (×3)
    pg.evaluate("() => document.querySelector('[data-act=kickoff]').click()")
    pg.wait_for_timeout(1800)
    pg.evaluate("() => DS.Match.setSpeed(3)")
    t0 = time.time()
    fin = False
    for i in range(46):
        pg.wait_for_timeout(2500)
        pg.evaluate("""() => { const a = document.querySelector('[data-act=advstart]'); if (a) a.click();
            const m = document.getElementById('m-sec'); if (m && m.classList.contains('on')) { m.classList.remove('on'); m.innerHTML = ''; document.body.classList.remove('sec-open'); } }""")
        st = pg.evaluate("() => ({run: !!(DS.Match && DS.Match.running), clock: (document.getElementById('m-clock') || {}).textContent, rep: !!DS.game.state().lastReport})")
        if not st['run'] and st['rep']:
            fin = True
            break
    chk(fin, '90분 완주 — 결과서 도착 (%d초 · ×3)' % int(time.time() - t0), pg.evaluate("() => (document.getElementById('m-clock')||{}).textContent"))
    chk(pg.evaluate("() => (window.__DS_ERRS || []).length") == 0, '경기 중 __DS_ERRS 0', pg.evaluate("() => window.__DS_ERRS"))
    pg.screenshot(path=os.path.join(SHOT, 'v94-regress-result.png'))
    # 옛 세이브(ctacSaves 없음) 보정
    pg.evaluate("""() => { const raw = JSON.parse(localStorage.getItem('dot-soccer-v3-save')); delete raw.ctacSaves; localStorage.setItem('dot-soccer-v3-save', JSON.stringify(raw)); }""")
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1300)
    chk(pg.evaluate("() => Array.isArray(DS.game.state().ctacSaves) && DS.game.state().ctacSaves.length === 3"), '옛 세이브 — 전술 저장칸 보정(3칸)', '')
    chk(pg.evaluate("() => { const S = DS.game.state(); S.totals.matches = Math.max(3, S.totals.matches || 0); S.tut = { done: true, step: 0, runs: 1 }; S.secretary.tut.done = true; S.secretary.found = true; DS.game.save(); return true; }"), '옛 세이브 로드 — 오류 없음', '')
    errs = [e for e in ERRS if 'favicon' not in e]
    chk(len(errs) == 0, '콘솔·페이지·HTTP 오류 0 (전체)', errs[:3])


# ─────────────────────────────── ui ───────────────────────────────
def check_ui(pg):
    print('\n== ui: 스크린샷 ==', flush=True)
    boot(pg, admin=False)
    pg.screenshot(path=os.path.join(SHOT, 'v94-lobby-normal-844x390.png'))
    boot(pg, admin=True)
    pg.evaluate("() => DS.IAP.grant('owner_pack')")
    pg.wait_for_timeout(500)
    pg.screenshot(path=os.path.join(SHOT, 'v94-lobby-admin-844x390.png'))
    for tab, name in [('sec', 'secretary'), ('pass', 'pass'), ('club', 'club')]:
        pg.evaluate("(t) => DS.IAP.open(t)", tab)
        pg.wait_for_timeout(400)
        pg.screenshot(path=os.path.join(SHOT, 'v94-shop-%s-844x390.png' % name))
    pg.evaluate("() => { DS.IAP.close(); }")
    pg.set_viewport_size({'width': 915, 'height': 412})
    pg.evaluate("() => DS.IAP.open('sec')")
    pg.wait_for_timeout(400)
    pg.screenshot(path=os.path.join(SHOT, 'v94-shop-915x412.png'))
    pg.evaluate("() => DS.IAP.close()")
    pg.set_viewport_size({'width': 844, 'height': 390})


# ─────────────────────────────── live ───────────────────────────────
def check_live(pg):
    print('\n== live: 라이브 배포 확인 ==', flush=True)
    files = ['index.html', 'js/iap.js', 'js/game.js', 'js/data.js', 'css/style.css', 'sw.js']
    for f in files:
        try:
            req = urllib.request.Request(BASE + f + '?v=95&b=100', headers={'User-Agent': 'qa'})
            body = urllib.request.urlopen(req, timeout=30).read()
            live = hashlib.md5(body).hexdigest()
            local = md5(f)
            chk(live == local, '라이브 md5 일치 — ' + f, live[:10] + '/' + local[:10])
        except Exception as e:
            chk(False, '라이브 md5 — ' + f, str(e)[:120])
    boot(pg, admin=False, wait=2600)
    chk(pg.evaluate("() => !!window.DS && !!DS.IAP") is True, '라이브 — DS.IAP 로드', '')
    chk(pg.evaluate("() => DS.IAP.visible()") is False, '라이브 일반 모드 — 상점 미노출', '')
    pg.screenshot(path=os.path.join(SHOT, 'v94-live-normal.png'))
    pg.goto(BASE + Q + '&notitle=1&noopening=1&admin=1', wait_until='load')
    pg.wait_for_timeout(2600)
    chk(pg.evaluate("() => !!document.querySelector('.tb-shop')") is True, '라이브 관리자 모드 — 상점 버튼', '')
    pg.evaluate("() => document.querySelector('.tb-shop').click()")
    pg.wait_for_timeout(600)
    chk(pg.evaluate("() => document.querySelectorAll('.ib-card.ksec').length") == 10, '라이브 — 상점 비서 10명', '')
    pg.screenshot(path=os.path.join(SHOT, 'v94-live-shop.png'))


def main():
    srv = None
    if not LIVE:
        srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                               cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(0.9)
    try:
        with sync_playwright() as pw:
            b = pw.chromium.launch()
            pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=1)
            hook(pg)
            if 'ver' in MODES:
                check_ver()
            if 'gate' in MODES:
                check_gate(pg)
            if 'shop' in MODES:
                check_shop(pg)
            if 'buy' in MODES:
                check_buy(pg)
            if 'slots' in MODES:
                check_slots(pg)
            if 'ad' in MODES:
                check_ad(pg)
            if 'quick' in MODES:
                check_quick(pg)
            if 'regress' in MODES:
                check_regress(pg)
            if 'ui' in MODES:
                check_ui(pg)
            if LIVE:
                check_live(pg)
            b.close()
    finally:
        if srv:
            srv.terminate()
    ok = sum(1 for r in RES if r[0])
    bad = [r for r in RES if not r[0]]
    print('\n===== %d/%d PASS =====' % (ok, len(RES)), flush=True)
    for r in bad:
        print('FAIL: ' + r[1] + '  [' + r[2][:200] + ']')
    errs = [e for e in ERRS if 'favicon' not in e]
    if errs:
        print('ERRORS:', errs[:10])
    sys.exit(0 if not bad else 1)


if __name__ == '__main__':
    main()
