#!/usr/bin/env python3
"""꼬마일레븐 FC v77 검수 — 타이틀 화면 검은망고 공식 추천 배지 + v76 타이틀·v75 수비 회귀.

사용:
  python3 scripts/v77_check.py            # ver badge regress
  python3 scripts/v77_check.py badge      # 배지만 (3해상도 · 이미지 로드 · 링크 · 흰박스 없음 · 리본 비겹침)
  python3 scripts/v77_check.py live       # 라이브(배포 후) 검증 — 배지·타이틀·로비·90분·md5
"""
import os, sys, json, time, subprocess, hashlib, re, urllib.request

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = ('/workspace/.libs-chromium:/workspace/.chromedeps/root/usr/lib/x86_64-linux-gnu:'
                                 + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('PORT', '8817'))
CHROME = os.environ.get('CHROME') or '/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell'
MODES = sys.argv[1:] or ['auto']
LIVE = 'live' in MODES
SHOT = os.path.join(REPO, 'preview/v77')
os.makedirs(SHOT, exist_ok=True)
Q = '?v=77&b=80'
QN = '?v=77&b=80&notitle=1'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
BADGE_HREF = ('https://www.mangomarket.ai.kr/service/kkoma-eleven-fc'
              '?ref=kkoma-eleven-fc&ref_user=I02drrrBBrVokWhbx51zhRRoUei2')
BADGE_IMG = 'https://www.mangomarket.ai.kr/assets/badge.svg?v=46'
RES, ERRS = [], []


def chk(ok, msg, extra=''):
    RES.append((bool(ok), msg, str(extra)))
    print(('PASS ' if ok else 'FAIL ') + msg + (('  [' + str(extra)[:280] + ']') if extra != '' else ''), flush=True)


def md5(path):
    return hashlib.md5(open(os.path.join(REPO, path), 'rb').read()).hexdigest()


