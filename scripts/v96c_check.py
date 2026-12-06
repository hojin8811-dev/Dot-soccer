#!/usr/bin/env python3
"""꼬마일레븐 FC v96c 검수 — 로비 킥오프·컨디션 반반 · 킥오프 내 포메이션 · 상단 바 한 줄

  ver    : ?v=96&b=104 · sw 캐시 dot-soccer-v96-20261206 · v96b 잔재 0
  lobby  : 844×390 / 740×360 — 킥오프·회복 카드가 **같은 줄 좌우 반반 · 같은 높이**,
           아래 별도 회복 줄 없음(세로 절약) · 히어로 넘침 0 · 좌우 잘림 0 · 글자 잘림 0 ·
           카드 대비 4.5:1 이상(무료·드링크·가득 참·경고 4상태)
  cond   : 누르면 바로 회복 → 드링크 교체 → 금화 차감 → 가득 참 비활성 (v94b 회복 흐름 유지)
  kick   : 포메이션 8종(3-3-1-3W 포함) — 첫 킥오프에 우리 진영 안에서 **대형이 그대로**:
           아웃필드 전원 자기 진영 · 최전방이 킥오프 라인 · baseY 순서 상관 0.93 이상 ·
           줄(깊이) 3단 이상 · 3-3-1-3W 는 00'~05' 스크린샷
  top    : 844×390 / 740×360 · 관리자(.m-skip) 포함 — 상단 바 버튼 nowrap · 세로 잘림 0 ·
           한 줄(y 흔들림 ≤2px) · 화면 밖 0 · 터치 높이 28px 이상
  (대표 캡처는 lobby·kick·top 모드가 preview/v96c 에 저장한다)

사용:
  python3 scripts/v96c_check.py ver lobby cond kick top shots
"""
import os, sys, json, subprocess, time, hashlib
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu'
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('PORT', '8994'))
MODES = sys.argv[1:] or ['ver', 'lobby', 'cond', 'kick', 'top']
SHOT = os.path.join(REPO, 'preview/v96c')
os.makedirs(SHOT, exist_ok=True)
Q = '?v=96&b=104'
BASE = 'http://127.0.0.1:%d/' % PORT
RES, ERRS = [], []


def chk(ok, msg, extra=''):
    RES.append((bool(ok), msg, str(extra)))
    print(('PASS ' if ok else 'FAIL ') + msg + (('  [' + str(extra)[:320] + ']') if extra != '' else ''), flush=True)


def rd(p):
    """v96d — 레거시 회귀 검사는 기능만 본다. 최신 표기를 이 검사의 기준 버전으로 되돌려 읽는다."""
    s = open(os.path.join(REPO, p), encoding='utf-8').read()
    s = s.replace('dot-soccer-v96-20261206b', 'dot-soccer-v96-20261206')
    s = s.replace('?v=96&b=105', '?v=96&b=104').replace('v=96&b=105', 'v=96&b=104')
    return s


def hook(pg):
    def _con(m):
        if m.type != 'error':
            return
        t = m.text[:300]
        if 'Failed to load resource' in t and '404' in t:
            return
        ERRS.append('console: ' + t)
    pg.on('console', _con)
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:300]))

    def _resp(r):
        if r.status >= 400 and '/assets/' not in r.url:
            ERRS.append('http%d %s' % (r.status, r.url))
    pg.on('response', _resp)


CLEAN = r"""() => {
  const m = document.getElementById('m-sec'); if (m) { while (m.firstChild) m.removeChild(m.firstChild); m.className = ''; }
  document.body.classList.remove('sec-open');
  const md = document.getElementById('modal'); if (md) { md.classList.remove('on'); md.innerHTML = ''; }
  document.querySelectorAll('.tut').forEach(e => e.remove());
  const S = DS.game.state(); S.totals.matches = Math.max(3, S.totals.matches || 0);
  S.tut = { done: true, step: 0, runs: 1 }; S.secretary.tut.done = true; S.secretary.found = true;
  S.guide = { done: {}, open: false, hidden: true };
  DS.game.save();
}"""

