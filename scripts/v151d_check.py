#!/usr/bin/env python3
"""v151d 검수 — 844×390 실제 버튼 클릭.

  A ver   — index b=178 · sw CACHE dot-soccer-v151d · 프리캐시 b=178 · v151d 사전 6종 · 코드 표식
  B team  — 마이팀: ① 초보 힌트가 스크롤 칸 **밖**(오른쪽 열 하단)에서 잘리지 않고 다 보인다
             ② 패널이 넘칠 때 스크롤 표시(스크롤바 폭 > 0)가 보인다
             ③ 모드 힌트(세부 포지션 · 핵심 전력)와 포메이션/전력 알약이 겹치지 않는다(대형 3종 + 긴 문자열 스트레스)
  C rel   — 선수 방출 시트(18행): 끝까지 스크롤하면 마지막 행이 하단 바에 가리지 않는다 + '▾ 목록 스크롤' 안내
  D nat   — 창단 국가 16개국이 844×390 에서 한눈에(카드 16장 전부 그리드·뷰포트 안)
  E rep   — 실제 경기(관리자 스킵) 결과서: '폼 급상승'은 결과서 안 한 줄 배지 · 토스트가 '득점' 제목을 덮지 않는다
  F shop  — 오픈 선물(⭐) 보유 시 이적시장 칩 '17+1⭐/18' — 총원(마이팀 18명)과 같은 숫자로 읽힌다
  G form  — 포메이션만 바꿔도 제 포지션/좌우가 맞게 재배치(CB가 윙으로 밀리지 않는다)
  H guard — 콘솔/페이지 오류 0

  python3 scripts/v151d_check.py
  DS_ONLY=ver,team scripts/v151d_check.py
  DS_LIVE=1 scripts/v151d_check.py
"""
import os, re, sys, json, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9525'))
VER = os.environ.get('VER', '151&b=178')
OUT = os.environ.get('OUT', '/workspace/downloads/v151d')
LIVE = os.environ.get('DS_LIVE', '') == '1'
ONLY = [s for s in os.environ.get('DS_ONLY', '').split(',') if s]
SAVEF = os.path.join(REPO, 'v151d-save.json')
os.makedirs(OUT, exist_ok=True)
RES, ERRS = [], []
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
PFX = 'live-' if LIVE else ''
KEY = 'dot-soccer-v3-save'


def want(sec):
    return (not ONLY) or (sec in ONLY)


def ck(ok, name, detail=''):
    RES.append((name, bool(ok), str(detail)))
    print(('PASS ' if ok else 'FAIL ') + name + (('  [' + str(detail)[:300] + ']') if detail != '' else ''), flush=True)


def saf(t):
    return str(t).encode('utf-8', 'replace').decode('utf-8')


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


def hud(pg):
    return saf(pg.evaluate("() => (document.body.innerText || '').replace(/\\s+/g, ' ')"))


def shot(pg, name):
    p = os.path.join(OUT, PFX + name + '.png')
    pg.screenshot(path=p)
    return p


def click_sel(pg, sel):
    return pg.evaluate("""(sel) => {
      const b = document.querySelector(sel);
      if (!b || !b.getClientRects().length || b.disabled) { return 'missing'; }
      const r = b.getBoundingClientRect();
      const el = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
      if (!el || !(el === b || b.contains(el))) { return 'covered:' + (el ? (el.className || el.tagName) : 'none'); }
      b.click(); return 'ok'; }""", sel)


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


def close_overlays(pg, n=10):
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
            pg.wait_for_timeout(450)
            continue
        if 'm-sec' in st:
            r = click_sel(pg, '[data-act="secclose"]')
            if r != 'ok':
                click_text(pg, ['이 감독님과 시작', '확인', '닫기', '나중에'])
            pg.wait_for_timeout(550)
            continue
        if 'modal' in st:
            click_sel(pg, '#modal [data-act="closemodal"]')
            pg.wait_for_timeout(450)
            continue
        if 'splash' in st:
            pg.evaluate("() => { const b = document.getElementById('title-start'); if (b) b.click(); }")
            pg.wait_for_timeout(700)
    return False


