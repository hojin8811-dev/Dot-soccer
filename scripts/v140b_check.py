#!/usr/bin/env python3
"""v140b 검수 — ① 감독·선수 이름 풀 정리(어색한 이름 0 · 더듬는 이름 0) ② 유소년 코칭 900 → 500원,
누르면 상단바 금화 즉시 차감(실제 S.money · 세이브 반영) · 7개 언어 표기 통일.

  python3 scripts/v140b_check.py            # 로컬(127.0.0.1:9145, 저장소 루트 서빙)
  python3 scripts/v140b_check.py live       # 라이브(hojin8811-dev.github.io/Dot-soccer)
  DS_ONLY=names,youth python3 scripts/v140b_check.py   # 절 단위 실행

캡처: browser/v140b/ (저장소에 커밋하지 않는다)
"""
import os, sys, re, json, hashlib, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE = len(sys.argv) > 1 and sys.argv[1] == 'live'
PORT = int(os.environ.get('DS_PORT', '9145'))
SHOTS = os.path.join(REPO, 'browser', 'v140b')
os.makedirs(SHOTS, exist_ok=True)
Q = '?v=140&b=155&notitle=1&noopening=1'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
RES, ERRS, ONLY = [], [], os.environ.get('DS_ONLY', '')
BAD_NAMES = ['서을녀', '편다인', '허문자', '임복순', '최돌이', '김세비', '서리한']
LANGS = ['en', 'ja', 'zhtw', 'vi', 'es', 'pt']


def ck(ok, name, detail=''):
    RES.append((name, bool(ok), str(detail)))
    print(('PASS ' if ok else 'FAIL ') + str(name) + (('  [' + str(detail)[:220] + ']') if detail != '' else ''), flush=True)


def rd(rel):
    return open(os.path.join(REPO, rel), encoding='utf-8').read()


def md5(rel):
    return hashlib.md5(open(os.path.join(REPO, rel), 'rb').read()).hexdigest()[:8]


def hook(pg):
    def _c(m):
        if m.type != 'error':
            return
        t = m.text[:200]
        if 'Failed to load resource' in t and ('404' in t or '503' in t):
            return
        ERRS.append('console: ' + t)
    pg.on('console', _c)
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:240]))


def boot(pg, w=844, h=390, lang='ko'):
    try:
        pg.set_viewport_size({'width': w, 'height': h})
    except Exception:
        pass
    pg.goto(BASE + Q + '&lang=' + lang)
    pg.wait_for_timeout(1300)
    for _ in range(4):
        pg.evaluate("() => { var b = document.querySelector('[data-act=\"secclose\"]') || document.querySelector('#m-sec .sc-btn'); if (b) b.click(); }")
        pg.wait_for_timeout(120)
    pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
    pg.wait_for_timeout(200)


def dismiss_sheets(pg, n=6):
    """주간 정산·비서 브리핑 같은 시트를 차례로 닫는다(검수 중 다른 창이 팝업을 가리지 않게)."""
    for _ in range(n):
        on = pg.evaluate("() => { var m = document.getElementById('modal'); return !!(m && String(m.className).indexOf('on') >= 0); }")
        if not on:
            return
        hit = pg.evaluate("""() => {
          var b = document.querySelector('[data-act="wksettleok"]') || document.querySelector('#modal [data-act="closemodal"]');
          if (b) { b.click(); return true; } return false;
        }""")
        pg.wait_for_timeout(350)
        if not hit:
            pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
            pg.wait_for_timeout(200)
            return



def clear_sec(pg):
    """비서 무대(창단식·취임 튜토리얼)가 떠 있으면 닫는다 — 시트 스크린샷을 가리지 않게."""
    for _ in range(8):
        on = pg.evaluate("() => { var o = document.getElementById('m-sec'); return !!(o && o.classList.contains('on')); }")
        if not on:
            break
        pg.evaluate("""() => { var b = document.querySelector('[data-act=\"secclose\"]'); if (b) b.click(); }""")
        pg.wait_for_timeout(160)
    # 브리핑(무대 mood 'a')은 닫기 버튼이 없어 스크림 클릭으로 안 닫힌다 → 무대를 직접 비운다
    pg.evaluate("""() => {
      var o = document.getElementById('m-sec');
      if (o) { o.className = ''; o.innerHTML = ''; }
      if (document.body) { document.body.classList.remove('sec-open'); }
      try { DS.game.secretary.state().tut.done = true; } catch (e) {}
    }""")


def tap(pg, sel, wait=300):
    ok = pg.evaluate("""(s) => { var e = document.querySelector(s); if (e) { e.click(); return true; } return false; }""", sel)
    pg.wait_for_timeout(wait)
    return ok


def text(pg, sel='body'):
    return pg.evaluate("""(s) => { var e = document.querySelector(s); return e ? (e.innerText || '') : ''; }""", sel)


def overflow(pg):
    return pg.evaluate("""() => {
      var out = { over: 0, bad: 0, list: [] };
      var vw = window.innerWidth;
      document.querySelectorAll('body *').forEach(function (e) {
        var r = e.getBoundingClientRect();
        if (!r.width || !r.height) return;
        /* 무대 장식(sec-halo·sec-glow)은 화면 밖까지 크게 깔리는 배경이라 제외 */
        var cn = String(e.className || '');
        if (cn.indexOf('sec-halo') >= 0 || cn.indexOf('sec-glow') >= 0) return;
        if (r.right > vw + 1.5 || r.left < -1.5) { out.over++; if (out.list.length < 6) out.list.push((cn || e.tagName) + ':' + Math.round(r.right)); }
      });
      var b = document.body;
      if (b.scrollWidth > vw + 1) { out.bad++; }
      return out;
    }""")


def gold(pg):
    return pg.evaluate("""() => { var e = document.querySelector('.tb-chip.gold'); return e ? e.innerText.replace(/\\n/g, ' ').trim() : ''; }""")


def money(pg):
    return pg.evaluate("() => DS.game.state().money")