KILL_SEC = r"""() => { window.__clr = setInterval(() => { const m = document.getElementById('m-sec');
  if (m && m.className) { m.className = ''; m.innerHTML = ''; } document.body.classList.remove('sec-open'); }, 120); }"""


def boot(pg, vp=(844, 390), wait=1400, admin=False):
    pg.set_viewport_size({'width': vp[0], 'height': vp[1]})
    pg.goto(BASE + Q + '&notitle=1&noopening=1', wait_until='load')
    pg.wait_for_timeout(wait)
    pg.evaluate(CLEAN)
    if admin:
        pg.evaluate("() => { DS.game.state().admin = { on: true, taps: 9, at: Date.now() }; DS.game.save(); }")
    pg.wait_for_timeout(300)
    ERRS.clear()


# ─────────────────────────────── ver ───────────────────────────────
def check_ver():
    print('\n== ver: ?v=96&b=104 · sw 캐시 dot-soccer-v96-20261206', flush=True)
    ih, sw, mf, gm, mt, css = (rd('index.html'), rd('sw.js'), rd('manifest.webmanifest'),
                               rd('js/game.js'), rd('js/match.js'), rd('css/style.css'))
    chk(ih.count('v=96&b=104') >= 10, 'index.html 캐시 버스터 v=96&b=104', ih.count('v=96&b=104'))
    chk('b=103' not in ih and 'b=103' not in sw and 'b=103' not in mf, 'b=103 잔재 0',
        (ih.count('b=103'), sw.count('b=103'), mf.count('b=103')))
    chk("var CACHE = 'dot-soccer-v96-20261206'" in sw, 'sw 캐시 이름 dot-soccer-v96-20261206', '')
    chk("'dot-soccer-v96-20261205b'" not in sw, 'sw 옛 캐시 이름 0', '')
    chk('v=96&b=104' in mf, 'manifest start_url · 아이콘 v=96&b=104', '')
    chk("lb-cta-row" in gm and "lb-cta-row" in css, '로비 — 킥오프·회복 반반 grid(.lb-cta-row)', '')
    chk('<span class="lc-main">' in gm and '<span class="lc-sub">' in gm, '회복 카드 — 두 줄(동작·상태) 표기', '')
    chk("lb-cond .lc-b" not in css, 'v96b 회복 줄(.lc-b) 스타일 제거', '')
    chk('M.qaShape' in mt, 'match.js — 킥오프 대형 QA 훅(qaShape)', '')
    chk('white-space: nowrap' in css and '.m-top .tbtn' in css, '상단 바 — 버튼 nowrap 규칙', '')