def seed_js(save, lang='ko'):
    return """(() => { try {
      const o = %s; localStorage.clear();
      Object.keys(o).forEach(function (k) { localStorage.setItem(k, o[k]); });
      localStorage.setItem('dot-soccer-lang', '%s');
    } catch (e) {} })()""" % (save, lang)


def to_lobby(pg, vtag, manual=False):
    """새 설치 → 타이틀 [게임 시작] → 국가 → 창단식 → 드래프트 → 로비."""
    pg.goto(BASE + 'index.html?v=%s' % VER, wait_until='load')
    pg.wait_for_timeout(1200)
    pg.evaluate("() => { localStorage.clear(); localStorage.setItem('dot-soccer-lang','ko'); }")
    pg.goto(BASE + 'index.html?v=%s' % VER, wait_until='load')
    pg.wait_for_timeout(2800)
    shot(pg, vtag + '-00-title')
    pg.evaluate("() => { const b = document.getElementById('title-start'); if (b) b.click(); }")
    pg.wait_for_timeout(1800)
    return 'ok'


def open_save(pg, vtag='v151d'):
    txt = open(SAVEF, encoding='utf-8').read()
    pg.add_init_script(seed_js(txt))
    pg.goto(BASE + 'index.html?v=%s' % VER, wait_until='load')
    pg.wait_for_timeout(2700)
    close_overlays(pg)
    pg.wait_for_timeout(500)


# ═══════════════════════════════════════════════════════════════════
def sec_ver():
    idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    mf = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
    game = open(os.path.join(REPO, 'js/game.js'), encoding='utf-8').read()
    css = open(os.path.join(REPO, 'css/style.css'), encoding='utf-8').read()
    v114 = open(os.path.join(REPO, 'css/v114.css'), encoding='utf-8').read()

    ck('v=151&b=178' in idx and 'v=151&b=177' not in idx, 'index.html 빌드 b=178', idx.count('v=151&b=178'))
    ck("dot-soccer-v151d-20261212-1" in sw, 'sw.js 캐시 v151d', (re.search(r"CACHE = '([^']+)'", sw) or [None, ''])[1])
    ck('v=151&b=178' in sw and 'v=151&b=177' not in sw, 'sw 프리캐시 b=178', sw.count('v=151&b=178'))
    ck('v=151&b=178' in mf, 'manifest b=178', '')
    langs = ('en', 'ja', 'zhtw', 'vi', 'es', 'pt')
    ck(all(('js/i18n/v151d-%s.js' % k) in idx for k in langs), 'index.html — v151d 사전 6종 로드', idx.count('v151d-'))
    ck(all(('js/i18n/v151d-%s.js' % k) in sw for k in langs), 'sw.js — v151d 사전 프리캐시', sw.count('v151d-'))
    ck(all(os.path.exists(os.path.join(REPO, 'js/i18n/v151d-%s.js' % k)) for k in langs), 'v151d 사전 파일 6개 존재', '')
    # ① 힌트는 스크롤 칸 밖
    ip = game.find("sq-pane-body\" data-pane=")
    hp = game.find("hintBarHTML('squad'")
    ck(ip > 0 and hp > ip and game.count("hintBarHTML('squad'") == 1, 'game.js — 힌트가 .sq-pane-body 밖(오른쪽 열 하단)',
       (ip, hp))
    ck("#screen-squad .sq-right > .co-hint { flex: 0 0 auto" in v114, 'v114.css — 힌트 고정 규칙', '')
    ck('.sq-pane-body::-webkit-scrollbar { width: 4px; }' in v114 and 'scrollbar-width: thin' not in v114,
       'v114.css — 패널 스크롤바(고전형 4px · 오버레이 아님)', '')
    # ② 헤더 겹침 방지
    ck('flex-wrap: wrap' in css and '.sq-mode .modehint' in css and 'text-overflow: ellipsis' in css,
       'style.css — 모드 힌트 줄바꿈·말줄임', '')
    ck('.sq-org { margin-left: auto' in css and 'flex: 0 0 auto; max-width: 100%' in css, 'style.css — 알약 고정 폭', '')
    # ③ 방출 시트
    ck('#modal .sheet.sf-sheet .sf-foot {' in css and 'position: static' in css, 'style.css — 방출 하단 바 고정 해제', '')
    ck('padding-bottom: 10px' in css and 'sf-list::-webkit-scrollbar' in css, 'style.css — 방출 목록 여백·스크롤바', '')
    ck('.sf-scroll' in css and 'scrollable .sf-scroll' in css, 'style.css — 목록 스크롤 안내', '')
    ck('sfMarkScroll' in game, 'game.js — 목록 넘칠 때 안내 켬', '')
    # ④ 창단 국가
    ck('v151d ④' in css and '.fdc-l { display: none; }' in css, 'style.css — 낮은 가로에서 16개국 한눈에', '')
    # ⑤ 결과서 폼 배지
    ck('.rs-formnote' in css, 'style.css — 결과서 폼 배지 스타일', '')
    ck('formNote' in game and "toast('🔥 ' + topD.name" not in game, 'game.js — 폼 급상승 토스트 제거', '')
    ck("r.formNote ? '<div class=\"rs-formnote\">" in game, 'game.js — 결과서 안 한 줄 배지', '')
    # ⑥ 이적시장 칩 · 포메이션
    ck("선수단 {n}+{k}⭐/18" in game, 'game.js — 이적시장 칩 17+1⭐/18 표기', '')
    ck('function promoteSlotFits(' in game and 'function posSideOf(' in game, 'game.js — 포메이션 재배치·좌우 보정', '')
    for k in langs:
        d = open(os.path.join(REPO, 'js/i18n/v151d-%s.js' % k), encoding='utf-8').read()
        ck('선수단 {n}+{k}⭐/18' in d, 'v151d 사전 — %s 칩 문구' % k, d.count('⭐'))
        ck('슬럼프를 이겨냈습니다!' in d, 'v151d 사전 — %s 부활 각성 문구' % k, '')
    ck(all(('T(r.formNote.what)' in game) for _ in [0]), 'game.js — 결과서 폼 배지 문구가 번역을 탄다', '')


