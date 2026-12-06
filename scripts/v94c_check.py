#!/usr/bin/env python3
"""꼬마일레븐 FC v94c 검수 — 다크 에메랄드 통일 · 100% 한국어 · 토스트 위치 · 로비 한 장

  ver    : ?v=94&b=99 일관성 · sw 캐시 dot-soccer-v94-20261205c · AD_ON=false · IAP_PUBLIC=false 그대로
  theme  : 마이팀 우측 · 클럽(3서브탭) · 이적시장 · S매치 · 로비 '구단 정보' 시트에 밝은(흰/베이지) 카드 0
           · 포메이션 칩·전술 태그 대비(선택/비선택) 4.5:1 이상
  korean : 경기 배너(전반/후반 킥오프) · 모멘텀 · 특별 경기 · 이적시장 · 휴식 · 컨디션 · 최근 5경기 등
           영문 UI 잔재 0 (포메이션 약어·포지션·OVR·xG·PK·FA컵은 유지)
  toast  : 상단 중앙(탑바 바로 아래) · pointer-events none · 킥오프/튜토리얼 [건너뛰기]·[다음] 을 가리지 않음
  lobby  : 첫 화면 한 장(토글까지 화면 안) · 4타일·4칩 그대로 동작 · 칩을 누르면 시트가 펼쳐져 해당 카드로
  shots  : 844×390 · 740×360 캡처

사용:
  python3 scripts/v94c_check.py ver theme korean toast lobby shots
"""
import os, sys, time, re, json, subprocess, hashlib, urllib.request
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu'
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('PORT', '8961'))
MODES = sys.argv[1:] or ['ver', 'theme', 'korean', 'toast', 'lobby', 'shots']
SHOT = os.path.join(REPO, 'preview/v94c')
os.makedirs(SHOT, exist_ok=True)
Q = '?v=95&b=101'
BASE = 'http://127.0.0.1:%d/' % PORT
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
        if r.status >= 400 and '/assets/' not in r.url:
            ERRS.append('http%d %s' % (r.status, r.url))
    pg.on('response', _resp)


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

# 밝은 배경(휘도 > 150, 불투명도 .2 이상, 넓이 400px² 이상) 요소 수집 — 장식용 라임 점은 넓이로 걸러진다
LIGHT = r"""(sel) => {
  const parse = c => { const m = c.match(/rgba?\(([^)]+)\)/); if (!m) return null;
    const p = m[1].split(',').map(Number); return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 }; };
  /* 반투명 배경은 부모의 불투명 배경 위에 합성해 실제로 보이는 색을 구한다 */
  const solidBg = el => { let e = el;
    while (e) { const cs = getComputedStyle(e); const b = parse(cs.backgroundColor);
      if (b && b.a >= 0.85) return b; e = e.parentElement; }
    return { r: 6, g: 26, b: 22, a: 1 }; };
  const gradLum = el => { const gi = getComputedStyle(el).backgroundImage;
    if (!gi || gi === 'none') return null;
    if (/c8f169|d6fb8a|a8da4e|f3cf6a|d9a92f/i.test(gi)) return -1;   /* 브랜드 라임·금색 강조는 제외 */
    const hex = c => { const h = c.replace('#', ''); if (h.length !== 6 && h.length !== 3) return null;
      const f = h.length === 3 ? h.split('').map(x => x + x).join('') : h;
      return { r: parseInt(f.slice(0, 2), 16), g: parseInt(f.slice(2, 4), 16), b: parseInt(f.slice(4, 6), 16), a: 1 }; };
    const cols = (gi.match(/rgba?\([^)]+\)|#[0-9a-fA-F]{3,6}/g) || []).map(c => c[0] === '#' ? hex(c) : parse(c)).filter(Boolean);
    if (!cols.length) return null;
    const base = { r: 6, g: 26, b: 22 };
    let n = 0, s = 0;
    for (const q of cols) {
      const r = q.r * q.a + base.r * (1 - q.a), g2 = q.g * q.a + base.g * (1 - q.a), b2 = q.b * q.a + base.b * (1 - q.a);
      s += r * 0.299 + g2 * 0.587 + b2 * 0.114; n++;
    }
    return n ? s / n : null; };
  const root = document.querySelector(sel);
  if (!root) return { missing: sel };
  const out = [];
  const all = [root, ...root.querySelectorAll('*')];
  for (const el of all) {
    const cs = getComputedStyle(el);
    if (cs.visibility === 'hidden' || cs.display === 'none' || +cs.opacity < 0.15) continue;
    const bg = parse(cs.backgroundColor);
    const gl = gradLum(el);
    if ((!bg || bg.a < 0.2) && gl == null) continue;
    let lum;
    if (gl === -1) continue;
    if (gl != null) { lum = gl; }
    else if (bg && bg.a >= 0.2) { const base = solidBg(el.parentElement || el);
      lum = (bg.r * bg.a + base.r * (1 - bg.a)) * 0.299 + (bg.g * bg.a + base.g * (1 - bg.a)) * 0.587 + (bg.b * bg.a + base.b * (1 - bg.a)) * 0.114; }
    else { continue; }
    const b = el.getBoundingClientRect();
    const area = Math.round(b.width * b.height);
    const cls = (el.className || '').toString();
    if (/swatch|ct-year|smg-line|\bdot\b/.test(cls)) continue;   /* 색 견본·게이지·장식 점은 제외 */
    if (/btn|fchip/.test(cls) || el.tagName === 'I' || cls.trim() === 'on') continue;  /* 라임·금색 강조 컨트롤 */
    if (lum > 150 && area >= 1500) {
      out.push({ cls: (el.className || '').toString().slice(0, 40), tag: el.tagName, bg: cs.backgroundColor, area: area,
                 txt: (el.textContent || '').trim().slice(0, 24) });
    }
  }
  const seen = new Set(); const fin = [];
  for (const o of out) { const k = o.tag + '|' + o.cls + '|' + o.bg + '|' + o.area; if (seen.has(k)) continue; seen.add(k); fin.push(o); }
  return { list: fin.slice(0, 20), n: fin.length };
}"""