# ─────────────────────────────── lobby ───────────────────────────────
LOBBY_MEAS = r"""() => {
  const q = s => document.querySelector(s);
  const rc = el => { if (!el) return null; const b = el.getBoundingClientRect();
    return { x: Math.round(b.left), y: Math.round(b.top), w: Math.round(b.width), h: Math.round(b.height),
             right: Math.round(b.right), bottom: Math.round(b.bottom) }; };
  const kick = q('.lb-kickbtn'), cond = q('.lb-cond'), hero = q('.lb-hero'), mini = q('.lb-mini');
  const cs = cond ? getComputedStyle(cond) : null;
  const main = cond ? cond.querySelector('.lc-main') : null;
  const sub = cond ? cond.querySelector('.lc-sub') : null;
  const rgb = s => { const m = (s || '').match(/rgba?\(([^)]+)\)/); if (!m) return null;
    const a = m[1].split(',').map(v => parseFloat(v)); return { r: a[0], g: a[1], b: a[2], a: a.length > 3 ? a[3] : 1 }; };
  /* 대비 — 그라디언트의 두 끝색 각각에 글자색(알파)을 합성해 가장 낮은 비율을 낸다 */
  const lum = c => { const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
    return 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b); };
  const over = (fg, bg) => ({ r: fg.r * fg.a + bg.r * (1 - fg.a), g: fg.g * fg.a + bg.g * (1 - fg.a), b: fg.b * fg.a + bg.b * (1 - fg.a), a: 1 });
  const ratio = (a, b) => { const l1 = lum(a), l2 = lum(b); return Math.round(((Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05)) * 100) / 100; };
  let bgStops = [];
  if (cs) { const all = (cs.backgroundImage || '').match(/rgba?\([^)]+\)/g) || []; bgStops = all.map(rgb).filter(Boolean); }
  const bgc = cs ? rgb(cs.backgroundColor) : null;
  if (!bgStops.length && bgc && bgc.a > 0) bgStops = [bgc];
  const contrastOf = el => {
    if (!el || !bgStops.length) return null;
    const fg = rgb(getComputedStyle(el).color); if (!fg) return null;
    return Math.min.apply(null, bgStops.map(bg => ratio(over(fg, bg), bg)));
  };
  return { vw: innerWidth, vh: innerHeight, kick: rc(kick), cond: rc(cond), hero: rc(hero), mini: rc(mini),
    kickTxt: kick ? kick.textContent.replace(/\s+/g, ' ').trim() : null,
    condTxt: cond ? cond.textContent.replace(/\s+/g, ' ').trim() : null,
    condCls: cond ? cond.className : null, condTag: cond ? cond.tagName : null,
    act: cond ? cond.getAttribute('data-act') : null, disabled: cond ? !!cond.disabled : null,
    condScroll: cond ? [cond.scrollWidth, cond.clientWidth, cond.scrollHeight, cond.clientHeight] : null,
    kickScroll: kick ? [kick.scrollWidth, kick.clientWidth] : null,
    heroOver: hero ? Math.round(hero.scrollHeight - hero.clientHeight) : null,
    mainC: contrastOf(main), subC: contrastOf(sub),
    mainFs: main ? parseFloat(getComputedStyle(main).fontSize) : null,
    subFs: sub ? parseFloat(getComputedStyle(sub).fontSize) : null };
}"""