# ═══════════════════════════════════════════════════════════════════
TEAM_JS = """() => {
  const q = s => document.querySelector(s), R = e => { if (!e) { return null; } const r = e.getBoundingClientRect();
    return { x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height),
      r: Math.round(r.right), b: Math.round(r.bottom) }; };
  const hint = q('#screen-squad .co-hint'), pane = q('#screen-squad .sq-pane-body'), aside = q('#screen-squad .sq-right');
  const mh = q('#screen-squad .modehint'), org = q('#screen-squad .sq-org');
  const out = { vw: innerWidth, vh: innerHeight, hint: R(hint), pane: R(pane), aside: R(aside),
    modehint: R(mh), org: R(org),
    hintParent: hint ? (hint.parentNode.className || '') : null,
    hintInPane: !!(hint && pane && pane.contains(hint)),
    hintTxt: hint ? (hint.innerText || '').replace(/\\s+/g, ' ') : null,
    paneScroll: pane ? { sh: pane.scrollHeight, ch: pane.clientHeight, sb: pane.offsetWidth - pane.clientWidth } : null,
    overlap: (mh && org) ? (function () { const a = mh.getBoundingClientRect(), b = org.getBoundingClientRect();
      return { gap: Math.round(b.left - a.right), hit: !(a.right <= b.left || b.right <= a.left || a.bottom <= b.top || b.bottom <= a.top) }; })() : null };
  if (hint) {
    const el = document.elementFromPoint(hint.getBoundingClientRect().left + 8, hint.getBoundingClientRect().top + 8);
    out.hintHit = el ? (el.className || el.tagName) : 'none';
    out.hintX = q('#screen-squad .co-hint .co-x') ? R(q('#screen-squad .co-hint .co-x')) : null;
  }
  return out; }"""


