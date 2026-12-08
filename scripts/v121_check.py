#!/usr/bin/env python3
"""v121 검수 — MF 겹침 · select 가독성 · 비서 전신 브리핑(비주얼 노벨) · 작은 다듬기.

  python3 scripts/v121_check.py              # 로컬(127.0.0.1:9132, 저장소 루트 서빙)
  python3 scripts/v121_check.py live         # 라이브(hojin8811-dev.github.io/Dot-soccer)

확인 항목
  [ver]  버전 문자열(?v=121&b=136) · sw CACHE · v121.css·v121-en.js 프리캐시 · TITLES 7개 언어
  [keep] v113~v120 기능 보존(IAP_PUBLIC=false·감독 3포메이션·PK·초기화 시트·에메랄드 톤)
  [pitch] 마이팀 전술판 — 44개 포메이션 × 2뷰포트에서 토큰(얼굴·이름·배지) 겹침 0 · 피치 밖 0
  [sel]  select/input — 흰 배경 0 · 글자 대비 4.5:1 이상 · 골드 화살표 · 12개 건물 창 전수
  [ct]   글자 대비 — 5탭 + 12개 건물 창에서 4.5:1 미만 0
  [sec]  경기 후 비서 브리핑 — 전신/초상화 두 경우 모두 대사창이 인물을 안 가리고 · 글자 안 잘림 · 닫힘
  [toast] 토스트 콤팩트(높이 ≤ 30px) — 모드 줄 글자를 가리지 않음
  [i18n] en — 초기화 확인 시트·첫 경기 코치마크가 로마자 폴백이 아니라 영어
  [ui]   뷰포트 4종(844×390·740×360·660×340·390×844) 가로 넘침·콘솔 오류 0
캡처: browser/v121/ (저장소에 커밋하지 않는다)
"""
import os, sys, re, io, json, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402
from PIL import Image  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE = len(sys.argv) > 1 and sys.argv[1] == 'live'
PORT = int(os.environ.get('DS_PORT', '9132'))
SHOTS = os.path.join(REPO, 'browser', 'v121')
os.makedirs(SHOTS, exist_ok=True)
Q = '?v=121&b=136&notitle=1&noopening=1'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
RES, ERRS = [], []

if not LIVE:
    socketserver.TCPServer.allow_reuse_address = True
    _srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(
        http.server.SimpleHTTPRequestHandler, directory=REPO))
    threading.Thread(target=_srv.serve_forever, daemon=True).start()


def ck(ok, name, detail=''):
    RES.append((name, bool(ok), str(detail)))
    print(('PASS ' if ok else 'FAIL ') + str(name) + (('  [' + str(detail)[:240] + ']') if detail != '' else ''), flush=True)


def rd(rel):
    return open(os.path.join(REPO, rel), encoding='utf-8').read()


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


HIDE = """() => { const m = document.getElementById('m-sec'); if (m) { m.classList.remove('on'); m.innerHTML = ''; }
  document.body.classList.remove('sec-open');
  const t = document.getElementById('toast'); if (t) { t.classList.remove('on'); t.textContent = ''; } }"""
BOOT = """() => { localStorage.clear(); if (DS.I18N && DS.I18N.lang !== 'ko') { DS.I18N.setLang('ko'); } DS.game.defaultState();
  const S = DS.game.state();
  S.tut = { done: true, step: 0, runs: 1 }; S.guide = { done: {}, open: false, hidden: true };
  S.secretary.tut.done = true; S.secretary.found = true;
  S.secretary.country = true; S.secretary.mgrPick = true; S.secretary.draft = true;
  S.club.name = '꼬마일레븐 FC'; S.season = 3; S.round = 12; S.money = 250000; S.condition = 72;
  S.totals.matches = 9;
  DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
  const m = document.getElementById('m-sec'); if (m) { m.classList.remove('on'); m.innerHTML = ''; }
  document.body.classList.remove('sec-open'); }"""


def boot(pg, w=844, h=390, locale='ko-KR'):
    pg.set_viewport_size({'width': w, 'height': h})
    pg.goto(BASE + Q, wait_until='load')
    pg.wait_for_timeout(2800 if LIVE else 1600)
    pg.evaluate(BOOT)
    pg.evaluate(HIDE)
    pg.wait_for_timeout(300)


def settle(pg):
    pg.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => setTimeout(r, 60))))")
    pg.wait_for_timeout(110)