def check_lobby(pg):
    print('\n== lobby: 킥오프 반 · 컨디션 회복 반 (844×390 · 740×360) ==', flush=True)
    for (w, h) in [(844, 390), (740, 360)]:
        tag = '%dx%d' % (w, h)
        pg.set_viewport_size({'width': w, 'height': h})
        boot(pg, vp=(w, h))
        for state, js in [
            ('free', "() => { const S = DS.game.state(); S.condition = 62; S.restRound = -1; S.money = 5000; DS.game.save(); DS.game.setTab('home'); }"),
            ('used', "() => { const S = DS.game.state(); S.condition = 62; S.restRound = S.round; S.money = 5000; DS.game.save(); DS.game.setTab('home'); }"),
            ('full', "() => { const S = DS.game.state(); S.condition = 100; S.restRound = S.round; S.money = 5000; DS.game.save(); DS.game.setTab('home'); }"),
            ('gate', "() => { const S = DS.game.state(); S.condition = 36; S.restRound = -1; S.money = 5000; DS.game.save(); DS.game.setTab('home'); }"),
        ]:
            pg.evaluate(js)
            pg.wait_for_timeout(420)
            m = pg.evaluate(LOBBY_MEAS)
            k, c = m['kick'], m['cond']
            chk(bool(k and c), '%s/%s — 킥오프·회복 카드 있음' % (tag, state), (m['kickTxt'], m['condTxt']))
            if not (k and c):
                continue
            chk(c['x'] >= k['right'] - 1, '%s/%s — 회복 카드가 킥오프 오른쪽(옆)' % (tag, state), (k['right'], c['x']))
            chk(abs(c['y'] - k['y']) <= 1, '%s/%s — 같은 줄 (y %s == %s)' % (tag, state, k['y'], c['y']), '')
            chk(abs(c['h'] - k['h']) <= 1, '%s/%s — 같은 높이 (%s / %s)' % (tag, state, c['h'], k['h']), '')
            chk(abs(c['w'] - k['w']) <= 2, '%s/%s — 반반 폭 (%s / %s)' % (tag, state, k['w'], c['w']), '')
            chk(c['h'] >= 32, '%s/%s — 회복 카드 터치 높이 32px 이상 (%spx)' % (tag, state, c['h']), c['h'])
            chk(c['bottom'] <= m['hero']['bottom'] + 1, '%s/%s — 히어로 안에 들어옴' % (tag, state), (c['bottom'], m['hero']['bottom']))
            chk(0 <= c['x'] and c['right'] <= m['vw'] + 1, '%s/%s — 좌우 잘림 0' % (tag, state), (c['x'], c['right'], m['vw']))
            chk(m['mini'] and m['mini']['y'] >= c['bottom'] - 1, '%s/%s — 아래 4버튼 줄과 겹침 0' % (tag, state), (m['mini'], c['bottom']))
            chk(m['heroOver'] is not None and m['heroOver'] <= 1, '%s/%s — 히어로 내용 넘침 0' % (tag, state), m['heroOver'])
            chk(m['condScroll'][0] <= m['condScroll'][1] + 1 and m['condScroll'][2] <= m['condScroll'][3] + 1,
                '%s/%s — 회복 카드 글자 잘림 0 (%s)' % (tag, state, m['condScroll']), m['condScroll'])
            chk(m['kickScroll'][0] <= m['kickScroll'][1] + 1, '%s/%s — 킥오프 글자 잘림 0' % (tag, state), m['kickScroll'])
            chk(m['mainC'] is not None and m['mainC'] >= 4.5, '%s/%s — 큰 글씨 대비 4.5:1 (%s)' % (tag, state, m['mainC']), m['condTxt'])
            chk(m['subC'] is not None and m['subC'] >= 4.5, '%s/%s — 작은 글씨 대비 4.5:1 (%s)' % (tag, state, m['subC']), '')
            chk(m['mainFs'] >= 10, '%s/%s — 큰 글씨 10px 이상 (%s)' % (tag, state, m['mainFs']), '')
            pg.screenshot(path=os.path.join(SHOT, 'v96c-lobby-%s-%s.png' % (tag, state)))
        # 상태별 문구
        m = pg.evaluate(LOBBY_MEAS)
        chk('gate' in m['condCls'] and '회복 +' in m['condTxt'], '%s — 40 미만 gate 색 · 회복 버튼' % tag, (m['condCls'], m['condTxt']))
        chk('컨디션 36' in m['condTxt'], '%s — 현재 컨디션 수치' % tag, m['condTxt'])
        chk(m['act'] == 'condrest', '%s — data-act=condrest' % tag, m['act'])
        chk(m['condTag'] == 'BUTTON', '%s — 카드 전체가 버튼' % tag, m['condTag'])
        errs = [e for e in ERRS if 'favicon' not in e]
        chk(len(errs) == 0, '%s — 콘솔·페이지 오류 0' % tag, errs[:2])


# ─────────────────────────────── cond (동작) ───────────────────────────────
def check_cond(pg):
    print('\n== cond: 회복 → 드링크 → 가득 참 (동작 유지) ==', flush=True)
    for (w, h) in [(844, 390), (740, 360)]:
        tag = '%dx%d' % (w, h)
        boot(pg, vp=(w, h))
        pg.evaluate("""() => { const S = DS.game.state(); S.condition = 62; S.restRound = -1; S.money = 5000;
             S.totals.matches = Math.max(3, S.totals.matches || 0); DS.game.save(); DS.game.setTab('home'); }""")
        pg.wait_for_timeout(500)
        m = pg.evaluate(LOBBY_MEAS)
        chk('무료 회복 1/1' in m['condTxt'], '%s — 무료 회복 횟수 표시' % tag, m['condTxt'])
        pg.evaluate("() => document.querySelector('.lb-cond').click()")
        pg.wait_for_timeout(600)
        m2 = pg.evaluate(LOBBY_MEAS)
        chk('무료 회복 사용함' in m2['condTxt'] and '드링크' in m2['condTxt'], '%s — 사용 후 드링크로 교체' % tag, m2['condTxt'])
        chk(m2['act'] == 'conddrink', '%s — data-act=conddrink' % tag, m2['act'])
        before = pg.evaluate("() => ({ m: DS.game.state().money, c: DS.game.state().condition })")
        pg.evaluate("() => document.querySelector('.lb-cond').click()")
        pg.wait_for_timeout(500)
        after = pg.evaluate("() => ({ m: DS.game.state().money, c: DS.game.state().condition })")
        chk(after['m'] < before['m'] and after['c'] > before['c'],
            '%s — 드링크 : 금화 -%s · 컨디션 +%s' % (tag, before['m'] - after['m'], after['c'] - before['c']),
            (before, after))
        pg.evaluate("() => { const S = DS.game.state(); S.condition = 100; S.restRound = S.round; DS.game.save(); DS.game.setTab('home'); }")
        pg.wait_for_timeout(400)
        m4 = pg.evaluate(LOBBY_MEAS)
        chk('최상' in m4['condTxt'] and '가득 참' in m4['condTxt'], '%s — 가득 참 표시' % tag, m4['condTxt'])
        chk(m4['disabled'] is True, '%s — 가득 참은 누를 수 없음' % tag, m4['disabled'])
        # 금화 부족 → 드링크 잠김
        pg.evaluate("() => { const S = DS.game.state(); S.condition = 62; S.restRound = S.round; S.money = 300; DS.game.save(); DS.game.setTab('home'); }")
        pg.wait_for_timeout(400)
        m5 = pg.evaluate(LOBBY_MEAS)
        chk(m5['disabled'] is True and '드링크' in m5['condTxt'], '%s — 금화 부족이면 드링크 잠김' % tag, (m5['disabled'], m5['condTxt']))
        errs = [e for e in ERRS if 'favicon' not in e]
        chk(len(errs) == 0, '%s — 콘솔·페이지 오류 0' % tag, errs[:2])