def sec_team():
    ERRS.clear()
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        hook(pg)
        open_save(pg)
        click_text(pg, ['마이팀'])
        pg.wait_for_timeout(1100)
        shot(pg, 'v151d-01-myteam')
        m = pg.evaluate(TEAM_JS)
        print('  team:', saf(json.dumps(m, ensure_ascii=False))[:560], flush=True)
        # ① 힌트 완전 가시
        ck(m['hintInPane'] is False, '① 힌트가 스크롤 칸(.sq-pane-body) 밖에 있다', m['hintParent'])
        ck(m['hint'] and m['hint']['y'] >= 0 and m['hint']['b'] <= m['vh'], '① 힌트가 뷰포트 안(잘림 0)',
           (m['hint'], m['vh']))
        ck(m['aside'] and m['hint'] and m['hint']['b'] <= m['aside']['b'] + 1, '① 힌트가 오른쪽 열 안',
           (m['hint'], m['aside']))
        ck(m['hintX'] and m['hintX']['w'] >= 10, '① 힌트 [✕] 버튼 자리 있음', m['hintX'])
        # 힌트 전체가 다른 요소에 가리지 않는지(가운데 점)
        covered = pg.evaluate("""() => { const h = document.querySelector('#screen-squad .co-hint');
          if (!h) { return 'none'; }
          const r = h.getBoundingClientRect();
          const pts = [[0.5, 0.5], [0.15, 0.5], [0.85, 0.5]];
          for (const p of pts) { const el = document.elementFromPoint(r.left + r.width * p[0], r.top + r.height * p[1]);
            if (!el || !(el === h || h.contains(el))) { return 'covered:' + (el ? el.className : 'none'); } }
          return 'ok'; }""")
        ck(covered == 'ok', '① 힌트 위에 덮는 요소 0', covered)
        # ② 패널 스크롤 표시 — 넘칠 때 아래쪽 페이드(.can-scroll) 또는 스크롤바
        ps = m['paneScroll']
        paneCan = pg.evaluate("""() => { const p = document.querySelector('#screen-squad .sq-pane-body');
          if (!p) { return null; }
          const cs = getComputedStyle(p);
          return { can: p.classList.contains('can-scroll'), mask: (cs.maskImage || cs.webkitMaskImage || 'none').slice(0, 24),
            over: p.scrollHeight > p.clientHeight + 1, sb: p.offsetWidth - p.clientWidth }; }""")
        ck(ps and (not paneCan['over'] or paneCan['can'] or paneCan['sb'] >= 2),
           '② 패널이 넘칠 때 스크롤 표시(페이드 또는 스크롤바)', paneCan)
        # 넘치는 패널(전술·지시)도 확인
        click_sel(pg, '[data-act="sqpane"][data-k="tac"]')
        pg.wait_for_timeout(500)
        paneCan2 = pg.evaluate("""() => { const p = document.querySelector('#screen-squad .sq-pane-body');
          return { can: p.classList.contains('can-scroll'), over: p.scrollHeight > p.clientHeight + 1, sb: p.offsetWidth - p.clientWidth }; }""")
        ck((not paneCan2['over']) or paneCan2['can'] or paneCan2['sb'] >= 2,
           '② 전술·지시 칸(넘침)도 스크롤 표시', paneCan2)
        click_sel(pg, '[data-act="sqpane"][data-k="form"]')
        pg.wait_for_timeout(400)
        # ③ 헤더 겹침 0 (대형 3종 실제 클릭)
        bad = []
        cards = pg.evaluate("() => Array.from(document.querySelectorAll('.fcard')).map(b => b.getAttribute('data-f'))")
        for f in cards:
            click_sel(pg, '.fcard[data-f="%s"]' % f)
            pg.wait_for_timeout(650)
            o = pg.evaluate(TEAM_JS)['overlap']
            print('    header', f, o, flush=True)
            if not o or o['hit'] or o['gap'] < 2:
                bad.append((f, o))
        ck(len(bad) == 0, '③ 모드 힌트 · 포메이션 알약 겹침 0 (대형 %d종)' % len(cards), bad)
        # 긴 문자열 스트레스 — 알약이 길어져도 힌트를 덮지 않는다
        st = pg.evaluate("""() => { const org = document.querySelector('#screen-squad .sq-org');
          const save = org.textContent;
          org.textContent = '4-1-4-1 · 조직력 100 · 전력 1,024 (감독 보너스 +19)';
          const a = document.querySelector('#screen-squad .modehint').getBoundingClientRect();
          const b = org.getBoundingClientRect();
          const hit = !(a.right <= b.left || b.right <= a.left || a.bottom <= b.top || b.bottom <= a.top);
          const inLeft = b.right <= document.querySelector('#screen-squad .sq-left').getBoundingClientRect().right + 1;
          org.textContent = save;
          return { hit: hit, inLeft: inLeft, left: Math.round(b.left), right: Math.round(b.right) }; }""")
        ck(st['hit'] is False, '③ 알약이 길어져도 겹침 0(줄바꿈)', st)
        ck(ERRS == [], 'C 콘솔·페이지 오류 0', ERRS[:2])
        br.close()


