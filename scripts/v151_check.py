#!/usr/bin/env python3
"""v151 검수 — 844×390 실제 버튼 클릭.

  A ver    — index.html v151(b=175) · sw CACHE v151 · manifest · 옛 b=174 잔재 0 · v151 사전 6종 200
  B coupon — 상단바 [🎟 쿠폰] 실제 클릭 → 입력창 포커스 → `  elevenopen  ` 지급(금화+1,000·드링크+3)
             → 같은 코드 재입력 차단 · 잘못된 코드 오류 · 나머지 3종(성향 변경권·망화·금화) 지급
             → 새로고침 뒤에도 사용 기록 유지 · 가로 넘침 0 · 버튼 가림 0
  C review — 38R 시뮬 → 시상식 → 결산. 하단 고정 액션 바([새 시즌 시작]·[시상식 다시 보기])가
             스크롤 없이 보이고 실제로 눌리는지(본문은 스크롤이 있는 상태에서도)
  D overlap— 결산 중·경기 중에 오픈 금카드 시트가 겹치지 않는지(0건), 로비로 돌아오면 뜨는지
  E compat — usedCoupons/drinks 없는 v150 세이브 로드 오류 0

  python3 scripts/v151_check.py            # 로컬
  DS_LIVE=1 python3 scripts/v151_check.py  # 라이브
  DS_ONLY=ver,coupon python3 scripts/v151_check.py
"""
import os, re, sys, json, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9511'))
VER = os.environ.get('VER', '151&b=175')
OUT = os.environ.get('OUT', '/workspace/downloads/v151')
LIVE = os.environ.get('DS_LIVE', '') == '1'
ONLY = [s for s in os.environ.get('DS_ONLY', '').split(',') if s]
os.makedirs(OUT, exist_ok=True)
RES, ERRS = [], []
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
PFX = 'live-' if LIVE else ''


def want(sec):
    return (not ONLY) or (sec in ONLY)


def ck(ok, name, detail=''):
    RES.append((name, bool(ok), str(detail)))
    print(('PASS ' if ok else 'FAIL ') + name + (('  [' + str(detail)[:300] + ']') if detail != '' else ''), flush=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


if not LIVE:
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()


def hook(pg):
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:200]))

    def _con(m):
        if m.type != 'error':
            return
        t = m.text[:180]
        if 'Failed to load resource' in t or 'favicon' in t:
            return
        ERRS.append('console: ' + t)
    pg.on('console', _con)


def saf(t):
    return str(t).encode('utf-8', 'replace').decode('utf-8')


def hud(pg):
    return saf(pg.evaluate("() => (document.body.innerText || '').replace(/\\s+/g, ' ')"))


def shot(pg, name):
    p = os.path.join(OUT, PFX + name + '.png')
    pg.screenshot(path=p)
    return p


def click_text(pg, words):
    for w in words:
        ok = pg.evaluate("""(w) => {
          const els = Array.from(document.querySelectorAll('button,[data-act]'))
            .filter(b => b.getClientRects().length && !b.disabled);
          const e = els.find(b => ((b.innerText || b.textContent || '')).includes(w));
          if (!e) { return false; }
          e.click(); return true; }""", w)
        if ok:
            return w
    return None


def click_sel(pg, sel):
    """data-act 등 선택자로 '실제 클릭' — 요소 중심에 다른 것이 덮여 있으면 False."""
    return pg.evaluate("""(sel) => {
      const b = document.querySelector(sel);
      if (!b || !b.getClientRects().length || b.disabled) { return 'missing'; }
      const r = b.getBoundingClientRect();
      const el = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
      if (!el || !(el === b || b.contains(el))) { return 'covered:' + (el ? (el.className || el.tagName) : 'none'); }
      b.click(); return 'ok'; }""", sel)


def close_overlays(pg, n=6):
    for _ in range(n):
        st = pg.evaluate("""() => {
          const out = [];
          ['modal', 'm-sec', 'opening'].forEach(function (id) {
            const e = document.getElementById(id); if (!e) { return; }
            if (String(e.className).indexOf('on') >= 0) { out.push(id); }
          });
          const s = document.getElementById('title-splash');
          if (s && String(s.className).indexOf('ts-gone') < 0) { out.push('splash'); }
          return out; }""")
        if not st:
            return True
        if 'opening' in st:
            pg.evaluate("() => { const b = document.getElementById('op-skip'); if (b) b.click(); }")
            pg.wait_for_timeout(500)
            continue
        if 'm-sec' in st:
            r = click_sel(pg, '[data-act="secclose"]')
            if r != 'ok':
                click_text(pg, ['이 감독님과 시작', '확인', '닫기'])
            pg.wait_for_timeout(600)
            continue
        if 'modal' in st:
            click_sel(pg, '#modal [data-act="closemodal"]')
            pg.wait_for_timeout(500)
            continue
        if 'splash' in st:
            pg.evaluate("() => { const b = document.getElementById('title-start'); if (b) b.click(); }")
            pg.wait_for_timeout(800)
    return False