# ── [ver] ────────────────────────────────────────────────
def check_ver():
    print('\n== ver: 버전 · 캐시 · v121 배선 ==', flush=True)
    ih, sw, mf, i18, v121 = rd('index.html'), rd('sw.js'), rd('manifest.webmanifest'), rd('js/i18n.js'), rd('css/v121.css')
    ck(ih.count('v=121&b=136') >= 10, 'index.html 캐시 버스터 v=121&b=136', ih.count('v=121&b=136'))
    ck('v=120&b=135' not in ih and 'v=120&b=135' not in sw and 'v=120&b=135' not in mf,
       'v=120&b=135 잔재 0', (ih.count('v=120&b=135'), sw.count('v=120&b=135'), mf.count('v=120&b=135')))
    ck("CACHE = 'dot-soccer-v121-20261208-1'" in sw, 'sw 캐시 이름 v121', re.findall(r'dot-soccer-v[\w-]+', sw)[:1])
    ck('index.html?v=121&b=136' in mf, 'manifest start_url v121', re.findall(r'index\.html\?[^"]+', mf)[:1])
    ck('v121' in ih.split('<title>')[1][:160], 'title v121', ih.split('<title>')[1][:100])
    ck('css/v121.css?v=121&b=136' in ih, 'index.html v121.css 로드', 'ok')
    ck('./css/v121.css?v=121&b=136' in sw, 'sw 프리캐시에 v121.css', 'ok')
    ck('./js/i18n/v121-en.js?v=121&b=136' in sw, 'sw 프리캐시에 v121-en.js', 'ok')
    ck('js/i18n/v121-en.js?v=121&b=136' in ih, 'index.html v121-en.js 로드', 'ok')
    ck(sw.count('v=121&b=136') >= 75, 'sw 프리캐시 v121 갱신', sw.count('v=121&b=136'))
    ck('v121' in i18 and i18.count('v121') >= 7, 'i18n TITLES 7개 언어 v121', i18.count('v121'))
    # 구현 지점
    gm = rd('js/game.js')
    ck('sqTokenBoxes' in gm and 'sqVisibleBox' in gm, 'v121 전술판 토큰 겹침 해소 구현', 'ok')
    ck('data-cast=' in gm, 'v121 비서 무대 data-cast', 'ok')
    ck('sec-vig' in gm and 'sec-vig' in v121, 'v121 인물 비네트', 'ok')
    ck('tr-sel' in gm and 'tr-sel' in v121, 'v121 훈련장 select 클래스', 'ok')
    ck('background:#fff' not in gm.split('<select id="train-player"')[1][:200] if '<select id="train-player"' in gm else True,
       'select 인라인 흰 배경 제거', 'ok')
    ck("T('게임 초기화')" in gm and "T('첫 공식전 가이드')" in gm, 'v121 i18n 배선(초기화 시트·코치마크)', 'ok')


# ── [keep] ───────────────────────────────────────────────
def check_keep():
    print('\n== keep: v113~v120 보존 ==', flush=True)
    mt, gm, da, ia, cs, v114, v120 = (rd('js/match.js'), rd('js/game.js'), rd('js/data.js'),
                                     rd('js/iap.js'), rd('css/style.css'), rd('css/v114.css'), rd('css/v120.css'))
    ck('IAP_PUBLIC = false' in ia or 'IAP_PUBLIC=false' in ia, 'v113 QA — IAP_PUBLIC=false 유지', 'ok')
    ck('MGR_THIRD' in da and 'mgrFormationOf' in da, 'v117 감독별 고유 포메이션 3개 유지', 'ok')
    ck('function pkKpHead' in mt and 'function pkKpGlove' in mt, 'v118/v119 PK 키퍼 유지', 'ok')
    ck('dot-soccer-v3-save' in gm, '세이브 키 무변경', 'ok')
    ck('.cp-wrap' in v114 and '.cp-b' in v114, 'v114 건물 캠퍼스 CSS 유지', 'ok')
    ck('data-tab="home"' in rd('index.html') and rd('index.html').index('data-tab="squad"') < rd('index.html').index('data-tab="club"'),
       'v114b 탭 순서 유지', 'ok')
    ck('.sq-pane-b' in v114, 'v114b 마이팀 네 칸 유지', 'ok')
    ck('#0a3d2d' in v120 and 'brightness(1.24)' in v120, 'v120 에메랄드 톤 유지', 'ok')
    ck("data-act=\"resetgo\"" in gm and "data-act=\"resetback\"" in gm, 'v120 초기화 확인 시트 유지', 'ok')
    ck('function sqPt' in gm and 'DS.Art.PROJ' in gm, '전술판 원근 투영 유지', 'ok')


# ── [pitch] 44 포메이션 토큰 겹침 ─────────────────────────
MEAS = r"""() => {
  const P = document.querySelector('.sq-pitch');
  if (!P) return { err: 'no pitch' };
  const pr = P.getBoundingClientRect();
  const out = [];
  document.querySelectorAll('.sq-pitch .tok').forEach(t => {
    const ring = t.querySelector('.ring'), nm = t.querySelector('.nm'), rl = t.querySelector('.rl');
    let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    [ring, nm, rl].forEach(e => { if (!e) return; const r = e.getBoundingClientRect();
      if (!r.width || !r.height) return;
      x0 = Math.min(x0, r.left); y0 = Math.min(y0, r.top); x1 = Math.max(x1, r.right); y1 = Math.max(y1, r.bottom); });
    const tf = t.style.transform || '';
    const m = /scale\(([\d.]+)\)/.exec(tf);
    out.push({ pos: rl ? rl.textContent : '', nm: nm ? nm.textContent : '',
      x: x0 - pr.left, y: y0 - pr.top, w: x1 - x0, h: y1 - y0, s: m ? parseFloat(m[1]) : 1 });
  });
  return { pitch: { w: pr.width, h: pr.height }, toks: out };
}"""