# ═══════════════════════════════════════════════════════════════════
def sec_rel():
    ERRS.clear()
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        hook(pg)
        open_save(pg)
        click_text(pg, ['마이팀'])
        pg.wait_for_timeout(900)
        r = click_sel(pg, '[data-act="releaselist"]')
        pg.wait_for_timeout(800)
        ck(r == 'ok', '선수 방출 시트 열림', r)
        shot(pg, 'v151d-02-release-top')
        info = pg.evaluate("""() => {
          const sh = document.querySelector('#modal .sheet'), list = document.querySelector('#modal .sf-list');
          const foot = document.querySelector('#modal .sf-foot'), rows = Array.from(document.querySelectorAll('#modal .sf-row'));
          const R = e => { const r = e.getBoundingClientRect(); return [Math.round(r.top), Math.round(r.bottom)]; };
          list.scrollTop = list.scrollHeight;
          const last = rows[rows.length - 1].getBoundingClientRect(), f = foot.getBoundingClientRect();
          return { rows: rows.length, list: R(list), foot: R(foot), last: [Math.round(last.top), Math.round(last.bottom)],
            hidden: Math.round(Math.max(0, last.bottom - f.top)), vh: innerHeight,
            sb: list.offsetWidth - list.clientWidth, cls: String(sh.className),
            hint: (function () { const h = sh.querySelector('.sf-scroll'); if (!h) { return null; }
              return { d: getComputedStyle(h).display, t: (h.innerText || '') }; })(),
            footBottom: Math.round(f.bottom), sheetBottom: Math.round(sh.getBoundingClientRect().bottom) }; }""")
        print('  rel:', saf(json.dumps(info, ensure_ascii=False)), flush=True)
        shot(pg, 'v151d-03-release-bottom')
        ck(info['rows'] >= 18, '18행 목록', info['rows'])
        ck(info['hidden'] == 0, '끝까지 스크롤하면 마지막 행이 하단 바에 가리지 않는다', info)
        ck(info['last'][1] <= info['vh'], '마지막 행이 뷰포트 안', info['last'])
        ck(info['hint'] and info['hint']['d'] != 'none', "'▾ 목록 스크롤' 안내가 보인다", info['hint'])
        # 안드로이드 WebView·리눅스 크로미움은 오버레이 스크롤바라 폭이 0으로 잡힌다 →
        # '스크롤된다는 표시(문구 또는 스크롤바)'가 보이는지로 판정한다.
        ck(info['sb'] >= 2 or (info['hint'] and info['hint']['d'] != 'none'),
           '목록을 넘길 수 있다는 표시가 보인다(스크롤바 또는 ▾ 안내)', (info['sb'], info['hint']))
        ck(info['footBottom'] <= info['sheetBottom'] + 1, '하단 바가 시트 밖으로 넘치지 않는다', info)
        # 확인 모달(방출 확정 버튼)도 잘리지 않는지 — 목록을 맨 위로 되돌린 뒤 첫 행 [방출] 실제 클릭
        pg.evaluate("() => { const l = document.querySelector('#modal .sf-list'); if (l) { l.scrollTop = 0; } }")
        pg.wait_for_timeout(300)
        ask = click_sel(pg, '#modal .sf-row [data-act="releaseask"]')
        ck(ask == 'ok', '방출 목록 첫 행 [방출] 실제 클릭', ask)
        pg.wait_for_timeout(700)
        a = pg.evaluate("""() => { const b = document.querySelector('#modal [data-act="releaseok"]');
          const body = document.querySelector('#modal .sheet-body');
          if (!b) { return null; }
          const r = b.getBoundingClientRect();
          return { bottom: Math.round(r.bottom), vh: innerHeight, sh: body.scrollHeight, ch: body.clientHeight }; }""")
        ck(a and a['bottom'] <= a['vh'], '방출 확인 [방출 확정] 버튼이 화면 안', a)
        ck(ERRS == [], 'C 콘솔·페이지 오류 0', ERRS[:2])
        br.close()