def to_lobby(pg, vtag):
    """새 설치 → 타이틀 [게임 시작] → 창단식 → 오프닝 → 비서 브리핑/드래프트 → 로비."""
    pg.goto(BASE + 'index.html?v=%s' % VER, wait_until='load')
    pg.wait_for_timeout(1200)
    pg.evaluate("() => { localStorage.clear(); localStorage.setItem('dot-soccer-lang','ko'); }")
    pg.goto(BASE + 'index.html?v=%s' % VER, wait_until='load')
    pg.wait_for_timeout(2800)
    shot(pg, vtag + '-00-title')
    st = pg.evaluate("() => { const b = document.getElementById('title-start'); if (!b) { return false; } b.click(); return true; }")
    pg.wait_for_timeout(1800)
    nat = click_sel(pg, 'button[data-act="fdcountry"][data-c="KR"]')
    if nat != 'ok':
        nat = click_sel(pg, 'button[data-act="fdcountry"]')
    pg.wait_for_timeout(1500)
    fin = click_sel(pg, 'button[data-act="fddone"]')
    pg.wait_for_timeout(2400)
    for _ in range(8):
        op = pg.evaluate("""() => { const o = document.getElementById('opening'); if (!o) { return false; }
          const s = getComputedStyle(o); return s.display !== 'none' && parseFloat(s.opacity) > 0.05; }""")
        if not op:
            break
        pg.evaluate("() => { const b = document.getElementById('op-skip'); if (b) b.click(); }")
        pg.wait_for_timeout(600)
    steps = []
    for _ in range(16):
        free = pg.evaluate("""() => { const b = Array.from(document.querySelectorAll('button,[data-act]')).find(x => /킥오프|Kickoff/.test(x.innerText || ''));
          if (!b) { return false; }
          const r = b.getBoundingClientRect();
          if (r.width < 4) { return false; }
          const el = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
          return !!el && (el === b || b.contains(el)); }""")
        if free:
            break
        adv = click_text(pg, ['이 감독님과 시작', '비서 브리핑 듣기', '브리핑', '건너뛰기', '다음', '창단 완료', '확인', '완료', '시작하기', '닫기'])
        if not adv:
            flips = pg.evaluate("""() => { const cs = Array.from(document.querySelectorAll('button[data-act="fddflip"]')).filter(b => b.getClientRects().length && !/\\bon\\b/.test(b.className));
              let n = 0; cs.forEach(b => { b.click(); n += 1; }); return n; }""")
            if flips:
                adv = '카드 %d장' % flips
                pg.wait_for_timeout(700)
                pg.evaluate('() => { const b = document.querySelector(\'button[data-act="fddraftdone"]\'); if (b && !b.disabled) { b.click(); } }')
                pg.wait_for_timeout(900)
        steps.append(saf(adv))
        pg.wait_for_timeout(700)
    print('  onboarding:', steps, flush=True)
    close_overlays(pg)
    pg.wait_for_timeout(600)
    return st, nat, fin