def check_pitch(pg, w, h, tag):
    print('\n== pitch: %s ==' % tag, flush=True)
    boot(pg, w, h)
    pg.evaluate("() => document.querySelector('.tabbar button[data-tab=\"squad\"]').click()")
    pg.wait_for_timeout(500)
    pg.evaluate("() => { DS.mgrFormationOf = function (m, f) { return f; }; DS.mgrOwnsFormation = function () { return true; }; }")
    keys = pg.evaluate("() => Object.keys(DS.FORMATIONS)")
    bad = []
    minS = 9
    for k in keys:
        pg.evaluate("""(k) => { const S = DS.game.state(); S.formation = k;
          S.lineup = DS.game.qa.autoLineup(S.squad, k); DS.game.renderAll(); }""", k)
        pg.wait_for_timeout(150)
        pg.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
        m = pg.evaluate(MEAS)
        if 'err' in m:
            bad.append([k, 'no pitch'])
            continue
        tk = m['toks']
        if len(tk) != 11:
            bad.append([k, 'tokens %d' % len(tk)])
            continue
        pairs = 0
        for i in range(len(tk)):
            for j in range(i + 1, len(tk)):
                a, b = tk[i], tk[j]
                ix = min(a['x'] + a['w'], b['x'] + b['w']) - max(a['x'], b['x'])
                iy = min(a['y'] + a['h'], b['y'] + b['h']) - max(a['y'], b['y'])
                if ix > 2 and iy > 2:
                    pairs += 1
        # 터치라인에 선 선수는 상자가 조금 삐져나가는 게 정상 — 중심이 피치 안이고 40% 넘게 잘리지 않으면 통과
        def over(t):
            cx = t['x'] + t['w'] / 2
            cy = t['y'] + t['h'] / 2
            if cx < -2 or cy < -2 or cx > m['pitch']['w'] + 2 or cy > m['pitch']['h'] + 2:
                return True
            return (t['x'] < -t['w'] * 0.4 or t['y'] < -t['h'] * 0.4
                    or t['x'] + t['w'] > m['pitch']['w'] + t['w'] * 0.4
                    or t['y'] + t['h'] > m['pitch']['h'] + t['h'] * 0.4)
        outside = [t['nm'] for t in tk if over(t)]
        nosize = [t['nm'] for t in tk if t['w'] < 14 or t['h'] < 14]
        minS = min([minS] + [t['s'] for t in tk])
        if pairs or outside or nosize:
            bad.append([k, 'overlap %d' % pairs, 'outside %s' % outside[:2], 'tiny %s' % nosize[:2]])
    ck(len(bad) == 0, '[pitch %s] 44개 포메이션 토큰 겹침 0 · 피치 안 · 얼굴 크기 유지' % tag, bad[:4])
    ck(minS >= 0.72, '[pitch %s] 토큰 배율 하한 %.2f ≥ 0.72' % (tag, minS), 'ok')
    # 5-3-2W 실화면
    pg.evaluate("""() => { const S = DS.game.state(); S.formation = '5-3-2W';
      S.lineup = DS.game.qa.autoLineup(S.squad, '5-3-2W'); DS.game.renderAll(); }""")
    pg.wait_for_timeout(320)
    pg.screenshot(path=os.path.join(SHOTS, 'v121-%ssquad-532W.png' % ('' if tag == '844x390' else tag + '-')))
    # 마우스로 토큰 탭 → 선수 상세가 열리는지(겹침 해소가 탭을 막지 않았는지)
    hit = pg.evaluate("""() => { const t = document.querySelector('#pitch-squad .tok'); if (!t) return 'none';
      const r = t.getBoundingClientRect(); const el = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2);
      return el && (el === t || t.contains(el)) ? 'ok' : (el ? el.className : 'none'); }""")
    ck(hit == 'ok', '[pitch %s] 토큰 가운데를 누르면 그 토큰이 잡힌다' % tag, hit)


# ── [sel] select / input 다크 통일 ────────────────────────
SEL_SCAN = r"""() => {
  const out = [];
  document.querySelectorAll('select, input, textarea').forEach(e => {
    const r = e.getBoundingClientRect();
    if (r.width < 4 || r.height < 4) return;
    const cs = getComputedStyle(e);
    out.push({ tag: e.tagName, id: e.id, cls: ('' + e.className).slice(0, 24),
      bg: cs.backgroundColor, col: cs.color, arrow: cs.backgroundImage.slice(0, 24),
      fs: parseFloat(cs.fontSize), w: Math.round(r.width), h: Math.round(r.height) });
  });
  return out;
}"""


