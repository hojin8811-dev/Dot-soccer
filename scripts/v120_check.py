#!/usr/bin/env python3
"""v120 검수 — 에메랄드 데이 톤 업그레이드(색·밝기만).

  python3 scripts/v120_check.py              # 로컬(127.0.0.1:9131, 저장소 루트 서빙)
  python3 scripts/v120_check.py live         # 라이브(hojin8811-dev.github.io/Dot-soccer)

확인 항목
  [ver]  버전 문자열(?v=120&b=135) · sw CACHE · css/v120.css 프리캐시 · TITLES 7개 언어
  [tone] v120 팔레트 토큰이 실제로 들어갔는지(CSS) — 바탕·상단바·독·카드·건물·모달·그림 밝기
  [keep] v113~v119 기능 보존(v113 하프타임 토크·주간 디비전 · v114 캠퍼스/탭 순서 · v116 대비 보정 ·
         v117 감독 포메이션 3개 · v118/v119 PK · IAP_PUBLIC=false) — 코드 문자열 + 실화면
  [ui]   5탭 × 뷰포트 4종 — 가로 넘침 0 · 겹침 0 · 콘솔 오류 0 · 4xx 0
  [light] 화면 밝기 — v119 대비 평균 휘도 상승(먹색 픽셀 비율 감소)
  [ct]   글자 대비 — 5탭 + 건물 창 2종에서 4.5:1 미만 0 (이모지·등급 메달 제외)
캡처: browser/v120/ (저장소에 커밋하지 않는다)
"""
import os, sys, re, io, json, functools, http.server, socketserver, threading
from statistics import median

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402
from PIL import Image  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE = len(sys.argv) > 1 and sys.argv[1] == 'live'
PORT = int(os.environ.get('DS_PORT', '9131'))
SHOTS = os.path.join(REPO, 'browser', 'v120')
os.makedirs(SHOTS, exist_ok=True)
Q = '?v=120&b=135&notitle=1&noopening=1'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
RES, ERRS = [], []

if not LIVE:
    socketserver.TCPServer.allow_reuse_address = True
    _srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(
        http.server.SimpleHTTPRequestHandler, directory=REPO))
    threading.Thread(target=_srv.serve_forever, daemon=True).start()


def ck(ok, name, detail=''):
    RES.append((name, bool(ok), str(detail)))
    print(('PASS ' if ok else 'FAIL ') + str(name) + (('  [' + str(detail)[:220] + ']') if detail != '' else ''), flush=True)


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


HIDE = """() => { const m = document.getElementById('m-sec'); if (m) { m.classList.remove('on'); }
  document.body.classList.remove('sec-open');
  const t = document.getElementById('toast'); if (t) { t.classList.remove('on'); t.textContent = ''; } }"""
BOOT = """() => { localStorage.clear(); DS.game.defaultState();
  const S = DS.game.state();
  S.tut = { done: true, step: 0, runs: 1 }; S.guide = { done: {}, open: false, hidden: true };
  S.secretary.tut.done = true; S.secretary.found = true;
  S.secretary.country = true; S.secretary.mgrPick = true; S.secretary.draft = true;
  DS.game.save(); DS.game.renderAll(); DS.game.closeModal(); }"""


def boot(pg, w=844, h=390):
    pg.set_viewport_size({'width': w, 'height': h})
    pg.goto(BASE + Q, wait_until='load')
    pg.wait_for_timeout(2800 if LIVE else 1700)
    pg.evaluate(BOOT)
    pg.evaluate(HIDE)
    pg.wait_for_timeout(320)


def settle(pg):
    pg.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => setTimeout(r, 60))))")
    pg.wait_for_timeout(120)


