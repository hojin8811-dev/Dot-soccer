#!/usr/bin/env python3
"""v122 검수 — 비서 전신 3포즈(모든 보고·이벤트) · 새 기본 비서 강준호 · 한하늘 새 단장.

  python3 scripts/v122_check.py              # 로컬(127.0.0.1:9152, 저장소 루트 서빙)
  python3 scripts/v122_check.py live         # 라이브(hojin8811-dev.github.io/Dot-soccer)

확인 항목
  [ver]  버전 문자열(?v=122&b=137) · sw CACHE · v122.css 배선 · TITLES 7개 언어
  [art]  비서 전신 36장 + 초상화 12장 — HTTP 200 · naturalWidth>0 · 1071px · 알파 투명 · 머리/발 잘림 없음
  [def]  새 게임 기본 비서 = 강준호(무료) · 한하늘도 무료 해금 · 옛 세이브(한하늘) 선택 유지 · 상점은 스페셜 10명
  [stage] #m-sec 무대 — 12명 전부 3포즈 순환 · 대사창이 인물을 안 가림 · 확인 버튼 화면 안
  [rep]  경기 결과서 — 전신 3포즈 순환 · 점수·기록·버튼과 겹침 0 · 잘림 0 (844×390 · 740×360)
  [ev]   락커룸 이벤트·주간 정산·시즌 결산·특수 룰·감독 계약·대회 돌발 변수 — 전신 + 겹침 0 (2뷰포트)
  [match] 경기 중 돌발 제보 — 배너 안 전신 컷 · 경기 정보 줄을 덮지 않음
  [ui]   뷰포트 4종 가로 넘침 0 · 콘솔 오류 0
캡처: browser/v122/ (저장소에 커밋하지 않는다)
"""
import os, sys, re, json, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/pwbrowsers')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402
from PIL import Image  # noqa: E402
import numpy as np  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE = len(sys.argv) > 1 and sys.argv[1] == 'live'
PORT = int(os.environ.get('DS_PORT', '9152'))
SHOTS = os.path.join(REPO, 'browser', 'v122')
os.makedirs(SHOTS, exist_ok=True)
Q = '?v=122&b=137&notitle=1&noopening=1'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
RES, ERRS = [], []

if not LIVE:
    socketserver.TCPServer.allow_reuse_address = True
    _srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(
        http.server.SimpleHTTPRequestHandler, directory=REPO))
    _srv.RequestHandlerClass.log_message = lambda *a, **k: None
    threading.Thread(target=_srv.serve_forever, daemon=True).start()


def ck(ok, name, detail=''):
    RES.append((name, bool(ok), str(detail)))
    print(('PASS ' if ok else 'FAIL ') + str(name) + (('  [' + str(detail)[:200] + ']') if detail != '' else ''), flush=True)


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


BOOT = """() => { localStorage.clear(); if (DS.I18N && DS.I18N.lang !== 'ko') { DS.I18N.setLang('ko'); } DS.game.defaultState();
  const S = DS.game.state();
  S.tut = { done: true, step: 0, runs: 1 }; S.guide = { done: {}, open: false, hidden: true };
  S.secretary.tut.done = true; S.secretary.found = true;
  S.secretary.country = true; S.secretary.mgrPick = true; S.secretary.draft = true;
  S.club.name = '꼬마일레븐 FC'; S.season = 3; S.round = 12; S.money = 250000; S.condition = 95;
  S.totals.matches = 9;
  DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
  const m = document.getElementById('m-sec'); if (m) { m.classList.remove('on'); m.innerHTML = ''; }
  document.body.classList.remove('sec-open'); }"""

HIDE = """() => { const m = document.getElementById('m-sec'); if (m) { m.classList.remove('on'); m.innerHTML = ''; }
  document.body.classList.remove('sec-open'); }"""

CASTBOX = """() => {
  const m = document.getElementById('modal');
  if (!m) return { on: false };
  const fig = m.querySelector('.sec-modalfig'), img = m.querySelector('.smf-img'), sh = m.querySelector('.sheet');
  const R = e => { if (!e) return null; const r = e.getBoundingClientRect();
    return { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height),
             r: Math.round(r.right), b: Math.round(r.bottom) }; };
  return { on: m.classList.contains('on'), cast: m.classList.contains('sec-cast-on'),
    fig: R(fig), img: R(img), sheet: R(sh), nat: img ? img.naturalWidth : 0,
    src: img ? img.getAttribute('src') : null, pose: fig ? fig.getAttribute('data-pose') : null,
    vw: innerWidth, vh: innerHeight,
    bodyScroll: (() => { const b = m.querySelector('.sheet-body'); return b ? b.scrollWidth - b.clientWidth : 0; })() };
}"""