def seed_youth(pg, cash=5000, n=3):
    return pg.evaluate("""(a) => {
      var S = DS.game.state();
      S.money = a.cash;
      /* 비서 취임 튜토리얼이 화면을 가리지 않게(검수용 세이브) */
      var x = DS.game.secretary.state();
      if (x.tut) { x.tut.done = true; }
      /* 창단식 3단계를 모두 마친 것으로 둔다 — 아니면 무대가 드래프트 화면으로 다시 열려 시트를 가린다 */
      x.found = true; x.mgrPick = true; x.draft = true;
      /* 취임 튜토리얼 타이머는 '경기 0'이면 무대를 다시 연다 — 검수 세이브는 1경기로 둔다 */
      if (S.totals && !(S.totals.matches > 0)) { S.totals.matches = 1; }
      DS.game.qa.youthSeed(a.n);
      DS.game.save();
      try { DS.game.renderAll(); } catch (e) {}
      return S.money;
    }""", {'cash': cash, 'n': n})


def open_youth(pg):
    tap(pg, '[data-act="tab"][data-tab="club"]', 450)
    ok = tap(pg, '[data-hub="club:youth"]', 600)
    return ok


# ── [ver] ────────────────────────────────────────────────
def check_ver(pg):
    print('\n== ver: v140b (?v=140&b=155) ==', flush=True)
    idx = rd('index.html')
    sw = rd('sw.js')
    mf = rd('manifest.webmanifest')
    ck('?v=140&b=155' in idx and 'b=154' not in idx, 'index.html ?v=140&b=155 (b=154 잔재 0)', idx.count('b=155'))
    ck("CACHE = 'dot-soccer-v140-20261209-2'" in sw, 'sw CACHE 갱신(20261209-2)', re.search(r"CACHE = '([^']+)'", sw).group(1))
    ck('?v=140&b=155' in mf and 'b=154' not in mf, 'manifest start_url b=155')
    ck('v140b' in idx, '제목·설명 v140b 반영', re.search(r'<title>([^<]{0,60})', idx).group(1))
    gj = rd('js/game.js')
    ck('rr.assists' in gj and "rr.assists + '도움'" in gj, 'code[결과서] 도움 렌더 코드 존재', '')
    ck("v(se, 'g'), v(ca, 'g')" in gj and gj.count("recRowHTML('도움'") >= 3, 'code[기록] 수비수·미드필더 골/도움 행', gj.count("recRowHTML('도움'"))
    ck("p.kind === 'ticket' || p.tk" in rd('js/iap.js'), 'code[상점] ticket 중복 제외', '')
    ck(idx.count('v140-en.js') == 1 and idx.count('v140-pt.js') == 1, 'v140 사전 6종 로드 유지')
    boot(pg)
    v = pg.evaluate("""() => ({ title: document.title.slice(0, 60), youth: DS.MANAGERS.length,
      tick: DS.game.state().round })""")
    ck('v140b' in v['title'], '화면 제목 v140b', v['title'])
    ck(v['youth'] == 50, '감독 50명 로드', v['youth'])


# ── [names] ─────────────────────────────────────────────
def check_names(pg):
    print('\n== names: 어색한 이름 0 · 더듬는 이름 0 ==', flush=True)
    boot(pg)
    r = pg.evaluate("""(bad) => {
      var mgr = DS.MANAGERS.map(function (m) { return m.name; });
      var hit = mgr.filter(function (n) { return bad.indexOf(n) >= 0; });
      var dup = mgr.filter(function (n, i) { return mgr.indexOf(n) !== i; });
      var stut = [], black = [], sample = [];
      for (var i = 0; i < 4000; i++) {
        var p = DS.makePlayer({ pos: ['GK','CB','LB','CM','AM','ST'][i % 6], rarity: ['dong','eun','geum'][i % 3] });
        if (i < 8) sample.push(p.name);
        if (p.name.length >= 3 && p.name.charAt(0) === p.name.charAt(1)) stut.push(p.name);
        if (bad.indexOf(p.name) >= 0) black.push(p.name);
      }
      var mgrStut = mgr.filter(function (n) { return n.length >= 3 && n.charAt(0) === n.charAt(1); });
      return { mgr: mgr, hit: hit, dup: dup, stut: stut.slice(0, 5), stutN: stut.length,
               black: black.slice(0, 5), blackN: black.length, sample: sample,
               mgrStut: mgrStut, names: DS.NAMES.surname.length + '/' + DS.NAMES.given.length };
    }""", BAD_NAMES)
    ck(not r['hit'], 'names[감독] 어색한 이름 0', r['hit'])
    ck(not r['dup'], 'names[감독] 중복 이름 0', r['dup'])
    ck(not r['mgrStut'], 'names[감독] 더듬는 이름 0', r['mgrStut'])
    ck(r['stutN'] == 0, 'names[생성기 4,000명] 성+이름 첫 글자 겹침 0', r['stut'][:5])
    ck(r['blackN'] == 0, 'names[생성기] 옛 어색한 이름 0', r['black'][:5])
    ck(r['names'] == '40/50', '이름 풀 40성 × 50이름 유지', r['names'])
    print('   sample:', ', '.join(r['sample']), flush=True)
    # 창단식 감독 3택1 — 실제 화면 흐름(구단명 → 감독)으로 열어 본다
    pg.evaluate("""() => {
      var x = DS.game.secretary.state();
      x.found = false; x.mgrPick = false; x.mgrCand = []; x.mgrSeen = []; x.mgrAd = 0;
      DS.game.secretary.found.open();
      var inp = document.getElementById('fdw-name');
      if (inp) { inp.value = '검수FC'; }
      var go = document.querySelector('#m-sec [data-act="fddone"]');
      if (go) { go.click(); }
    }""")
    pg.wait_for_timeout(900)
    cards = pg.evaluate("""() => Array.from(document.querySelectorAll('.fdm-card')).map(function (e) {
      var b = e.querySelector('.fdm-top b'); return b ? b.innerText : ''; })""")
    ck(len(cards) == 3, 'names[창단식 화면] 감독 카드 3장', cards)
    ck(not [c for c in cards if c in BAD_NAMES], 'names[창단식 화면] 어색한 이름 0', cards)
    names_txt = text(pg, '#m-sec')
    ck(not any(b in names_txt for b in BAD_NAMES), 'names[창단식 화면] 어색한 이름 글자 0', '')
    pg.screenshot(path=os.path.join(SHOTS, 'v140b-1-founding-mgr-844x390.png'))
    o = overflow(pg)
    ck(o['over'] == 0 and not o['bad'], 'names[창단식] 844×390 넘침 0', o)
    pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
    # 후보 풀 — 동급 감독 전원이 자연스러운 이름인지(API 수준)
    r2 = pg.evaluate("""(bad) => {
      var dong = DS.MANAGERS.filter(function (m) { return m.rarity === 'dong'; }).map(function (m) { return m.name; });
      return { dong: dong, hits: dong.filter(function (n) { return bad.indexOf(n) >= 0; }) };
    }""", BAD_NAMES)
    ck(not r2['hits'], 'names[창단식 후보 풀] 어색한 동급 감독 0', r2['hits'])
    ck(len(r2['dong']) >= 8, 'names[창단식 후보 풀] 동급 감독 %d명' % len(r2['dong']), r2['dong'][:6])
    pg.evaluate("""() => {
      var x = DS.game.secretary.state();
      x.found = true; x.mgrPick = true; x.draft = true;
      if (!DS.game.state().manager) { DS.game.state().manager = 'm01'; }
      DS.game.save();
    }""")