def hook(pg, bucket):
    pg.on('console', lambda m: bucket.append('console: ' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: bucket.append('pageerror: ' + str(e)[:240]))
    pg.on('response', lambda r: bucket.append('http%d %s' % (r.status, r.url)) if r.status >= 400 else None)


BDG_JS = r"""() => {
  const a = document.getElementById('title-badge');
  const img = a ? a.querySelector('img') : null;
  const r = a ? a.getBoundingClientRect() : null;
  const b = document.getElementById('title-start');
  const br = b ? b.getBoundingClientRect() : null;
  const st = a ? getComputedStyle(a) : {};
  const ist = img ? getComputedStyle(img) : {};
  return {
    state: window.__DS_TITLE_STATE || null,
    measured: window.__DS_TITLE_BADGE_RECT || null,
    rect: r ? { x: r.x, y: r.y, w: r.width, h: r.height, right: r.right, bottom: r.bottom } : null,
    btn: br ? { x: br.x, y: br.y, w: br.width, h: br.height, right: br.right, bottom: br.bottom } : null,
    nw: img ? img.naturalWidth : 0, nh: img ? img.naturalHeight : 0,
    complete: img ? !!img.complete : false,
    src: img ? img.src : null,
    href: a ? a.getAttribute('href') : null,
    target: a ? a.getAttribute('target') : null,
    rel: a ? (a.getAttribute('rel') || '') : '',
    alt: img ? img.alt : null,
    aria: a ? (a.getAttribute('aria-label') || '') : '',
    imgOpacity: ist.opacity, imgFilter: ist.filter, imgBlend: ist.mixBlendMode,
    pos: st.position,
    vw: window.innerWidth, vh: window.innerHeight,
    docx: document.documentElement.scrollWidth - document.documentElement.clientWidth,
    docy: document.documentElement.scrollHeight - document.documentElement.clientHeight
  };
}"""


def check_badge_at(br, W, H, name, shot=True):
    """한 해상도 — 배지 표시·이미지 로드·링크·위치·리본 비겹침·흰 박스 없음(픽셀)."""
    from PIL import Image
    import numpy as np
    ctx = br.new_context(viewport={'width': W, 'height': H}, device_scale_factor=2, is_mobile=True, has_touch=True)
    pg = ctx.new_page()
    errs = []
    hook(pg, errs)
    pg.goto(BASE + Q, wait_until='load')
    pg.wait_for_timeout(2600)
    tag = '%dx%d' % (W, H)
    i = pg.evaluate(BDG_JS)
    print('BADGE', tag, json.dumps(i, ensure_ascii=False)[:520], flush=True)
    chk(i['rect'] is not None and i['state'] == 'shown', tag + ' 타이틀 화면에 배지 존재', i['state'])
    chk(i['nw'] == 200 and i['nh'] == 52 and i['complete'], tag + ' badge.svg 로드(naturalWidth 200 · 52)', (i['nw'], i['nh'], i['complete']))
    chk(i['src'] and i['src'].split('?')[0] == BADGE_IMG.split('?')[0], tag + ' 배지 이미지 URL', i['src'])
    chk(i['href'] == BADGE_HREF, tag + ' 배지 링크 = 꼬마일레븐 FC 검은망고 페이지', i['href'])
    chk(i['target'] == '_blank' and 'noopener' in (i['rel'] or ''), tag + ' 새 창 + noopener', (i['target'], i['rel']))
    chk((i['alt'] or '').strip() != '' and (i['aria'] or '').strip() != '', tag + ' alt·aria-label 있음', (i['alt'], i['aria'][:40]))
    r = i['rect'] or {}
    inside = (r.get('x', -9) >= 7 and r.get('y', -9) >= 7 and
              r.get('right', 9e9) <= i['vw'] - 7 and r.get('bottom', 9e9) <= i['vh'] - 7)
    chk(inside, tag + ' 배지가 화면 안(여백 8px 이상 · 잘림 0)',
        (round(r.get('x', 0), 1), round(r.get('y', 0), 1), round(r.get('right', 0), 1), round(r.get('bottom', 0), 1), i['vw'], i['vh']))
    b = i['btn'] or {}
    ovx = min(r.get('right', 0), b.get('right', 0)) - max(r.get('x', 0), b.get('x', 0))
    ovy = min(r.get('bottom', 0), b.get('bottom', 0)) - max(r.get('y', 0), b.get('y', 0))
    chk(not (ovx > 0 and ovy > 0), tag + ' 게임 시작 버튼과 겹치지 않음', 'overlap %s x %s' % (round(max(0, ovx), 1), round(max(0, ovy), 1)))
    chk(r.get('h', 0) >= 28, tag + ' 배지 높이 28px 이상(읽힘)', round(r.get('h', 0), 1))
    chk('invert' in (i['imgFilter'] or ''), tag + ' 흰 박스 제거 필터(invert) 적용', i['imgFilter'][:60])
    chk(i['docx'] == 0 and i['docy'] == 0, tag + ' 타이틀 넘침·스크롤 0', (i['docx'], i['docy']))

    # ── 픽셀: 흰 박스가 없고(밝은 흰 면적 없음) 글자는 떠 있다 ──
    shot_path = os.path.join(SHOT, name)
    pg.screenshot(path=shot_path)
    a = np.asarray(Image.open(shot_path).convert('RGB')).astype(int)
    sc = a.shape[1] / float(i['vw'])
    x0, y0 = int(r['x'] * sc) + 2, int(r['y'] * sc) + 2
    x1, y1 = int(r['right'] * sc) - 2, int(r['bottom'] * sc) - 2
    crop = a[max(0, y0):y1, max(0, x0):x1]
    lum = crop.mean(axis=2)
    white = float(((crop[:, :, 0] > 228) & (crop[:, :, 1] > 228) & (crop[:, :, 2] > 228)).mean())
    light = float((lum > 150).mean())
    dark = float((lum < 60).mean())
    print('  PIXEL white %.3f light %.3f dark %.3f meanLum %.1f' % (white, light, dark, lum.mean()), flush=True)
    chk(white < 0.06, tag + ' 흰 박스 없음(흰 픽셀 6% 미만)', round(white, 3))
    chk(light > 0.012, tag + ' 배지 글자가 실제로 그려짐(밝은 글자 픽셀)', round(light, 3))
    chk(dark > 0.30 and lum.mean() < 110, tag + ' 배경과 어울리는 어두운 판(반투명)', (round(dark, 3), round(lum.mean(), 1)))

    # ── 배지 클릭 → 새 창(검은망고) + 게임은 시작되지 않는다 ──
    try:
        with ctx.expect_page(timeout=12000) as pinfo:
            pg.click('#title-badge', force=True)
        np_ = pinfo.value
        url = np_.url
        np_.close()
    except Exception as e:                       # 새 창이 안 열리면 같은 창 이동 여부 확인
        url = 'no-new-page: ' + str(e)[:120]
    print('  CLICK', url, flush=True)
    chk('mangomarket.ai.kr/service/kkoma-eleven-fc' in url and 'ref_user=I02drrrBBrVokWhbx51zhRRoUei2' in url,
        tag + ' 배지 클릭 → 검은망고 페이지(새 창)', url[:160])
    pg.wait_for_timeout(700)
    chk(pg.evaluate("() => window.__DS_TITLE_STATE") == 'shown', tag + ' 배지를 눌러도 게임이 시작되지 않음(타이틀 유지)',
        pg.evaluate("() => window.__DS_TITLE_STATE"))
    # ── 타이틀 빈 곳 탭하면 게임 시작(기존 동작 유지) ──
    pg.mouse.click(40, 40)
    pg.wait_for_timeout(900)
    chk(pg.evaluate("() => window.__DS_TITLE_STATE") == 'hidden', tag + ' 빈 곳 탭 = 게임 시작(기존 동작 유지)', 'hidden')
    after = pg.evaluate("""() => { const el = document.getElementById('title-splash');
      const a = document.getElementById('title-badge');
      return { gone: getComputedStyle(el).display, badgeBox: a ? a.getBoundingClientRect().height : null,
               lobby: !!document.querySelector('#screen-home.on .lb-hero') }; }""")
    chk(after['gone'] == 'none' and after['lobby'], tag + ' 시작하면 타이틀·배지 함께 사라지고 로비', (after['gone'], after['lobby']))
    chk(not errs, tag + ' 콘솔·페이지·HTTP 오류 0', errs[:3])
    ERRS.extend(errs)
    ctx.close()


def main():
    srv = None
    if not LIVE:
        srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                               cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1.0)
    try:
        with sync_playwright() as pw:
            br = pw.chromium.launch(executable_path=CHROME, args=['--no-sandbox', '--disable-dev-shm-usage'])

            # ── 버전 문자열 ──
            if not LIVE and ('ver' in MODES or 'auto' in MODES):
                ih = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
                sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
                mf = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
                chk(ih.count('v=77&b=80') >= 10, 'index.html 캐시 버스터 v=77&b=80', ih.count('v=77&b=80'))
                chk('v=76&b=79' not in ih and 'v=76&b=79' not in sw and 'v=76&b=79' not in mf,
                    'v=76&b=79 잔재 0', (ih.count('v=76&b=79'), sw.count('v=76&b=79'), mf.count('v=76&b=79')))
                chk('dot-soccer-v77-20261203' in sw, 'sw 캐시 이름 v77', re.findall(r'dot-soccer-v[\w-]+', sw)[:1])
                chk("'./assets/lobby/title-splash.webp?v=77&b=80'" in sw, 'sw addAll 타이틀 v77', 'title-splash' in sw)
                chk('index.html?v=77&b=80' in mf, 'manifest start_url v77', re.findall(r'index\.html\?[^"]+', mf)[:1])
                chk(BADGE_HREF.replace('&', '&amp;') in ih, 'index.html 에 배지 링크', 'badge' in ih)
                chk(BADGE_IMG in ih.replace('&amp;', '&'), 'index.html 에 배지 이미지', 'badge.svg' in ih)
                chk('id="title-badge"' in ih, 'index.html 에 배지 요소', 'title-badge' in ih)

            # ── 배지 (3해상도) ──
            if ('badge' in MODES or 'auto' in MODES):
                check_badge_at(br, 844, 390, 'v77-title-badge-844x390.png')
                check_badge_at(br, 844, 360, 'v77-title-badge-844x360.png')
                check_badge_at(br, 915, 412, 'v77-title-badge-915x412.png')

            # ── 타이틀·로비 회귀 ──
            if not LIVE and ('regress' in MODES or 'auto' in MODES):
                print('\n== regress: 타이틀 → 로비 · 세이브 · 스킵 · 레이아웃 ==', flush=True)
                ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, is_mobile=True, has_touch=True)
                pg = ctx.new_page()
                errs = []
                hook(pg, errs)
                pg.goto(BASE + Q, wait_until='load')
                pg.wait_for_timeout(2300)
                chk(pg.evaluate("() => window.__DS_TITLE_STATE") == 'shown', '새 접속 = 타이틀 먼저', 'shown')
                pg.evaluate("() => { const G = DS.game, S = G.state(); S.money = 987654; S.season = 7; G.save(); }")
                pg.reload(wait_until='load')
                pg.wait_for_timeout(2300)
                chk(pg.evaluate("() => window.__DS_TITLE_STATE") == 'shown', '세이브가 있어도 타이틀 먼저', 'shown')
                pg.click('#title-start', force=True)
                pg.wait_for_timeout(1100)
                af = pg.evaluate("""() => { const el = document.getElementById('title-splash'); const b = DS.Bgm.state ? DS.Bgm.state() : {};
                  const S = DS.game.state();
                  return { state: window.__DS_TITLE_STATE, display: getComputedStyle(el).display, money: S.money, season: S.season,
                           lobby: !!document.querySelector('#screen-home.on .lb-hero'), bgm: b.theme || null, playing: !!b.playing }; }""")
                print('AFTER START', json.dumps(af, ensure_ascii=False), flush=True)
                chk(af['state'] == 'hidden' and af['display'] == 'none' and af['lobby'], '게임 시작 → 타이틀 제거 + 로비', (af['state'], af['display'], af['lobby']))
                chk(af['money'] == 987654 and af['season'] == 7, '세이브 보존(새 게임 아님)', (af['money'], af['season']))
                chk(af['bgm'] == 'lobby' and af['playing'], '로비 BGM 재생', (af['bgm'], af['playing']))
                pg.screenshot(path=os.path.join(SHOT, 'v77-lobby-after-start.png'))
                o = pg.evaluate("() => { const d = document.documentElement; return { x: d.scrollWidth - d.clientWidth }; }")
                chk(o['x'] == 0, '로비 가로 넘침 0', o['x'])
                pg.goto(BASE + QN, wait_until='load'); pg.wait_for_timeout(1200)
                sk = pg.evaluate("() => ({ s: window.__DS_TITLE_STATE, d: getComputedStyle(document.getElementById('title-splash')).display })")
                chk(sk['s'] == 'hidden' and sk['d'] == 'none', '?notitle=1 즉시 로비', sk)
                pg.goto(BASE + Q, wait_until='load'); pg.wait_for_timeout(1500)
                s2 = pg.evaluate("() => { window.__DS_SKIP_TITLE(); return { s: window.__DS_TITLE_STATE, d: getComputedStyle(document.getElementById('title-splash')).display }; }")
                chk(s2['s'] == 'hidden' and s2['d'] == 'none', '__DS_SKIP_TITLE() 즉시 로비', s2)
                chk(not errs, '회귀 콘솔·페이지·HTTP 오류 0', errs[:3])
                ERRS.extend(errs)
                ctx.close()

            # ── 라이브 ──
            if LIVE:
                print('\n== live: 배지 · 타이틀 · 로비 · 경기 ==', flush=True)
                check_badge_at(br, 844, 390, 'v77-live-title-badge-844x390.png')
                ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, is_mobile=True, has_touch=True)
                pg = ctx.new_page()
                errs = []
                hook(pg, errs)
                pg.goto(BASE + Q, wait_until='load')
                pg.wait_for_timeout(3200)
                li = pg.evaluate("""() => ({ title: document.title, src: document.querySelector('script[src*=game]').src,
                  state: window.__DS_TITLE_STATE, nw: (document.querySelector('#title-badge img') || {}).naturalWidth,
                  href: (document.getElementById('title-badge') || {}).href || null })""")
                print('LIVE', json.dumps(li, ensure_ascii=False), flush=True)
                chk('v77' in li['title'], '라이브 타이틀 v77', li['title'])
                chk('v=77&b=80' in li['src'], '라이브 game.js v=77&b=80', li['src'])
                chk(li['state'] == 'shown' and li['nw'] == 200, '라이브 타이틀·배지 이미지', (li['state'], li['nw']))
                pg.evaluate("() => localStorage.clear()")
                pg.reload(wait_until='load'); pg.wait_for_timeout(3000)
                pg.click('#title-start', force=True); pg.wait_for_timeout(1300)
                chk(pg.evaluate("() => window.__DS_TITLE_STATE") == 'hidden', '라이브 게임 시작 → 로비', 'hidden')
                pg.evaluate("() => { const G = DS.game, S = G.state(); S.tut = {done:true,step:0,runs:1}; G.save(); G.renderAll(); G.closeModal(); }")
                pg.wait_for_timeout(400)
                pg.screenshot(path=os.path.join(SHOT, 'v77-live-lobby-844x390.png'))
                pg.click('#screen-home [data-act="kickoff"]', force=True)
                pg.wait_for_timeout(2800)
                pg.evaluate("() => DS.Match.qaTurbo(true)")
                lr = pg.evaluate("() => DS.Match.qaSim({maxMin: 100})")
                chk(lr and lr.get('phase') == 'ended' and 88 <= lr.get('clock', 0) <= 100,
                    '라이브 90분 완주(배지 추가 뒤 경기 정상)', ((lr or {}).get('phase'), (lr or {}).get('clock')))
                pg.screenshot(path=os.path.join(SHOT, 'v77-live-match-844x390.png'))
                chk(not errs, '라이브 콘솔·페이지·HTTP 오류 0', errs[:3])
                ERRS.extend(errs)
                ctx.close()
            br.close()
    finally:
        if srv:
            srv.terminate()

    # ── 라이브 파일 대조 ──
    if LIVE:
        live = urllib.request.urlopen('https://hojin8811-dev.github.io/Dot-soccer/index.html', timeout=30).read().decode('utf-8')
        chk('v=77&b=80' in live, '라이브 캐시 버스터 v=77&b=80', re.findall(r'v=77&b=80', live)[:1])
        chk('id="title-badge"' in live and 'kkoma-eleven-fc?ref=kkoma-eleven-fc' in live, '라이브 index 에 배지', 'title-badge' in live)
        for f in ('index.html', 'js/game.js', 'css/style.css', 'sw.js', 'manifest.webmanifest', 'HANDOFF.md', 'README.md'):
            remote = urllib.request.urlopen('https://raw.githubusercontent.com/hojin8811-dev/Dot-soccer/main/' + f, timeout=30).read()
            chk(hashlib.md5(remote).hexdigest() == md5(f), '라이브 md5 일치 ' + f, hashlib.md5(remote).hexdigest()[:10])

    ok = sum(1 for r in RES if r[0])
    print('\n==== RESULT %d/%d ====' % (ok, len(RES)), flush=True)
    for r in RES:
        if not r[0]:
            print('  FAIL', r[1], r[2], flush=True)
    if ERRS:
        print('ERRS', json.dumps(ERRS[:8], ensure_ascii=False), flush=True)
    sys.exit(0 if ok == len(RES) else 1)


main()