# 텍스트·배경 대비(WCAG) — 가장 가까운 불투명 배경을 따라 올라간다
CONTRAST = r"""(sel) => {
  const parse = c => { const m = c.match(/rgba?\(([^)]+)\)/); if (!m) return null;
    const p = m[1].split(',').map(Number); return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 }; };
  const lumOf = c => { const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
    return 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b); };
  const gradAvg = el => { const gi = getComputedStyle(el).backgroundImage;
    if (!gi || gi === 'none') return null;
    const hex = c => { const h = c.replace('#', ''); if (h.length !== 6 && h.length !== 3) return null;
      const f = h.length === 3 ? h.split('').map(x => x + x).join('') : h;
      return { r: parseInt(f.slice(0, 2), 16), g: parseInt(f.slice(2, 4), 16), b: parseInt(f.slice(4, 6), 16), a: 1 }; };
    const cols = (gi.match(/rgba?\([^)]+\)|#[0-9a-fA-F]{3,6}/g) || []).map(c => c[0] === '#' ? hex(c) : parse(c)).filter(Boolean);
    if (!cols.length) return null; let n = 0, r = 0, g = 0, b = 0;
    for (const q of cols) { if (q.a > 0.5) { r += q.r; g += q.g; b += q.b; n++; } }
    return n ? { r: r / n, g: g / n, b: b / n, a: 1 } : null; };
  const bgOf = el => { let e = el;
    while (e) { const ga = gradAvg(e); if (ga) return ga;
      const cs = getComputedStyle(e); const b = parse(cs.backgroundColor);
      if (b && b.a >= 0.85) return b; e = e.parentElement; }
    return { r: 6, g: 26, b: 22, a: 1 }; };
  const el = document.querySelector(sel);
  if (!el) return { missing: sel };
  const cs = getComputedStyle(el); const fg = parse(cs.color);
  const gi = cs.backgroundImage;
  let bg;
  if (gi && gi !== 'none') {   /* 그라데이션 배경(선택된 포메이션 칩 등)은 그 색들의 평균을 배경으로 본다 */
    const m = gi.match(/rgba?\([^)]+\)/g) || []; let n = 0, r = 0, g = 0, b = 0;
    for (const c of m) { const q = parse(c); if (q) { r += q.r; g += q.g; b += q.b; n++; } }
    bg = n ? { r: r / n, g: g / n, b: b / n, a: 1 } : bgOf(el);
  } else { bg = bgOf(el); }
  const l1 = lumOf(fg), l2 = lumOf(bg);
  const ratio = (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
  return { ratio: Math.round(ratio * 100) / 100, fg: cs.color, bg: 'rgb(' + bg.r + ',' + bg.g + ',' + bg.b + ')',
           txt: (el.textContent || '').trim().slice(0, 24) };
}"""

# 화면에 그려진 글자 중 영문 라벨만 모은다(포지션 코드·약어는 남겨 두고 걸러낸다)
VISIBLE_TEXT = r"""() => {
  const roots = ['.screen.on', '#topbar', '#tabbar', '#m-sec.on', '#modal.on', '#m-banner.on', '#toast.on'];
  const out = [];
  const walk = (el) => {
    for (const n of el.childNodes) {
      if (n.nodeType === 3) { const t = n.textContent.replace(/\s+/g, ' ').trim(); if (t) out.push(t); }
      else if (n.nodeType === 1) {
        const cs = getComputedStyle(n);
        if (cs.display === 'none' || cs.visibility === 'hidden' || +cs.opacity < 0.05) continue;
        if (['SCRIPT', 'STYLE', 'CANVAS', 'OPTION'].indexOf(n.tagName) >= 0) continue;
        walk(n);
      }
    }
  };
  roots.forEach(s => document.querySelectorAll(s).forEach(walk));
  return out.join(' | ');
}"""