# ── [youth] ─────────────────────────────────────────────
def check_youth(pg):
    print('\n== youth: 코칭 500원 · 상단바 즉시 차감 ==', flush=True)
    boot(pg)
    seed_youth(pg, 5000)
    clear_sec(pg)
    ck(gold(pg).replace(' ', '').startswith('금화5,000'), 'youth[시드] 상단바 금화 5,000', gold(pg))
    pre = gold(pg)
    pg.wait_for_timeout(900)     # 비서 무대 타이머(620ms)가 지나간 뒤에 연다
    clear_sec(pg)
    ck(open_youth(pg), 'youth[클럽>유소년] 건물 열림')
    clear_sec(pg)
    btn = pg.evaluate("() => { var e = document.querySelector('[data-act=\"youthcoach\"]'); return e ? { t: e.innerText, d: e.disabled } : null; }")
    ck(btn and '500' in btn['t'] and not btn['d'], 'youth[코칭 버튼] 코칭 · 500 (활성)', btn)
    ck('900' not in text(pg, '#modal'), 'youth[아카데미] 900 표기 0', '')
    # 브리핑 타이머가 한 박자 늦게 다시 열 수 있어, 잠잠해질 때까지 두어 번 더 비운다
    for _ in range(3):
        clear_sec(pg)
        pg.wait_for_timeout(750)
    clear_sec(pg)
    dbg = pg.evaluate("""() => {
      var el = document.elementFromPoint(400, 160), chain = [];
      while (el && chain.length < 6) { chain.push(el.tagName + '.' + String(el.className).slice(0, 26)); el = el.parentElement; }
      var sec = document.getElementById('m-sec');
      return { chain: chain, sec: sec ? sec.className : 'none', body: document.body.className };
    }""")
    # 시트 본문을 아래로 내려 '코칭 · 500' 버튼까지 한 장에 담는다.
    # 비서 무대가 늦게 다시 그려져 캡처를 가리는 일이 있어, 캡처 동안만 무대를 display:none 으로 둔다.
    pg.evaluate("""() => {
      var b = document.querySelector('#modal .sheet-body'); if (b) { b.scrollTop = b.scrollHeight; }
      var o = document.getElementById('m-sec'); if (o) { o.style.display = 'none'; }
    }""")
    pg.wait_for_timeout(350)
    pg.screenshot(path=os.path.join(SHOTS, 'v140b-2-youth-coach-500-844x390.png'))
    pg.evaluate("""() => { var o = document.getElementById('m-sec'); if (o) { o.style.display = ''; } }""")
    # 1회 코칭
    tap(pg, '[data-act="youthcoach"]', 700)
    a = pg.evaluate("""() => {
      var S = DS.game.state();
      var k = Object.keys(localStorage).filter(function (x) { return x.indexOf('dot-soccer-v3-save') === 0; })[0];
      var sv = null; try { sv = JSON.parse(localStorage.getItem(k)).money; } catch (e) {}
      return { money: S.money, top: (document.querySelector('.tb-chip.gold') || {}).innerText.replace(/\\n/g, ' ').trim(),
               saved: sv, toast: (document.querySelector('#toast') || {}).innerText || '' };
    }""")
    ck(a['money'] == 4500, 'youth[1회] S.money 5,000 → 4,500', a['money'])
    ck('4,500' in a['top'], 'youth[1회] 상단바 금화 즉시 4,500', a['top'])
    ck(a['saved'] == 4500, 'youth[1회] 세이브 money 4,500', a['saved'])
    ck('코칭 완료' in a['toast'], 'youth[1회] 완료 토스트', a['toast'])
    # 2회 — 버튼·금액이 바로 갱신되는지
    tap(pg, '[data-act="youthcoach"]', 700)
    b = pg.evaluate("""() => ({ money: DS.game.state().money,
      top: (document.querySelector('.tb-chip.gold') || {}).innerText.replace(/\\n/g, ' ').trim(),
      btn: (document.querySelector('[data-act="youthcoach"]') || {}).innerText })""")
    ck(b['money'] == 4000, 'youth[2회] S.money 4,500 → 4,000', b['money'])
    ck('4,000' in b['top'], 'youth[2회] 상단바 금화 4,000', b['top'])
    ck('500' in (b['btn'] or ''), 'youth[2회] 버튼 금액 유지(500)', b['btn'])
    # 새로고침 뒤에도 유지
    pg.reload()
    pg.wait_for_timeout(1400)
    rg = pg.evaluate("() => ({ money: DS.game.state().money, top: (document.querySelector('.tb-chip.gold') || {}).innerText.replace(/\\n/g, ' ').trim() })")
    ck(rg['money'] == 4000, 'youth[새로고침] 세이브 4,000 유지', rg['money'])
    ck('4,000' in rg['top'], 'youth[새로고침] 상단바 4,000', rg['top'])
    # 잔액 부족 — 버튼 비활성
    seed_youth(pg, 400)
    pg.evaluate("() => { try { DS.game.renderAll(); } catch (e) {} }")
    open_youth(pg)
    d = pg.evaluate("() => { var e = document.querySelector('[data-act=\"youthcoach\"]'); return e ? { t: e.innerText, d: e.disabled } : null; }")
    ck(d and d['d'], 'youth[잔액 400] 코칭 버튼 비활성', d)
    pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
    pg.wait_for_timeout(250)
    m0 = money(pg)
    tap(pg, '[data-act="youthcoach"]', 300)   # 닫힌 화면에서 눌러도 돈이 새지 않아야
    ck(money(pg) == m0, 'youth[닫힌 화면] 유령 클릭 금화 변동 0', money(pg))
    # 클럽 화면(시트 닫힘)에서도 상단바 갱신 확인용 캡처
    seed_youth(pg, 5000)
    pg.evaluate("() => { try { DS.game.renderAll(); } catch (e) {} }")
    pg.wait_for_timeout(900)
    clear_sec(pg)
    pg.wait_for_timeout(300)
    pg.screenshot(path=os.path.join(SHOTS, 'v140b-3-gold-before-844x390.png'))
    open_youth(pg)
    tap(pg, '[data-act="youthcoach"]', 700)
    pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
    pg.wait_for_timeout(500)
    pg.screenshot(path=os.path.join(SHOTS, 'v140b-4-gold-after-844x390.png'))
    ck('4,500' in gold(pg).replace(' ', ''), 'youth[시트 닫힘] 상단바 4,500', gold(pg))