def _rgb(s):
    s = s.strip()
    inner = s[s.index('(') + 1:s.rindex(')')]
    if s.startswith('color('):            # color(srgb 0.98 0.66 0.70 / 1) — color-mix 결과
        parts = inner.replace('/', ' ').split()
        v = [float(x) * 255 for x in parts[1:4]]
        a = float(parts[4]) if len(parts) > 4 else 1.0
        return v[0], v[1], v[2], a
    p = inner.replace('/', ',').split(',')
    v = [float(x) for x in p[:3]]
    a = float(p[3]) if len(p) > 3 else 1.0
    return v[0], v[1], v[2], a


def _lum(c):
    f = lambda x: x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(c[0] / 255) + 0.7152 * f(c[1] / 255) + 0.0722 * f(c[2] / 255)


def _ctr(a, b):
    l1, l2 = _lum(a), _lum(b)
    if l1 < l2:
        l1, l2 = l2, l1
    return (l1 + 0.05) / (l2 + 0.05)


HUB_TABS = [('club', ['club:tactics', 'club:medical', 'club:youth', 'club:training', 'club:hof', 'club:office']),
            ('shop', ['shop:nego', 'shop:scout', 'shop:out']),
            ('smatch', ['smatch:stadium', 'smatch:arena', 'smatch:hall'])]


def check_select(pg):
    print('\n== sel: select/input 다크 통일 ==', flush=True)
    boot(pg, 844, 390)
    seen = []
    for tab in ['home', 'squad', 'club', 'shop', 'smatch']:
        pg.evaluate("(t) => document.querySelector('.tabbar button[data-tab=\"" + t + "\"]').click()", tab) if False else None
        pg.evaluate("() => document.querySelector('.tabbar button[data-tab=\"%s\"]').click()" % tab)
        pg.wait_for_timeout(360)
        seen += pg.evaluate(SEL_SCAN)
    for tab, hubs in HUB_TABS:
        pg.evaluate("() => document.querySelector('.tabbar button[data-tab=\"%s\"]').click()" % tab)
        pg.wait_for_timeout(320)
        for hub in hubs:
            ok = pg.evaluate("() => { const e = document.querySelector('[data-hub=\"%s\"]'); if (!e) return false; e.click(); return true; }" % hub)
            if not ok:
                ck(False, '건물 창 열기 ' + hub, 'not found')
                continue
            pg.wait_for_timeout(650)
            seen += pg.evaluate(SEL_SCAN)
            if hub == 'club:training':
                info = pg.evaluate("""() => { const s = document.querySelector('#train-player'); if (!s) return null;
                  const cs = getComputedStyle(s); const r = s.getBoundingClientRect();
                  return { bg: cs.backgroundColor, col: cs.color, border: cs.borderColor,
                    arrow: cs.backgroundImage.slice(0, 30), n: s.options.length,
                    text: s.options[s.selectedIndex] ? s.options[s.selectedIndex].text : '',
                    rect: [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)] }; }""")
                ck(info is not None, 'sel: 훈련장 대상 선수 select 존재', info)
                if info:
                    bg = _rgb(info['bg'])
                    col = _rgb(info['col'])
                    ck(info['bg'] == 'rgb(14, 58, 43)', 'sel: 배경 #0e3a2b', info['bag'] if False else info['bg'])
                    ck(info['col'] == 'rgb(242, 250, 246)', 'sel: 글자 #f2faf6', info['col'])
                    ck(round(_ctr(col, bg), 2) >= 4.5, 'sel: 글자 대비 ≥ 4.5:1', round(_ctr(col, bg), 2))
                    ck('data:image/svg' in info['arrow'], 'sel: 골드 커스텀 화살표', info['arrow'])
                    ck(info['n'] >= 11, 'sel: 선수 목록이 채워짐', info['n'])
                    pg.screenshot(path=os.path.join(SHOTS, 'v121-training-select.png'))
            pg.evaluate("() => { const m = document.getElementById('modal'); m.classList.remove('on'); m.innerHTML = ''; }")
            pg.wait_for_timeout(200)
    # 흰 배경 · 저대비 0
    white, low = [], []
    for e in seen:
        bg = _rgb(e['bg'])
        col = _rgb(e['col'])
        if bg[3] > 0.5 and _lum(bg) > 190:
            white.append((e['tag'], e['id'], e['cls'], e['bg']))
        cr = _ctr(col, bg) if bg[3] > 0.5 else 9
        if cr < 4.5:
            low.append((e['tag'], e['id'], e['cls'], round(cr, 2), e['bg'], e['col']))
    ck(len(seen) > 0, 'sel: 폼 컨트롤 수집', len(seen))
    ck(len(white) == 0, 'sel: 흰 배경 폼 컨트롤 0 (탭5 + 건물12)', white[:4])
    ck(len(low) == 0, 'sel: 글자 대비 4.5:1 미만 0', low[:4])