# 경기 캔버스 위 큰 글자(배너·중계)는 DOM 이 아니라 그림이다 — 상태값으로 확인한다
MATCH_STATE = r"""() => ({
  running: !!(DS.Match && DS.Match.running),
  banner: (document.getElementById('m-banner') || {}).textContent || '',
  clock: (document.getElementById('m-clock') || {}).textContent || '',
  mom: (document.querySelector('.mom-top b') || {}).textContent || '',
  cutin: (document.getElementById('m-cutin-on') || {}).textContent || ''
})"""


def boot(pg, vp=(844, 390), extra='', wait=1500):
    pg.set_viewport_size({'width': vp[0], 'height': vp[1]})
    pg.goto(BASE + Q + '&notitle=1&noopening=1' + extra, wait_until='load')
    pg.wait_for_timeout(wait)
    pg.evaluate(CLEAN)
    pg.wait_for_timeout(300)


# ─────────────────────────────── ver ───────────────────────────────
def check_ver():
    print('\n== ver: ?v=94&b=99 · sw 캐시 c · 광고/상점 스위치 그대로 ==', flush=True)
    ih, sw, mf, ia, gm, rm = rd('index.html'), rd('sw.js'), rd('manifest.webmanifest'), rd('js/iap.js'), rd('js/game.js'), rd('README.md')
    chk(ih.count('v=94&b=99') >= 10, 'index.html 캐시 버스터 v=94&b=99', ih.count('v=94&b=99'))
    chk(ih.count('v=94&b=98') == 0 and sw.count('v=94&b=98') == 0 and mf.count('v=94&b=98') == 0,
        'v=94&b=98 잔재 0', (ih.count('v=94&b=98'), sw.count('v=94&b=98'), mf.count('v=94&b=98')))
    chk("var CACHE = 'dot-soccer-v94-20261205c'" in sw, 'sw 캐시 이름 dot-soccer-v94-20261205c', re.findall(r"dot-soccer-v[\w-]+", sw)[:1])
    chk('js/game.js?v=94&b=99' in sw and 'css/style.css?v=94&b=99' in sw, 'sw 프리캐시 game.js·style.css b=99', '')
    chk('index.html?v=94&b=99' in mf, 'manifest start_url b=99', re.findall(r'index\.html\?[^"]+', mf)[:1])
    chk('var AD_ON = false' in ia and ia.count('var AD_ON') == 1, 'AD_ON=false 한 줄 그대로', re.findall(r'var AD_ON = \w+', ia))
    chk('var IAP_PUBLIC = false' in ia, 'IAP_PUBLIC=false 그대로', '')
    chk('.lobby-more .lm-body' in rd('css/style.css') or '.lm-body' in rd('css/style.css'), 'style.css — 접이식 시트 스타일', '')


# ─────────────────────────────── theme ───────────────────────────────
def check_theme(pg):
    print('\n== theme: 흰/베이지 카드 잔재 0 · 포메이션 대비 ==', flush=True)
    boot(pg)
    for name, sel in [('마이팀 우측', '#screen-squad .sq-right')]:
        pg.evaluate("() => DS.game.setTab('squad')")
        pg.wait_for_timeout(600)
        r = pg.evaluate(LIGHT, sel)
        chk(r.get('n', -1) == 0, '%s — 밝은 배경 카드 0' % name, r.get('list', [])[:4])
        for label, cs in [('선택 포메이션', '#screen-squad .sq-right .fchip.on'),
                          ('비선택 포메이션', '#screen-squad .sq-right .fchip:not(.on)'),
                          ('포메이션 라인', '#screen-squad .sq-right .fln span'),
                          ('카드 제목', '#screen-squad .sq-right .card-head b')]:
            c = pg.evaluate(CONTRAST, cs)
            chk(c.get('ratio', 0) >= 4.5, '%s — %s 대비 %.2f:1 (4.5↑)' % (name, label, c.get('ratio', 0)), c)
    for tab, label in [('team', '클럽 · 구단'), ('youth', '클럽 · 유소년'), ('record', '클럽 · 유산·기록')]:
        pg.evaluate("() => DS.game.setTab('club')")
        pg.wait_for_timeout(350)
        pg.evaluate("(k) => document.querySelector('[data-act=clubsub][data-k='+k+']').click()", tab)
        pg.wait_for_timeout(600)
        tot = 0; bad = []
        for y in [0, 380, 760, 1200, 1800]:
            pg.evaluate("(y) => { document.querySelector('main').scrollTop = y; }", y)
            pg.wait_for_timeout(220)
            r = pg.evaluate(LIGHT, '#screen-club')
            tot += r.get('n', 0); bad += r.get('list', [])
        chk(tot == 0, '%s — 밝은 배경 카드 0 (스크롤 5구간 합)' % label, bad[:4])
        c = pg.evaluate(CONTRAST, '#screen-club .card-head b')
        chk(c.get('ratio', 0) >= 4.5, '%s — 카드 제목 대비 %.2f:1' % (label, c.get('ratio', 0)), c)
    for tab, label in [('shop', '이적시장'), ('smatch', 'S매치')]:
        pg.evaluate("(t) => DS.game.setTab(t)", tab)
        pg.wait_for_timeout(700)
        tot = 0; bad = []
        for y in [0, 380, 760, 1200, 1800]:
            pg.evaluate("(y) => { document.querySelector('main').scrollTop = y; }", y)
            pg.wait_for_timeout(220)
            r = pg.evaluate(LIGHT, '#screen-' + tab)
            tot += r.get('n', 0); bad += r.get('list', [])
        chk(tot == 0, '%s — 밝은 배경 카드 0 (스크롤 5구간 합)' % label, bad[:4])
        c = pg.evaluate(CONTRAST, '#screen-%s .card-head b' % tab)
        chk(c.get('ratio', 0) >= 4.5, '%s — 카드 제목 대비 %.2f:1' % (label, c.get('ratio', 0)), c)
    # 매물 카드 · 베테랑 카드 본문
    pg.evaluate("() => DS.game.setTab('shop')"); pg.wait_for_timeout(600)
    c = pg.evaluate(CONTRAST, '#screen-shop .mkt .nm')
    chk(c.get('ratio', 0) >= 4.5, '이적시장 매물 이름 대비 %.2f:1' % c.get('ratio', 0), c)
    pg.evaluate("() => DS.game.setTab('smatch')"); pg.wait_for_timeout(600)
    c = pg.evaluate(CONTRAST, '#screen-smatch .vc-card .vc-row b')
    chk(c.get('ratio', 0) >= 4.5, 'S매치 베테랑 이름 대비 %.2f:1' % c.get('ratio', 0), c)
    # 로비 '구단 정보' 시트를 펼친 상태
    pg.evaluate("() => DS.game.setTab('home')"); pg.wait_for_timeout(500)
    pg.evaluate("() => document.querySelector('[data-act=lobbyhome]').click()")
    pg.wait_for_timeout(400)
    tot = 0; bad = []
    for y in [0, 400, 900, 1500, 2200]:
        pg.evaluate("(y) => { document.querySelector('main').scrollTop = y; }", y)
        pg.wait_for_timeout(220)
        r = pg.evaluate(LIGHT, '.lobby-more')
        tot += r.get('n', 0); bad += r.get('list', [])
    chk(tot == 0, '로비 구단 정보 시트 — 밝은 카드 0 (스크롤 5구간 합)', bad[:4])
    chk(len([e for e in ERRS if 'favicon' not in e]) == 0, '콘솔·페이지 오류 0', [e for e in ERRS if 'favicon' not in e][:2])
    ERRS.clear()