# ── [i18n] ──────────────────────────────────────────────
def check_i18n(pg):
    print('\n== i18n: 코칭 500 표기 7개 언어 ==', flush=True)
    boot(pg)
    KEY = '500원 — 포지션·롤을 지정해 키웁니다. 잠재는 등급 고정값(동 69·은 79·금 89·레전드 100)이라, 유망주는 출전·훈련으로 그 값까지 키웁니다.'
    r = pg.evaluate("""(key) => {
      var out = {};
      ['en', 'ja', 'zh-TW', 'vi', 'es', 'pt'].forEach(function (k) {
        DS.I18N.setLang(k);
        out[k] = DS.I18N.translate(key);
      });
      DS.I18N.setLang('ko');
      return out;
    }""", KEY)
    for k, v in r.items():
        ck('500' in v and '900' not in v and re.search(r'[가-힣]', v) is None or (k == 'ja' and '500' in v and '900' not in v),
           'i18n[%s] 백과 유소년 코칭 500' % k, v[:70])
    for f in ['js/i18n/v140-%s.js' % x for x in LANGS]:
        t = rd(f)
        ck('900원 — 포지션' not in t and '900 gold' not in t and '900ウォン' not in t and '900元' not in t
           and '900 vàng' not in t and '900 de oro' not in t, 'i18n[%s] 900 잔재 0' % os.path.basename(f), '')
    # 실제 화면(영어) 백과사전
    boot(pg, lang='en')
    tap(pg, '[data-act="guidesheet"]', 320)
    tap(pg, '[data-act="guidebook"]', 480)
    for k in ['grow', 'trait', 'tactic', 'club', 'tour', 'youth']:
        tap(pg, '[data-act="gbtab"][data-t="%s"]' % k, 300)
    body = text(pg, '#modal')
    ck('500' in body and '900' not in body and 'Youth coaching' in body,
       'i18n[en 백과 youth] 500 표기 · 900 0', body[:80].replace('\n', ' '))
    pg.screenshot(path=os.path.join(SHOTS, 'v140b-5-book-en-500.png'))
    pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")



# ── [gift] ─────────────────────────────────────────────
def wait_gift(pg, want=True, secs=10):
    """오픈 금카드 시트(data-v135)가 뜨는지/안 뜨는지 기다려 판정한다."""
    for _ in range(int(secs * 5)):
        pg.wait_for_timeout(200)
        on = pg.evaluate("() => { var m = document.getElementById('modal'); return !!(m && m.getAttribute('data-v135') === '1' && String(m.className).indexOf('on') >= 0); }")
        if on == want:
            return True
    return False