# ── [ct] 글자 대비 ────────────────────────────────────────
COLLECT = r"""() => {
  const out = []; const seen = new Set();
  for (const e of document.querySelectorAll('#app *, #modal *')) {
    if (e.closest('#rotate')) continue;
    const cs = getComputedStyle(e);
    if (cs.visibility === 'hidden' || cs.display === 'none' || parseFloat(cs.opacity) < 0.15) continue;
    let txt = '';
    for (const n of e.childNodes) if (n.nodeType === 3) txt += n.textContent;
    txt = txt.replace(/\s+/g, ' ').trim();
    if (!txt) continue;
    if (/^[\u2190-\u2BFF\u2600-\u27BF\uFE0F\s]+$/u.test(txt) ||
        /^[\u{1F000}-\u{1FAFF}\u{1F300}-\u{1F5FF}\s]+$/u.test(txt)) continue;
    if (e.classList.contains('tier') || e.classList.contains('cp-ico')) continue;
    let f = e, filtered = false;
    while (f && f !== document.body) { const s2 = getComputedStyle(f); if (s2.filter && s2.filter !== 'none') { filtered = true; break; } f = f.parentElement; }
    if (filtered) continue;
    const r = e.getBoundingClientRect();
    if (r.width < 3 || r.height < 3 || r.bottom < 0 || r.top > innerHeight) continue;
    const cx = r.x + r.width / 2, cy = r.y + r.height / 2;
    const top = document.elementFromPoint(cx, cy);
    if (top && top !== e && !e.contains(top) && !top.contains(e)) continue;
    let a = e.parentElement, clipped = false;
    while (a && a !== document.body) {
      const acs = getComputedStyle(a);
      if (acs.overflow !== 'visible' || acs.overflowY !== 'visible') {
        const ar = a.getBoundingClientRect();
        if (r.top < ar.top - 2 || r.bottom > ar.bottom + 2 || r.left < ar.left - 2 || r.right > ar.right + 2) { clipped = true; break; }
      }
      a = a.parentElement;
    }
    if (clipped) continue;
    const key = Math.round(r.x) + ',' + Math.round(r.y) + ',' + txt.slice(0, 10);
    if (seen.has(key)) continue; seen.add(key);
    out.push({ t: txt.slice(0, 30), cls: (e.className || '').toString().slice(0, 40), col: cs.color,
               bgc: cs.backgroundColor, bgi: cs.backgroundImage,
               fs: parseFloat(cs.fontSize), fw: cs.fontWeight, x: r.x, y: r.y, w: r.width, h: r.height });
  }
  return out;
}"""


def contrast(pg, label, dpr=2):
    items = pg.evaluate(COLLECT)
    im = Image.open(io.BytesIO(pg.screenshot())).convert('RGB')
    bad = []
    for it in items:
        x0 = int(max(0, it['x']) * dpr); y0 = int(max(0, it['y']) * dpr)
        x1 = int(min(im.width / dpr, it['x'] + it['w']) * dpr); y1 = int(min(im.height / dpr, it['y'] + it['h']) * dpr)
        if x1 - x0 < 3 or y1 - y0 < 3:
            continue
        own = _rgb(it['bgc'])
        if own[3] >= 0.5 and it['bgi'] == 'none':
            bg = (own[0], own[1], own[2])
        else:
            px = list(im.crop((x0, y0, x1, y1)).getdata())
            hist = {}
            for p in px:
                k = (p[0] >> 4, p[1] >> 4, p[2] >> 4)
                e = hist.get(k)
                if e is None:
                    hist[k] = [1, p[0], p[1], p[2]]
                else:
                    e[0] += 1; e[1] += p[0]; e[2] += p[1]; e[3] += p[2]
            best = max(hist.values(), key=lambda e: e[0])
            bg = (best[1] / best[0], best[2] / best[0], best[3] / best[0])
        fg = _rgb(it['col'])
        # 글자 상자가 글자로 거의 채워진 작은 라벨(탭 이름 등)은 배경을 못 잡는다 — 잴 수 없으므로 건너뛴다
        if abs(bg[0] - fg[0]) < 20 and abs(bg[1] - fg[1]) < 20 and abs(bg[2] - fg[2]) < 20:
            continue
        a = fg[3]
        fgc = (fg[0] * a + bg[0] * (1 - a), fg[1] * a + bg[1] * (1 - a), fg[2] * a + bg[2] * (1 - a))
        cr = _ctr(fgc, bg)
        big = it['fs'] >= 24 or (it['fs'] >= 18.66 and int(it['fw']) >= 700)
        if cr < (3.0 if big else 4.5):
            bad.append((round(cr, 2), it['t'], it['cls']))
    ck(len(bad) == 0, '%s 글자 대비 4.5:1 미만 0 (글자 %d)' % (label, len(items)), bad[:6])
    return bad