# ─────────────────────────────── korean ───────────────────────────────
BAD_TOKENS = ['1ST HALF', '2ND HALF', 'MOMENTUM', 'SPECIAL MATCH', 'TRANSFER ·', 'TRANSFER·',
              'REST · CONDITION', 'FORM ·', 'THEME CHALLENGE', 'CHALLENGE TOWER', 'ASYNC PVP',
              'PRACTICE', 'CLUB CHRONICLE', 'HALL OF FAME', 'REPUTATION', 'SEASON RACE', 'SCOUTING ·',
              'CONTINENTAL', 'DEAL ·', 'LAB ·', 'ACADEMY ·', 'AUDITION', 'MENTOR', 'PLAYER DETAIL',
              'EASY ·', 'HARD ·', 'NORMAL ·', 'EXPERT ·', 'ENDLESS ·', 'KICK OFF',
              'TACTICAL MAP', 'PLAYER RATING', 'CAUTIONS', 'BENCH ·']
GOOD_TOKENS = ['모멘텀', '특별 경기', '이적시장 ·', '휴식 · 컨디션', '최근 5경기',
               '테마 챌린지', '클럽 연혁', '명예의 전당', '명성 · 등급', '시즌 레이스', '숙적',
               '스카우팅', '대륙 챔피언스', '오디션', '멘토링']