def check_gift(pg):
    print('\n== gift: 오픈 금카드 세이브당 1회 · 기간 뒤 구단주 응원 팩 ==', flush=True)
    boot(pg)
    # ① 기기에 이미 받은 기록(LS_GOT)이 있어도 이 구단이 아직이면 다시 뜬다
    prep = pg.evaluate("""() => {
      var S = DS.game.state();
      S.openLegend = null;
      var x = DS.game.secretary.state(); if (x.tut) { x.tut.done = true; }
      if (S.totals && !(S.totals.matches > 0)) { S.totals.matches = 1; }
      try { localStorage.setItem('dot-soccer-v135-legend-got', '1'); } catch (e) {}
      DS.game.save();
      return { can: DS.V135.canShow(), ls: localStorage.getItem('dot-soccer-v135-legend-got'), got: DS.V135.state().got };
    }""")
    ck(prep['can'] and prep['ls'] == '1' and not prep['got'], 'gift[기기 기록 있어도] 새 구단 canShow true · 기기기록 무시', prep)
    pg.reload()
    ck(wait_gift(pg, True), 'gift[자동 팝업] LS_GOT 가 있어도 뜬다', '')
    body = text(pg, '#modal')
    ck('구단마다 한 번' in body, 'gift[문구] 구단마다 한 번', body[:90].replace('\n', ' '))
    ck(len(pg.query_selector_all('.v135-card')) >= 1 if hasattr(pg, 'query_selector_all') else True, 'gift[시트] 후보 카드 렌더', '')
    cards = pg.evaluate("() => document.querySelectorAll('.v135-card').length")
    ck(cards == 5, 'gift[시트] 후보 5명', cards)
    pg.screenshot(path=os.path.join(SHOTS, 'v140b-6-gift-per-save-844x390.png'))
    # ② 영입 — 스펙(금 69 · 잠재 89 · 주급 0) · 세이브 기록
    before = pg.evaluate("() => DS.game.state().squad.length")
    tap(pg, '.v135-card[data-pic="2"]', 320)
    tap(pg, '.v135-claim', 1000)
    got = pg.evaluate("""() => {
      var S = DS.game.state();
      var p = S.squad[S.squad.length - 1];
      return { n: S.squad.length, got: S.openLegend && S.openLegend.got, seen: S.openLegend && S.openLegend.seen,
               name: p && p.name, ovr: p && DS.ratingOf(p), pot: p && p.pot, wage: p && DS.wageOf(p),
               open: p && p.openLegend, can: DS.V135.canShow() };
    }""")
    ck(got['n'] == before + 1, 'gift[영입] 1군 +1명', (before, got['n']))
    ck(got['got'] == 1 and got['seen'] == 1, 'gift[영입] 세이브 got·seen 기록', (got['got'], got['seen']))
    ck(got['pot'] == 89 and got['wage'] == 0 and got['open'] == 1, 'gift[스펙] 잠재 89 · 주급 0 · 오픈 배지', got)
    ck(not got['can'], 'gift[영입 뒤] 같은 구단 다시 안 뜸', got['can'])
    # ③ 새로고침 — 같은 구단은 다시 안 뜬다
    pg.reload()
    ck(wait_gift(pg, False, 8), 'gift[새로고침] 같은 구단 재노출 0', '')
    # ④ 새 구단(초기화) → 기기 기록과 무관하게 다시 뜬다
    again = pg.evaluate("""() => {
      var S = DS.game.state(); S.openLegend = null;
      var x = DS.game.secretary.state(); if (x.tut) { x.tut.done = true; }
      DS.game.save();
      try { localStorage.setItem('dot-soccer-v135-legend-got', '1'); } catch (e) {}
      return { can: DS.V135.canShow() };
    }""")
    ck(again['can'], 'gift[구단 초기화] 다시 canShow true', again)
    pg.reload()
    ck(wait_gift(pg, True), 'gift[구단 초기화] 팝업 다시 뜬다', '')
    pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
    # ⑤ 오픈 기간 종료 — 일반 유저는 안 뜨고, 구단주 응원 팩 보유 구단은 뜬다
    pg.evaluate("""() => {
      DS.game.state().openLegend = null; DS.game.save();
      window.__realNow = Date.now;
      Date.now = function () { return DS.V135.deadline + 86400000; };
    }""")
    st = pg.evaluate("() => ({ can: DS.V135.canShow(), inPeriod: DS.V135.state().inPeriod, pack: DS.V135.state().ownerPack, for: DS.V135.openFor() })")
    ck((not st['can']) and (not st['inPeriod']) and (not st['pack']), 'gift[기간 뒤·팩 없음] canShow false', st)
    pg.reload()
    pg.evaluate("""() => {
      window.__realNow = window.__realNow || Date.now;
      Date.now = function () { return DS.V135.deadline + 86400000; };
      var S = DS.game.state(); S.openLegend = null;
      var x = DS.game.secretary.state(); if (x.tut) { x.tut.done = true; }
      if (S.totals && !(S.totals.matches > 0)) { S.totals.matches = 1; }
      DS.game.save();
    }""")
    ck(wait_gift(pg, False, 7), 'gift[기간 뒤·팩 없음] 자동 팝업 0', '')
    dismiss_sheets(pg)   # 주간 정산·브리핑 등 떠 있는 시트 정리
    pack = pg.evaluate("() => { var r = DS.IAP.grant('owner_pack', 'test'); return { ok: r && r.ok, pack: DS.V135.state().ownerPack, can: DS.V135.canShow(), openFor: DS.V135.openFor() }; }")
    ck(pack['pack'] and pack['can'] and pack['openFor'] == 'pack', 'gift[기간 뒤·팩 보유] canShow true(pack)', pack)
    # iapApply 가 부르는 경로 그대로(다른 시트는 먼저 닫아 둔다) — 영입창이 열려야 한다
    dismiss_sheets(pg, 10)
    pg.evaluate("() => { var b = document.querySelector('[data-act=\"wksettleok\"]'); if (b) b.click(); try { DS.game.closeModal(); } catch (e) {} }")
    pg.wait_for_timeout(400)
    opened = pg.evaluate("() => DS.V135.afterPack()")
    ck(bool(opened) or wait_gift(pg, True, 4), 'gift[팩 구매 직후] 영입창이 바로 열린다', opened)
    lead = text(pg, '#modal')
    ck('구단주 응원 팩' in lead, 'gift[팩 문구] 팩 혜택 안내', lead[:70].replace('\n', ' '))
    pg.screenshot(path=os.path.join(SHOTS, 'v140b-7-gift-owner-pack-844x390.png'))
    tap(pg, '.v135-card[data-pic="9"]', 320)
    tap(pg, '.v135-claim', 1000)
    end = pg.evaluate("() => { var S = DS.game.state(); return { got: S.openLegend && S.openLegend.got, can: DS.V135.canShow() }; }")
    ck(end['got'] == 1 and not end['can'], 'gift[팩 경로 영입] 세이브 got · 재노출 0', end)
    pg.evaluate("() => { if (window.__realNow) { Date.now = window.__realNow; delete window.__realNow; } }")
    # ⑥ 7개 언어 — 시트 문구 번역
    tr = pg.evaluate("""() => {
      var K1 = '2027년 1월 10일까지 · 구단마다 한 번 받을 수 있습니다';
      var K2 = '구단주 응원 팩 혜택 · 구단마다 한 번, 금카드 1명을 영입할 수 있습니다';
      var out = {};
      ['en','ja','zh-TW','vi','es','pt'].forEach(function (k) { DS.I18N.setLang(k); out[k] = [DS.I18N.translate(K1), DS.I18N.translate(K2)]; });
      DS.I18N.setLang('ko');
      return out;
    }""")
    for k, v in tr.items():
        ok = ('구단마다' not in v[0] and '구단주 응원' not in v[1] and len(v[0]) > 10 and len(v[1]) > 10)
        ck(ok, 'gift[i18n %s] 시트 문구 번역' % k, v[0][:40])