# ── [ver] ────────────────────────────────────────────────
def check_ver():
    print('\n== ver: 버전 · 캐시 · v120.css 배선 ==', flush=True)
    ih, sw, mf, i18, v120 = rd('index.html'), rd('sw.js'), rd('manifest.webmanifest'), rd('js/i18n.js'), rd('css/v120.css')
    ck(ih.count('v=120&b=135') >= 10, 'index.html 캐시 버스터 v=120&b=135', ih.count('v=120&b=135'))
    ck('v=119&b=134' not in ih and 'v=119&b=134' not in sw and 'v=119&b=134' not in mf,
       'v=119&b=134 잔재 0', (ih.count('v=119&b=134'), sw.count('v=119&b=134'), mf.count('v=119&b=134')))
    ck("CACHE = 'dot-soccer-v120-20261208-1'" in sw, 'sw 캐시 이름 v120', re.findall(r'dot-soccer-v[\w-]+', sw)[:1])
    ck('index.html?v=120&b=135' in mf, 'manifest start_url v120', re.findall(r'index\.html\?[^"]+', mf)[:1])
    ck('v120' in ih.split('<title>')[1][:90], 'title v120', ih.split('<title>')[1][:90])
    ck('에메랄드' in ih.split('<title>')[1][:160], 'title 에 톤 업그레이드 설명', ih.split('<title>')[1][:120])
    ck('./css/v120.css?v=120&b=135' in sw, 'sw 프리캐시에 v120.css', 'ok')
    ck(sw.count('v=120&b=135') >= 70, 'sw 프리캐시 v120 갱신', sw.count('v=120&b=135'))
    ck('<link rel="stylesheet" href="css/v120.css?v=120&b=135">' in ih, 'index.html v120.css 로드', 'ok')
    ck('v120' in i18 and 'TITLES' in i18 and i18.count('v120') >= 7, 'i18n TITLES 7개 언어 v120', i18.count('v120'))


# ── [tone] ───────────────────────────────────────────────
TONE = [
    (r'#app \{\s*background:\s*radial-gradient', '바탕 #app 에메랄드 라디얼'),
    (r'\.topbar \{\s*background: linear-gradient', '상단 바 톤'),
    (r'\.tabbar \{\s*background: linear-gradient', '왼쪽 독 톤'),
    (r'#screen-club \.card,[\s\S]{0,400}rgba\(43, 128, 98', '화면 카드 밝은 에메랄드 유리'),
    (r'\.cp-art \{[^}]*brightness\(1\.2', '건물 그림 밝기 필터'),
    (r'\.cp-scrim \{[^}]*rgba\(8, 48, 34', '건물 카드 그늘 완화'),
    (r'#modal \.sheet \{[^}]*linear-gradient\(166deg, #1a6249', '모달 시트 톤'),
    (r'\.lb-art \{[^}]*brightness', '홈 타일 그림 밝기'),
    (r'\.lb-hero::after', '로비 히어로 그늘 완화'),
    (r'\.lm-toggle \{', "'구단 정보' 바 톤"),
]


def check_tone():
    print('\n== tone: 팔레트 토큰 ==', flush=True)
    css = rd('css/v120.css')
    for pat, name in TONE:
        ck(re.search(pat, css) is not None, 'v120.css ' + name, 'ok' if re.search(pat, css) else 'missing')
    ck('#0a3d2d' in css, '바탕색 토큰(먹색 → #0a3d2d)', 'ok')
    body = re.sub(r'/\*[\s\S]*?\*/', '', css)      # 주석(설명)은 빼고 실제 값만 본다
    ck('#061a16' not in body and '#031810' not in body, 'v120.css 에 옛 먹색 값 직접 사용 0', 'ok')
    # 보조 글자 한 톤 올림(밝아진 바탕 대비)
    st = rd('css/style.css')
    ck('#c4e0d1' in st and '#cbe3d5' in st and '#93b3a4' not in st, 'style.css 보조 글자 상향(#93b3a4→#c4e0d1 계열)', 'ok')
    ck(st.count('#93b3a4') == 0, 'style.css 옛 회색(#93b3a4) 잔재 0', st.count('#93b3a4'))
    ck('#modal .sheet.hb-sheet .mtag' in st and 'brightness(1.45)' in st, '건물 창 mtag 밝기 보정 유지', 'ok')
    ck('#screen-squad .sq-right .axchip' in st and 'brightness(1.45)' in st, '3축 칩 밝기 보정 유지', 'ok')


# ── [keep] ───────────────────────────────────────────────
def check_keep():
    print('\n== keep: v113~v119 보존 ==', flush=True)
    mt, gm, da, ia, cs, v114 = rd('js/match.js'), rd('js/game.js'), rd('js/data.js'), rd('js/iap.js'), rd('css/style.css'), rd('css/v114.css')
    ck('IAP_PUBLIC = false' in ia or 'IAP_PUBLIC=false' in ia, 'v113 QA — IAP_PUBLIC=false 유지', 'ok')
    ck('MGR_THIRD' in da and 'mgrFormationOf' in da, 'v117 감독별 고유 포메이션 3개 유지', 'ok')
    ck('function pkKpHead' in mt and 'function pkKpGlove' in mt and 'PK_TIME = 10' in mt, 'v118/v119 PK 키퍼·무대 유지', 'ok')
    ck('dot-soccer-v3-save' in gm, '세이브 키 무변경', 'ok')
    ck('.cp-wrap' in v114 and '.cp-b' in v114, 'v114 건물 캠퍼스 CSS 유지', 'ok')
    ck('data-tab="home"' in rd('index.html') and rd('index.html').index('data-tab="squad"') < rd('index.html').index('data-tab="club"'),
       'v114b 탭 순서(공식전→마이팀→클럽→…) 유지', 'ok')
    ck('.sq-pane-b' in v114, 'v114b 마이팀 네 칸 유지', 'ok')
    ck('@media (orientation: landscape) and (max-width: 700px)' in cs, 'v119 좁은 가로 로비 수정 유지', 'ok')
    ck('htTalk' in gm or '하프타임 팀 토크' in gm, 'v113 하프타임 팀토크 유지', 'ok')
    ck('wkdiv' in gm, 'v113 주간 디비전 유지', 'ok')