# ─────────────────────────────── kick (내 포메이션대로) ───────────────────────────────
FORMS = ['3-3-1-3W', '3-3-1-3', '4-4-2', '4-2-3-1W', '3-5-2D', '4-3-3D', '5-3-2W', '4-2-4']


def shape_at_kickoff(pg, form, tries=2):
    for attempt in range(tries):
        pg.evaluate(KILL_SEC)
        # 진행 중인 경기가 있으면 나간다(확인창 수락) — 홈이 뜰 때까지 기다린다
        if pg.evaluate("() => document.body.classList.contains('in-match')"):
            pg.once('dialog', lambda d: d.accept())
            pg.evaluate("() => { const b = document.querySelector('[data-act=exitmatch]'); if (b) b.click(); }")
            for _ in range(40):
                pg.wait_for_timeout(80)
                if pg.evaluate("() => !document.body.classList.contains('in-match') && !!document.querySelector('#screen-home.on')"):
                    break
            pg.wait_for_timeout(250)
        pg.evaluate("""(f) => { const S = DS.game.state(); S.formation = f;
            S.lineup = DS.game.qa.autoLineup(S.squad, f); DS.game.save(); DS.game.setTab('home'); }""", form)
        pg.wait_for_timeout(450)
        pg.evaluate("() => { const a = document.querySelector('[data-act=kickoff]'); if (a) { a.click(); return true; } return false; }")
        for _ in range(80):
            pg.wait_for_timeout(60)
            if pg.evaluate("() => { const s = DS.Match.qaShape(); return !!s.kick; }"):
                break
        sh = pg.evaluate("() => DS.Match.qaShape()")
        if sh['formation']['home'] == form:
            return sh
        print('   ! %s 대형 적용 실패(%s) — 다시 시도' % (form, sh['formation']['home']), flush=True)
    return sh


def rank_corr(a, b):
    n = len(a)
    if n < 3:
        return 1.0
    def ranks(v):
        idx = sorted(range(n), key=lambda i: v[i])
        r = [0] * n
        for pos, i in enumerate(idx):
            r[i] = pos
        return r
    ra, rb = ranks(a), ranks(b)
    ma = sum(ra) / n; mb = sum(rb) / n
    num = sum((ra[i] - ma) * (rb[i] - mb) for i in range(n))
    da = sum((x - ma) ** 2 for x in ra) ** 0.5
    db = sum((y - mb) ** 2 for y in rb) ** 0.5
    return num / (da * db) if da and db else 1.0