# ── [shop] ──────────────────────────────────────────────
def check_shop(pg):
    print('\n== shop: 편의·패스 탭 성향 변경권 1개 ==', flush=True)
    boot(pg)
    pg.evaluate("() => { DS.game.admin.set(true); }")
    pg.wait_for_timeout(250)
    ok = pg.evaluate("() => { try { return DS.IAP.open('pass'); } catch (e) { return false; } }")
    pg.wait_for_timeout(700)
    r = pg.evaluate("""() => {
      var cards = Array.from(document.querySelectorAll('.ib-card'));
      var titles = cards.map(function (c) { var b = c.querySelector('.ib-tt b'); return b ? b.innerText : ''; });
      var tk = titles.filter(function (t) { return t.indexOf('성향 변경권') >= 0; }).length;
      var term = Array.from(document.querySelectorAll('.ib-term')).map(function (e) { return e.innerText; });
      var top = Array.from(document.querySelectorAll('.kticket .ib-ownpin')).map(function (e) { return e.innerText; });
      return { open: DS.IAP.isOpen(), n: cards.length, titles: titles, tk: tk, term: term, top: top };
    }""")
    ck(r['open'], 'shop[편의·패스] 상점 열림', ok)
    ck(r['tk'] == 1, 'shop[편의·패스] 성향 변경권 카드 1개', (r['tk'], r['titles']))
    ck(r['term'].count('영구 · 1회 결제') == 2, 'shop[편의·패스] 영구 상품 카드 2개(패스만)', r['term'])
    ck(any('보유' in x for x in r['top']), 'shop[편의·패스] 상단 보유 N장 카드 유지', r['top'])
    pg.screenshot(path=os.path.join(SHOTS, 'v140b-8-shop-pass-844x390.png'))
    pg.evaluate("() => { try { DS.IAP.close(); } catch (e) {} }")
    pg.evaluate("() => { try { DS.game.admin.set(false); } catch (e) {} }")