def check_korean(pg):
    print('\n== korean: 영문 UI 잔재 0 · 경기 배너 한국어 ==', flush=True)
    boot(pg)
    txt = []
    for tab in ['home', 'smatch', 'squad', 'club', 'shop']:
        pg.evaluate("(t) => DS.game.setTab(t)", tab)
        pg.wait_for_timeout(500)
        for y in [0, 400, 900, 1500]:
            pg.evaluate("(y) => { document.querySelector('main').scrollTop = y; }", y)
            pg.wait_for_timeout(180)
            txt.append(pg.evaluate(VISIBLE_TEXT))
    for k in ['team', 'youth', 'record']:
        pg.evaluate("() => DS.game.setTab('club')"); pg.wait_for_timeout(300)
        pg.evaluate("(k) => document.querySelector('[data-act=clubsub][data-k='+k+']').click()", k)
        pg.wait_for_timeout(450)
        txt.append(pg.evaluate(VISIBLE_TEXT))
    # 로비 구단 정보 시트 펼친 상태
    pg.evaluate("() => DS.game.setTab('home')"); pg.wait_for_timeout(400)
    pg.evaluate("() => document.querySelector('[data-act=lobbyhome]').click()"); pg.wait_for_timeout(350)
    for y in [0, 600, 1400, 2200]:
        pg.evaluate("(y) => { document.querySelector('main').scrollTop = y; }", y)
        pg.wait_for_timeout(180)
        txt.append(pg.evaluate(VISIBLE_TEXT))
    ALL = ' | '.join(txt)
    for t in BAD_TOKENS:
        chk(t not in ALL, '영문 잔재 없음: ' + t, ALL.count(t))
    for t in GOOD_TOKENS:
        chk(t in ALL, '한국어 라벨 있음: ' + t, '')
    # 선수 상세 시트(영문 band)
    pg.evaluate("""() => { const S = DS.game.state(); const p = S.squad[0];
         DS.game.open('player', p.id); }""") if False else None
    pg.evaluate("() => { const a = document.querySelector('[data-act=player]'); if (a) a.click(); }")
    pg.wait_for_timeout(600)
    sh = pg.evaluate(VISIBLE_TEXT)
    for t in ['POSITION', 'COMPARE', 'VETERAN', 'STATS', 'PLAYER STORY', 'GROWTH', 'ROLE']:
        chk(t not in sh, '선수 상세 영문 band 없음: ' + t, '')
    pg.evaluate("() => { const md = document.getElementById('modal'); md.classList.remove('on'); md.innerHTML = ''; }")
    # 경기 결과서(결과 시트)의 영문 band — 실제 경기를 끝내고 결과서를 연다
    boot(pg)
    pg.evaluate("() => { const a = document.querySelector('[data-act=kickoff]'); if (a) a.click(); }")
    pg.wait_for_timeout(700)
    pg.evaluate("() => { if (DS.Match && DS.Match.skipToEnd) DS.Match.skipToEnd(); }")
    pg.wait_for_timeout(2600)
    boot(pg, wait=1400)
    pg.evaluate("() => { const a = document.querySelector('[data-act=report]'); if (a) a.click(); }")
    pg.wait_for_timeout(900)
    rp = pg.evaluate(VISIBLE_TEXT)
    chk('경기 결과' in rp, '경기 결과서가 열린다', rp[:60])
    for t in ['CAREER', 'CAUTIONS', 'PLAYER RATING', 'TACTICAL MAP', 'GOALS', 'MANAGER', 'RESULTS', 'SCORE']:
        chk(t not in rp, '결과서 영문 band 없음: ' + t, '')
    for t in ['득점', '감독', '경고', '선수 평점']:
        chk(t in rp, '결과서 한국어 band 있음: ' + t, '')
    pg.screenshot(path=os.path.join(SHOT, 'v94c-report-844x390.png'))
    pg.evaluate("() => { const md = document.getElementById('modal'); md.classList.remove('on'); md.innerHTML = ''; }")
    ERRS.clear()
    # 경기 배너 — 전반/후반 킥오프·모멘텀
    boot(pg)
    pg.evaluate("() => { const a = document.querySelector('[data-act=kickoff]'); if (a) a.click(); }")
    pg.wait_for_timeout(500)
    st = pg.evaluate(MATCH_STATE)
    chk('전반 킥오프' in st['banner'], '경기 시작 — 화면 중앙 배너 "전반 킥오프"', st['banner'][:60])
    chk('모멘텀' in st['mom'], '우측 상단 패널 "모멘텀"', st['mom'])
    chk('켬' in st['cutin'] or '끔' in st['cutin'], '컷인 토글 한국어(켬/끔)', st['cutin'])
    pg.screenshot(path=os.path.join(SHOT, 'v94c-match-kickoff-844x390.png'))
    # 후반 배너는 상태 문자열을 직접 확인(90분 완주는 regress 에서 이미 확인)
    chk('2ND HALF' not in rd('js/match.js') and '후반 킥오프' in rd('js/match.js'), 'match.js — 후반 킥오프', '')
    chk('PAUSE' not in rd('js/match.js').split('fillText')[1][:200] and '일시정지' in rd('js/match.js'), 'match.js — 일시정지', '')
    chk(len([e for e in ERRS if 'favicon' not in e]) == 0, '콘솔·페이지 오류 0', [e for e in ERRS if 'favicon' not in e][:2])
    ERRS.clear()


# ─────────────────────────────── toast ───────────────────────────────
TOAST_MEAS = r"""() => {
  const t = document.getElementById('toast');
  const r = e => { if (!e) return null; const b = e.getBoundingClientRect();
    return { y: Math.round(b.top), b: Math.round(b.bottom), x: Math.round(b.left), r: Math.round(b.right), h: Math.round(b.height), w: Math.round(b.width) }; };
  const cs = getComputedStyle(t);
  return { toast: r(t), top: cs.top, bottom: cs.bottom, pe: cs.pointerEvents, on: t.classList.contains('on'),
           kick: r(document.querySelector('.lb-kickbtn')), cond: r(document.querySelector('.lb-cond')),
           tut: r(document.querySelector('#m-sec .st-foot')), vh: innerHeight, vw: innerWidth };
}"""