STAGEBOX = """() => {
  const ov = document.getElementById('m-sec');
  if (!ov || ov.className.indexOf('on') < 0) return { on: false };
  const st = ov.querySelector('.sec-stage'), p = ov.querySelector('.sec-panel'), c = ov.querySelector('.sec-cast');
  const R = e => { if (!e) return null; const r = e.getBoundingClientRect();
    return { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height),
             r: Math.round(r.right), b: Math.round(r.bottom) }; };
  const foot = ov.querySelector('.st-foot, .sc-foot');
  return { on: true, panel: R(p), cast: R(c), foot: R(foot), nat: c ? c.naturalWidth : 0,
    src: c ? c.getAttribute('src') : null, castKind: st ? st.getAttribute('data-cast') : null,
    vw: innerWidth, vh: innerHeight };
}"""


def boot(pg, w=844, h=390):
    pg.set_viewport_size({'width': w, 'height': h})
    pg.goto(BASE + Q, wait_until='load')
    pg.wait_for_timeout(2800 if LIVE else 1500)
    pg.evaluate(BOOT)
    pg.evaluate(HIDE)
    pg.wait_for_timeout(250)


# ── [ver] ────────────────────────────────────────────────
def check_ver():
    print('\n== ver: 버전 · 캐시 · v122 배선 ==', flush=True)
    ih, sw, mf, i18, v122 = rd('index.html'), rd('sw.js'), rd('manifest.webmanifest'), rd('js/i18n.js'), rd('css/v122.css')
    ck(ih.count('v=122&b=137') >= 10, 'index.html 캐시 버스터 v=122&b=137', ih.count('v=122&b=137'))
    ck('v=121&b=136' not in ih and 'v=121&b=136' not in sw and 'v=121&b=136' not in mf,
       'v=121&b=136 잔재 0', (ih.count('v=121&b=136'), sw.count('v=121&b=136'), mf.count('v=121&b=136')))
    ck("CACHE = 'dot-soccer-v122-20261208-1'" in sw, 'sw 캐시 이름 v122', re.findall(r'dot-soccer-v[\w-]+', sw)[:1])
    ck('index.html?v=122&b=137' in mf, 'manifest start_url v122', re.findall(r'index\.html\?[^"]+', mf)[:1])
    ck('v122' in ih.split('<title>')[1][:160], 'title v122', ih.split('<title>')[1][:100])
    ck('css/v122.css?v=122&b=137' in ih, 'index.html v122.css 로드', 'ok')
    ck('./css/v122.css?v=122&b=137' in sw, 'sw 프리캐시에 v122.css', 'ok')
    ck(sw.count('v=122&b=137') >= 75, 'sw 프리캐시 v122 갱신', sw.count('v=122&b=137'))
    ck(i18.count('v122') >= 7, 'i18n TITLES 7개 언어 v122', i18.count('v122'))
    da, gm, mt = rd('js/data.js'), rd('js/game.js'), rd('js/match.js')
    ck("DS.SECRETARY_DEFAULT = 'sec_junho'" in da, '기본 비서 = 강준호(sec_junho)', 'ok')
    ck(da.count('fullArts: [') == 12, '비서 12명 전부 fullArts(3포즈)', da.count('fullArts: ['))
    ck("id: 'sec_haneul'" in da and "tier: 'special'" in da.split("id: 'sec_haneul'")[1][:120],
       '한하늘 스페셜(tier special) 승격', 'ok')
    ck("sec_haneul:" in rd('js/v107.js'), 'V107 한하늘 메인·서브 등록', 'ok')
    ck('secCastModal' in gm and "secPoseAdvance(sec, 'modal')" in gm, 'game.js 모달 전신 + 자리별 포즈', 'ok')
    ck("secPoseAdvance(secCur(), 'stage')" in gm, 'game.js 무대 포즈 순환', 'ok')
    ck('msr-img' in mt and 'msr-cast' in mt, 'match.js 경기 중 제보 전신', 'ok')
    ck('.sec-modalfig' in v122 and '.msr-img' in v122, 'v122.css 전신 무대·배너 규칙', 'ok')
    ck('setSheet(title, body, cls, cast)' in gm, 'setSheet 전신 옵션', 'ok')
    for name, key in (('경기 결과서', 'secCastModal(\'rep:'), ('락커룸 이벤트', "'ev-sheet', 1)"),
                      ('시즌 결산', "'rv-sheet', 1)"), ('주간 정산', "'wk-sheet', 1)"),
                      ('특수 룰', "L.rule"), ('감독 계약', "'', 1);")):
        ck(key in gm, '[배선] %s 전신' % name, 'ok')