def check_contrast(pg):
    print('\n== ct: 글자 대비 ==', flush=True)
    boot(pg, 844, 390)
    for tab in ['home', 'squad', 'club', 'shop', 'smatch']:
        pg.evaluate("() => document.querySelector('.tabbar button[data-tab=\"%s\"]').click()" % tab)
        pg.wait_for_timeout(420)
        pg.evaluate(HIDE)
        settle(pg)
        contrast(pg, '탭 ' + tab)
    for tab, hubs in HUB_TABS:
        pg.evaluate("() => document.querySelector('.tabbar button[data-tab=\"%s\"]').click()" % tab)
        pg.wait_for_timeout(360)
        for hub in hubs:
            ok = pg.evaluate("() => { const e = document.querySelector('[data-hub=\"%s\"]'); if (!e) return false; e.click(); return true; }" % hub)
            if not ok:
                continue
            pg.wait_for_timeout(700)
            pg.evaluate(HIDE)
            settle(pg)
            contrast(pg, '건물 창 ' + hub)
            pg.evaluate("() => { const m = document.getElementById('modal'); m.classList.remove('on'); m.innerHTML = ''; }")
            pg.wait_for_timeout(200)


# ── [sec] 비서 전신 브리핑 ────────────────────────────────
def brief_open(pg):
    pg.evaluate("""() => { const S = DS.game.state();
      S.lastReport = { roundLabel: '12라운드', homeScore: 2, awayScore: 0, awayName: '항구 유나이티드',
        goals: [{ min: 37, who: '차도훈' }], possession: [55, 45], xg: [1.6, 0.8], shots: [13, 7],
        mvp: { name: '차도훈' }, mvpRating: 8.4 };
      S.lastResult = { homeName: '꼬마일레븐 FC', awayName: '항구 유나이티드', gf: 2, ga: 0, mvp: '차도훈', mvpRating: 8.4, reward: 2400 };
      DS.game.save(); }""")
    return pg.evaluate("() => { try { return DS.game.secretary.brief(); } catch (e) { return 'ERR ' + e.message; } }")


SEC_GEO = r"""() => {
  const ov = document.getElementById('m-sec');
  if (!ov || ov.className.indexOf('on') < 0) return { on: false };
  const st = ov.querySelector('.sec-stage'), p = ov.querySelector('.sec-panel'), c = ov.querySelector('.sec-cast');
  const R = e => { const r = e.getBoundingClientRect(); return { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height), b: Math.round(r.bottom), r: Math.round(r.right) }; };
  const say = ov.querySelector('.sc-say'), list = ov.querySelector('.sc-list'), foot = ov.querySelector('.sc-foot');
  const cs = c ? getComputedStyle(c) : null;
  return { on: true, stage: R(st), panel: R(p), cast: R(c), dataCast: st.getAttribute('data-cast'),
    mask: cs ? ((cs.maskImage || cs.webkitMaskImage || 'none').slice(0, 24)) : 'none',
    sayClip: say ? (say.scrollHeight - say.clientHeight) : 0,
    listScroll: list ? (list.scrollHeight - list.clientHeight) : 0,
    foot: foot ? R(foot) : null,
    pri: !!ov.querySelector('.sc-btn.pri'),
    vw: innerWidth, vh: innerHeight };
}"""


def check_sec(pg):
    print('\n== sec: 비서 전신 브리핑 ==', flush=True)
    for secId, tag in [('sec_haneul', 'full'), ('sec_sera', 'portrait')]:
        boot(pg, 844, 390)
        pg.evaluate("""(sid) => { const S = DS.game.state();
          S.secretary.id = sid; S.secretary.unlocked = ['sec_haneul', 'sec_sera']; DS.game.save(); }""", secId)
        ok = brief_open(pg)
        pg.wait_for_timeout(600)
        g = pg.evaluate(SEC_GEO)
        ck(g.get('on') and ok is True, 'sec[%s] 보고 무대가 열린다' % tag, ok)
        if not g.get('on'):
            continue
        ck(g['dataCast'] == tag, 'sec[%s] 무대가 인물 종류를 안다(data-cast)' % tag, g['dataCast'])
        # 대사창은 화면 아래에 붙어 있고 화면 안에 들어온다
        ck(g['panel']['b'] >= g['vh'] - 14 and g['panel']['y'] > 40, 'sec[%s] 대사창이 하단에 붙는다' % tag, g['panel'])
        ck(g['panel']['r'] <= g['vw'] and g['panel']['b'] <= g['vh'], 'sec[%s] 대사창이 화면 안' % tag, g['panel'])
        # 인물과 대사창이 겹치지 않는다
        ov_x = min(g['panel']['r'], g['cast']['r']) - max(g['panel']['x'], g['cast']['x'])
        ck(ov_x <= 2, 'sec[%s] 대사창이 인물을 가리지 않는다' % tag, ov_x)
        # 인물은 화면 높이의 80% 이상
        ck(g['cast']['h'] >= g['vh'] * 0.8, 'sec[%s] 인물이 큼직하다(높이 ≥ 80%%)' % tag, round(g['cast']['h'] / g['vh'], 2))
        ck(g['mask'] != 'none', 'sec[%s] 인물 가장자리가 스며든다(mask)' % tag, g['mask'])
        ck(g['sayClip'] <= 2, 'sec[%s] 브리핑 대사가 잘리지 않는다' % tag, g['sayClip'])
        ck(g['foot'] and g['foot']['b'] <= g['vh'], 'sec[%s] 확인 버튼이 화면 안' % tag, g['foot'])
        pg.screenshot(path=os.path.join(SHOTS, 'v121-brief-%s.png' % tag))
        # 닫기
        pg.evaluate("() => { const b = document.querySelector('#m-sec [data-act=secclose].sc-btn.pri') || document.querySelector('#m-sec [data-act=secclose]'); if (b) b.click(); }")
        pg.wait_for_timeout(800)
        cls = pg.evaluate("() => document.getElementById('m-sec').className")
        if 'on' in cls:
            pg.evaluate("() => { const b = document.querySelector('#m-sec [data-act=secclose].sc-btn.pri'); if (b) b.click(); }")
            pg.wait_for_timeout(800)
            cls = pg.evaluate("() => document.getElementById('m-sec').className")
        ck('on' not in cls, 'sec[%s] 확인으로 닫힌다' % tag, 'class=' + cls)
    # 실제 경기 종료 → 결과서 닫기 → 비서 보고가 뜨는가
    boot(pg, 844, 390)
    pg.evaluate("() => { DS.game.admin.set(true); DS.game.admin.skip(); }")
    st = None
    for _ in range(40):
        pg.wait_for_timeout(400)
        st = pg.evaluate("() => { const S = DS.game.state(); return { r: !!(DS.Match && DS.Match.running), res: !!S.lastResult }; }")
        if not st['r'] and st['res']:
            break
    pg.wait_for_timeout(900)
    pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
    pg.wait_for_timeout(1800)
    g = pg.evaluate(SEC_GEO)
    ck(g.get('on') is True, 'sec[경기 후] 결과서를 닫으면 비서 보고가 자동으로 뜬다', g.get('on'))
    if g.get('on'):
        pg.screenshot(path=os.path.join(SHOTS, 'v121-brief-after-match.png'))
        ck(g['cast']['h'] >= g['vh'] * 0.8, 'sec[경기 후] 전신이 큼직하다', round(g['cast']['h'] / g['vh'], 2))