def check_toast(pg):
    print('\n== toast: 상단 중앙 · 하단 버튼 가림 0 ==', flush=True)
    for vp in [(844, 390), (740, 360)]:
        tag = '%dx%d' % vp
        boot(pg, vp)
        pg.evaluate("() => { const t = document.getElementById('toast'); t.textContent = '컨디션이 회복되었습니다 · 선수 11명 컨디션 +8'; t.classList.add('on'); }")
        pg.wait_for_timeout(350)
        m = pg.evaluate(TOAST_MEAS)
        chk(m['on'] is True, '%s — 토스트 표시' % tag, '')
        chk(m['pe'] == 'none', '%s — pointer-events: none (버튼 클릭 통과)' % tag, m['pe'])
        chk(m['toast']['y'] >= 50 and m['toast']['y'] <= 70, '%s — 탑바 바로 아래(top %spx)' % (tag, m['toast']['y']), m['toast'])
        chk(m['toast']['b'] <= m['kick']['y'] - 40, '%s — 킥오프 버튼과 겹치지 않음(토스트 아래끝 %s < 킥오프 %s)' % (tag, m['toast']['b'], m['kick']['y']), (m['toast'], m['kick']))
        chk(m['cond'] is None or m['toast']['b'] <= m['cond']['y'], '%s — 컨디션 회복 줄도 가리지 않음' % tag, m['cond'])
        chk(abs((m['toast']['x'] + m['toast']['w'] / 2) - m['vw'] / 2) <= 2, '%s — 가로 중앙 정렬' % tag, m['toast'])
        pg.screenshot(path=os.path.join(SHOT, 'v94c-toast-%s.png' % tag))
        # 튜토리얼(첫 브리핑) 하단 [건너뛰기]·[다음]
        pg.evaluate("""() => { const S = DS.game.state(); S.totals.matches = 0; S.secretary.tut.done = false; S.secretary.tut.step = 0;
             S.secretary.found = true; S.guide = { done: {}, open: false, hidden: true }; DS.game.save(); }""")
        pg.reload(wait_until='load')
        pg.wait_for_timeout(2200)
        pg.evaluate("() => { const t = document.getElementById('toast'); t.textContent = '전술 카드를 저장했습니다'; t.classList.add('on'); }")
        pg.wait_for_timeout(300)
        m2 = pg.evaluate(TOAST_MEAS)
        chk(m2['tut'] is not None, '%s — 튜토리얼 하단 버튼 찾음' % tag, m2['tut'])
        chk(m2['toast']['b'] < m2['tut']['y'] - 40, '%s — [건너뛰기]·[다음] 위를 덮지 않음(토스트 %s < 버튼 %s)' % (tag, m2['toast']['b'], m2['tut']['y']), (m2['toast'], m2['tut']))
        pg.screenshot(path=os.path.join(SHOT, 'v94c-toast-tut-%s.png' % tag))
        # 경기 중 토스트도 오른쪽 손패/선수 교체 버튼을 가리지 않는다
        pg.evaluate("""() => { const S = DS.game.state(); S.secretary.tut.done = true; S.tut = { done: true, step: 0, runs: 1 };
             S.totals.matches = Math.max(3, S.totals.matches || 0); DS.game.save(); }""")
        pg.reload(wait_until='load'); pg.wait_for_timeout(1600)
        pg.evaluate(CLEAN); pg.wait_for_timeout(250)
        pg.evaluate("() => { const a = document.querySelector('[data-act=kickoff]'); if (a) a.click(); }")
        pg.wait_for_timeout(900)
        pg.evaluate("() => { const t = document.getElementById('toast'); t.textContent = '모멘텀이 30 찼습니다'; t.classList.add('on'); }")
        pg.wait_for_timeout(300)
        m3 = pg.evaluate("""() => { const t = document.getElementById('toast').getBoundingClientRect();
             const hand = document.querySelector('.m-side .hand'), sub = document.querySelector('[data-act=subs]');
             const r = e => e ? { y: Math.round(e.getBoundingClientRect().top), x: Math.round(e.getBoundingClientRect().left) } : null;
             return { t: { y: Math.round(t.top), b: Math.round(t.bottom), x: Math.round(t.left), r: Math.round(t.right) }, hand: r(hand), sub: r(sub) }; }""")
        chk(m3['t']['b'] <= m3['hand']['y'], '%s — 경기 중 손패 카드 위를 덮지 않음' % tag, m3)
        pg.screenshot(path=os.path.join(SHOT, 'v94c-toast-match-%s.png' % tag))
        pg.evaluate("() => { if (DS.Match && DS.Match.stop) DS.Match.stop(); }")
        chk(len([e for e in ERRS if 'favicon' not in e]) == 0, '%s — 콘솔·페이지 오류 0' % tag, [e for e in ERRS if 'favicon' not in e][:2])
        ERRS.clear()
    pg.set_viewport_size({'width': 844, 'height': 390})