# ── [art] ────────────────────────────────────────────────
POSES = (['sec_haneul_full.webp', 'sec_haneul_full_2.webp', 'sec_haneul_full_3.webp',
          'sec_junho_full_1.webp', 'sec_junho_full_2.webp', 'sec_junho_full_3.webp'] +
         ['sp_%02d_full_%d.webp' % (i, p) for i in range(1, 11) for p in (1, 2, 3)])
PORTRAITS = ['sec_junho.webp', 'sec_haneul.webp'] + ['sp_%02d.webp' % i for i in range(1, 11)]


def check_art_files():
    print('\n== art: 파일 · 알파 · 잘림 ==', flush=True)
    d = os.path.join(REPO, 'assets', 'secretaries')
    bad = []
    for f in POSES:
        p = os.path.join(d, f)
        if not os.path.exists(p):
            bad.append([f, 'missing']); continue
        im = Image.open(p).convert('RGBA')
        w, h = im.size
        a = np.asarray(im)[:, :, 3]
        trans = (a == 0).mean()
        top = (a[0] > 40).sum() / max(1, w)
        bot = (a[-1] > 40).sum() / max(1, w)
        kb = os.path.getsize(p) / 1024.0
        if h < 1000 or h > 1200: bad.append([f, 'height %d' % h])
        if not (0.15 <= trans <= 0.92): bad.append([f, 'alpha0 %.2f' % trans])
        if top > 0.35: bad.append([f, 'top cut %.2f' % top])
        if bot > 0.72: bad.append([f, 'bottom cut %.2f' % bot])
        if kb > 240: bad.append([f, 'size %dKB' % kb])
    ck(not bad, '전신 36장 — 크기·알파·머리/발 잘림·용량', json.dumps(bad, ensure_ascii=False)[:300])
    sizes = []
    for f in PORTRAITS:
        p = os.path.join(d, f)
        if not os.path.exists(p): bad.append([f, 'missing']); continue
        im = Image.open(p)
        sizes.append(im.size)
    ck(len(set(sizes)) == 1 and sizes and sizes[0] == (512, 512), '초상화 12장 512×512', str(set(sizes)))
    total = sum(os.path.getsize(os.path.join(d, f)) for f in POSES if os.path.exists(os.path.join(d, f))) / 1024.0
    ck(total < 3600, '전신 36장 총 용량 < 3.6MB', '%.0fKB' % total)


def check_art_http(pg):
    print('\n== art: 브라우저 로드 ==', flush=True)
    boot(pg, 844, 390)
    res = pg.evaluate("""(list) => new Promise(done => {
      let left = list.length, out = [];
      list.forEach(f => { const i = new Image();
        i.onload = () => { out.push({ f: f, w: i.naturalWidth, h: i.naturalHeight }); if (--left === 0) done(out); };
        i.onerror = () => { out.push({ f: f, w: 0, h: 0 }); if (--left === 0) done(out); };
        i.src = 'assets/secretaries/' + f; });
      if (!list.length) done(out); })""", POSES + PORTRAITS)
    bad = [r['f'] for r in res if not r['w']]
    ck(not bad, '전신 36 + 초상화 12 = 48장 HTTP 200 · naturalWidth>0', bad[:6])
    poses = [r for r in res if '_full' in r['f']]
    ck(all(r['h'] == 1071 for r in poses), '전신 36장 높이 1071px', sorted(set(r['h'] for r in poses))[:4])