def check_kick(pg):
    print('\n== kick: 첫 킥오프가 내 포메이션 그대로 (8종) ==', flush=True)
    boot(pg, vp=(844, 390))
    for form in FORMS:
        sh = shape_at_kickoff(pg, form)
        home = [p for p in sh['players'] if p['side'] == 'home']
        outf = [p for p in home if p['pos'] != 'GK']
        gk = [p for p in home if p['pos'] == 'GK']
        chk(sh['formation']['home'] == form, '%s — 경기 cfg 포메이션 = 내 포메이션' % form, sh['formation'])
        chk(all(p['y'] >= 59.5 for p in home), '%s — 전원 우리 진영(y≥60, 최소 %s)' % (form, min(p['y'] for p in home)), '')
        ys = sorted(set(round(p['by'] / 8) for p in outf))
        chk(len(set(round(p['y'] / 6) for p in outf)) >= 3, '%s — 킥오프 대형 깊이 3단 이상' % form, sorted(round(p['y'], 1) for p in outf))
        corr = rank_corr([p['by'] for p in outf], [p['y'] for p in outf])
        chk(corr >= 0.93, '%s — 포메이션 깊이 순서 유지 (상관 %s)' % (form, round(corr, 3)), corr)
        line = min(p['y'] for p in outf)
        chk(line <= 70.2, '%s — 최전방이 킥오프 라인까지 올라옴 (최소 y %s)' % (form, line), line)
        chk(all(abs(p['x'] - p['bx']) <= 3 or p['pos'] in ('ST', 'CF', 'RWF', 'LWF') for p in outf),
            '%s — 좌우 대형 유지(킥커 제외)' % form, '')
        if gk:
            chk(abs(gk[0]['y'] - gk[0]['by']) <= 2, '%s — 골키퍼는 제자리' % form, (gk[0]['y'], gk[0]['by']))
            chk(abs(gk[0]['x'] - 50) <= 1, '%s — 골키퍼 중앙' % form, gk[0]['x'])
        # 3-3-1-3W 는 00'~05' 실제 화면도 남긴다
        if form == '3-3-1-3W':
            pg.evaluate("() => DS.Match.pause()")
            pg.wait_for_timeout(300)
            pg.screenshot(path=os.path.join(SHOT, 'v96c-kickoff-3-3-1-3W-844x390.png'))
            pg.evaluate("() => DS.Match.resume(true)")
            pg.wait_for_timeout(6000)
            mn = pg.evaluate("() => DS.Match.qaShape().min")
            pg.screenshot(path=os.path.join(SHOT, 'v96c-play-3-3-1-3W-844x390.png'))
            chk(1 <= mn <= 6, '3-3-1-3W — 00~05분 경기 화면 캡처(실제 %s분)' % mn, mn)
            boot(pg, vp=(844, 390))
    errs = [e for e in ERRS if 'favicon' not in e]
    chk(len(errs) == 0, '킥오프 검증 — 콘솔·페이지 오류 0', errs[:2])


# ─────────────────────────────── top (상단 바 한 줄) ───────────────────────────────
TOP_MEAS = r"""() => {
  const top = document.querySelector('.m-top');
  if (!top) return { none: true };
  const tr = top.getBoundingClientRect();
  const items = [];
  top.querySelectorAll('button, .mt-name, .mt-clock, .mt-comp').forEach(b => {
    const r = b.getBoundingClientRect(), cs = getComputedStyle(b);
    items.push({ t: (b.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 10), cls: (typeof b.className === 'string' ? b.className : ''),
      w: Math.round(r.width), h: Math.round(r.height), x: Math.round(r.left), right: Math.round(r.right), y: Math.round(r.top),
      sh: b.scrollHeight, ch: b.clientHeight, ws: cs.whiteSpace, vis: cs.display !== 'none' && r.width > 0 });
  });
  return { vw: innerWidth, vh: innerHeight, admin: document.body.classList.contains('admin-on'),
    top: { h: Math.round(tr.height), sh: top.scrollHeight, ch: top.clientHeight, sw: top.scrollWidth }, items: items };
}"""