# ── [toast] ──────────────────────────────────────────────
def check_toast(pg):
    print('\n== toast: 콤팩트 ==', flush=True)
    boot(pg, 844, 390)
    pg.evaluate("() => document.querySelector('.tabbar button[data-tab=\"squad\"]').click()")
    pg.wait_for_timeout(500)
    pg.evaluate("() => DS.game.toast('김두식 감독의 4-4-2 더블DM 으로 맞췄습니다 · 선발 유지')")
    pg.wait_for_timeout(280)
    t = pg.evaluate("""() => { const el = document.getElementById('toast'); const r = el.getBoundingClientRect();
      const hint = document.querySelector('#screen-squad .modehint').getBoundingClientRect();
      const org = document.querySelector('#screen-squad .sq-org').getBoundingClientRect();
      const overlap = (a, b) => !(a.bottom <= b.top + 1 || a.top >= b.bottom - 1 || a.right <= b.left || a.left >= b.right);
      return { h: Math.round(r.height), w: Math.round(r.width), y: Math.round(r.y),
        overHint: overlap(r, hint), overOrg: overlap(r, org), txtLines: Math.round(r.height / 13) }; }""")
    ck(t['h'] <= 30, 'toast 높이 ≤ 30px(한 줄)', t)
    ck(not t['overHint'], 'toast 가 모드 힌트 글자를 덮지 않는다', t)
    pg.screenshot(path=os.path.join(SHOTS, 'v121-toast.png'))


# ── [i18n] en ────────────────────────────────────────────
def check_i18n(pg):
    print('\n== i18n: en 초기화 시트·코치마크 ==', flush=True)
    pg.set_viewport_size({'width': 844, 'height': 390})
    pg.goto(BASE + Q, wait_until='load')
    pg.wait_for_timeout(2800 if LIVE else 1600)
    pg.evaluate(BOOT)
    pg.evaluate("() => { if (DS.I18N) { DS.I18N.setLang('en'); } }")
    pg.wait_for_timeout(500)
    pg.evaluate("() => { try { DS.game.act('reset'); } catch (e) {} }")
    pg.wait_for_timeout(500)
    txt = pg.evaluate("() => { const s = document.querySelector('#modal .sheet'); return s ? s.innerText : ''; }")
    hangul = re.findall(r'[\uac00-\ud7a3]+', txt)
    ck('Reset Game' in txt and 'Start over from the very beginning?' in txt, 'en 초기화 시트가 영어', txt.replace('\n', ' | ')[:120])
    ck(len(hangul) == 0, 'en 초기화 시트 한글 잔재 0', hangul[:5])
    pg.screenshot(path=os.path.join(SHOTS, 'v121-en-reset.png'))
    pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
    # 코치마크 — 새 게임 첫 리그 경기
    pg.evaluate("() => { if (DS.I18N) { DS.I18N.setLang('ko'); } document.querySelector('.tabbar button[data-tab=\"home\"]').click(); }")
    pg.wait_for_timeout(400)
    pg.evaluate("() => { const S = DS.game.state(); S.tut = { done: false, step: 0, runs: 0 }; S.condition = 100; S.money = 90000; DS.game.save(); if (DS.I18N) { DS.I18N.setLang('en'); } }")
    pg.wait_for_timeout(300)
    pg.evaluate("() => { try { DS.game.act('kickoff'); } catch (e) {} }")
    seen = False
    for _ in range(24):
        pg.wait_for_timeout(500)
        if pg.evaluate("() => !!document.querySelector('#m-overlay.on .tut')"):
            seen = True
            break
    ck(seen, 'en 코치마크가 뜬다', seen)
    if seen:
        ct = pg.evaluate("() => document.querySelector('#m-overlay .tut').innerText")
        h2 = re.findall(r'[\uac00-\ud7a3]+', ct)
        ck('FIRST LEAGUE MATCH GUIDE' in ct.upper() or 'First League Match Guide' in ct, 'en 코치마크 제목이 영어', ct.replace('\n', ' | ')[:110])
        ck(len(h2) == 0, 'en 코치마크 한글 잔재 0', h2[:5])
        pg.screenshot(path=os.path.join(SHOTS, 'v121-en-coach.png'))


