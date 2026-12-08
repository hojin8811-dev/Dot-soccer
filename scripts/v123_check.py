#!/usr/bin/env python3
"""v123 검수 — 첫 브리핑 '쭈욱 설명' · 마이팀 상단 주급 칩 · 전체+사선 피치 정합 · 하프타임 팀 토크 ·
극장 슛 일러(골일 때만) · 홈 상단 두 배너 한 줄 · 커스텀 전술↔터치라인 지시 · 비활성 버튼 대비.

  python3 scripts/v123_check.py              # 로컬(127.0.0.1:9152, 저장소 루트 서빙)
  python3 scripts/v123_check.py live         # 라이브(hojin8811-dev.github.io/Dot-soccer)
  DS_ONLY=tut,squad python3 scripts/v123_check.py   # 절 단위 실행

확인 항목
  [ver]  버전 문자열(?v=123&b=138) · sw CACHE v123 · v123.css 배선 · TITLES 7개 언어 · v123 정적 확인(브리핑·주급·CSS)
  [art]  비서 전신 36장 + 초상화 12장 — HTTP 200 · 1071px · 알파 · 머리/발 잘림 없음
  [tut]  첫 브리핑 — 1/6 → 6/6 → [시작] · 이동 링크 0 · 브리핑 안을 눌러도 그대로 (844×390 · 740×360)
  [squad] 마이팀 상단 — 전력 잘림 0px · 주급 칩 둘째 줄 · 세로 증가 0 (기본/마스터 × 2뷰포트)
  [iso]  전체+사선 — 눌림 바뀔 때 피치 레이어 재작성 · 22명 다이아몬드 안 · 흰 라인 픽셀 일치
  [talk] 하프타임 팀 토크 — [자동] 중에도 상자 클릭 → 시트 → 고른 한마디가 창에 표시
  [cutin] 85분+ 극장 슛 — 골 아닌 슛에 일러 0 · 실제 골은 CELEBRATION
  [home] 홈 상단 — 비서 배너 + 주간 배지 한 줄(≤36px) · 히어로 안 접힘 · 킥오프/체력과 겹침 0
  [ctac] 커스텀 전술 — 공격 성향·라인·압박 → S.touch · 저장/불러오기 · 경기 중 드로어 반영
  [ct]   비활성 primary 버튼(감독실 가격) — 어두운 바탕 · 대비 ≥ 4.5:1 · opacity 1
  [def]  기본 비서 강준호 · 한하늘 스페셜 · 옛 세이브 보호 · 상점 11명
  [stage] #m-sec 무대 12명 3포즈 순환 · 대사창이 인물을 안 가림
  [rep]  경기 결과서 전신 3포즈 · 겹침 0 / [ev] 이벤트·정산 6종 / [match] 경기 중 제보
  [ui]   뷰포트 4종 가로 넘침 0 · 콘솔 오류 0
캡처: browser/v123/ (저장소에 커밋하지 않는다)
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
SHOTS = os.path.join(REPO, 'browser', 'v123')
os.makedirs(SHOTS, exist_ok=True)
Q = '?v=123&b=138&notitle=1&noopening=1'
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
    print('\n== ver: 버전 · 캐시 · v123 배선 ==', flush=True)
    ih, sw, mf, i18 = rd('index.html'), rd('sw.js'), rd('manifest.webmanifest'), rd('js/i18n.js')
    v122, v123 = rd('css/v122.css'), rd('css/v123.css')
    ck(ih.count('v=123&b=138') >= 10, 'index.html 캐시 버스터 v=123&b=138', ih.count('v=123&b=138'))
    ck('v=122&b=137' not in ih and 'v=122&b=137' not in sw and 'v=122&b=137' not in mf,
       'v=122&b=137 잔재 0', (ih.count('v=122&b=137'), sw.count('v=122&b=137'), mf.count('v=122&b=137')))
    ck("CACHE = 'dot-soccer-v123-20261209-1'" in sw, 'sw 캐시 이름 v123', re.findall(r'dot-soccer-v[\w-]+', sw)[:1])
    ck('index.html?v=123&b=138' in mf, 'manifest start_url v123', re.findall(r'index\.html\?[^"]+', mf)[:1])
    ck('v123' in ih.split('<title>')[1][:160], 'title v123', ih.split('<title>')[1][:100])
    ck('css/v123.css?v=123&b=138' in ih, 'index.html v123.css 로드', 'ok')
    ck('./css/v123.css?v=123&b=138' in sw, 'sw 프리캐시에 v123.css', 'ok')
    ck('css/v122.css?v=123&b=138' in ih, 'index.html v122.css 유지', 'ok')
    ck(sw.count('v=123&b=138') >= 75, 'sw 프리캐시 v123 갱신', sw.count('v=123&b=138'))
    ck(i18.count('v123') >= 7, 'i18n TITLES 7개 언어 v123', i18.count('v123'))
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
    for name, key in (('경기 결과서', "secCastModal('rep:"), ('락커룸 이벤트', "'ev-sheet', 1)"),
                      ('시즌 결산', "'rv-sheet', 1)"), ('주간 정산', "'wk-sheet', 1)"),
                      ('특수 룰', 'L.rule'), ('감독 계약', ', 1);')):
        ck(key in gm, '[배선] %s 전신' % name, 'ok')
    # ── v123 ① 첫 브리핑: 중간 이동 링크 0 · 설명만 ──
    ck('secTutJumpHTML' not in gm and 'secTutRowsHTML' not in gm and 'st-jump' not in gm,
       '첫 브리핑 — 이동 링크 생성기(secTutJumpHTML/secTutRowsHTML) 제거', 'ok')
    ck('궁금한 항목을' not in gm, '첫 브리핑 — "궁금한 항목을 톡 눌러" 문구 제거', 'ok')
    region = gm[gm.index('function secTutPanelHTML(step)'):gm.index('function secTutOpen(step)')]
    ck('secjump' not in region and 'st-rows' not in region and 'st-jump' not in region,
       'secTutPanelHTML 안에 secjump·이동 행 0', region.count('secjump'))
    deftxt = gm[gm.index('function secTutDef()'):gm.index('function secArt(sec)')]
    d0 = deftxt[:deftxt.index("k: 'squad'")]
    ck('다음 ›' in d0 and '쭉' in d0, '1단계 = 다음 › 로 쭉 들어보라는 안내', d0[60:190])
    ck('go:' not in gm[gm.index('function secTutDef()'):gm.index('function secArt(sec)')],
       '첫 브리핑 단계 정의에 go/go2(이동) 0', 'ok')
    # ── v123 ② 마이팀 주급 칩 둘째 줄 ──
    sq = gm[gm.index('var paneBody = paneKey'):]
    sq = sq[:sq.index('drawPitchBG();')]
    ck(sq.index('sq-org') < sq.index('sq-tcrow') and 'sq-wage' in sq[sq.index('sq-tcrow'):],
       '마이팀 — 주급 칩이 첫 줄이 아니라 둘째 줄(.sq-tcrow) 안', 'ok')
    ck('.sq-org' in v123 and 'flex: 0 0 auto' in v123.split('.sq-org')[1][:90],
       'v123.css 포메이션·조직력·전력 고정(안 잘림)', 'ok')
    ck('.sq-tcrow .sq-wage' in v123 and 'margin-left: auto' in v123.split('.sq-tcrow .sq-wage')[1][:90],
       'v123.css 주급 칩을 둘째 줄 오른쪽 끝에', 'ok')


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
    pg.screenshot(path=os.path.join(SHOTS, 'v123-room-12.png'))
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
        pg.screenshot(path=os.path.join(SHOTS, 'v123-brief-%dx%d.png' % (w, h)))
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
                pg.screenshot(path=os.path.join(SHOTS, 'v123-result-%dx%d.png' % (w, h)))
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
            pg.screenshot(path=os.path.join(SHOTS, 'v123-%s-%dx%d.png' % (key, w, h)))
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
            pg.screenshot(path=os.path.join(SHOTS, 'v123-inmatch-%dx%d.png' % (w, h)))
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
    out = os.path.join(SHOTS, 'v123-contact-36.png')
    sheet.save(out)
    ck(os.path.exists(out), '전신 36장 컨택트시트', out)
    # 초상화 12
    W2 = 190
    sheet2 = Image.new('RGB', (W2 * 6, W2 * 2), (10, 61, 45))
    for i, f in enumerate(PORTRAITS):
        p = os.path.join(d, f)
        im = Image.open(p).convert('RGB').resize((W2 - 6, W2 - 6))
        sheet2.paste(im, ((i % 6) * W2 + 3, (i // 6) * W2 + 3))
    out2 = os.path.join(SHOTS, 'v123-portraits-12.png')
    sheet2.save(out2)
    ck(os.path.exists(out2), '초상화 12장 컨택트시트', out2)


# ── [tut] 첫 브리핑 — 이동 없이 1/N → N/N → 시작 ──────────
TUTBOX = """() => {
  const ov = document.getElementById('m-sec');
  if (!ov || ov.className.indexOf('on') < 0) return { on: false };
  const R = e => { if (!e) return null; const r = e.getBoundingClientRect();
    return { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height),
             r: Math.round(r.right), b: Math.round(r.bottom) }; };
  const tx = ov.querySelector('.st-txt'), foot = ov.querySelector('.st-foot'), p = ov.querySelector('.sec-panel');
  const em = ov.querySelector('.st-step em'), ti = ov.querySelector('.st-title');
  return { on: true,
    step: em ? em.innerText.trim() : null,
    title: ti ? ti.innerText.trim() : null,
    say: (ov.querySelector('.st-say') ? ov.querySelector('.st-say').innerText : '').replace(/\\s+/g, ' ').trim(),
    txt: tx ? tx.innerText.replace(/\\s+/g, ' ').trim() : '',
    jump: ov.querySelectorAll('[data-act=secjump]').length,
    rows: ov.querySelectorAll('.st-row, .st-jump, .st-rows').length,
    links: ov.querySelectorAll('a[href]').length,
    dots: ov.querySelectorAll('.st-step i').length,
    dotOn: ov.querySelectorAll('.st-step i.on').length,
    btns: [...ov.querySelectorAll('.st-btns .st-btn')].map(b => ({ act: b.getAttribute('data-act'), t: b.innerText.trim(),
      inside: (() => { const r = b.getBoundingClientRect(); return r.right <= innerWidth + 1 && r.bottom <= innerHeight + 1 && r.x >= -1 && r.y >= -1; })() })),
    panel: R(p), foot: R(foot), cast: R(ov.querySelector('.sec-cast')),
    ovx: document.documentElement.scrollWidth - document.documentElement.clientWidth,
    vw: innerWidth, vh: innerHeight };
}"""

TUT_START = """() => { const S = DS.game.state();
  S.secretary.tut.done = false; S.secretary.tut.step = 0;
  S.secretary.found = true; S.secretary.country = true; S.secretary.mgrPick = true; S.secretary.draft = true;
  S.totals.matches = 0; S.guide = { done: {}, open: false, hidden: true };
  DS.game.save(); return DS.game.secretary.tutStart(); }"""


def check_tut(pg):
    print('\n== tut: 첫 브리핑 — 이동 없이 다음 › 로만 ==========', flush=True)
    for w, h in ((844, 390), (740, 360)):
        boot(pg, w, h)
        pg.evaluate(TUT_START)
        pg.wait_for_timeout(1200)
        b = pg.evaluate(TUTBOX)
        ck(b['on'], 'tut[%dx%d] 새 구단 브리핑이 뜬다' % (w, h), b.get('on'))
        if not b['on']:
            continue
        n = int(b['step'].split('/')[1].strip())
        ck(b['step'] == '1 / %d' % n and b['dotOn'] == 1 and b['dots'] == n,
           'tut[%dx%d] 1 / %d 로 시작 · 점 %d개' % (w, h, n, n), (b['step'], b['dots'], b['dotOn']))
        ck(b['jump'] == 0 and b['rows'] == 0 and b['links'] == 0,
           'tut[%dx%d] 브리핑 안에 이동 링크·이동 행 0' % (w, h), (b['jump'], b['rows'], b['links']))
        acts = [x['act'] for x in b['btns']]
        ck('sectskip' in acts and 'sectnext' in acts and 'sectprev' not in acts,
           'tut[%dx%d] 1단계 버튼 = 건너뛰기 · 다음 ›(이전 없음)' % (w, h), acts)
        nxt = [x['t'] for x in b['btns'] if x['act'] == 'sectnext']
        ck(nxt and nxt[0] in ('다음 ›', '시작'), 'tut[%dx%d] 다음 버튼 문구' % (w, h), nxt)
        ck(all(x['inside'] for x in b['btns']), 'tut[%dx%d] 버튼이 모두 화면 안' % (w, h),
           [(x['t'], x['inside']) for x in b['btns']])
        ck(b['panel'] and b['panel']['b'] <= h + 1 and b['panel']['r'] <= w + 1,
           'tut[%dx%d] 브리핑 카드가 화면 안' % (w, h), b['panel'])
        ck(b['ovx'] <= 1, 'tut[%dx%d] 가로 넘침 0' % (w, h), b['ovx'])
        ck('다음' in b['txt'] and '이동' not in b['txt'],
           'tut[%dx%d] 1단계 문구 = 다음 › 안내(이동 안내 아님)' % (w, h), b['txt'][:120])
        pg.screenshot(path=os.path.join(SHOTS, 'v123-brief-step1-%dx%d.png' % (w, h)))
        # 끝까지 넘긴다 — 매 단계 이동 링크 0 · 마지막 버튼은 [시작]
        seq, bad, lastbtn = [b['step']], [], None
        for i in range(1, n):
            pg.click('#m-sec .st-btns [data-act=sectnext]')
            pg.wait_for_timeout(320)
            d = pg.evaluate(TUTBOX)
            seq.append(d.get('step'))
            if d.get('jump') or d.get('rows') or d.get('links'):
                bad.append((d.get('step'), d.get('jump'), d.get('rows')))
            lastbtn = [x['t'] for x in d.get('btns') or [] if x['act'] == 'sectnext']
            if i == n - 1:
                ck(d.get('step') == '%d / %d' % (n, n) and lastbtn and lastbtn[0] == '시작',
                   'tut[%dx%d] 마지막 = %d / %d · 버튼 [시작]' % (w, h, n, n), (d.get('step'), lastbtn))
                ck(d.get('txt') and '킥오프' in d.get('txt'), 'tut[%dx%d] 마지막 단계 = 첫 경기 설명' % (w, h), (d.get('txt') or '')[:80])
                pg.screenshot(path=os.path.join(SHOTS, 'v123-brief-step%d-%dx%d.png' % (n, w, h)))
        ck(seq == ['%d / %d' % (i + 1, n) for i in range(n)], 'tut[%dx%d] 1/%d → %d/%d 순서대로' % (w, h, n, n, n), seq)
        ck(not bad, 'tut[%dx%d] 모든 단계에 이동 링크 0' % (w, h), bad[:3])
        # 이전 — 마지막에서 한 칸 되돌아갔다가 다시
        pg.click('#m-sec .st-btns [data-act=sectprev]')
        pg.wait_for_timeout(320)
        d = pg.evaluate(TUTBOX)
        ck(d.get('step') == '%d / %d' % (n - 1, n), 'tut[%dx%d] 이전 → %d / %d' % (w, h, n - 1, n), d.get('step'))
        # 브리핑 글자를 눌러도 튕기지 않는다(이동·닫힘 0)
        box = d['txt'] and pg.evaluate("""() => { const t = document.querySelector('#m-sec .st-txt');
          const r = t.getBoundingClientRect(); return { x: Math.round(r.x + r.width / 2), y: Math.round(r.y + r.height / 2) }; }""")
        tab0 = pg.evaluate("() => { const b = document.querySelector('.tabbar button.on'); return b ? b.getAttribute('data-tab') : null; }")
        if box:
            pg.mouse.click(box['x'], box['y'])
            pg.wait_for_timeout(500)
        d2 = pg.evaluate(TUTBOX)
        tab1 = pg.evaluate("() => { const b = document.querySelector('.tabbar button.on'); return b ? b.getAttribute('data-tab') : null; }")
        ck(d2.get('on') and d2.get('step') == d.get('step') and tab0 == tab1,
           'tut[%dx%d] 브리핑 안을 눌러도 그대로(화면 이동·닫힘 0)' % (w, h), (d2.get('on'), d2.get('step'), tab0, tab1))
        # 다시 마지막으로 → [시작] → 닫히고 tut.done
        pg.click('#m-sec .st-btns [data-act=sectnext]')
        pg.wait_for_timeout(320)
        pg.click('#m-sec .st-btns [data-act=sectnext]')
        pg.wait_for_timeout(800)
        st = pg.evaluate("""() => { const ov = document.getElementById('m-sec'); const S = DS.game.state();
          return { on: !!(ov && ov.className.indexOf('on') >= 0), done: S.secretary.tut.done, step: S.secretary.tut.step,
                   runs: S.secretary.tut.runs, body: document.body.classList.contains('sec-open') }; }""")
        ck(not st['on'] and st['done'] and not st['body'], 'tut[%dx%d] [시작] → 브리핑 닫힘 · tut.done 저장' % (w, h), st)
        # 다시 열어 [건너뛰기]
        pg.evaluate("() => DS.game.secretary.tut(0)")
        pg.wait_for_timeout(500)
        pg.click('#m-sec .st-btns [data-act=sectskip]')
        pg.wait_for_timeout(800)
        st2 = pg.evaluate("""() => { const ov = document.getElementById('m-sec'); const S = DS.game.state();
          return { on: !!(ov && ov.className.indexOf('on') >= 0), done: S.secretary.tut.done, runs: S.secretary.tut.runs }; }""")
        ck(not st2['on'] and st2['done'] and st2['runs'] >= 1,
           'tut[%dx%d] [건너뛰기] → 닫힘 · 다시 보기 횟수 증가' % (w, h), st2)


# ─ [squad] 마이팀 상단 줄 — 전력 잘림 0 · 주급은 둘째 줄 ──
SQUADBOX = """() => {
  const S = DS.game.state();
  const q = s => document.querySelector(s);
  const R = e => { if (!e) return null; const r = e.getBoundingClientRect();
    return { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height),
             r: Math.round(r.right), b: Math.round(r.bottom) }; };
  const cut = e => e ? e.scrollWidth - e.clientWidth : null;
  const org = q('#screen-squad .sq-org'), wage = q('#screen-squad .sq-wage'), hint = q('#screen-squad .sq-mode .modehint');
  const left = q('#screen-squad .sq-left'), row1 = q('#screen-squad .sq-mode'), row2 = q('#screen-squad .sq-tcrow');
  const tc = q('#screen-squad .sq-tcrow .tcbar');
  return { mode: S.uiMode, org: R(org), orgTxt: org ? org.innerText.replace(/\\s+/g, ' ').trim() : null, orgCut: cut(org),
    wage: R(wage), wageTxt: wage ? wage.innerText.replace(/\\s+/g, ' ').trim() : null,
    hint: R(hint), hintCut: cut(hint), row1: R(row1), row2: R(row2), tc: R(tc), tcCut: cut(tc),
    left: R(left), vw: innerWidth, vh: innerHeight,
    ovx: document.documentElement.scrollWidth - document.documentElement.clientWidth };
}"""

SQUAD_MODE = """(m) => { const S = DS.game.state(); S.uiMode = m; DS.game.save();
  const b = document.querySelector('.tabbar button[data-tab="squad"]'); if (b) b.click(); }"""


def check_squad(pg):
    print('\n== squad: 마이팀 상단 — 전력 잘림 0 · 주급 칩 둘째 줄 ==', flush=True)
    for w, h in ((844, 390), (740, 360)):
        for m in ('master', 'basic'):
            boot(pg, w, h)
            pg.evaluate(SQUAD_MODE, m)
            pg.wait_for_timeout(650)
            d = pg.evaluate(SQUADBOX)
            tag = 'squad[%s %dx%d]' % (m, w, h)
            ck(d['org'] and d['org']['w'] > 0 and '전력' in (d['orgTxt'] or ''),
               tag + ' 첫 줄에 포메이션 · 조직력 · 전력', d['orgTxt'])
            ck(d['orgCut'] is not None and d['orgCut'] <= 0, tag + ' 전력 … 잘림 0px', d['orgCut'])
            ck(d['org'] and d['org']['r'] <= (d['left']['r'] + 1),
               tag + ' 전력이 첫 줄 오른쪽 안에 들어옴', (d['org']['r'], d['left']['r']))
            ck(d['wage'] and d['wage']['y'] >= d['row1']['b'] - 2,
               tag + ' 주급 칩은 첫 줄이 아니라 둘째 줄', (d['wage']['y'] if d['wage'] else None, d['row1']['b']))
            ck(d['wage'] and d['wage']['y'] >= d['row2']['y'] - 1 and d['wage']['b'] <= d['row2']['b'] + 1,
               tag + ' 주급 칩이 둘째 줄 안에', (d['wage'], d['row2']))
            ck(d['wage'] and d['wage']['r'] <= d['left']['r'] + 1 and d['left']['r'] - d['wage']['r'] <= 12,
               tag + ' 주급 칩이 둘째 줄 오른쪽 끝', (d['wage']['r'] if d['wage'] else None, d['left']['r']))
            ck(d['tc'] and d['wage'] and d['tc']['r'] <= d['wage']['x'] + 1,
               tag + ' 팀컬러 바와 주급 칩 겹침 0', ((d['tc'] or {}).get('r'), (d['wage'] or {}).get('x')))
            ck(d['row2']['h'] <= 27, tag + ' 둘째 줄 높이 ≤ 27px(세로 증가 없음)', d['row2']['h'])
            ck(d['ovx'] <= 1, tag + ' 가로 넘침 0', d['ovx'])
            pg.screenshot(path=os.path.join(SHOTS, 'v123-squad-%s-%dx%d.png' % (m, w, h)))
            if m == 'master' and w == 844:
                ck('주급' in (d['wageTxt'] or ''), tag + ' 주급 문구', d['wageTxt'])


# ── [iso] 전체 + 사선: 피치 레이어와 선수 좌표가 같은 눌림 ─────────
def _start_match(pg):
    pg.evaluate("() => { try { DS.game.admin.set(true); } catch (e) {} }")
    pg.evaluate('() => { const b = document.querySelector(".lb-kickbtn") || document.querySelector("[data-act=kickoff]"); if (b) b.click(); }')
    for _ in range(40):
        pg.wait_for_timeout(300)
        if pg.evaluate("() => !!(DS.Match && DS.Match.running)"):
            break
    pg.wait_for_timeout(1200)


def _inside(corners, x, y, tol=8):
    """다이아몬드(사선 피치) 안인가 — 볼록 사각형이므로 네 변의 같은 쪽 판정."""
    n = len(corners)
    sign = 0
    for i in range(n):
        ax, ay = corners[i]['x'], corners[i]['y']
        bx, by = corners[(i + 1) % n]['x'], corners[(i + 1) % n]['y']
        cr = (bx - ax) * (y - ay) - (by - ay) * (x - ax)
        L = ((bx - ax) ** 2 + (by - ay) ** 2) ** 0.5 or 1
        d = cr / L                      # 변까지의 부호 있는 거리(px)
        if abs(d) <= tol:
            continue
        s = 1 if d > 0 else -1
        if sign == 0:
            sign = s
        elif s != sign:
            return False
    return True


def _white_line_hits(img_path, corners):
    im = Image.open(img_path).convert('RGB')
    a = np.asarray(im)
    h, w = a.shape[:2]
    hits, tot = 0, 0
    for i in range(4):
        p, q = corners[i], corners[(i + 1) % 4]
        for t in (0.25, 0.4, 0.5, 0.6, 0.75):
            x = p['x'] + (q['x'] - p['x']) * t
            y = p['y'] + (q['y'] - p['y']) * t
            xi, yi = int(round(x)), int(round(y))
            tot += 1
            found = False
            for dy in range(-4, 5):
                for dx in range(-4, 5):
                    yy, xx = yi + dy, xi + dx
                    if 0 <= yy < h and 0 <= xx < w:
                        r, g, b = a[yy, xx][:3]
                        if r > 190 and g > 190 and b > 190 and abs(int(r) - int(g)) < 45 and abs(int(g) - int(b)) < 45:
                            found = True
                            break
                if found:
                    break
            if found:
                hits += 1
    return hits, tot


def check_iso(pg):
    print('\n== iso: 전체 + 사선 — 피치 레이어 ↔ 선수 좌표 동기 ======', flush=True)
    for w, h in ((844, 390), (740, 360)):
        boot(pg, w, h)
        _start_match(pg)
        ck(pg.evaluate("() => !!(DS.Match && DS.Match.running)"), 'iso[%dx%d] 경기 시작' % (w, h), 'ok')
        # 사선 ON → 전체뷰
        pg.evaluate("() => { DS.Match.setIso(true); }")
        pg.wait_for_timeout(400)
        b0 = pg.evaluate("() => DS.Match.v123Iso()")
        pg.evaluate("() => { DS.Match.setView('full'); }")
        pg.wait_for_timeout(500)
        d = pg.evaluate("() => DS.Match.v123Iso()")
        ck(d['iso'] and d['cam'] == 'full', 'iso[%dx%d] 사선 + 전체뷰' % (w, h), (d['iso'], d['cam']))
        ck(abs(d['tilt'] - d['tiltFull']) < 1e-6, 'iso[%dx%d] 눌림 = 전체뷰 값(%.2f)' % (w, h, d['tiltFull']), d['tilt'])
        ck(d['builds'] > b0['builds'], 'iso[%dx%d] 전체뷰 전환 때 피치 레이어를 다시 구움' % (w, h),
           (b0['builds'], d['builds']))
        pls = d['players']
        out = [(p['name'], p['x'], p['y']) for p in pls if not _inside(d['corners'], p['x'], p['y'])]
        ck(len(pls) >= 20 and not out, 'iso[%dx%d] 22명 전원이 사선 피치(다이아몬드) 안' % (w, h),
           {'n': len(pls), 'out': out[:4]})
        ck(_inside(d['corners'], d['ball']['x'], d['ball']['y'], 10), 'iso[%dx%d] 공도 피치 안' % (w, h), d['ball'])
        pg.screenshot(path=os.path.join(SHOTS, 'v123-match-full-iso-%dx%d.png' % (w, h)))
        el = pg.locator('#m-pitch')
        shot = os.path.join(SHOTS, 'v123-match-full-iso-canvas-%dx%d.png' % (w, h))
        el.screenshot(path=shot)
        hits, tot = _white_line_hits(shot, d['corners'])
        ck(hits >= int(tot * 0.8), 'iso[%dx%d] 그려진 흰 라인이 선수 좌표와 같은 자리(코너 일치)' % (w, h),
           '%d/%d' % (hits, tot))
        # 다시 중계뷰 — 눌림이 돌아오고 레이어도 다시
        b1 = d['builds']
        pg.evaluate("() => { DS.Match.setView('broadcast'); }")
        pg.wait_for_timeout(500)
        d2 = pg.evaluate("() => DS.Match.v123Iso()")
        ck(abs(d2['tilt'] - d2['tiltBase']) < 1e-6 and d2['builds'] > b1,
           'iso[%dx%d] 중계뷰 복귀 — 눌림 %.2f · 레이어 재작성' % (w, h, d2['tiltBase']), (d2['tilt'], d2['builds']))
        out2 = [(p['name'], p['x'], p['y']) for p in d2['players'] if not _inside(d2['corners'], p['x'], p['y'])]
        ck(not out2, 'iso[%dx%d] 중계뷰에서도 전원 피치 안' % (w, h), out2[:4])
        pg.evaluate("() => { try { DS.Match.stop(); } catch (e) {} }")
        pg.wait_for_timeout(300)


# ── [talk] 하프타임 팀 토크 — [자동] 중에도 눌러서 연다 ─────────────
def check_talk(pg):
    print('\n== talk: 하프타임 팀 토크 — 자동 개입 중에도 열린다 ======', flush=True)
    for w, h in ((844, 390), (740, 360)):
        boot(pg, w, h)
        _start_match(pg)
        pg.evaluate("() => { DS.Match.setAuto(true); DS.Match.qaClockSet(44.99, 2); }")
        r = None
        for _ in range(30):
            r = pg.evaluate("""() => { const M = DS.Match; M.qaShotForce(null);
              for (let i = 0; i < 40 && !M.halftime; i++) { M.qaStep(1); }
              return { half: !!M.halftime, min: Math.round(M.clock), paused: !!M.paused }; }""")
            if r and r['half']:
                break
            pg.wait_for_timeout(150)
        pg.wait_for_timeout(1200)
        ck(r and r['half'], 'talk[%dx%d] 하프타임 도달' % (w, h), r)
        ck(pg.evaluate("() => DS.Match.isAuto()"), 'talk[%dx%d] [자동 개입] ON' % (w, h), 'ok')
        st = pg.evaluate("""() => { const ov = document.getElementById('m-overlay');
          const box = ov ? ov.querySelector('.tt-box') : null;
          return { ov: !!(ov && ov.classList.contains('on')), box: !!box, quiet: !!box && box.classList.contains('quiet'),
                   act: box ? box.getAttribute('data-act') : null, tag: box ? box.tagName : null,
                   txt: box ? box.innerText.replace(/\\s+/g, ' ').trim() : '' }; }""")
        ck(st['ov'], 'talk[%dx%d] 자동 개입이라 팀 토크 시트 없이 하프타임 창이 먼저' % (w, h), st['ov'])
        ck(st['quiet'] and st['act'] == 'wktalkopen' and st['tag'] == 'BUTTON',
           'talk[%dx%d] 하프타임 창의 팀 토크 상자가 눌리는 버튼' % (w, h), st)
        pg.screenshot(path=os.path.join(SHOTS, 'v123-talk-half-%dx%d.png' % (w, h)))
        # 상자를 눌러 시트 열기
        pg.click('#m-overlay .tt-box.quiet')
        pg.wait_for_timeout(600)
        sh = pg.evaluate("""() => { const m = document.getElementById('modal'), ov = document.getElementById('m-overlay');
          const z = e => e ? parseInt(getComputedStyle(e).zIndex || '0', 10) : 0;
          return { on: !!(m && m.classList.contains('on')), sheet: !!document.querySelector('#modal .wk-talk-sheet'),
                   opts: document.querySelectorAll('#modal .wk-talk').length,
                   above: document.body.classList.contains('tt-above'),
                   zm: z(m), zo: z(ov), ovOn: !!(ov && ov.classList.contains('on')),
                   title: m ? (m.innerText || '').slice(0, 40) : '' }; }""")
        ck(sh['on'] and sh['sheet'] and sh['opts'] >= 3,
           'talk[%dx%d] 눌렀더니 팀 토크 시트가 열린다(선택지 %d개)' % (w, h, sh['opts']), sh['opts'])
        ck(sh['zm'] > sh['zo'], 'talk[%dx%d] 시트가 하프타임 창 위에 보인다(z %d > %d)' % (w, h, sh['zm'], sh['zo']),
           (sh['zm'], sh['zo']))
        pg.screenshot(path=os.path.join(SHOTS, 'v123-talk-sheet-%dx%d.png' % (w, h)))
        # 한마디 고르기
        pick = pg.evaluate("""() => { const b = document.querySelector('#modal .wk-talk');
          return b ? { k: b.getAttribute('data-k'), name: (b.querySelector('.wk-tb b') || {}).innerText || '' } : null; }""")
        pg.click('#modal .wk-talk')
        pg.wait_for_timeout(800)
        af = pg.evaluate("""() => { const m = document.getElementById('modal'), ov = document.getElementById('m-overlay');
          const box = ov ? ov.querySelector('.tt-box') : null;
          return { mOn: !!(m && m.classList.contains('on')), above: document.body.classList.contains('tt-above'),
                   ovOn: !!(ov && ov.classList.contains('on')), on: !!box && box.classList.contains('on'),
                   quiet: !!box && box.classList.contains('quiet'),
                   txt: box ? box.innerText.replace(/\\s+/g, ' ').trim() : '',
                   talk: (window.DS.Match.talkState ? DS.Match.talkState() : null) }; }""")
        ck(not af['mOn'] and not af['above'], 'talk[%dx%d] 고르면 시트가 닫히고 z-index 원복' % (w, h),
           (af['mOn'], af['above']))
        ck(af['ovOn'] and af['on'] and not af['quiet'],
           'talk[%dx%d] 하프타임 창이 고른 팀 토크로 다시 그려진다' % (w, h), (af['on'], af['quiet']))
        ck(pick and pick['name'] and pick['name'] in af['txt'],
           'talk[%dx%d] 고른 한마디(%s)가 하프타임 창에 표시' % (w, h, (pick or {}).get('name')), af['txt'][:90])
        pg.screenshot(path=os.path.join(SHOTS, 'v123-talk-picked-%dx%d.png' % (w, h)))
        pg.evaluate("() => { try { DS.Match.stop(); } catch (e) {} }")
        pg.wait_for_timeout(300)


# ── [cutin] 85분+ 극장 슛 — 골이 아니면 일러 없음 ────────────────
SEED = r"""
(seed) => { let a = seed | 0;
  Math.random = function () { a |= 0; a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  return true; }
"""

BUILD = r"""
(a) => {
  const hf = DS.FORMATIONS[a.hform] || DS.FORMATIONS['4-4-2'];
  const af = DS.FORMATIONS[a.aform] || DS.FORMATIONS['4-4-2'];
  function mkExact(pos, idx, tag, ovr) {
    let best = null, bestD = 99;
    for (let v = 1; v <= 10; v += 0.02) {
      const p = DS.makePlayer({ pos: pos, s: v, t: v, p: v, pot: 99, rarity: 'dong',
        trait: 'diligent', lock: 'fight', age: 25, tenure: 2, number: idx + 1, name: tag + '-' + (idx + 1) });
      const r = DS.ratingOf(p), d = Math.abs(r - ovr);
      if (d < bestD) { bestD = d; best = p; }
      if (r === ovr) { break; }
    }
    best.role = DS.pickRoleFor(best); best.pic = (idx * 7 + (tag === 'H' ? 1 : 3)) % 500 + 1;
    return best;
  }
  const home = [], awayP = [];
  for (let i = 0; i < 11; i++) {
    const s = hf.slots[i], t = af.slots[i];
    home.push({ player: mkExact(s.pos, i, 'H', a.hovr), role: s.role, pos: s.pos, x: s.x, y: s.y });
    awayP.push(mkExact(t.pos, i, 'A', a.aovr));
  }
  window.__B = {
    homeName: 'H', awayName: 'A', homeShort: 'H', awayShort: 'A',
    homeKit: '#2f8dff', awayKit: '#ff4b4b', homeEmblem: 1, awayEmblem: 2,
    lineup: home, bench: [], homeFormation: a.hform, awayPlayers: awayP, awayFormation: a.aform,
    homeTacticStyle: a.htac, awayTacticStyle: a.atac, homePower: a.hovr, awayPower: a.aovr,
    tactics: 'balanced', condition: 80, morale: 66,
    ctac: { line: 50, press: 50, wide: 50 }, deck: [], managerFx: {}, roles: {}, kind: 'league',
    tips: false
  };
  return true;
}
"""

CUTIN_SHOT = r"""
(a) => {
  const M = DS.Match;
  M.qaShotForce(a.force || null);
  if (a.minute) { M.qaClockSet(a.minute, 2); }
  const tagsBefore = JSON.parse(JSON.stringify(M.v62().wcutTag || {}));
  const s0 = [M.homeScore, M.awayScore];
  let fired = null, end = null, texts = [];
  for (let i = 0; i < 420 && !fired; i++) {
    M.qaHoldBall(a.side, a.x != null ? a.x : 50, a.y != null ? a.y : 16);
    const st = M.qaStep(1);
    const d = M.v97c();
    if (d.wcut && d.wcut.on) { texts.push(d.wcut.text); }
    if (st.ball.kind === 'shot') { fired = { i: i, ball: st.ball }; }
  }
  for (let j = 0; j < 420 && fired; j++) {
    const st = M.qaStep(1); const d = M.v97c();
    if (d.wcut && d.wcut.on) { texts.push(d.wcut.text); }
    if (d.phase === 'goal' || d.play === 'goal') { end = 'goal'; break; }
    if (st.ball.kind === 'idle' && d.play !== 'shot') { end = 'resolved'; break; }
    if (/kickoff|goalkick|setpiece|ended/.test(d.play || '')) { end = d.play; break; }
  }
  M.qaShotForce(null);
  const v = M.v62();
  return { fired: !!fired, end: end, s0: s0, s1: [M.homeScore, M.awayScore],
    tagsBefore: tagsBefore, tags: v.wcutTag, last: v.wcutLast, suppress: v.suppress,
    texts: texts.slice(0, 4) };
}
"""


def _match_new(pg):
    """실제 킥오프로 경기를 열고(엔진·캔버스 배선 그대로) QA 스텝 모드로 잡는다."""
    _start_match(pg)
    pg.evaluate("""() => { const M = DS.Match; M.speed = 1; M.setCutin(true); M.qaPause(true); M.qaStep(30); }""")
    pg.wait_for_timeout(300)


def check_cutin(pg):
    print('\n== cutin: 85분+ 극장 슛 — 골 아닌 슛에는 일러 없음 ======', flush=True)
    # ① 골이 아닌 86분 슛 — '극장 슛!' 카드 0
    boot(pg, 844, 390)
    _match_new(pg)
    ck(pg.evaluate("() => !!(DS.Match && DS.Match.running)"), 'cutin 경기 — 엔진 구동', 'ok')
    r = pg.evaluate(CUTIN_SHOT, {'side': 'home', 'x': 50, 'y': 16, 'force': {'onTarget': True, 'isGoal': False}, 'minute': 86})
    late = (r['tags'] or {}).get('late', 0) - (r['tagsBefore'] or {}).get('late', 0)
    txts = ' '.join(r['texts'])
    ck(r['fired'], 'cutin 경기 — 86분 슛이 실제로 떴다', r['fired'])
    ck(late == 0 and '극장 슛' not in txts, 'cutin — 골 아닌 86분 슛에 ⏱ 극장 슛! 일러 0', (late, r['texts'], r['last']))
    ck(r['s1'] == r['s0'], 'cutin — 스코어 변화 0(골 아님)', (r['s0'], r['s1']))
    # ② 실제 86분 골 — 극장골(cele) 카드
    boot(pg, 844, 390)
    _match_new(pg)
    pg.evaluate("() => { DS.Match.qaV95(0); }")     # v95 골 연출을 끄고 웹툰 카드 자체를 본다
    r2 = pg.evaluate(CUTIN_SHOT, {'side': 'home', 'x': 50, 'y': 16, 'force': {'onTarget': True, 'isGoal': True}, 'minute': 86})
    scored = (r2['s1'][0] - r2['s0'][0]) + (r2['s1'][1] - r2['s0'][1])
    ck(r2['fired'] and scored == 1, 'cutin — 86분 강제 골이 실제 득점으로', (r2['s0'], r2['s1'], r2['end']))
    # 카드가 떠 있거나, 예약(goalCardPend)이 잡혀 있으면 OK — 실제 시간을 흘려 확인
    pg.evaluate("() => { DS.Match.qaPause(false); }")
    pg.wait_for_timeout(1800)
    g = pg.evaluate("""() => { const v = DS.Match.v62(); const wc = document.getElementById('m-wcut');
      return { tags: v.wcutTag, last: v.wcutLast, on: wc ? wc.classList.contains('on') : false,
               txt: wc ? (wc.textContent || '').slice(0, 60) : '', card: DS.Match.v91 ? DS.Match.v91().card : null }; }""")
    cele = (g['tags'] or {}).get('cele', 0)
    ck(cele >= 1 or 'CELEBRATION' in (g['txt'] or '') or (g['last'] or {}).get('kind') == 'cele',
       'cutin — 실제 86분 골에는 극장골(CELEBRATION) 카드', g)
    pg.screenshot(path=os.path.join(SHOTS, 'v123-cutin-late-goal-844x390.png'))
    pg.evaluate("() => { try { DS.Match.stop(); } catch (e) {} }")


# ── [home] 홈 상단 배너 + 배지 한 줄 — 히어로 접힘 0 ───────────────
HOME_SETUP = """() => { const S = DS.game.state();
  S.secretary.tut.done = true; S.secretary.found = true; S.secretary.country = true;
  S.secretary.mgrPick = true; S.secretary.draft = true; S.secretary.hide = -1;
  S.totals.matches = 12; S.season = 1; S.round = 12; S.condition = 100;
  S.lastResult = { homeName: '꼬마일레븐 FC', awayName: '통영', gf: 1, ga: 0, mvp: '차도훈', mvpRating: 7.9, reward: 3200 };
  S.lastReport = { season: 1, roundLabel: '11라운드', homeScore: 1, awayScore: 0, awayName: '통영',
    goals: [{ min: 55, who: '차도훈' }], mvp: { name: '차도훈' }, mvpRating: 7.9 };
  DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
  const m = document.getElementById('m-sec'); if (m) { m.classList.remove('on'); m.innerHTML = ''; }
  document.body.classList.remove('sec-open');
  document.querySelector('.tabbar button[data-tab="home"]').click(); }"""

HOMEBOX = """() => {
  const R = e => { if (!e) return null; const r = e.getBoundingClientRect();
    return { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height),
             r: Math.round(r.right), b: Math.round(r.bottom) }; };
  const q = s => document.querySelector(s);
  const nm = q('.lb-team b');
  return { banner: R(q('#screen-home .sec-banner')), badge: R(q('#screen-home .wk-badge')),
    row: R(q('#screen-home .lb-toprow')), hero: R(q('.lb-hero')), teams: R(q('.lb-teams')),
    names: [...document.querySelectorAll('.lb-team b')].map(e => ({ t: e.innerText.trim(), cut: e.scrollWidth - e.clientWidth })),
    kick: R(q('.lb-kickbtn')), cond: R(q('.lb-cond')), mini: R(q('.lb-mini')), cta: R(q('.lb-cta')),
    tiles: R(q('.lb-tiles')), vw: innerWidth, vh: innerHeight,
    ovx: document.documentElement.scrollWidth - document.documentElement.clientWidth }; }"""


def check_home(pg):
    print('\n== home: 비서 배너 + 주간 배지 한 줄 — 다음경기 안 접힘 ======', flush=True)
    for w, h in ((844, 390), (740, 360)):
        boot(pg, w, h)
        pg.evaluate(HOME_SETUP)
        pg.wait_for_timeout(900)
        d = pg.evaluate(HOMEBOX)
        tag = 'home[%dx%d]' % (w, h)
        ck(d['banner'] and d['badge'], tag + ' 비서 배너 + 주간 배지가 함께 뜬다',
           (bool(d['banner']), bool(d['badge'])))
        ck(d['banner'] and d['badge'] and abs(d['banner']['y'] - d['badge']['y']) <= 2,
           tag + ' 두 배너가 한 줄(같은 y)', ((d['banner'] or {}).get('y'), (d['badge'] or {}).get('y')))
        ck(d['row'] and d['row']['h'] <= 36, tag + ' 상단 줄 높이 ≤ 36px', (d['row'] or {}).get('h'))
        ck(d['hero'] and d['hero']['h'] >= 140, tag + ' 히어로(다음 경기)가 접히지 않음(높이 ≥ 140)',
           (d['hero'] or {}).get('h'))
        ck(d['teams'] and d['cta'] and d['teams']['b'] <= d['cta']['y'] + 1,
           tag + ' 팀 줄이 킥오프/체력 줄과 겹침 0', ((d['teams'] or {}).get('b'), (d['cta'] or {}).get('y')))
        ck(d['kick'] and d['teams'] and d['kick']['y'] >= d['teams']['b'] - 1,
           tag + ' 킥오프 버튼이 팀 이름을 덮지 않음', ((d['kick'] or {}).get('y'), (d['teams'] or {}).get('b')))
        ck(d['cond'] and d['teams'] and d['cond']['y'] >= d['teams']['b'] - 1,
           tag + ' 체력 박스도 팀 줄 아래', ((d['cond'] or {}).get('y'), (d['teams'] or {}).get('b')))
        ck(all(n['cut'] <= 0 for n in d['names']) and len(d['names']) == 2,
           tag + ' 팀 이름 잘림 0', d['names'])
        ck(d['mini'] and d['hero'] and d['mini']['b'] <= d['hero']['b'] + 1,
           tag + ' 아래 버튼 줄이 카드 안', ((d['mini'] or {}).get('b'), (d['hero'] or {}).get('b')))
        ck(d['tiles'] and d['hero'] and abs(d['tiles']['b'] - d['hero']['b']) <= 2,
           tag + ' 타일과 히어로 높이 정렬', ((d['tiles'] or {}).get('b'), (d['hero'] or {}).get('b')))
        ck(d['ovx'] <= 1, tag + ' 가로 넘침 0', d['ovx'])
        pg.screenshot(path=os.path.join(SHOTS, 'v123-home-banner-badge-%dx%d.png' % (w, h)))


# ── [ctac] 마이팀 커스텀 전술 → 경기 중 터치라인 지시 동기화 ─────────
CTACBOX = """() => {
  const S = DS.game.state();
  const R = e => { if (!e) return null; const r = e.getBoundingClientRect();
    return { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height),
             r: Math.round(r.right), b: Math.round(r.bottom) }; };
  const pane = document.querySelector('#screen-squad .sq-pane-body');
  const men = document.querySelector('#screen-squad .ctac-men-seg');
  return { ctac: S.ctac, touch: S.touch, slot1: (S.ctacSaves && S.ctacSaves[0]) || S.ctacSave || null,
    men: R(men), menOn: men ? [].map.call(men.querySelectorAll('button'), b => ({ v: b.getAttribute('data-v'), on: b.classList.contains('on') })) : [],
    pane: R(pane), paneScroll: pane ? pane.scrollHeight - pane.clientHeight : null,
    paneOvx: pane ? pane.scrollWidth - pane.clientWidth : null,
    card: R(document.querySelector('#screen-squad .sq-ctac')),
    ovx: document.documentElement.scrollWidth - document.documentElement.clientWidth,
    vw: innerWidth, vh: innerHeight }; }"""

DRAWER = """() => {
  const box = document.getElementById('m-touch') || document.querySelector('.mt-drawer');
  const out = { open: !!(box && (box.className || '').indexOf('on') >= 0), groups: {} };
  if (!box) { return out; }
  box.querySelectorAll('button[data-act="touch"]').forEach(b => {
    const k = b.getAttribute('data-k'), v = b.getAttribute('data-v');
    if (b.classList.contains('on')) { out.groups[k] = { v: v, t: (b.innerText || '').trim() }; }
  });
  return out;
}"""


def check_ctac(pg):
    print('\n== ctac: 마이팀 커스텀 전술 ↔ 터치라인 지시 ================', flush=True)
    for w, h in ((844, 390), (740, 360)):
        tag = 'ctac[%dx%d]' % (w, h)
        boot(pg, w, h)
        pg.evaluate("() => { document.querySelector('.tabbar button[data-tab=\"squad\"]').click(); }")
        pg.wait_for_timeout(500)
        pg.evaluate("() => { const b = document.querySelector('[data-act=sqpane][data-k=tac]'); if (b) b.click(); }")
        pg.wait_for_timeout(500)
        d = pg.evaluate(CTACBOX)
        ck(d['men'] and d['men']['w'] > 0, tag + ' 전술·지시에 공격 성향 줄이 있다', d['men'])
        ck(len(d['menOn']) == 4, tag + ' 공격 성향 4칸(수비적·균형·공격적·총공세)', len(d['menOn']))
        ck(d['paneOvx'] is not None and d['paneOvx'] <= 1 and d['ovx'] <= 1,
           tag + ' 패널 가로 넘침 0', (d['paneOvx'], d['ovx']))
        pg.screenshot(path=os.path.join(SHOTS, 'v123-ctac-panel-%dx%d.png' % (w, h)))
        # 공격 성향 → 공격적
        pg.click('#screen-squad .ctac-men-seg button[data-v="attacking"]')
        pg.wait_for_timeout(400)
        # 라인 100 · 압박 0
        pg.click('#screen-squad .ctac-seg[data-ctac="line"] button[data-v="100"]')
        pg.wait_for_timeout(300)
        pg.click('#screen-squad .ctac-seg[data-ctac="press"] button[data-v="0"]')
        pg.wait_for_timeout(400)
        s1 = pg.evaluate("() => ({ ctac: DS.game.state().ctac, touch: DS.game.state().touch })")
        ck(s1['touch']['mentality'] == 'attacking', tag + ' 공격 성향 → S.touch.mentality attacking', s1['touch'])
        ck(s1['touch']['line'] == 'high', tag + ' 라인 100 → S.touch.line high(올리기)', s1['touch']['line'])
        ck(s1['touch']['pressing'] == 'low', tag + ' 압박 0 → S.touch.pressing low(낮음)', s1['touch']['pressing'])
        # 저장 → 다른 값으로 바꿈 → 불러오기
        pg.click('#screen-squad [data-act=ctacsave][data-n="1"]')
        pg.wait_for_timeout(400)
        sl = pg.evaluate("() => (DS.game.state().ctacSaves || [])[0] || DS.game.state().ctacSave")
        ck(sl and sl.get('touch', {}).get('mentality') == 'attacking' and sl.get('touch', {}).get('line') == 'high',
           tag + ' 저장칸에 성향·라인이 함께 담긴다', sl)
        pg.click('#screen-squad .ctac-men-seg button[data-v="defensive"]')
        pg.wait_for_timeout(250)
        pg.click('#screen-squad .ctac-seg[data-ctac="line"] button[data-v="0"]')
        pg.wait_for_timeout(250)
        pg.click('#screen-squad .ctac-seg[data-ctac="press"] button[data-v="100"]')
        pg.wait_for_timeout(350)
        s2 = pg.evaluate("() => ({ ctac: DS.game.state().ctac, touch: DS.game.state().touch })")
        ck(s2['touch']['mentality'] == 'defensive' and s2['touch']['line'] == 'deep' and s2['touch']['pressing'] == 'high',
           tag + ' 바꾼 값이 곧바로 S.touch 에', s2['touch'])
        pg.click('#screen-squad [data-act=ctacload][data-n="1"]')
        pg.wait_for_timeout(450)
        s3 = pg.evaluate("() => ({ ctac: DS.game.state().ctac, touch: DS.game.state().touch })")
        ck(s3['ctac']['line'] == 100 and s3['ctac']['press'] == 0, tag + ' 불러오기 → ctac 복원', s3['ctac'])
        ck(s3['touch']['mentality'] == 'attacking' and s3['touch']['line'] == 'high' and s3['touch']['pressing'] == 'low',
           tag + ' 불러오기 → 터치라인 지시도 복원', s3['touch'])
        # 실제 경기 → 터치라인 지시 드로어
        pg.evaluate("() => { try { DS.game.admin.set(true); } catch (e) {} }")
        pg.evaluate('() => { const b = document.querySelector(".lb-kickbtn") || document.querySelector("[data-act=kickoff]"); if (b) b.click(); }')
        for _ in range(30):
            pg.wait_for_timeout(300)
            if pg.evaluate("() => !!(DS.Match && DS.Match.running)"):
                break
        pg.wait_for_timeout(1200)
        pg.click('#m-tl-strip')
        pg.wait_for_timeout(500)
        dr = pg.evaluate(DRAWER)
        ck(dr['open'], tag + ' 경기 중 터치라인 지시 드로어가 열린다', dr['open'])
        ck(dr['groups'].get('mentality', {}).get('v') == 'attacking', tag + ' 드로어 공격 성향 = 공격적',
           dr['groups'].get('mentality'))
        ck(dr['groups'].get('line', {}).get('v') == 'high', tag + ' 드로어 수비 라인 = 올리기', dr['groups'].get('line'))
        ck(dr['groups'].get('pressing', {}).get('v') == 'low', tag + ' 드로어 압박 강도 = 낮음', dr['groups'].get('pressing'))
        pg.screenshot(path=os.path.join(SHOTS, 'v123-ctac-drawer-%dx%d.png' % (w, h)))
        pg.evaluate("() => { try { DS.Match.stop(); } catch (e) {} }")
        pg.wait_for_timeout(300)


# ── [contrast] 비활성 버튼도 읽힌다 — 감독실 14,000 ────────────────
def _lum(rgb):
    def c(v):
        v = v / 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = rgb[:3]
    return 0.2126 * c(r) + 0.7152 * c(g) + 0.0722 * c(b)


def _ratio(a, b):
    la, lb = _lum(a), _lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def _btn_probe(pg, sel):
    el = pg.locator(sel).first
    p = os.path.join(SHOTS, '_btn.png')
    el.screenshot(path=p)
    im = Image.open(p).convert('RGB')
    a = np.asarray(im).reshape(-1, 3).astype(float)
    mean = a.mean(axis=0)
    style = pg.evaluate("""(s) => { const e = document.querySelector(s); if (!e) return null;
      const cs = getComputedStyle(e);
      return { color: cs.color, bg: cs.backgroundColor, op: cs.opacity, dis: e.disabled === true,
               w: Math.round(e.getBoundingClientRect().width), h: Math.round(e.getBoundingClientRect().height),
               txt: (e.innerText || '').trim() }; }""", sel)
    return mean, style


def check_contrast_btn(pg):
    print('\n== contrast: 비활성 primary 버튼(감독실 14,000) ==========', flush=True)
    for w, h in ((844, 390), (740, 360)):
        tag = 'ct[%dx%d]' % (w, h)
        boot(pg, w, h)
        pg.evaluate("() => { const S = DS.game.state(); S.money = 100; DS.game.save(); DS.game.renderAll(); }")
        pg.evaluate("() => { const t = document.querySelector('.tabbar button[data-tab=\"squad\"]'); if (t) t.click(); }")
        pg.wait_for_timeout(500)
        pg.evaluate("() => { const b = document.querySelector('[data-act=mgrmodal]'); if (b) b.click(); }")
        pg.wait_for_timeout(700)
        st = pg.evaluate("""() => { const m = document.getElementById('modal');
          const bs = [...m.querySelectorAll('[data-act=mgrsign]')].map(b => ({ dis: b.disabled, t: b.innerText.trim(),
            cls: b.className, color: getComputedStyle(b).color, op: getComputedStyle(b).opacity }));
          return { on: m.classList.contains('on'), n: bs.length, dis: bs.filter(b => b.dis),
                   en: bs.filter(b => !b.dis), title: (m.innerText || '').slice(0, 30) }; }""")
        ck(st['on'], tag + ' 감독실 모달이 열린다', st['title'])
        ck(len(st['dis']) >= 1, tag + ' 값이 모자란 감독 영입 버튼이 비활성으로 있다', st['dis'][:2])
        if st['dis']:
            # 비활성 버튼 픽셀 평균 밝기 vs 글자색 대비
            mean, style = _btn_probe(pg, '#modal [data-act=mgrsign][disabled]')
            col = style['color']
            nums = [int(x) for x in re.findall(r'\d+', col)[:3]] or [255, 255, 255]
            ratio = _ratio(nums, mean)
            ck(style['op'] == '1', tag + ' 비활성 버튼 opacity 1(반투명 아님)', style['op'])
            ck(float(np.mean(mean)) < 110, tag + ' 비활성 버튼 바탕이 어둡다(밝은 라임 아님)',
               round(float(np.mean(mean)), 1))
            ck(ratio >= 4.5, tag + ' 비활성 가격(%s) 글자 대비 ≥ 4.5:1' % style['txt'], round(ratio, 2))
        if st['en']:
            m2, s2 = _btn_probe(pg, '#modal [data-act=mgrsign]:not([disabled])')
            ck(float(np.mean(m2)) > 140, tag + ' 살 수 있는 버튼은 그대로 밝은 라임', round(float(np.mean(m2)), 1))
        pg.screenshot(path=os.path.join(SHOTS, 'v123-mgr-disabled-%dx%d.png' % (w, h)))
        pg.evaluate("() => DS.game.closeModal()")
        # 상점 — 못 사는 상품 버튼도 읽히는지
        pg.evaluate("() => { const S = DS.game.state(); S.money = 0; DS.game.save(); document.querySelector('.tabbar button[data-tab=\"shop\"]').click(); }")
        pg.wait_for_timeout(700)
        sp = pg.evaluate("""() => { const bs = [...document.querySelectorAll('#screen-shop button[disabled]')];
          return { n: bs.length, op: bs.length ? getComputedStyle(bs[0]).opacity : null,
                   color: bs.length ? getComputedStyle(bs[0]).color : null, t: bs.length ? bs[0].innerText.trim() : '' }; }""")
        if sp['n']:
            ck(sp['op'] == '1', tag + ' 상점 비활성 버튼도 opacity 1', (sp['t'], sp['op']))
        pg.screenshot(path=os.path.join(SHOTS, 'v123-shop-disabled-%dx%d.png' % (w, h)))


def main():
    only = os.environ.get('DS_ONLY', '')
    check_ver()
    check_art_files()
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--force-color-profile=srgb'])
        pg = b.new_page()
        hook(pg)
        steps = [('art', check_art_http), ('tut', check_tut), ('squad', check_squad),
                 ('iso', check_iso), ('talk', check_talk), ('cutin', check_cutin),
                 ('home', check_home), ('ctac', check_ctac), ('ct', check_contrast_btn),
                 ('def', check_default), ('stage', check_stage), ('rep', check_report),
                 ('ev', check_sheets), ('match', check_inmatch), ('ui', check_ui)]
        for name, fn in steps:
            if only and name not in only.split(','):
                continue
            fn(pg)
        b.close()
    if not only or 'sheet' in only:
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