# ── [stats] ─────────────────────────────────────────────
def check_stats(pg):
    print('\n== stats: 경기 결과 도움 · 수비수/미드필더 기록 ==', flush=True)
    boot(pg)
    pg.evaluate("() => { DS.game.admin.set(true); DS.game.admin.skip(); }")
    st = None
    for _ in range(40):
        pg.wait_for_timeout(400)
        st = pg.evaluate("() => { var S = DS.game.state(); return { run: !!(DS.Match && DS.Match.running), res: !!S.lastResult, round: S.round }; }")
        if not st['run'] and st['res']:
            break
    ck(bool(st and st['res']), 'stats[리그 1경기] 완주 · 결과 있음', st)
    pg.wait_for_timeout(900)
    body = text(pg, '#modal')
    r = pg.evaluate("""() => {
      var S = DS.game.state(), lr = S.lastReport || {};
      var rs = lr.ratings || [];
      var as = rs.reduce(function (a, x) { return a + (x.assists || 0); }, 0);
      var gl = rs.reduce(function (a, x) { return a + (x.goals || 0); }, 0);
      var withAs = rs.filter(function (x) { return (x.assists || 0) > 0; }).map(function (x) { return x.name + ':' + x.assists; });
      var by = (S.stats && S.stats.by) || {};
      var df = [], mf = [], dsum = 0, msum = 0;
      function grp(pos) { return DS.posGroup(pos); }
      rs.forEach(function (x) {
        var def = (x.clears || 0) + (x.intercepts || 0) + (x.tackles || 0) + (x.blocks || 0);
        var rec = { n: x.name, pos: x.pos, apps: (by[x.id] && by[x.id].apps) || 0, g: x.goals || 0, a: x.assists || 0,
                    clr: x.clears || 0, itc: x.intercepts || 0, tk: x.tackles || 0, blk: x.blocks || 0 };
        if (grp(x.pos) === 'DF') { dsum += def; if (df.length < 4) df.push(rec); }
        if (grp(x.pos) === 'MF') { msum += def; if (mf.length < 4) mf.push(rec); }
      });
      return { as: as, gl: gl, withAs: withAs, df: df, mf: mf, dsum: dsum, msum: msum, nRatings: rs.length };
    }""")
    print('   ratings:', r['nRatings'], '· goals', r['gl'], '· assists', r['as'], '·', r['withAs'], flush=True)
    # 한 경기에 도움이 0일 수 있다 — 최대 3경기까지 돌려 도움 표기가 실제로 뜨는지 본다
    tries = 0
    while r['as'] == 0 and tries < 2:
        tries += 1
        pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
        pg.wait_for_timeout(400)
        pg.evaluate("() => { DS.game.admin.skip(); }")
        for _ in range(40):
            pg.wait_for_timeout(400)
            st2 = pg.evaluate("() => { var S = DS.game.state(); return { run: !!(DS.Match && DS.Match.running), res: !!S.lastReport }; }")
            if not st2['run'] and st2['res']:
                break
        pg.wait_for_timeout(900)
        body = text(pg, '#modal')
        r2d = pg.evaluate("""() => {
          var S = DS.game.state(), lr = S.lastReport || {};
          var rs = lr.ratings || [];
          var as = rs.reduce(function (a, x) { return a + (x.assists || 0); }, 0);
          var gl = rs.reduce(function (a, x) { return a + (x.goals || 0); }, 0);
          var withAs = rs.filter(function (x) { return (x.assists || 0) > 0; }).map(function (x) { return x.name + ':' + x.assists; });
          var dsum = 0, msum = 0;
          rs.forEach(function (x) {
            var d = (x.clears || 0) + (x.intercepts || 0) + (x.tackles || 0) + (x.blocks || 0);
            if (DS.posGroup(x.pos) === 'DF') { dsum += d; }
            if (DS.posGroup(x.pos) === 'MF') { msum += d; }
          });
          return { as: as, gl: gl, withAs: withAs, nRatings: rs.length, dsum: dsum, msum: msum };
        }""")
        r = dict(r); r.update(r2d)
        print('   +1경기 ratings:', r['nRatings'], '· goals', r['gl'], '· assists', r['as'], '·', r['withAs'], flush=True)
    print('   DF:', r['df'], flush=True)
    print('   MF:', r['mf'], flush=True)
    ck(r['nRatings'] >= 11, 'stats[결과] 평점 11명 이상', r['nRatings'])
    # 결과서 표기 — 도움이 있으면 'N도움' 줄이 보인다
    if r['as'] > 0:
        n_expected = ('%s도움' % r['withAs'][0].split(':')[1]) if r['withAs'] else None
        ck('도움' in body, 'stats[결과서] 선수 평점에 도움 표기', (r['withAs'], body.count('도움')))
        ck(bool(n_expected and n_expected in body), 'stats[결과서] 도움 수치 일치', n_expected)
    else:
        ck(True, 'stats[결과서] 3경기 모두 도움 0 — 표기 없음(정상)', r['as'])
    # 누적 — 수비수·미드필더의 클리어/인터셉트/태클/블록이 실제로 쌓였는지
    dsum, msum = r['dsum'], r['msum']
    ck(bool(r['df']), 'stats[수비수] 평점·기록 수집', r['df'][:2])
    # 한 경기에서 수비수 개인 기록이 0일 수는 있어도(공이 안 오는 경기), 수비진 전체로는 매 경기 쌓인다
    ck(dsum + msum > 0, 'stats[수비진] 클리어·인터셉트·태클·블록 누적 > 0 (DF %d · MF %d)' % (dsum, msum), dsum + msum)
    # 선수 상세 기록 표 — 수비수/미드필더에 골·도움 행이 보인다
    pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
    pg.wait_for_timeout(300)
    names = pg.evaluate("""() => {
      var S = DS.game.state(), out = { df: '', mf: '', dfPos: '', mfPos: '' };
      S.squad.forEach(function (p) {
        var g = DS.posGroup(p.pos);
        if (g === 'DF' && !out.df) { out.df = p.id; out.dfPos = p.pos; }
        if (g === 'MF' && !out.mf) { out.mf = p.id; out.mfPos = p.pos; }
      });
      return out;
    }""")
    for key, tag in [('df', '수비수'), ('mf', '미드필더')]:
        if not names[key]:
            ck(False, 'stats[%s] 스쿼드에 없음' % tag)
            continue
        ok = pg.evaluate("""(id) => { try { DS.game.qa.playerModal(id); return true; } catch (e) { return false; } }""", names[key])
        if not ok:
            pg.evaluate("""(id) => { try { var e = document.querySelector('[data-act="player"][data-id="'+id+'"]'); if (e) e.click(); } catch (e) {} }""", names[key])
        pg.wait_for_timeout(600)
        rec = pg.evaluate("() => { var e = document.querySelector('.pd-rec'); return e ? e.innerText : ''; }")
        if not rec:
            pg.evaluate("""() => { var e = document.querySelector('[data-act=\"tab\"][data-tab=\"squad\"]'); if (e) e.click(); }""")
            pg.wait_for_timeout(400)
            pg.evaluate("""(id) => { var e = document.querySelector('[data-act="starter"][data-id="'+id+'"]') || document.querySelector('[data-act="player"][data-id="'+id+'"]'); if (e) e.click(); }""", names[key])
            pg.wait_for_timeout(600)
            rec = pg.evaluate("() => { var e = document.querySelector('.pd-rec'); return e ? e.innerText : ''; }")
        rows = [x for x in rec.split('\n') if x.strip()]
        print('   %s(%s) 기록: %s' % (tag, names[key + 'Pos'], ' | '.join(rows)[:120]), flush=True)
        ck('골' in rec and '도움' in rec, 'stats[%s %s] 기록 표에 골·도움 행' % (tag, names[key + 'Pos']), rec[:60].replace('\n', ' '))
        if key == 'df':
            ck('클리어' in rec and '인터셉트' in rec and '태클/블록' in rec, 'stats[수비수] 클리어·인터셉트·태클/블록 행', '')
        else:
            ck('클리어' in rec and '인터셉트' in rec and '태클/블록' in rec, 'stats[미드필더] 클리어·인터셉트·태클/블록 행', '')
        pg.screenshot(path=os.path.join(SHOTS, 'v140b-9-record-%s-844x390.png' % key))
        pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
        pg.wait_for_timeout(250)
    # i18n — '1도움' 패턴
    tr = pg.evaluate("""() => {
      var out = {};
      ['en','ja','zh-TW','vi','es','pt'].forEach(function (k) { DS.I18N.setLang(k); out[k] = DS.I18N.translate('1도움'); });
      DS.I18N.setLang('ko');
      return out;
    }""")
    for k, v in tr.items():
        ck('도움' not in v and '1' in v, 'stats[i18n %s] 1도움 → %s' % (k, v), v)
    # 기록 표 행 라벨(수비수·미드필더 새 행 포함)도 6개 언어로
    labels = ['출전', '골', '도움', '유효슈팅', '키패스', '클리어', '인터셉트', '태클/블록', '무실점', '선방', '평균 평점']
    tr2 = pg.evaluate("""(ks) => {
      var out = {};
      ['en','ja','zh-TW','vi','es','pt'].forEach(function (k) {
        DS.I18N.setLang(k);
        out[k] = ks.map(function (s) { return DS.I18N.translate(s); });
      });
      DS.I18N.setLang('ko');
      return out;
    }""", labels)
    for k, v in tr2.items():
        bad = [labels[i] for i, x in enumerate(v) if re.search(r'[가-힣]', x or '')]
        ck(not bad, 'stats[i18n %s] 기록 행 라벨 11개 번역' % k, bad)