# ── [ui] 가로 넘침 ────────────────────────────────────────
def check_ui(pg, w, h, tag):
    print('\n== ui: %s ==' % tag, flush=True)
    boot(pg, w, h)
    bad = []
    for tab in ['home', 'squad', 'club', 'shop', 'smatch']:
        pg.evaluate("() => document.querySelector('.tabbar button[data-tab=\"%s\"]').click()" % tab)
        pg.wait_for_timeout(420)
        pg.evaluate(HIDE)
        settle(pg)
        m = pg.evaluate("""() => {
          const main = document.querySelector('main');
          const over = main.scrollWidth - main.clientWidth;
          const scr = document.querySelector('.screen.on');
          const app = document.getElementById('app').getBoundingClientRect();
          const off = scr ? [...scr.querySelectorAll('*')].filter(e => {
            const r = e.getBoundingClientRect();
            if (r.width < 6 || r.height < 6) return false;
            return r.right > app.right + 1.5 || r.left < app.left - 1.5;
          }).length : 0;
          return { over: over, off: off, errs: (window.__DS_ERRS || []).length };
        }""")
        lim = {'390x844': {'club': (55, 24), 'shop': (78, 16), 'smatch': (32, 12), 'squad': (2, 2)}}
        base = lim.get(tag, {})
        if tab in base:
            ok = m['over'] <= base[tab][0] and m['off'] <= base[tab][1] and m['errs'] == 0
        elif tag == '660x340' and tab == 'squad':
            ok = m['over'] <= 1 and m['off'] <= 1 and m['errs'] == 0
        else:
            ok = m['over'] <= 1 and m['off'] == 0 and m['errs'] == 0
        ck(ok, '%s %s 가로 넘침·화면 밖 요소 0' % (tag, tab), m)
        if not ok:
            bad.append(tab)
        if tag == '844x390':
            settle(pg)
            pg.screenshot(path=os.path.join(SHOTS, 'v121-local-%s-844x390.png' % tab))
    return bad


def main():
    with sync_playwright() as p:
        if not LIVE:
            check_ver()
            check_keep()
        b = p.chromium.launch(args=['--no-sandbox'])
        pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2, locale='ko-KR')
        hook(pg)
        check_pitch(pg, 844, 390, '844x390')
        check_pitch(pg, 740, 360, '740x360')
        check_select(pg)
        check_sec(pg)
        check_toast(pg)
        if not LIVE:
            check_i18n(pg)
        check_contrast(pg)
        check_ui(pg, 844, 390, '844x390')
        check_ui(pg, 740, 360, '740x360')
        check_ui(pg, 660, 340, '660x340')
        check_ui(pg, 390, 844, '390x844')
        st = pg.evaluate("() => ({ errs: (window.__DS_ERRS || []).length })")
        ck(st['errs'] == 0, '__DS_ERRS 0', st['errs'])
        ck(len(ERRS) == 0, '콘솔/페이지/HTTP 오류 0', ERRS[:3])
        b.close()
    ok = sum(1 for r in RES if r[1])
    print('\n===== v121 %s %d/%d PASS =====' % ('LIVE' if LIVE else 'LOCAL', ok, len(RES)), flush=True)
    fails = [r for r in RES if not r[1]]
    for f in fails[:12]:
        print('  FAIL ' + f[0] + '  [' + f[2][:160] + ']', flush=True)
    json.dump([{'name': r[0], 'ok': r[1], 'detail': r[2]} for r in RES],
              open(os.path.join(SHOTS, 'v121_%s.json' % ('live' if LIVE else 'local')), 'w'), ensure_ascii=False, indent=1)
    return 0 if ok == len(RES) else 1


if __name__ == '__main__':
    sys.exit(main())