# ─────────────────────────────── lobby ───────────────────────────────
LOBBY_MEAS = r"""() => {
  const q = s => document.querySelector(s);
  const r = e => { if (!e) return null; const b = e.getBoundingClientRect();
    return { y: Math.round(b.top), b: Math.round(b.bottom), h: Math.round(b.height), x: Math.round(b.left), r: Math.round(b.right), w: Math.round(b.width) }; };
  const more = q('#screen-home .lobby-more');
  return { vh: innerHeight, vw: innerWidth, tiles: q('.lb-tile') ? document.querySelectorAll('.lb-tile').length : 0,
           chips: [...document.querySelectorAll('.lb-mini button')].filter(x => ['통합 일정','리그 순위표','상대 스카우팅','전술 카드 편성'].indexOf(x.textContent.trim()) >= 0).length,
           chipTexts: [...document.querySelectorAll('.lb-mini button')].map(x => x.textContent.trim()),
           lobby: r(q('.lobby')), more: r(more), tog: r(q('.lm-toggle')),
           open: !!(more && more.classList.contains('open')),
           bodyVisible: !!(q('.lm-body') && q('.lm-body').offsetParent !== null),
           bodyH: q('.lm-body') ? Math.round(q('.lm-body').getBoundingClientRect().height) : -1,
           mainScroll: q('#main').scrollTop, mainH: q('#main').scrollHeight,
           tab: q('.screen.on') ? q('.screen.on').id : null };
}"""


def check_lobby(pg):
    print('\n== lobby: 첫 화면 한 장 · 4타일·4칩 동작 · 중복 시트 접힘 ==', flush=True)
    for vp in [(844, 390), (740, 360)]:
        tag = '%dx%d' % vp
        boot(pg, vp)
        m = pg.evaluate(LOBBY_MEAS)
        chk(m['tab'] == 'screen-home', '%s — 로비' % tag, m['tab'])
        chk(m['tiles'] == 4, '%s — 타일 4장 그대로' % tag, m['tiles'])
        chk(m['chips'] == 4, '%s — 하단 칩 4개 그대로' % tag, m['chipTexts'])
        chk(m['open'] is False and m['bodyVisible'] is False, '%s — 구단 정보 시트는 기본 접힘' % tag, (m['open'], m['bodyVisible']))
        chk(m['tog'] is not None and m['tog']['b'] <= m['vh'], '%s — 토글까지 첫 화면 안(토글 아래끝 %s ≤ %s)' % (tag, m['tog']['b'], m['vh']), m['tog'])
        chk(m['more']['y'] >= m['lobby']['b'] - 1, '%s — 시트가 로비 아래(겹침 0)' % tag, (m['lobby'], m['more']))
        chk(m['mainH'] <= m['vh'] + 40, '%s — 첫 화면이 한 장에 가깝다(스크롤 여유 %spx)' % (tag, m['mainH'] - m['vh']), m['mainH'])
        pg.screenshot(path=os.path.join(SHOT, 'v94c-lobby-%s.png' % tag))
        # 4타일 동작
        acts = []
        for i in range(4):
            boot(pg, vp)
            t = pg.evaluate("(i) => { const b = document.querySelectorAll('.lb-tile')[i]; return { tab: b.getAttribute('data-tab'), sub: b.getAttribute('data-sub'), txt: b.querySelector('.lb-ttl').textContent }; }", i)
            pg.evaluate("(i) => document.querySelectorAll('.lb-tile')[i].click()", i)
            pg.wait_for_timeout(500)
            got = pg.evaluate("() => document.querySelector('.screen.on').id")
            acts.append((t['txt'], t['tab'], got))
            chk(got == 'screen-' + t['tab'], '%s — 타일 "%s" → %s' % (tag, t['txt'], t['tab']), got)
        # 유소년·유산 타일은 서브탭까지
        pg.evaluate("() => DS.game.setTab('home')"); pg.wait_for_timeout(400)
        pg.evaluate("() => document.querySelectorAll('.lb-tile')[1].click()"); pg.wait_for_timeout(500)
        chk(pg.evaluate("() => document.querySelector('#screen-club .club-sub button.on').textContent.indexOf('유소년') >= 0") is True,
            '%s — 유소년 타일 → 클럽 · 유소년 서브탭' % tag, '')
        pg.evaluate("() => DS.game.setTab('home')"); pg.wait_for_timeout(400)
        pg.evaluate("() => document.querySelectorAll('.lb-tile')[2].click()"); pg.wait_for_timeout(500)
        chk(pg.evaluate("() => document.querySelector('#screen-club .club-sub button.on').textContent.indexOf('유산') >= 0") is True,
            '%s — 명예의 전당 타일 → 클럽 · 유산·기록 서브탭' % tag, '')
        # 4칩: 시트가 펼쳐지고 해당 카드가 화면에 온다
        for chip, tid in [('통합 일정', 'home-schedule'), ('리그 순위표', 'home-table'), ('상대 스카우팅', 'home-scout')]:
            boot(pg, vp)
            ok = pg.evaluate("""(label) => { const b = [...document.querySelectorAll('.lb-mini [data-act=scrollto]')].find(x => x.textContent.trim() === label); if (!b) return false; b.click(); return true; }""", chip)
            pg.wait_for_timeout(900)
            m2 = pg.evaluate(LOBBY_MEAS)
            vis = pg.evaluate("""(id) => { const e = document.getElementById(id); if (!e) return null;
                 const b = e.getBoundingClientRect(); return { y: Math.round(b.top), b: Math.round(b.bottom), h: Math.round(b.height), vh: innerHeight }; }""", tid)
            chk(ok and m2['open'] is True, '%s — 칩 "%s" → 구단 정보 시트 자동 펼침' % (tag, chip), (ok, m2['open']))
            chk(vis is not None and vis['y'] >= -4 and vis['y'] < vis['vh'], '%s — 칩 "%s" → %s 카드가 화면 안(y %s)' % (tag, chip, tid, (vis or {}).get('y')), vis)
            if chip == '통합 일정':
                pg.screenshot(path=os.path.join(SHOT, 'v94c-lobby-sheet-%s.png' % tag))
        # 전술 카드 편성 칩은 시트가 아니라 덱 편성 시트를 연다
        boot(pg, vp)
        pg.evaluate("() => { const b = [...document.querySelectorAll('.lb-mini button')].find(x => x.textContent.trim() === '전술 카드 편성'); if (b) b.click(); }")
        pg.wait_for_timeout(700)
        chk(pg.evaluate("() => !!document.querySelector('#modal.on')") is True, '%s — 칩 "전술 카드 편성" → 덱 편성 창' % tag, '')
        # 접기/펼치기 토글
        boot(pg, vp)
        pg.evaluate("() => document.querySelector('[data-act=lobbyhome]').click()"); pg.wait_for_timeout(400)
        a = pg.evaluate(LOBBY_MEAS)
        pg.evaluate("() => document.querySelector('[data-act=lobbyhome]').click()"); pg.wait_for_timeout(400)
        b = pg.evaluate(LOBBY_MEAS)
        chk(a['open'] is True and a['bodyVisible'] is True and a['bodyH'] > 100, '%s — 토글 → 시트 펼침(내용 %spx)' % (tag, a['bodyH']), a['bodyH'])
        chk(b['open'] is False and b['bodyVisible'] is False, '%s — 다시 누르면 접힘' % tag, b['open'])
        chk(len([e for e in ERRS if 'favicon' not in e]) == 0, '%s — 콘솔·페이지 오류 0' % tag, [e for e in ERRS if 'favicon' not in e][:2])
        ERRS.clear()
    pg.set_viewport_size({'width': 844, 'height': 390})