# ── [layout] ────────────────────────────────────────────
def check_layout(pg):
    print('\n== layout: 844×390 · 740×360 ==', flush=True)
    boot(pg)
    seed_youth(pg, 5000)
    pg.evaluate("() => { try { DS.game.renderAll(); } catch (e) {} }")
    clear_sec(pg)
    for tab in ['home', 'squad', 'club', 'shop', 'smatch']:
        tap(pg, '[data-act="tab"][data-tab="%s"]' % tab, 380)
        o = overflow(pg)
        ck(o['over'] == 0 and not o['bad'], 'layout[%s] 844×390 넘침 0' % tab, o)
    pg.set_viewport_size({'width': 740, 'height': 360})
    boot(pg, 740, 360)
    seed_youth(pg, 5000)
    open_youth(pg)
    clear_sec(pg)
    o = overflow(pg)
    ck(o['over'] == 0 and not o['bad'], 'layout[유소년] 740×360 넘침 0', o)
    b = pg.evaluate("() => { var e = document.querySelector('[data-act=\"youthcoach\"]'); return e ? e.innerText : ''; }")
    ck('500' in (b or ''), 'layout[유소년] 740×360 코칭 · 500', b)
    pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")


# ── [live] ──────────────────────────────────────────────
def check_live(pg):
    print('\n== live: md5 · 이름 · 코칭 ==', flush=True)
    files = ['index.html', 'sw.js', 'manifest.webmanifest', 'js/data.js', 'js/game.js', 'js/i18n/v140-en.js']
    for f in files:
        url = BASE + f.replace('index.html', 'index.html') + ('?x=1' if False else '')
        try:
            body = pg.evaluate("""async (u) => { var r = await fetch(u, { cache: 'no-store' }); return await r.text(); }""", url)
            h = hashlib.md5(body.encode('utf-8')).hexdigest()[:8]
            ck(h == md5(f), 'live[md5] %s %s' % (f, h), 'local ' + md5(f))
        except Exception as e:
            ck(False, 'live[md5] %s' % f, str(e)[:80])
    boot(pg)
    a = pg.evaluate("""(bad) => {
      var st = { mgr: DS.MANAGERS.map(function (m) { return m.name; }) };
      st.hit = st.mgr.filter(function (n) { return bad.indexOf(n) >= 0; });
      var stut = 0;
      for (var i = 0; i < 1500; i++) { var p = DS.makePlayer({ pos: 'CM', rarity: 'dong' }); if (p.name.length >= 3 && p.name.charAt(0) === p.name.charAt(1)) stut++; }
      st.stut = stut;
      st.title = document.title.slice(0, 40);
      return st;
    }""", BAD_NAMES)
    ck(a['hit'] == [], 'live[이름] 어색한 감독 0', a['hit'])
    ck(a['stut'] == 0, 'live[이름] 더듬는 이름 0', a['stut'])
    seed_youth(pg, 5000)
    open_youth(pg)
    btn = pg.evaluate("() => { var e = document.querySelector('[data-act=\"youthcoach\"]'); return e ? e.innerText : ''; }")
    ck('500' in btn, 'live[코칭] 코칭 · 500', btn)
    pg.screenshot(path=os.path.join(SHOTS, 'v140b-live-1-youth-500-844x390.png'))
    tap(pg, '[data-act="youthcoach"]', 700)
    L = pg.evaluate("""() => ({ money: DS.game.state().money, top: (document.querySelector('.tb-chip.gold') || {}).innerText.replace(/\\n/g, ' ').trim() })""")
    ck(L['money'] == 4500, 'live[코칭] S.money 4,500', L['money'])
    ck('4,500' in L['top'], 'live[코칭] 상단바 4,500', L['top'])
    pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
    pg.wait_for_timeout(300)
    # 라이브 창단식 감독 3택1
    r2 = pg.evaluate("""(bad) => {
      var x = DS.game.secretary.state();
      x.found = false; x.mgrPick = false; x.mgrCand = []; x.mgrSeen = [];
      DS.game.secretary.found.open();
      var inp = document.getElementById('fdw-name'); if (inp) { inp.value = '검수FC'; }
      var go = document.querySelector('#m-sec [data-act="fddone"]'); if (go) { go.click(); }
      return { opened: true };
    }""", BAD_NAMES)
    pg.wait_for_timeout(900)
    r2 = pg.evaluate("""(bad) => {
      var cards = Array.from(document.querySelectorAll('.fdm-card')).map(function (e) { var b = e.querySelector('.fdm-top b'); return b ? b.innerText : ''; });
      return { cards: cards, hits: cards.filter(function (n) { return bad.indexOf(n) >= 0; }) };
    }""", BAD_NAMES)
    ck(len(r2['cards']) == 3 and not r2['hits'], 'live[창단식] 감독 3택1 어색한 이름 0', r2['cards'])
    pg.screenshot(path=os.path.join(SHOTS, 'v140b-live-2-founding-844x390.png'))


def main():
    if not LIVE:
        os.chdir(REPO)
        h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=REPO)
        socketserver.TCPServer.allow_reuse_address = True
        srv = socketserver.TCPServer(('127.0.0.1', PORT), h)
        srv.RequestHandlerClass.log_message = lambda *a, **k: None
        threading.Thread(target=srv.serve_forever, daemon=True).start()
    sections = [('ver', check_ver), ('names', check_names), ('youth', check_youth),
                ('i18n', check_i18n), ('gift', check_gift), ('shop', check_shop),
                ('stats', check_stats), ('layout', check_layout)]
    if LIVE:
        sections = [('live', check_live)]
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(viewport={'width': 844, 'height': 390}, locale='ko-KR')
        hook(pg)
        for name, fn in sections:
            if ONLY and name not in ONLY.split(','):
                continue
            ERRS.clear()
            fn(pg)
            errs = [e for e in ERRS if '__DS_ERRS' not in e]
            ds = pg.evaluate("() => (window.__DS_ERRS || []).length")
            ck(not errs and ds == 0, '[%s] 콘솔·페이지 오류 0' % name, (errs[:2], ds))
        b.close()
    ok = sum(1 for _, v, _ in RES if v)
    print('\n결과 %d/%d PASS' % (ok, len(RES)), flush=True)
    for n, v, d in RES:
        if not v:
            print('  FAIL', n, d, flush=True)
    sys.exit(0 if ok == len(RES) else 1)


if __name__ == '__main__':
    main()