# ── [def] ────────────────────────────────────────────────
def check_default(pg):
    print('\n== def: 기본 비서(강준호) · 한하늘 스페셜 승격 · 옛 세이브 ==', flush=True)
    pg.set_viewport_size({'width': 844, 'height': 390})
    pg.goto(BASE + Q, wait_until='load')
    pg.wait_for_timeout(2800 if LIVE else 1500)
    pg.evaluate("() => { localStorage.clear(); }")
    pg.reload(wait_until='load')
    pg.wait_for_timeout(2800 if LIVE else 1600)
    pg.evaluate("() => { try { DS.game.secretary.found.open(); } catch (e) {} }")
    pg.wait_for_timeout(600)
    st = pg.evaluate("""() => { const S = DS.game.state(); const s = DS.secretaryOf(S.secretary.id);
      const h = DS.secretaryOf('sec_haneul');
      return { id: S.secretary.id, name: s.name, tier: s.tier, price: s.price, premium: s.premium,
        unlocked: S.secretary.unlocked.slice(), poses: (s.fullArts || []).length,
        hTier: h.tier, hPremium: h.premium, hPrice: h.price, hPoses: (h.fullArts || []).length,
        hUnlocked: S.secretary.unlocked.indexOf('sec_haneul') >= 0,
        basic: DS.SECRETARIES.filter(x => x.tier === 'basic').map(x => x.id),
        stage: (function () { const c = document.querySelector('#m-sec .sec-cast'); return c ? c.getAttribute('src') : null; })() }; }""")
    ck(st['id'] == 'sec_junho' and st['name'] == '강준호', '새 게임 기본 비서 = 강준호', st['id'] + ' / ' + st['name'])
    ck(st['tier'] == 'basic' and st['price'] == 0 and st['premium'] is False, '강준호만 기본·무료(price 0)', st['tier'])
    ck(st['basic'] == ['sec_junho'], '기본(basic) 비서는 강준호 1명뿐', st['basic'])
    ck(st['hTier'] == 'special' and st['hPremium'] is True and st['hPrice'] == '프리미엄',
       '한하늘 = 스페셜(premium · 프리미엄)', (st['hTier'], st['hPremium'], st['hPrice']))
    ck(st['hUnlocked'] is False, '새 게임에서 한하늘은 잠김(상점 해금)', st['hUnlocked'])
    ck(st['poses'] == 3 and st['hPoses'] == 3, '기본·한하늘 모두 전신 3포즈', (st['poses'], st['hPoses']))
    ck(st['stage'] and 'sec_junho_full' in st['stage'], '첫 화면(창단식) 무대에 강준호 전신', st['stage'])
    # V107 — 한하늘도 메인+서브 2줄
    v = pg.evaluate("""() => { const d = DS.V107.sec('sec_haneul');
      return d ? { form: d.main.form, label: d.main.label, sub: d.sub.k, subLabel: d.sub.label } : null; }""")
    ck(v and v['form'] and v['label'] and v['sub'] and v['subLabel'], 'V107 한하늘 메인·서브 2줄', v)
    # 옛 세이브 — 한하늘을 모시던 세이브는 그대로(자동 해금)
    pg.evaluate("""() => { const S = DS.game.state();
      S.secretary.id = 'sec_haneul'; S.secretary.found = true; S.secretary.tut.done = true;
      S.secretary.unlocked = ['sec_haneul']; DS.game.save(); }""")
    pg.reload(wait_until='load'); pg.wait_for_timeout(2800 if LIVE else 1500)
    st2 = pg.evaluate("() => { const S = DS.game.state(); return { id: S.secretary.id, un: S.secretary.unlocked.slice() }; }")
    ck(st2['id'] == 'sec_haneul', '옛 세이브(한하늘) 선택 유지', st2['id'])
    ck('sec_haneul' in st2['un'] and 'sec_junho' in st2['un'], '옛 세이브 — 한하늘 자동 해금 + 기본 비서 해금', st2['un'])
    # 옛 세이브 — 한하늘 자체가 없던(비서 필드 없는) 세이브는 기본 강준호로
    pg.evaluate("() => { const S = DS.game.state(); delete S.secretary; DS.game.save(); }")
    pg.reload(wait_until='load'); pg.wait_for_timeout(2800 if LIVE else 1500)
    st3 = pg.evaluate("() => { const S = DS.game.state(); return { id: S.secretary.id, un: S.secretary.unlocked.slice() }; }")
    ck(st3['id'] == 'sec_junho' and 'sec_haneul' not in st3['un'], '비서 없는 옛 세이브 → 강준호(한하늘은 잠김)', st3)
    # 상점 상품 = 스페셜 11명(한하늘 포함 · 기본 강준호 제외)
    shops = pg.evaluate("""() => { const out = []; (DS.IAP.products ? DS.IAP.products() : []).forEach(p => { if (p.tab === 'sec') out.push(p.id); });
      return out; }""")
    ck(len(shops) == 11 and 'sec_haneul' in shops and 'sec_junho' not in shops,
       '상점 스페셜 비서 11명(한하늘 포함)', len(shops))
    ck(pg.evaluate("() => DS.IAP.priceOf('sec_haneul')") == 1900, '한하늘 상점가 1,900원', pg.evaluate("() => DS.IAP.priceOf('sec_haneul')"))
    # 비서실 로스터 12명 · 한하늘 잠금 표시
    boot(pg, 844, 390)
    pg.evaluate("() => DS.game.secretary.open()")
    pg.wait_for_timeout(500)
    n = pg.evaluate("() => document.querySelectorAll('#modal .sec-item').length")
    ck(n == 12, '비서실 로스터 12명', n)
    txt = pg.evaluate("() => document.querySelector('#modal').innerText")
    ck('기본 1명 무료' in txt and '스페셜 11명' in txt, '비서실 문구 = 기본 1명 · 스페셜 11명', 'ok')
    ck(pg.evaluate("() => !!document.querySelector('#modal .sec-item.lock[data-id=\"sec_haneul\"]')"),
       '한하늘 로스터에 잠금 표시', 'ok')
    pg.screenshot(path=os.path.join(SHOTS, 'v122-room-12.png'))
    pg.evaluate("() => DS.game.closeModal()")