def main():
    # ── A. 버전·자산 ────────────────────────────────────────────────
    if want('ver'):
        idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
        sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
        mf = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
        gj = open(os.path.join(REPO, 'js/game.js'), encoding='utf-8').read()
        ck('v=151&b=175' in idx, 'index.html 빌드 b=175', idx.count('v=151&b=175'))
        ck('v=150&b=174' not in idx, 'index.html 옛 b=174 잔재 0', idx.count('v=150&b=174'))
        ck("dot-soccer-v151-20261211-1" in sw, 'sw.js 캐시 v151', (re.search(r"CACHE = '([^']+)'", sw) or [None, ''])[1])
        ck('v=151&b=175' in sw and 'v=150&b=174' not in sw, 'sw 프리캐시 b=175', sw.count('v=151&b=175'))
        ck('v=151&b=175' in mf, 'manifest start_url b=175', '')
        for k in ('en', 'ja', 'zhtw', 'vi', 'es', 'pt'):
            f = 'js/i18n/v151-%s.js' % k
            ck(os.path.exists(os.path.join(REPO, f)) and ("'./" + f) in sw, 'v151 사전 로컬·프리캐시 ' + k, '')
        ck('COUPON_CODES' in gj and 'ELEVENOPEN' in gj and 'WELCOMEFAN' in gj, 'game.js 쿠폰 4종 등록', '')
        ck('function setSheet(title, body, cls, cast, foot)' in gj, 'setSheet 하단 액션 바 파라미터', '')
        ck('.sheet-foot' in open(os.path.join(REPO, 'css/style.css'), encoding='utf-8').read(), 'style.css 하단 고정 바', '')
        v135 = open(os.path.join(REPO, 'js/v135.js'), encoding='utf-8').read()
        ck("indexOf('in-match') >= 0) { return 'match'; }" in v135 and 'busyWhy' in v135, 'v135 겹침 방지(경기 중 판정)', '')

    # ── B. 쿠폰 ─────────────────────────────────────────────────────
    if want('coupon'):
        ERRS.clear()
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
            pg = br.new_page(viewport={'width': 844, 'height': 390})
            hook(pg)
            req = []
            pg.on('response', lambda r: req.append((r.status, r.url.split('/')[-1])) if 'i18n/v151' in r.url else None)
            to_lobby(pg, 'v151')
            # 오픈 금카드가 떠 있으면 닫는다(쿠폰 검수의 방해물)
            close_overlays(pg)
            pg.wait_for_timeout(1200)
            close_overlays(pg)
            shot(pg, 'v151-01-lobby-coupon-chip')
            h0 = hud(pg)
            ck(('킥오프' in h0), '로비 진입', h0[:80])
            # 상단바 🎟 쿠폰 칩 — 가로 넘침 없이 보이고 실제로 눌리는가
            tb = pg.evaluate("""() => {
              const t = document.getElementById('topbar');
              const c = document.querySelector('.tb-chip.tb-coupon');
              const r = c ? c.getBoundingClientRect() : null;
              return { sw: t.scrollWidth, cw: t.clientWidth, r: r ? [Math.round(r.left), Math.round(r.right), Math.round(r.width)] : null,
                       label: c ? (c.innerText || '').replace(/\\s+/g,' ').trim() : '' }; }""")
            ck(tb['r'] is not None, '상단바 [🎟 쿠폰] 칩 존재', tb['label'])
            ck(tb['sw'] <= tb['cw'] + 1, '상단바 가로 넘침 0', (tb['sw'], tb['cw']))
            ck(tb['r'] and tb['r'][1] <= 844 and tb['r'][0] >= 0, '쿠폰 칩이 화면 안(844)', tb['r'])
            res = click_sel(pg, '.tb-chip.tb-coupon')
            ck(res == 'ok', '[🎟 쿠폰] 실제 클릭(가려짐 없음)', res)
            pg.wait_for_timeout(700)
            shot(pg, 'v151-02-coupon-sheet')
            lay = pg.evaluate("""() => {
              const sheet = document.querySelector('.sheet.cpn-sheet');
              const inp = document.getElementById('cp-input');
              const go = document.querySelector('.cpn-go');
              const body = sheet ? sheet.querySelector('.sheet-body') : null;
              const rI = inp ? inp.getBoundingClientRect() : null;
              const rG = go ? go.getBoundingClientRect() : null;
              const at = (r) => { const e = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return e ? (e.id || e.className || e.tagName) : 'none'; };
              return {
                sheet: sheet ? [Math.round(sheet.getBoundingClientRect().width), Math.round(sheet.getBoundingClientRect().height)] : null,
                focus: document.activeElement ? (document.activeElement.id || document.activeElement.tagName) : '',
                inp: rI ? [Math.round(rI.left), Math.round(rI.top), Math.round(rI.width), Math.round(rI.height)] : null,
                go: rG ? [Math.round(rG.left), Math.round(rG.top), Math.round(rG.width), Math.round(rG.height)] : null,
                goAt: rG ? at(rG) : 'none', inpAt: rI ? at(rI) : 'none',
                overX: body ? body.scrollWidth - body.clientWidth : -1,
                cards: document.querySelectorAll('.cpn-card').length }; }""")
            ck(lay['sheet'] is not None, '쿠폰 시트 열림', lay['sheet'])
            ck(lay['focus'] == 'cp-input', '입력창 포커스', lay['focus'])
            ck(lay['overX'] <= 0, '쿠폰 시트 가로 넘침 0', lay['overX'])
            ck(lay['inp'] and lay['inp'][1] >= 0 and lay['inp'][1] + lay['inp'][3] <= 390, '입력창이 390 화면 안', lay['inp'])
            ck(lay['go'] and lay['go'][0] + lay['go'][2] <= 844, '[사용] 버튼 화면 안', lay['go'])
            ck(str(lay['goAt']).startswith('btn') or lay['goAt'] == 'cpn-go', '[사용] 버튼 가림 없음', lay['goAt'])
            ck(lay['cards'] == 4, '쿠폰 카드 4장', lay['cards'])
            # 소문자·공백 섞은 코드 — 실제 키보드 입력
            pg.click('#cp-input')
            pg.keyboard.type('  elevenopen  ')
            shot(pg, 'v151-03-coupon-typed')
            before = pg.evaluate("() => ({ money: DS.game.state().money, drinks: DS.game.state().drinks })")
            r1 = click_sel(pg, '.cpn-go')
            pg.wait_for_timeout(900)
            after = pg.evaluate("""() => { const S = DS.game.state();
              return { money: S.money, drinks: S.drinks, used: (S.usedCoupons || []).slice(),
                       toast: (document.getElementById('toast') || {}).textContent || '',
                       head: (document.getElementById('topbar') || {}).innerText || '' }; }""")
            ck(r1 == 'ok', '[사용] 실제 클릭', r1)
            ck(after['money'] == before['money'] + 1000, 'ELEVENOPEN — 금화 +1,000 즉시 반영', (before['money'], after['money']))
            ck(after['drinks'] == before['drinks'] + 3, 'ELEVENOPEN — 드링크 +3장', (before['drinks'], after['drinks']))
            ck('ELEVENOPEN' in after['used'], '사용 기록 저장(S.usedCoupons)', after['used'])
            ck('1,000' in after['toast'] or '1000' in after['toast'], '지급 토스트', after['toast'])
            ck('1,000' in after['head'] or '7,200' in after['head'] or ',' in after['head'], '상단바 금화 즉시 갱신', after['head'][:60])
            shot(pg, 'v151-04-coupon-success')
            # 쿠폰 창을 닫으면 로비 컨디션 바에 보유 드링크가 보인다(지급분이 아이템으로 남는다)
            click_sel(pg, '#modal [data-act="closemodal"]')
            pg.wait_for_timeout(600)
            cb = pg.evaluate("() => { const b = document.querySelector('.lb-cond'); return b ? (b.innerText || '').replace(/\\s+/g, ' ') : ''; }")
            ck('드링크 3장' in cb, '로비 컨디션 바 — 보유 드링크 3장 표시', cb)
            shot(pg, 'v151-04b-condbar-drinks')
            click_sel(pg, '.tb-chip.tb-coupon')
            pg.wait_for_timeout(500)
            done_mark = pg.evaluate("() => document.querySelectorAll('.cpn-card.done').length")
            ck(done_mark == 1, '사용한 쿠폰 카드 표시(1장)', done_mark)
            ov = pg.evaluate("""() => { const c = document.querySelector('.cpn-card');
              const a = c.querySelector('.cpn-code').getBoundingClientRect(), b = c.querySelector('.cpn-st').getBoundingClientRect();
              const vex = a.right > b.left + 1 && a.bottom > b.top + 1 && b.bottom > a.top + 1;
              return { codeRight: Math.round(a.right), stLeft: Math.round(b.left), codeBottom: Math.round(a.bottom), stTop: Math.round(b.top), overlap: vex }; }""")
            ck(not ov['overlap'], '상태 배지가 코드를 덮지 않음', ov)
            # 같은 코드 다시 — 차단
            pg.click('#cp-input')
            pg.keyboard.type('ELEVENOPEN')
            click_sel(pg, '.cpn-go')
            pg.wait_for_timeout(800)
            dup = pg.evaluate("() => ({ money: DS.game.state().money, toast: (document.getElementById('toast')||{}).textContent||'' })")
            ck(dup['money'] == after['money'], '같은 코드 재사용 차단(금화 불변)', (after['money'], dup['money']))
            ck('이미' in dup['toast'], '중복 안내 토스트', dup['toast'])
            shot(pg, 'v151-05-coupon-dup')
            # 잘못된 코드
            pg.click('#cp-input')
            pg.keyboard.type('NOPE1234')
            click_sel(pg, '.cpn-go')
            pg.wait_for_timeout(800)
            bad = pg.evaluate("() => ({ money: DS.game.state().money, toast: (document.getElementById('toast')||{}).textContent||'', msg: (document.querySelector('.cpn-msg')||{}).textContent||'' })")
            ck(bad['money'] == after['money'], '잘못된 코드 — 지급 없음', bad['money'])
            ck('확인' in bad['toast'], '오류 토스트', bad['toast'])
            shot(pg, 'v151-06-coupon-bad')
            # 코드 카드 탭으로 채우기 → 나머지 3종
            tk0 = pg.evaluate("() => DS.game.iap.ticketCount('personality')")
            m0 = pg.evaluate("() => DS.game.state().money")
            d0 = pg.evaluate("() => DS.game.state().drinks")
            for code, tag in (('COACHSTYLE', '성향'), ('MANGOCLUB', '망고'), ('WELCOMEFAN', '웰컴')):
                r = click_sel(pg, '.cpn-card[data-code="%s"]' % code)
                pg.wait_for_timeout(400)
                filled = pg.evaluate("() => (document.getElementById('cp-input')||{}).value || ''")
                go = click_sel(pg, '.cpn-go')
                pg.wait_for_timeout(800)
                print('  coupon %s: card=%s filled=%s go=%s' % (code, r, saf(filled), go), flush=True)
            tk1 = pg.evaluate("() => DS.game.iap.ticketCount('personality')")
            m1 = pg.evaluate("() => DS.game.state().money")
            d1 = pg.evaluate("() => DS.game.state().drinks")
            used = pg.evaluate("() => DS.game.state().usedCoupons.slice()")
            ck(tk1 == tk0 + 1, 'COACHSTYLE — 성향 변경권 +1장', (tk0, tk1))
            ck(d1 == d0 + 3, 'COACHSTYLE+MANGOCLUB — 드링크 +3장', (d0, d1))
            ck(m1 == m0 + 2000, 'MANGOCLUB+WELCOMEFAN — 금화 +2,000', (m0, m1))
            ck(len(used) == 4, '4종 모두 사용 기록', used)
            shot(pg, 'v151-07-coupon-all-used')
            badge = pg.evaluate("() => { const b = document.querySelector('.tb-chip.tb-coupon .tb-gb'); return b ? b.className : 'none'; }")
            ck('hide' in badge, '쿠폰 배지 — 다 쓰면 숨김', badge)
            # 새로고침 뒤에도 기록·재화 유지
            pg.goto(BASE + 'index.html?v=%s' % VER, wait_until='load')
            pg.wait_for_timeout(3200)
            pers = pg.evaluate("() => ({ money: DS.game.state().money, drinks: DS.game.state().drinks, used: DS.game.state().usedCoupons.slice() })")
            ck(pers['money'] == m1 and pers['drinks'] == d1 and len(pers['used']) == 4, '새로고침 뒤 사용 기록·재화 유지', pers)
            # 새로고침은 타이틀 화면부터 시작한다 — [게임 시작]을 실제로 눌러 로비로 돌아온다
            pg.evaluate("() => { const b = document.getElementById('title-start'); if (b) b.click(); }")
            pg.wait_for_timeout(1800)
            close_overlays(pg)
            pg.wait_for_timeout(500)
            close_overlays(pg)
            # 드링크 보유분이 컨디션 바에서 먼저 소모되는가(지급분이 실제 아이템으로 쓰인다)
            drink = pg.evaluate("""() => {
              const S = DS.game.state();
              const before = { drinks: S.drinks, money: S.money, cond: S.condition };
              const r = DS.game.coupons.drinkUse();
              const S2 = DS.game.state();
              return { before: before, r: r, after: { drinks: S2.drinks, money: S2.money, cond: S2.condition } }; }""")
            ck(drink['after']['drinks'] == drink['before']['drinks'] - 1 and drink['after']['money'] == drink['before']['money'],
               '드링크 보유분 사용 — 금화 차감 0', drink['after'])
            ck(drink['after']['cond'] >= drink['before']['cond'], '드링크 사용 — 컨디션 반영', (drink['before']['cond'], drink['after']['cond']))
            # 컨디션이 낮고 무료 회복을 쓴 상태 — 컨디션 바가 '드링크 보유분'을 먼저 권하는가
            low = pg.evaluate("""() => { const S = DS.game.state();
              S.squad.forEach(function (p) { p.cond = 70; });
              S.restRound = S.round; DS.game.save(); DS.game.renderAll();
              const b = document.querySelector('.lb-cond');
              return b ? (b.innerText || '').replace(/\\s+/g, ' ') : ''; }""")
            ck('보유' in low and '드링크' in low, '컨디션 낮을 때 — 보유 드링크 우선 안내', low)
            ck('금화가' not in low, '보유 드링크가 있으면 금화 요구 없음', low)
            shot(pg, 'v151-04c-condbar-use-drink')
            # 7개 언어 — 영어·일본어 화면에서도 쿠폰 창이 번역되고 코드는 그대로인가
            for lg, word in (('en', 'open'), ('ja', 'オープン')):
                pg.evaluate("(lg) => { localStorage.setItem('dot-soccer-lang', lg); }", lg)
                pg.goto(BASE + 'index.html?v=%s' % VER, wait_until='load')
                pg.wait_for_timeout(3200)
                close_overlays(pg)
                pg.evaluate("() => DS.game.coupons.sheet()")
                pg.wait_for_timeout(600)
                tx = pg.evaluate("""() => { const s = document.querySelector('.sheet.cpn-sheet');
                  return { lead: (s.querySelector('.cpn-lead') || {}).textContent || '',
                           foot: (s.querySelector('.cpn-foot') || {}).textContent || '',
                           title: (s.querySelector('.sheet-head b') || {}).textContent || '',
                           codes: Array.from(s.querySelectorAll('.cpn-code')).map(e => e.textContent) }; }""")
                ck(re.search(r'[가-힣]', tx['lead'] + tx['foot'] + tx['title']) is None, '쿠폰 시트 번역(' + lg + ')', (tx['title'], tx['lead'][:50]))
                ck(tx['codes'] == ['ELEVENOPEN', 'COACHSTYLE', 'MANGOCLUB', 'WELCOMEFAN'], '쿠폰 코드는 번역하지 않음(' + lg + ')', tx['codes'])
                ck(word.lower() in (tx['lead'] + tx['title']).lower(), '쿠폰 시트 문구 확인(' + lg + ')', tx['lead'][:60])
                shot(pg, 'v151-08-coupon-' + lg)
            pg.evaluate("() => { localStorage.setItem('dot-soccer-lang', 'ko'); }")
            ck(not ERRS, '쿠폰 검증 중 콘솔 오류 0', ERRS[:3])
            print('  v151 사전 응답:', req[:6], flush=True)
            br.close()

    # ── C. 시즌 결산 하단 고정 버튼 ─────────────────────────────────
    if want('review'):
        ERRS.clear()
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
            pg = br.new_page(viewport={'width': 844, 'height': 390})
            hook(pg)
            to_lobby(pg, 'v151r')
            close_overlays(pg)
            pg.wait_for_timeout(800)
            close_overlays(pg)
            # 38라운드 즉시 시뮬 → 시즌 종료
            n = pg.evaluate("""() => { let i = 0, last = null;
              for (i = 0; i < 40; i++) { last = DS.game.simRound(); if (!last) { break; } }
              DS.game.renderAll(); return i; }""")
            pg.wait_for_timeout(1500)
            print('  sim rounds:', n, flush=True)
            over = pg.evaluate("() => !!DS.game.state().seasonOver")
            ck(over, '38R 시뮬 → 시즌 종료', over)
            close_overlays(pg)
            pg.wait_for_timeout(600)
            close_overlays(pg)
            shot(pg, 'v151-10-lobby-season-over')
            r = click_text(pg, ['결산 보기'])
            pg.wait_for_timeout(900)
            ha = hud(pg)
            aw = '시즌 시상식' in ha or '시상식' in ha
            ck(aw, '시상식(1단계) 열림', ha[:70])
            shot(pg, 'v151-11-awards')
            awbtn = pg.evaluate("""() => { const b = document.querySelector('#modal [data-act="awtoreview"]');
              if (!b) { return null; }
              const r = b.getBoundingClientRect();
              const el = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
              return { vis: r.width > 4 && r.top >= 0 && r.bottom <= 390, at: el ? (el.className || el.tagName) : 'none', bottom: Math.round(r.bottom) }; }""")
            ck(awbtn and awbtn['vis'], '시상식 [구단 결산 보기] 스크롤 없이 보임', awbtn)
            click_sel(pg, '#modal [data-act="awtoreview"]')
            pg.wait_for_timeout(900)
            shot(pg, 'v151-12-review-footer')
            foot = pg.evaluate("""() => {
              const sheet = document.querySelector('.sheet.rv-sheet');
              const body = sheet ? sheet.querySelector('.sheet-body') : null;
              const f = sheet ? sheet.querySelector('.sheet-foot') : null;
              const g = sheet ? sheet.querySelector('.rv-f-go') : null;
              const a = sheet ? sheet.querySelector('.rv-f-aw') : null;
              const at = (e) => { if (!e) { return 'none'; } const r = e.getBoundingClientRect();
                const el = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
                return { top: Math.round(r.top), bottom: Math.round(r.bottom), left: Math.round(r.left), w: Math.round(r.width),
                         at: el ? (el.className || el.tagName) : 'none', inView: r.top >= 0 && r.bottom <= 391 && r.left >= 0 && r.right <= 845 }; };
              return { hasFoot: !!f, foot: f ? [Math.round(f.getBoundingClientRect().top), Math.round(f.getBoundingClientRect().height)] : null,
                       bodyScroll: body ? { sh: body.scrollHeight, ch: body.clientHeight, top: Math.round(body.scrollTop), x: body.scrollWidth - body.clientWidth } : null,
                       go: at(g), aw: at(a) }; }""")
            ck(foot['hasFoot'], '결산 시트 — 하단 고정 액션 바 존재', foot['foot'])
            ck(foot['go'] and foot['go']['inView'], '[새 시즌 시작] 스크롤 없이 화면 안', foot['go'])
            ck(foot['aw'] and foot['aw']['inView'], '[시상식 다시 보기] 스크롤 없이 화면 안', foot['aw'])
            ck(foot['go'] and str(foot['go']['at']).startswith('btn'), '[새 시즌 시작] 가림 없음', foot['go']['at'] if foot['go'] else None)
            ck(foot['aw'] and str(foot['aw']['at']).startswith('btn'), '[시상식 다시 보기] 가림 없음', foot['aw']['at'] if foot['aw'] else None)
            ck(foot['bodyScroll'] and foot['bodyScroll']['sh'] > foot['bodyScroll']['ch'], '본문은 스크롤이 있는 긴 문서(하단 바와 별개)',
               foot['bodyScroll'])
            ck(foot['bodyScroll'] and foot['bodyScroll']['x'] <= 0, '결산 본문 가로 넘침 0', foot['bodyScroll']['x'] if foot['bodyScroll'] else None)
            # 맨 아래로 스크롤해도 하단 바가 그대로인지
            pg.evaluate("() => { const b = document.querySelector('.sheet.rv-sheet .sheet-body'); if (b) b.scrollTop = b.scrollHeight; }")
            pg.wait_for_timeout(400)
            shot(pg, 'v151-13-review-scrolled')
            foot2 = pg.evaluate("""() => { const g = document.querySelector('.sheet.rv-sheet .rv-f-go');
              const r = g.getBoundingClientRect();
              const el = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
              return { bottom: Math.round(r.bottom), at: el ? (el.className || el.tagName) : 'none' }; }""")
            ck(foot2['bottom'] <= 391 and str(foot2['at']).startswith('btn'), '스크롤을 내려도 [새 시즌 시작] 그 자리', foot2)
            ck(not ERRS, '결산 검증 중 콘솔 오류 0', ERRS[:3])
            br.close()

    # ── D. 오픈 금카드 겹침 ──
    if want('overlap'):
        ERRS.clear()
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
            pg = br.new_page(viewport={'width': 844, 'height': 390})
            hook(pg)
            to_lobby(pg, 'v151o')
            close_overlays(pg)
            pg.wait_for_timeout(900)
            close_overlays(pg)
            # .v135-sheet 가 '실제로 DOM 에 들어온 순간'을 기록하는 감시자(오래된 data-v135 속성과 구분)
            pg.evaluate("""() => {
              window.__v135ev = [];
              const t0 = Date.now();
              new MutationObserver(() => {
                if (document.querySelector('.v135-sheet')) {
                  window.__v135ev.push({ t: Date.now() - t0, body: document.body.className.slice(0, 40) });
                }
              }).observe(document.getElementById('modal'), { childList: true, subtree: true });
            }""")
            # 오픈 금카드는 아직 안 받은 상태로 되돌린다(자동 팝업이 노리는 상태)
            pg.evaluate("() => { DS.game.state().openLegend = null; DS.game.save(); DS.V135.onReset(); }")
            # 38R 시뮬 → 시상식 → 결산 시트를 연 채로 14초 관찰
            pg.evaluate("""() => { for (let i = 0; i < 40; i++) { if (!DS.game.simRound()) { break; } } DS.game.renderAll(); }""")
            pg.wait_for_timeout(1200)
            close_overlays(pg)
            pg.wait_for_timeout(500)
            close_overlays(pg)
            pg.evaluate("() => { DS.game.state().openLegend = null; DS.game.save(); DS.V135.onReset(); }")
            click_text(pg, ['결산 보기'])
            pg.wait_for_timeout(900)
            click_sel(pg, '#modal [data-act="awtoreview"]')
            pg.wait_for_timeout(800)
            rvopen = pg.evaluate("() => { const s = document.querySelector('#modal .sheet'); return { cls: s ? s.className : '', v135: !!document.querySelector('.v135-sheet'), busy: DS.V135.busyWhy() }; }")
            ck('rv-sheet' in rvopen['cls'] and not rvopen['v135'], '결산 시트 위에 금카드 시트 없음(겹침 0)', rvopen)
            hits = []
            for i in range(14):
                pg.wait_for_timeout(1000)
                st = pg.evaluate("() => ({ v135: !!document.querySelector('.v135-sheet'), busy: DS.V135.busyWhy(), cls: (document.querySelector('#modal .sheet') || {}).className || '' })")
                if st['v135'] or 'rv-sheet' not in st['cls']:
                    hits.append((i + 1, st))
                    break
            ck(not hits, '결산 14초 — 금카드 겹침 0건 · 결산 시트 유지', hits[:2])
            shot(pg, 'v151-20-review-no-popup')
            # [새 시즌 시작] 실제 클릭 → 새 시즌 로비 → 그때 금카드가 뜨는가(대기 → 로비 복귀 뒤 표시)
            go = click_sel(pg, '.sheet.rv-sheet .rv-f-go')
            ck(go == 'ok', '결산 [새 시즌 시작] 실제 클릭', go)
            pg.wait_for_timeout(700)
            got = None
            for i in range(20):
                pg.wait_for_timeout(1000)
                st = pg.evaluate("() => ({ v135: !!document.querySelector('.v135-sheet'), busy: DS.V135.busyWhy(), season: DS.game.state().season })")
                if st['v135']:
                    got = (i + 1, st)
                    break
            ck(bool(got), '로비로 돌아오면 금카드 시트 표시(대기 뒤)', got)
            shot(pg, 'v151-21-popup-in-lobby')
            ev1 = pg.evaluate("() => window.__v135ev.slice(0, 6)")
            print('  v135 등장 기록:', ev1, flush=True)
            # 경기 중 — 시트 닫고 바로 킥오프, 14초 관찰(.v135-sheet 가 한 번이라도 그려지면 실패)
            close_overlays(pg)
            pg.evaluate("() => { DS.game.state().openLegend = null; DS.game.save(); DS.V135.onReset(); window.__v135ev = []; }")
            click_text(pg, ['킥오프'])
            pg.wait_for_timeout(1000)
            for _ in range(3):
                click_text(pg, ['확인', '시작', '계속'])
                pg.wait_for_timeout(600)
            inmatch = pg.evaluate("() => ({ body: document.body.className, running: !!(DS.Match && DS.Match.running), busy: DS.V135.busyWhy() })")
            ck(inmatch['running'] or 'in-match' in inmatch['body'], '경기 진행 중', inmatch)
            mhits = []
            for i in range(14):
                pg.wait_for_timeout(1000)
                st = pg.evaluate("() => ({ v135: !!document.querySelector('.v135-sheet'), busy: DS.V135.busyWhy(), running: !!(DS.Match && DS.Match.running) })")
                if st['v135']:
                    mhits.append((i + 1, st))
                    break
            ck(not mhits, '경기 14초 — 금카드 겹침 0건', mhits[:2])
            shot(pg, 'v151-22-in-match')
            ev2 = pg.evaluate("() => window.__v135ev.slice(0, 6)")
            ck(not ev2, '경기 중 .v135-sheet 등장 기록 0건', ev2)
            ck(not ERRS, '겹침 검증 중 콘솔 오류 0', ERRS[:3])
            br.close()

    # ── F. 우편함 [받기] → 금카드 시트(open() 게이트 회귀) ──
    if want('mail'):
        ERRS.clear()
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
            pg = br.new_page(viewport={'width': 844, 'height': 390})
            hook(pg)
            to_lobby(pg, 'v151m')
            close_overlays(pg)
            pg.wait_for_timeout(700)
            close_overlays(pg)
            opened = click_sel(pg, '.tb-chip.tb-mail')
            pg.wait_for_timeout(900)
            ck(opened == 'ok', '우편함 열기', opened)
            gift = pg.evaluate("""() => { const d = Array.from(document.querySelectorAll('[data-act="mbox"]')).find(x => /금카드/.test(x.innerText || ''));
              if (!d) { return false; } d.click(); return true; }""")
            pg.wait_for_timeout(700)
            claim = pg.evaluate("""() => { const b = Array.from(document.querySelectorAll('[data-act="mbclaim"], button')).filter(x => x.getClientRects().length && /받기/.test(x.innerText || ''));
              if (!b.length) { return false; } b[0].click(); return true; }""")
            pg.wait_for_timeout(900)
            st = pg.evaluate("() => ({ v135: !!document.querySelector('.v135-sheet'), why: DS.V135.busyWhy() })")
            ck(gift and claim, '우편함 금카드 선물 [받기] 클릭', (gift, claim))
            ck(st['v135'], '우편함 [받기] → 금카드 시트 열림(강제 열기 회귀 없음)', st)
            shot(pg, 'v151-30-mail-gift-sheet')
            ck(not ERRS, '우편함 경로 콘솔 오류 0', ERRS[:3])
            br.close()

    # ── E. 구세이브 호환 ───────────────────────────────────────────
    if want('compat'):
        ERRS.clear()
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
            pg = br.new_page(viewport={'width': 844, 'height': 390})
            hook(pg)
            to_lobby(pg, 'v151c')
            close_overlays(pg)
            old = pg.evaluate("""() => { const k = 'dot-soccer-v3-save';
              const d = JSON.parse(localStorage.getItem(k));
              delete d.usedCoupons; delete d.drinks;
              localStorage.setItem(k, JSON.stringify(d)); return { v: d.v, used: 'usedCoupons' in d }; }""")
            print('  old save:', old, flush=True)
            pg.goto(BASE + 'index.html?v=%s' % VER, wait_until='load')
            pg.wait_for_timeout(3200)
            st = pg.evaluate("() => { const S = DS.game.state(); return { drinks: S.drinks, used: S.usedCoupons, money: S.money }; }")
            ck(st['drinks'] == 0 and isinstance(st['used'], list) and len(st['used']) == 0, '구세이브 — usedCoupons [] · drinks 0 보정', st)
            close_overlays(pg)
            r = click_sel(pg, '.tb-chip.tb-coupon')
            pg.wait_for_timeout(600)
            ck(r == 'ok' and pg.evaluate("() => !!document.querySelector('.sheet.cpn-sheet')"), '구세이브에서도 쿠폰 시트 열림', r)
            ck(not ERRS, '구세이브 로드 오류 0', ERRS[:3])
            br.close()

    print('\n==== RESULT %d/%d ====' % (sum(1 for r in RES if r[1]), len(RES)), flush=True)
    for n, ok, d in RES:
        if not ok:
            print('FAILED:', n, d[:200], flush=True)
    sys.exit(0 if all(r[1] for r in RES) else 1)


if __name__ == '__main__':
    main()