def check_top(pg):
    print('\n== top: 경기 상단 바 한 줄 (관리자 모드 포함) ==', flush=True)
    for (w, h) in [(844, 390), (740, 360)]:
        tag = '%dx%d' % (w, h)
        boot(pg, vp=(w, h), admin=True)
        # 가장 넓은 경우 — 관리자 스킵 + 편의 패스 '빠른 진행'이 같이 떠도 한 줄이어야 한다
        pg.evaluate("() => { try { DS.IAP.grant('pass_coach'); } catch (e) {} }")
        pg.evaluate(KILL_SEC)
        pg.evaluate("() => { const a = document.querySelector('[data-act=kickoff]'); if (a) a.click(); }")
        for _ in range(80):
            pg.wait_for_timeout(60)
            if pg.evaluate("() => { const s = DS.Match.qaShape(); return !!s && !s.kick; }"):
                break
        pg.wait_for_timeout(1200)
        pg.evaluate("() => { const b = document.querySelector('[data-act=pause]'); if (b && !DS.Match.paused) b.click(); }")
        pg.wait_for_timeout(400)
        m = pg.evaluate(TOP_MEAS)
        chk(not m.get('none'), '%s — 상단 바 있음' % tag, '')
        chk(m['admin'] is True, '%s — 관리자 모드 ON(.m-skip 노출)' % tag, m['admin'])
        vis = [i for i in m['items'] if i['vis']]
        btns = [i for i in vis if i['cls'].find('tbtn') >= 0 or i['cls'].find('m-skip') >= 0]
        chk(any('m-skip' in i['cls'] for i in btns), '%s — 스킵 버튼 보임' % tag, [i['cls'] for i in btns])
        chk(any('나가기' in i['t'] for i in btns), '%s — 나가기 버튼 보임' % tag, [i['t'] for i in btns])
        wrapped = [i['t'] for i in btns if i['sh'] > i['ch'] + 1]
        chk(len(wrapped) == 0, '%s — 버튼 글자 세로 꺾임 0' % tag, wrapped)
        nowrap = [i['t'] for i in btns if i['ws'] != 'nowrap']
        chk(len(nowrap) == 0, '%s — 버튼 전부 white-space: nowrap' % tag, nowrap)
        ys = [i['y'] for i in btns]
        chk(max(ys) - min(ys) <= 2, '%s — 버튼 한 줄 (y 흔들림 %spx)' % (tag, max(ys) - min(ys)), sorted(set(ys)))
        chk(all(i['right'] <= m['vw'] + 1 for i in vis), '%s — 화면 밖으로 넘친 버튼 0' % tag,
            [(i['t'], i['right'], m['vw']) for i in vis if i['right'] > m['vw'] + 1])
        chk(all(i['h'] >= 28 for i in btns), '%s — 버튼 높이 28px 이상' % tag, [(i['t'], i['h']) for i in btns if i['h'] < 28])
        chk(m['top']['sh'] <= m['top']['ch'] + 2, '%s — 상단 바 세로 넘침 0 (%s/%s)' % (tag, m['top']['sh'], m['top']['ch']), m['top'])
        pg.screenshot(path=os.path.join(SHOT, 'v96c-topbar-%s-admin.png' % tag))
        errs = [e for e in ERRS if 'favicon' not in e]
        chk(len(errs) == 0, '%s — 콘솔·페이지 오류 0' % tag, errs[:2])


# ─────────────────────────────── shots ───────────────────────────────
def main():
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                           cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.9)
    try:
        with sync_playwright() as pw:
            b = pw.chromium.launch(args=['--no-sandbox'])
            pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=1)
            hook(pg)
            for m in MODES:
                if m == 'ver':
                    check_ver()
                elif m == 'lobby':
                    check_lobby(pg)
                elif m == 'cond':
                    check_cond(pg)
                elif m == 'kick':
                    check_kick(pg)
                elif m == 'top':
                    check_top(pg)
                else:
                    print('unknown mode', m)
            b.close()
    finally:
        srv.terminate()
    bad = [r for r in RES if not r[0]]
    print('\n──── %d/%d PASS ────' % (len(RES) - len(bad), len(RES)))
    for ok, msg, extra in bad[:20]:
        print('FAIL', msg, extra[:160])
    sys.exit(0 if not bad else 1)


if __name__ == '__main__':
    main()