# ── [stage] ──────────────────────────────────────────────
def check_stage(pg):
    print('\n== stage: #m-sec 무대 — 12명 3포즈 순환 ==', flush=True)
    ids = pg.evaluate("() => DS.SECRETARIES.map(s => s.id)")
    for sid in ids:
        boot(pg, 844, 390)
        pg.evaluate("""(sid) => { const S = DS.game.state();
          S.secretary.id = sid; S.secretary.unlocked = DS.SECRETARIES.map(s => s.id);
          S.secretary.tut.done = true; DS.game.save(); }""", sid)
        got = []
        for i in range(3):
            pg.evaluate("""() => { const S = DS.game.state();
              S.lastReport = { roundLabel: '12라운드', homeScore: 2, awayScore: 0, awayName: '항구 유나이티드',
                goals: [{ min: 37, who: '차도훈' }], possession: [55, 45], xg: [1.6, 0.8], shots: [13, 7],
                mvp: { name: '차도훈' }, mvpRating: 8.4 };
              S.lastResult = { homeName: '꼬마일레븐 FC', awayName: '항구 유나이티드', gf: 2, ga: 0, mvp: '차도훈', mvpRating: 8.4, reward: 2400 };
              S.secretary.brief = -1; DS.game.save(); DS.game.secretary.brief(); }""")
            pg.wait_for_timeout(420)
            b = pg.evaluate(STAGEBOX)
            got.append((b.get('src') or '').split('/')[-1])
            pg.evaluate("() => { const b = document.querySelector('#m-sec [data-act=secclose].sc-btn.pri') || document.querySelector('#m-sec [data-act=secclose]'); if (b) b.click(); }")
            pg.wait_for_timeout(520)
        uniq = len(set(got)) == 3 and all(got)
        ck(uniq, 'stage[%s] 무대 3회 → 서로 다른 3포즈' % sid, got)
    # 레이아웃 — 844×390 · 740×360
    for w, h in ((844, 390), (740, 360)):
        boot(pg, w, h)
        pg.evaluate("""() => { const S = DS.game.state();
          S.lastReport = { roundLabel: '12라운드', homeScore: 2, awayScore: 0, awayName: '항구 유나이티드',
            goals: [{ min: 37, who: '차도훈' }], possession: [55, 45], xg: [1.6, 0.8], shots: [13, 7],
            mvp: { name: '차도훈' }, mvpRating: 8.4 };
          S.lastResult = { homeName: '꼬마일레븐 FC', awayName: '항구 유나이티드', gf: 2, ga: 0, mvp: '차도훈', mvpRating: 8.4, reward: 2400 };
          S.secretary.brief = -1; DS.game.save(); DS.game.secretary.brief(); }""")
        pg.wait_for_timeout(600)
        b = pg.evaluate(STAGEBOX)
        ck(b['on'] and b['nat'] > 0, 'stage[%dx%d] 무대 열림 · 전신 로드' % (w, h), b.get('nat'))
        ck(b['cast']['h'] >= h * 0.72, 'stage[%dx%d] 전신이 큼직(높이 ≥ 72%%)' % (w, h), round(b['cast']['h'] / h, 2))
        ov_x = min(b['panel']['r'], b['cast']['r']) - max(b['panel']['x'], b['cast']['x'])
        ck(ov_x <= 2, 'stage[%dx%d] 대사창이 인물을 안 가림' % (w, h), ov_x)
        ck(b['foot'] and b['foot']['b'] <= h and b['foot']['r'] <= w, 'stage[%dx%d] 버튼이 화면 안' % (w, h), b['foot'])
        pg.screenshot(path=os.path.join(SHOTS, 'v122-brief-%dx%d.png' % (w, h)))
        pg.evaluate("() => { const b = document.querySelector('#m-sec [data-act=secclose].sc-btn.pri') || document.querySelector('#m-sec [data-act=secclose]'); if (b) b.click(); }")
        pg.wait_for_timeout(500)