# ═══════════════════════════════════════════════════════════════════
def sec_nat():
    ERRS.clear()
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        hook(pg)
        pg.goto(BASE + 'index.html?v=%s' % VER, wait_until='load')
        pg.wait_for_timeout(900)
        pg.evaluate("() => { localStorage.clear(); localStorage.setItem('dot-soccer-lang','ko'); }")
        pg.goto(BASE + 'index.html?v=%s' % VER, wait_until='load')
        pg.wait_for_timeout(2800)
        pg.evaluate("() => { const b = document.getElementById('title-start'); if (b) b.click(); }")
        pg.wait_for_timeout(1800)
        shot(pg, 'v151d-04-countries')
        info = pg.evaluate("""() => {
          const g = document.querySelector('#m-sec .fdc-grid');
          const cards = Array.from(document.querySelectorAll('#m-sec .fdc-card'));
          const gr = g ? g.getBoundingClientRect() : null;
          const out = { n: cards.length, vh: innerHeight, grid: gr ? [Math.round(gr.top), Math.round(gr.bottom)] : null,
            hidden: [], names: [] };
          cards.forEach(function (c) {
            const r = c.getBoundingClientRect();
            const nm = (c.querySelector('.fdc-n') || {}).innerText || '';
            out.names.push(nm);
            if (!gr || r.top < gr.top - 1 || r.bottom > gr.bottom + 1 || r.bottom > innerHeight) {
              out.hidden.push([nm, Math.round(r.top), Math.round(r.bottom)]);
            }
          });
          return out; }""")
        print('  nat:', saf(json.dumps(info, ensure_ascii=False)), flush=True)
        ck(info['n'] == 16, '창단 국가 16개', info['n'])
        ck(len(info['hidden']) == 0, '16개국 모두 한눈에(그리드·뷰포트 안, 잘림 0)', info['hidden'])
        names = ' '.join(info['names'])
        ck(all(x in names for x in ['프랑스', '독일', '이탈리아', '네덜란드']), '프랑스·독일·이탈리아·네덜란드 모두 보인다', names[:80])
        # 실제 클릭으로 네덜란드 선택 → 다음 단계로 넘어간다
        r = click_sel(pg, 'button[data-act="fdcountry"][data-c="NL"]')
        pg.wait_for_timeout(1400)
        ck(r == 'ok', '네덜란드 카드 실제 클릭', r)
        ck(ERRS == [], 'D 콘솔·페이지 오류 0', ERRS[:2])
        br.close()


# ═══════════════════════════════════════════════════════════════════
def sec_rep():
    ERRS.clear()
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        hook(pg)
        open_save(pg)
        adm = pg.evaluate("() => { DS.game.admin.set(true); return DS.game.admin.on(); }")
        ck(adm is True, '관리자 모드 ON(검수용 경기 스킵)', adm)
        pg.evaluate("() => DS.game.admin.skip()")
        got = False
        for _ in range(60):
            pg.wait_for_timeout(600)
            if pg.evaluate("""() => { const m = document.getElementById('modal'); return !!(m && m.getAttribute('data-report') === '1'); }"""):
                got = True
                break
            click_text(pg, ['계속하기', '계속', '확인', '건너뛰기'])
        ck(got, '실제 경기 → 결과서 열림', pg.evaluate("() => document.body.className"))
        pg.wait_for_timeout(900)
        shot(pg, 'v151d-05-report')
        info = pg.evaluate("""() => {
          const m = document.getElementById('modal'), toast = document.getElementById('toast');
          const note = m.querySelector('.rs-formnote');
          const R = e => { if (!e) { return null; } const r = e.getBoundingClientRect();
            return { x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height),
              r: Math.round(r.right), b: Math.round(r.bottom) }; };
          const dot = Array.from(m.querySelectorAll('*')).filter(e => e.children.length === 0 && (e.innerText || '').trim() === '득점')[0];
          const dr = dot ? dot.getBoundingClientRect() : null;
          let hitNote = null;
          if (note && dr) { const nr = note.getBoundingClientRect();
            hitNote = !(nr.right <= dr.left || nr.left >= dr.right || nr.bottom <= dr.top || nr.top >= dr.bottom); }
          const at = dr ? document.elementFromPoint(dr.left + dr.width / 2, dr.top + dr.height / 2) : null;
          return { note: note ? (note.innerText || '').replace(/\\s+/g, ' ') : null, noteRect: R(note),
            dot: R(dot), hitNote: hitNote,
            dotAt: at ? (at.className || at.tagName) : 'none',
            dotCovered: dr ? !(at && (at === dot || dot.contains(at) || at.closest('.band'))) : null,
            toastOn: toast ? String(toast.className).indexOf('on') >= 0 : false,
            toastTxt: toast ? (toast.innerText || '').slice(0, 60) : '',
            modalText: (m.innerText || '').replace(/\\s+/g, ' ').slice(0, 120) }; }""")
        print('  rep:', saf(json.dumps(info, ensure_ascii=False))[:520], flush=True)
        ck(info['toastOn'] is False, "결과서 위에 토스트(폼 급상승)가 뜨지 않는다", info['toastTxt'])
        ck('폼 급상승' not in info['toastTxt'], '토스트 문구에 폼 급상승 없음', info['toastTxt'])
        if info['note']:
            ck('폼 급상승' in info['note'] or '부활' in info['note'], '결과서 안 폼 배지 표시', info['note'])
            ck(info['hitNote'] is False, "'득점' 제목과 폼 배지가 겹치지 않는다", (info['noteRect'], info['dot']))
        else:
            ck(True, '이번 경기는 폼 급상승 없음(배지 미표시 — 구조 확인은 A에서)', '')
        ck(info['dotCovered'] is False, "'득점' 제목을 덮는 요소 0", info['dotAt'])
        ck(ERRS == [], 'E 콘솔·페이지 오류 0', ERRS[:2])
        br.close()