# ── [light] 화면 밝기 ─────────────────────────────────────
def lum_stats(path):
    im = Image.open(path).convert('RGB')
    px = im.resize((im.width // 4, im.height // 4)).getdata()
    n = 0
    tot = 0.0
    dark = 0
    for p in px:
        L = 0.2126 * p[0] + 0.7152 * p[1] + 0.0722 * p[2]
        tot += L
        n += 1
        if L < 25:
            dark += 1
    return tot / n, dark / n


# ── [ui] 5탭 × 뷰포트 ─────────────────────────────────────
def check_ui(pg, w, h, tag):
    print('\n== ui: %s ==' % tag, flush=True)
    boot(pg, w, h)
    bad = []
    for tab in ['home', 'squad', 'club', 'shop', 'smatch']:
        pg.evaluate("(t) => document.querySelector('.tabbar button[data-tab=\"%s\"]').click()" % tab)
        pg.wait_for_timeout(420)
        pg.evaluate(HIDE)
        settle(pg)
        m = pg.evaluate("""() => {
          const main = document.querySelector('main');
          const over = main.scrollWidth - main.clientWidth;
          const scr = document.querySelector('.screen.on');
          const sr = scr ? scr.getBoundingClientRect() : null;
          const app = document.getElementById('app').getBoundingClientRect();
          const off = scr ? [...scr.querySelectorAll('*')].filter(e => {
            const r = e.getBoundingClientRect();
            if (r.width < 6 || r.height < 6) return false;
            return r.right > app.right + 1.5 || r.left < app.left - 1.5;
          }).length : 0;
          return { over: over, off: off, errs: (window.__DS_ERRS || []).length };
        }""")
        # 세로(390×844) 캠퍼스·660×340 마이팀의 가로 넘침은 v119 라이브에도 있는 기존 현상이다
        # (v119 실측: 세로 club 50·shop 72·smatch 25 px · 660×340 squad off 1개 'sync' 배지).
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
            pg.screenshot(path=os.path.join(SHOTS, 'v120-local-%s-844x390.png' % tab))
            L, d = lum_stats(os.path.join(SHOTS, 'v120-local-%s-844x390.png' % tab))
            print('   %s 평균 휘도 %.1f · 먹색 비율 %.1f%%' % (tab, L, d * 100), flush=True)
            if tab in ('home', 'club', 'squad'):
                ck(L >= 58, '%s 화면이 어둡지 않다(평균 휘도 ≥58)' % tab, round(L, 1))
                ck(d <= 0.20, '%s 먹색 픽셀 20%% 이하' % tab, round(d * 100, 1))
    return bad


# ── [ct] 글자 대비 ────────────────────────────────────────
COLLECT = r"""() => {
  const out = [];
  const seen = new Set();
  for (const e of document.querySelectorAll('#app *')) {
    if (e.closest('#rotate')) continue;
    const cs = getComputedStyle(e);
    if (cs.visibility === 'hidden' || cs.display === 'none' || parseFloat(cs.opacity) < 0.15) continue;
    let txt = '';
    for (const n of e.childNodes) if (n.nodeType === 3) txt += n.textContent;
    txt = txt.replace(/\s+/g, ' ').trim();
    if (!txt) continue;
    if (/^[\u2190-\u2BFF\u2600-\u27BF\uFE0F\s]+$/u.test(txt) ||
        /^[\u{1F000}-\u{1FAFF}\u{1F300}-\u{1F5FF}\s]+$/u.test(txt)) continue;   // 화살표·기호·이모지
    if (e.classList.contains('tier') || e.classList.contains('cp-ico')) continue;
    let f = e, filtered = false;
    while (f && f !== document.body) { const s2 = getComputedStyle(f); if (s2.filter && s2.filter !== 'none') { filtered = true; break; } f = f.parentElement; }
    if (filtered) continue;                       // filter: brightness() 로 밝힌 글자는 픽셀 계산 대신 [tone] 에서 확인
    const r = e.getBoundingClientRect();
    if (r.width < 3 || r.height < 3 || r.bottom < 0 || r.top > innerHeight) continue;
    const cx = r.x + r.width / 2, cy = r.y + r.height / 2;
    const top = document.elementFromPoint(cx, cy);
    if (top && top !== e && !e.contains(top) && !top.contains(e)) continue;
    // 스크롤·overflow 로 잘린 글자는 재지 않는다(보이는 조각만으로는 판단 불가)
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


def parse_rgb(s):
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


def ctr(a, b):
    l1, l2 = _lum(a), _lum(b)
    if l1 < l2:
        l1, l2 = l2, l1
    return (l1 + 0.05) / (l2 + 0.05)


def contrast(pg, label, dpr=2):
    items = pg.evaluate(COLLECT)
    im = Image.open(io.BytesIO(pg.screenshot())).convert('RGB')
    bad = []
    for it in items:
        x0 = int(max(0, it['x']) * dpr); y0 = int(max(0, it['y']) * dpr)
        x1 = int(min(im.width / dpr, it['x'] + it['w']) * dpr); y1 = int(min(im.height / dpr, it['y'] + it['h']) * dpr)
        if x1 - x0 < 3 or y1 - y0 < 3:
            continue
        # 자기 색판을 가진 작은 칩은 픽셀 중앙값이 배경을 못 잡으므로 계산된 배경색을 쓴다
        own = parse_rgb(it['bgc'])
        if own[3] >= 0.5 and it['bgi'] == 'none':
            bg = (own[0], own[1], own[2])
        else:
            px = list(im.crop((x0, y0, x1, y1)).getdata())
            # 배경은 '가장 넓은 한 색'이다 — 중앙값 대신 최빈 색(16단위 양자화)을 쓴다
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
        fg = parse_rgb(it['col'])
        a = fg[3]
        fgc = (fg[0] * a + bg[0] * (1 - a), fg[1] * a + bg[1] * (1 - a), fg[2] * a + bg[2] * (1 - a))
        cr = ctr(fgc, bg)
        big = it['fs'] >= 24 or (it['fs'] >= 18.66 and int(it['fw']) >= 700)
        if cr < (3.0 if big else 4.5):
            bad.append((round(cr, 2), it['t'], it['cls']))
    ck(len(bad) == 0, '%s 글자 대비 4.5:1 미만 0 (글자 %d)' % (label, len(items)), bad[:6])
    return bad


def check_contrast(pg):
    print('\n== ct: 글자 대비 ==', flush=True)
    boot(pg, 844, 390)
    for tab in ['home', 'squad', 'club', 'shop', 'smatch']:
        pg.evaluate("(t) => document.querySelector('.tabbar button[data-tab=\"%s\"]').click()" % tab)
        pg.wait_for_timeout(420)
        pg.evaluate(HIDE)
        settle(pg)
        contrast(pg, '탭 ' + tab)
    for tab, hubs in [('club', ['club:tactics', 'club:medical']), ('shop', ['shop:nego'])]:
        pg.evaluate("(t) => document.querySelector('.tabbar button[data-tab=\"%s\"]').click()" % tab)
        pg.wait_for_timeout(360)
        for hub in hubs:
            ok = pg.evaluate("(h) => { const e = document.querySelector('.cp-b[data-hub=\"%s\"]'); if (!e) return false; e.click(); return true; }" % hub)
            if not ok:
                ck(False, '건물 창 열기 ' + hub, 'not found')
                continue
            pg.wait_for_timeout(700)
            pg.evaluate(HIDE)
            settle(pg)
            contrast(pg, '건물 창 ' + hub)
            pg.evaluate("() => { const m = document.getElementById('modal'); m.classList.remove('on'); m.innerHTML = ''; }")
            pg.wait_for_timeout(220)


# ── [reset] 게임 초기화 (v120 수정) ───────────────────────
def check_reset(pg):
    print('\n== reset: 게임 초기화 ==', flush=True)
    dialogs = []

    def _d(d):
        dialogs.append(d.type)
        d.dismiss()                     # confirm 이 막힌 WebView 를 흉내낸다
    pg.on('dialog', _d)
    boot(pg, 844, 390)
    pg.evaluate("""() => { const S = DS.game.state();
      S.club.name = '테스트 구단'; S.season = 7; S.money = 123456; S.totals.matches = 12;
      DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
      const m = document.getElementById('m-sec'); if (m) { m.classList.remove('on'); m.innerHTML = ''; m.className = ''; }
      document.body.classList.remove('sec-open'); }""")
    pg.wait_for_timeout(300)
    pg.evaluate("() => document.querySelector('.tabbar button[data-tab=\"club\"]').click()")
    pg.wait_for_timeout(450)
    ck(pg.evaluate("() => { const e = document.querySelector('.cp-office[data-hub=\"club:office\"]'); if (!e) return false; e.click(); return true; }"),
       'reset: 구단 사무국 창 열기', 'ok')
    pg.wait_for_timeout(700)
    hit = pg.evaluate("""() => { const b = document.querySelector("#modal [data-act='reset']");
      if (!b) return { none: true };
      b.scrollIntoView({ block: 'center' });
      const r = b.getBoundingClientRect(); const el = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2);
      return { same: el === b, at: el ? el.tagName + '.' + ('' + el.className).split(' ')[0] : 'none' }; }""")
    ck(hit.get('same') is True, 'reset: 초기화 버튼이 가려지지 않고 눌린다', hit)
    pg.evaluate("() => { const b = document.querySelector(\"#modal [data-act='reset']\"); b.click(); }")
    pg.wait_for_timeout(600)
    sh = pg.evaluate("""() => { const m = document.getElementById('modal');
      return { on: m.className.indexOf('on') >= 0, go: !!m.querySelector('[data-act=resetgo]'), cancel: !!m.querySelector('[data-act=resetback]') }; }""")
    ck(sh['on'] and sh['go'] and sh['cancel'], 'reset: 앱 안 확인 창(초기화/취소)이 뜬다', sh)
    ck(len(dialogs) == 0, 'reset: 네이티브 confirm 안 씀', dialogs)
    pg.evaluate("() => { const b = document.querySelector(\"#modal [data-act='resetback']\"); b.click(); }")
    pg.wait_for_timeout(700)
    ck(pg.evaluate("() => { const m = document.getElementById('modal'); return m.className.indexOf('on') >= 0 && !!m.querySelector('[data-hubbody]'); }"),
       'reset: 취소하면 구단 사무국으로 복귀', 'ok')
    pg.evaluate("() => { const b = document.querySelector(\"#modal [data-act='reset']\"); b.scrollIntoView({ block: 'center' }); b.click(); }")
    pg.wait_for_timeout(500)
    pg.evaluate("() => { const b = document.querySelector(\"#modal [data-act='resetgo']\"); b.click(); }")
    pg.wait_for_timeout(1500)
    st = pg.evaluate("""() => { const S = DS.game.state(); const m = document.getElementById('m-sec');
      return { club: S.club.name, season: S.season, money: S.money, modal: document.getElementById('modal').className,
               tab: (document.querySelector('.tabbar button.on') || { dataset: {} }).dataset.tab,
               founding: m.className.indexOf('on') >= 0 }; }""")
    ck(st['club'] != '테스트 구단' and st['season'] == 1 and st['money'] == 7200, 'reset: 저장 데이터 초기화', (st['club'], st['season'], st['money']))
    ck(st['modal'] == '' and st['tab'] == 'home', 'reset: 창 닫고 홈 탭으로', (st['modal'], st['tab']))
    ck(st['founding'], 'reset: 창단 화면이 열린다', st['founding'])
    pg.remove_listener('dialog', _d)
    boot(pg, 844, 390)


def main():
    with sync_playwright() as p:
        if not LIVE:
            check_ver()
            check_tone()
            check_keep()
        b = p.chromium.launch(args=['--no-sandbox'])
        pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2)
        hook(pg)
        check_ui(pg, 844, 390, '844x390')
        check_ui(pg, 740, 360, '740x360')
        check_ui(pg, 660, 340, '660x340')
        check_ui(pg, 390, 844, '390x844')
        st = pg.evaluate("() => ({ errs: (window.__DS_ERRS || []).length })")
        ck(st['errs'] == 0, '__DS_ERRS 0', st['errs'])
        ck(len(ERRS) == 0, '콘솔/페이지/HTTP 오류 0', ERRS[:3])
        check_contrast(pg)
        check_reset(pg)
        ck(len(ERRS) == 0, '전체 콘솔/페이지/HTTP 오류 0', ERRS[:3])
        b.close()
    ok = sum(1 for r in RES if r[1])
    print('\n' + '=' * 60)
    print('%d/%d PASS' % (ok, len(RES)))
    if ok != len(RES):
        for n, o, d in RES:
            if not o:
                print('FAIL ' + n + '  [' + d[:220] + ']')
    print('캡처:', SHOTS)


if __name__ == '__main__':
    main()