# ── [rep] 결과서 ──────────────────────────────────────────
def play_match(pg):
    pg.evaluate("() => { DS.game.admin.set(true); DS.game.admin.skip(); }")
    for _ in range(60):
        pg.wait_for_timeout(320)
        st = pg.evaluate("() => { const S = DS.game.state(); return { r: !!(DS.Match && DS.Match.running), res: !!S.lastResult }; }")
        if not st['r'] and st['res']:
            break
    pg.wait_for_timeout(900)


def check_report(pg):
    print('\n== rep: 경기 결과서 ==', flush=True)
    for w, h in ((844, 390), (740, 360)):
        boot(pg, w, h)
        poses = []
        for i in range(3):
            play_match(pg)
            b = pg.evaluate(CASTBOX)
            poses.append((b.get('src') or '').split('/')[-1])
            if i == 0:
                ck(b['on'] and b['cast'], 'rep[%dx%d] 결과서에 전신 자리' % (w, h), b['cast'])
                ck(b['nat'] > 0, 'rep[%dx%d] 전신 이미지 로드' % (w, h), b['nat'])
                ck(b['img']['r'] <= b['vw'] and b['img']['y'] >= 0 and b['img']['b'] <= b['vh'] + 1,
                   'rep[%dx%d] 전신이 화면 밖으로 잘리지 않음' % (w, h), b['img'])
                gap = b['img']['x'] - b['sheet']['r']
                ck(gap >= 0, 'rep[%dx%d] 결과서 글자·점수와 겹침 0' % (w, h), 'gap %dpx' % gap)
                ck(b['sheet']['y'] >= 0 and b['sheet']['b'] <= b['vh'] + 1, 'rep[%dx%d] 결과서가 화면 안' % (w, h), b['sheet'])
                ck(b['bodyScroll'] <= 1, 'rep[%dx%d] 가로 스크롤 0' % (w, h), b['bodyScroll'])
                pg.screenshot(path=os.path.join(SHOTS, 'v122-result-%dx%d.png' % (w, h)))
            pg.evaluate("() => DS.game.closeModal()")
            pg.wait_for_timeout(400)
        ck(len(set(poses)) == 3 and all(poses), 'rep[%dx%d] 결과서 3연속 → 서로 다른 3포즈' % (w, h), poses)
        left = pg.evaluate("() => document.getElementById('modal').className")
        ck('sec-cast-on' not in left, 'rep[%dx%d] 닫으면 전신 자리도 정리' % (w, h), left)


# ── [ev] 이벤트·보고 시트 ─────────────────────────────────
SHEETS = [('event', '락커룸 이벤트'), ('weekly', '주간 정산'), ('season', '시즌 결산'),
          ('rule', '특수 룰 시즌'), ('offer', '감독 계약'), ('wcev', '대회 돌발 변수')]