# ═══════════════════════════════════════════════════════════════════
def sec_shop():
    ERRS.clear()
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        hook(pg)
        open_save(pg)
        click_text(pg, ['마이팀'])
        pg.wait_for_timeout(900)
        # 우편함 → 오픈 선물 [받기]
        o = click_sel(pg, '#topbar .tb-mail')
        pg.wait_for_timeout(700)
        c = click_sel(pg, '.mb-claim[data-id="open-gift"]')
        pg.wait_for_timeout(1000)
        ck(o == 'ok' and c == 'ok', '우편함 → 오픈 선물 [받기] 실제 클릭', (o, c))
        pick = click_sel(pg, '.v135-card')
        pg.wait_for_timeout(400)
        conf = click_sel(pg, '.v135-claim')
        pg.wait_for_timeout(900)
        ck(pick == 'ok' and conf == 'ok', '후보 카드 → [영입 확정]', (pick, conf))
        rel = click_sel(pg, '[data-act="releasefor"]')
        pg.wait_for_timeout(1400)
        ck(rel == 'ok', '18/18 방출 시트에서 [방출] 실제 클릭', rel)
        st = pg.evaluate("""() => { const S = DS.game.state();
          return { squad: S.squad.length, special: S.squad.filter(p => p && p.openLegend).length,
            cap: DS.game.qa.squadCap(), modal: !!(document.getElementById('modal') && String(document.getElementById('modal').className).indexOf('on') >= 0) }; }""")
        print('  gift:', saf(json.dumps(st, ensure_ascii=False)), flush=True)
        ck(st['special'] == 1 and st['squad'] == 18, '오픈 선물(⭐) 1명 + 총원 18명', st)
        close_overlays(pg)
        pg.wait_for_timeout(500)
        # 이적시장 탭 → 상단 칩
        click_text(pg, ['이적시장'])
        pg.wait_for_timeout(1100)
        shot(pg, 'v151d-06-shop-chip')
        chip = pg.evaluate("""() => { const cs = Array.from(document.querySelectorAll('.cp-chip')).map(e => (e.innerText || '').replace(/\\s+/g, ' '));
          const t = cs.filter(x => x.indexOf('선수단') >= 0)[0] || null;
          const S = DS.game.state();
          return { chips: cs, chip: t, squad: S.squad.length, special: S.squad.filter(p => p && p.openLegend).length }; }""")
        print('  chip:', saf(json.dumps(chip, ensure_ascii=False)), flush=True)
        m = re.search(r'(\d+)\+(\d+)⭐/18', chip['chip'] or '')
        ck(bool(m), '이적시장 칩이 N+K⭐/18 형식', chip['chip'])
        if m:
            ck(int(m.group(1)) + int(m.group(2)) == chip['squad'], '칩의 합(일반+특별)이 총원과 같다(마이팀과 일치)',
               (m.group(1), m.group(2), chip['squad']))
        ck('⭐' in (chip['chip'] or ''), '특별 자리 ⭐ 표시 유지', chip['chip'])
        ck(ERRS == [], 'F 콘솔·페이지 오류 0', ERRS[:2])
        br.close()