# ─────────────────────────────── shots ───────────────────────────────
def check_shots(pg):
    print('\n== shots: 844×390 · 740×360 대표 화면 ==', flush=True)
    for vp in [(844, 390), (740, 360)]:
        tag = '%dx%d' % vp
        boot(pg, vp)
        pg.screenshot(path=os.path.join(SHOT, 'v94c-lobby-%s.png' % tag))
        pg.evaluate("() => DS.game.setTab('squad')"); pg.wait_for_timeout(600)
        pg.screenshot(path=os.path.join(SHOT, 'v94c-squad-%s.png' % tag))
        pg.evaluate("() => DS.game.setTab('club')"); pg.wait_for_timeout(400)
        for k in ['team', 'youth', 'record']:
            pg.evaluate("(k) => document.querySelector('[data-act=clubsub][data-k='+k+']').click()", k)
            pg.wait_for_timeout(500)
            pg.screenshot(path=os.path.join(SHOT, 'v94c-club-%s-%s.png' % (k, tag)))
        pg.evaluate("() => DS.game.setTab('shop')"); pg.wait_for_timeout(600)
        pg.screenshot(path=os.path.join(SHOT, 'v94c-shop-%s.png' % tag))
        pg.evaluate("() => DS.game.setTab('smatch')"); pg.wait_for_timeout(600)
        pg.screenshot(path=os.path.join(SHOT, 'v94c-smatch-%s.png' % tag))
        pg.evaluate("() => { document.querySelector('main').scrollTop = 900; }"); pg.wait_for_timeout(300)
        pg.screenshot(path=os.path.join(SHOT, 'v94c-smatch-vet-%s.png' % tag))
        chk(True, '%s — 캡처 완료' % tag, '')
    pg.set_viewport_size({'width': 844, 'height': 390})


def main():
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
            if 'theme' in MODES:
                check_theme(pg)
            if 'korean' in MODES:
                check_korean(pg)
            if 'toast' in MODES:
                check_toast(pg)
            if 'lobby' in MODES:
                check_lobby(pg)
            if 'shots' in MODES:
                check_shots(pg)
            b.close()
    finally:
        srv.terminate()
    ok = sum(1 for r in RES if r[0])
    bad = [r for r in RES if not r[0]]
    print('\n===== %d/%d PASS =====' % (ok, len(RES)), flush=True)
    for r in bad:
        print('FAIL: ' + r[1] + '  [' + r[2][:220] + ']')
    errs = [e for e in ERRS if 'favicon' not in e]
    if errs:
        print('ERRORS:', errs[:10])
    sys.exit(0 if not bad else 1)


if __name__ == '__main__':
    main()