def check_sheets(pg):
    print('\n== ev: 이벤트·보고 시트 ==', flush=True)
    for w, h in ((844, 390), (740, 360)):
        for key, label in SHEETS:
            boot(pg, w, h)
            ok = pg.evaluate("(n) => { try { return DS.game.v122sheet(n); } catch (e) { return 'ERR ' + e.message; } }", key)
            pg.wait_for_timeout(600)
            b = pg.evaluate(CASTBOX)
            ck(b['on'] and ok is True, 'ev[%s %dx%d] 시트가 열린다' % (label, w, h), ok)
            if not b['on']:
                continue
            ck(b['cast'] and b['nat'] > 0, 'ev[%s %dx%d] 전신이 선다' % (label, w, h), b['nat'])
            gap = b['img']['x'] - b['sheet']['r']
            ck(gap >= 0, 'ev[%s %dx%d] 시트 글자와 겹침 0' % (label, w, h), 'gap %dpx' % gap)
            ck(b['img']['y'] >= 0 and b['img']['b'] <= b['vh'] + 1 and b['img']['r'] <= b['vw'] + 1,
               'ev[%s %dx%d] 전신이 화면 안(잘림 0)' % (label, w, h), b['img'])
            ck(b['sheet']['y'] >= 0 and b['sheet']['b'] <= b['vh'] + 1, 'ev[%s %dx%d] 시트가 화면 안' % (label, w, h), b['sheet'])
            ck(b['bodyScroll'] <= 1, 'ev[%s %dx%d] 가로 스크롤 0' % (label, w, h), b['bodyScroll'])
            pg.screenshot(path=os.path.join(SHOTS, 'v122-%s-%dx%d.png' % (key, w, h)))
            pg.evaluate("() => DS.game.closeModal()")
    # 포즈 순환 — 같은 시트를 두 번 열면 다른 포즈
    boot(pg, 844, 390)
    seq = []
    for i in range(4):
        pg.evaluate("() => DS.game.v122sheet('event')")
        pg.wait_for_timeout(450)
        seq.append(pg.evaluate("() => { const f = document.querySelector('.sec-modalfig'); return f ? f.getAttribute('data-pose').split('/').pop() : null; }"))
        pg.evaluate("() => DS.game.closeModal()")
        pg.wait_for_timeout(300)
        pg.evaluate("() => { const S = DS.game.state(); S.events.pending = DS.game.eventPool()[%d].k; DS.game.save(); }" % (i % 5))
    ck(len(set(seq)) == 3, 'ev[락커룸] 열 때마다 포즈가 돈다', seq)


# ── [match] 경기 중 돌발 제보 ────────────────────────────
def check_inmatch(pg):
    print('\n== match: 경기 중 돌발 제보 ==', flush=True)
    for w, h in ((844, 390), (740, 360)):
        boot(pg, w, h)
        pg.evaluate("() => DS.game.admin.set(true)")
        pg.evaluate('() => { const b = document.querySelector(".lb-kickbtn") || document.querySelector("[data-act=kickoff]"); if (b) b.click(); }')
        pg.wait_for_timeout(2600)
        run = pg.evaluate("() => !!(DS.Match && DS.Match.running)")
        ck(run, 'match[%dx%d] 경기 시작' % (w, h), run)
        r = pg.evaluate("() => { try { return DS.Match.secReportNow(); } catch (e) { return 'ERR ' + e.message; } }")
        pg.wait_for_timeout(500)
        b = pg.evaluate("""() => { const el = document.getElementById('m-secrep'); if (!el || !el.classList.contains('on')) return { on: false };
          const img = el.querySelector('.msr-img'), tx = el.querySelector('.msr-tx'), wrap = el.closest('.pitch-wrap');
          const R = e => { const r = e.getBoundingClientRect(); return { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height), r: Math.round(r.right), b: Math.round(r.bottom) }; };
          return { on: true, bar: R(el), img: img ? R(img) : null, tx: tx ? R(tx) : null,
            nat: img ? img.naturalWidth : 0, wrap: wrap ? R(wrap) : null, vw: innerWidth, vh: innerHeight }; }""")
        ck(b['on'] and b['nat'] > 0, 'match[%dx%d] 제보 배너에 전신 컷이 뜬다' % (w, h), b.get('nat'))
        if b['on']:
            ck(b['img']['r'] <= b['tx']['x'] + 1, 'match[%dx%d] 전신이 제보 글자를 가리지 않는다' % (w, h), (b['img']['r'], b['tx']['x']))
            ck(b['img']['y'] >= b['wrap']['y'] - 1, 'match[%dx%d] 전신이 경기 정보 줄을 덮지 않는다' % (w, h), (b['img']['y'], b['wrap']['y']))
            ck(b['img']['b'] <= b['bar']['b'] + 1, 'match[%dx%d] 전신이 배너 밖으로 삐져나오지 않는다' % (w, h), (b['img']['b'], b['bar']['b']))
            ck(b['bar']['h'] <= 100, 'match[%dx%d] 배너 높이 ≤ 100px' % (w, h), b['bar']['h'])
            pg.screenshot(path=os.path.join(SHOTS, 'v122-inmatch-%dx%d.png' % (w, h)))
        ck(r and r != 'ERR', 'match[%dx%d] 제보 문구' % (w, h), (r or {}).get('tag') if isinstance(r, dict) else r)
        pg.evaluate("() => { try { DS.Match.abort && DS.Match.abort(); } catch (e) {} }")