# ═══════════════════════════════════════════════════════════════════
FORM_JS = """() => {
  const S = DS.game.state();
  const F = DS.FORMATIONS[S.formation];
  const map = {}; S.squad.forEach(p => map[p.id] = p);
  const posGroup = DS.posGroup;
  const side = p => (p === 'LB' || p === 'LWB' || p === 'LWF') ? 'L' : ((p === 'RB' || p === 'RWB' || p === 'RWF') ? 'R' : '');
  const rows = F.slots.map((s, i) => { const p = map[S.lineup[i]]; return { slot: s.pos, pos: p ? p.pos : null, name: p ? p.name : null }; });
  const bad = rows.filter(r => !r.pos || (r.pos !== r.slot && posGroup(r.pos) !== posGroup(r.slot)));
  const wing = rows.filter(r => (r.slot === 'LWB' || r.slot === 'RWB') && r.pos && side(r.pos) && side(r.pos) !== side(r.slot));
  const cbBad = rows.filter(r => r.slot === 'CB' && r.pos && r.pos !== 'CB');
  const bench = (S.bench || []).map(id => map[id] ? map[id].pos : null);
  return { form: S.formation, rows: rows, bad: bad, wing: wing, cbBad: cbBad, bench: bench }; }"""


def sec_form():
    ERRS.clear()
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        hook(pg)
        open_save(pg)
        click_text(pg, ['마이팀'])
        pg.wait_for_timeout(900)
        cards = pg.evaluate("() => Array.from(document.querySelectorAll('.fcard')).map(b => b.getAttribute('data-f'))")
        for f in cards:
            click_sel(pg, '.fcard[data-f="%s"]' % f)
            pg.wait_for_timeout(800)
            d = pg.evaluate(FORM_JS)
            print('  form', f, saf(json.dumps(d, ensure_ascii=False))[:330], flush=True)
            ck(len(d['bad']) == 0, '포메이션 %s — 모든 슬롯이 제 포지션/포지션군' % f,
               [(r['slot'], r['pos']) for r in d['bad']])
            ck(len(d['cbBad']) == 0, '포메이션 %s — CB 자리에 CB가 선다(윙 밀림 0)' % f,
               [(r['slot'], r['pos'], r['name']) for r in d['cbBad']])
            ck(len(d['wing']) == 0, '포메이션 %s — 좌우 윙백에 반대쪽 발 선수 없음' % f,
               [(r['slot'], r['pos']) for r in d['wing']])
        shot(pg, 'v151d-07-formation')
        ck(ERRS == [], 'G 콘솔·페이지 오류 0', ERRS[:2])
        br.close()


def main():
    if want('ver'):
        print('── A. 버전·코드', flush=True)
        sec_ver()
    if want('team'):
        print('── B. 마이팀 (힌트·헤더)', flush=True)
        sec_team()
    if want('rel'):
        print('── C. 방출 시트', flush=True)
        sec_rel()
    if want('nat'):
        print('── D. 창단 국가', flush=True)
        sec_nat()
    if want('rep'):
        print('── E. 결과서 폼 배지', flush=True)
        sec_rep()
    if want('shop'):
        print('── F. 이적시장 칩', flush=True)
        sec_shop()
    if want('form'):
        print('── G. 포메이션 재배치', flush=True)
        sec_form()
    p = sum(1 for r in RES if r[1])
    f = len(RES) - p
    print('\n%d/%d PASS' % (p, len(RES)), ('· FAIL %d' % f) if f else '', flush=True)
    if f:
        for r in RES:
            if not r[1]:
                print('  FAIL:', r[0], '|', r[2][:200], flush=True)
    return 0 if f == 0 else 1


sys.exit(main())