# ── [ui] ────────────────────────────────────────────────
TABS = ['home', 'squad', 'club', 'shop', 'smatch']


def check_ui(pg):
    print('\n== ui: 뷰포트 · 콘솔 ==', flush=True)
    for w, h in ((844, 390), (740, 360), (660, 340), (390, 844)):
        boot(pg, w, h)
        bad = []
        for t in TABS:
            pg.evaluate("() => document.querySelector('.tabbar button[data-tab=\"%s\"]').click()" % t)
            pg.wait_for_timeout(360)
            pg.evaluate(HIDE)
            ov = pg.evaluate("""() => { const de = document.documentElement;
              return { x: de.scrollWidth - de.clientWidth, xs: document.body.scrollWidth - document.body.clientWidth }; }""")
            if ov['x'] > 1 or ov['xs'] > 1:
                bad.append([t, ov])
        ck(not bad, 'ui[%dx%d] 5탭 가로 넘침 0' % (w, h), bad[:3])
    ck(not ERRS, '콘솔/페이지 오류 0', ERRS[:3])


def contact_sheets():
    print('\n== contact sheet ==', flush=True)
    d = os.path.join(REPO, 'assets', 'secretaries')
    groups = [('haneul', ['sec_haneul_full.webp', 'sec_haneul_full_2.webp', 'sec_haneul_full_3.webp']),
              ('junho', ['sec_junho_full_1.webp', 'sec_junho_full_2.webp', 'sec_junho_full_3.webp'])]
    for i in range(1, 11):
        groups.append(('sp_%02d' % i, ['sp_%02d_full_%d.webp' % (i, p) for p in (1, 2, 3)]))
    W, H = 200, 500
    sheet = Image.new('RGB', (W * 3, H * len(groups)), (10, 61, 45))
    for gi, (name, files) in enumerate(groups):
        for pi, f in enumerate(files):
            p = os.path.join(d, f)
            if not os.path.exists(p):
                continue
            im = Image.open(p).convert('RGBA')
            im.thumbnail((W - 8, H - 8))
            sheet.paste(im, (pi * W + 4, gi * H + 4), im)
    out = os.path.join(SHOTS, 'v122-contact-36.png')
    sheet.save(out)
    ck(os.path.exists(out), '전신 36장 컨택트시트', out)
    # 초상화 12
    W2 = 190
    sheet2 = Image.new('RGB', (W2 * 6, W2 * 2), (10, 61, 45))
    for i, f in enumerate(PORTRAITS):
        p = os.path.join(d, f)
        im = Image.open(p).convert('RGB').resize((W2 - 6, W2 - 6))
        sheet2.paste(im, ((i % 6) * W2 + 3, (i // 6) * W2 + 3))
    out2 = os.path.join(SHOTS, 'v122-portraits-12.png')
    sheet2.save(out2)
    ck(os.path.exists(out2), '초상화 12장 컨택트시트', out2)


def main():
    check_ver()
    check_art_files()
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--force-color-profile=srgb'])
        pg = b.new_page()
        hook(pg)
        check_art_http(pg)
        check_default(pg)
        check_stage(pg)
        check_report(pg)
        check_sheets(pg)
        check_inmatch(pg)
        check_ui(pg)
        b.close()
    contact_sheets()
    n = len(RES)
    ok = sum(1 for _, v, _ in RES if v)
    print('\n=== %d/%d PASS ===' % (ok, n), flush=True)
    if ok != n:
        print('FAILED:')
        for name, v, d in RES:
            if not v:
                print('  -', name, d[:160])
    return 0 if ok == n else 1


sys.exit(main())
