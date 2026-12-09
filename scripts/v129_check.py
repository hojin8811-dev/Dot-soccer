#!/usr/bin/env python3
"""v129 검수 — 로비 하단 빈 띠 완전 제거 · 미니 버튼/타일 제목 잘림 0.

  python3 scripts/v129_check.py            # 로컬(127.0.0.1:9160, 저장소 루트 서빙)
  python3 scripts/v129_check.py live       # 라이브(hojin8811-dev.github.io/Dot-soccer)
  DS_ONLY=ver,home python3 scripts/v129_check.py

  [ver]  버전(?v=129&b=144) · sw CACHE · v129.css 배선·프리캐시 · v128 잔재 0 · 게임 JS 무변경
  [home] 비서 배너 있음/없음 × 844×390·915×412·740×360·720×350·700×340·683×318
         → 로비가 '구단 정보' 바 위까지 꽉 참(빈 줄 0 · 빈 띠 0px) · 바가 화면 안(잘림 0) · 세로 스크롤 0
  [clip] 회복 버튼 '📺 회복 +10 (3/3)' · 타일 제목 4종 한 줄 잘림 0 (한국어)
  [open] '구단 정보' 펼침 → 본문 보임 · main 스크롤 · 히어로/타일 겹침 0
  [ui]   5탭 가로 넘침 0 · 세로(390×844) 회귀 0 · 콘솔/HTTP 오류 0
캡처: preview/v129/ (저장소에 커밋)
"""
import os, sys, re, functools, http.server, socketserver, threading, json

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/pwbrowsers')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE = len(sys.argv) > 1 and sys.argv[1] == 'live'
PORT = int(os.environ.get('DS_PORT', '9160'))
SHOTS = os.path.join(REPO, 'preview', 'v129')
os.makedirs(SHOTS, exist_ok=True)
VER = '129&b=144'
Q = '?v=%s&notitle=1&noopening=1' % VER
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
RES, ERRS = [], []
ONLY = [s for s in os.environ.get('DS_ONLY', '').split(',') if s]

if not LIVE:
    socketserver.TCPServer.allow_reuse_address = True
    _srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(
        http.server.SimpleHTTPRequestHandler, directory=REPO))
    _srv.RequestHandlerClass.log_message = lambda *a, **k: None
    threading.Thread(target=_srv.serve_forever, daemon=True).start()


def ck(ok, name, detail=''):
    RES.append((name, bool(ok), str(detail)))
    print(('PASS ' if ok else 'FAIL ') + str(name) + (('  [' + str(detail)[:300] + ']') if detail != '' else ''), flush=True)


def want(sec):
    return (not ONLY) or (sec in ONLY)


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


BOOT = """() => { localStorage.clear();
  if (DS.I18N && DS.I18N.lang !== 'ko') { DS.I18N.setLang('ko'); }
  DS.game.defaultState();
  const S = DS.game.state();
  S.tut = { done: true, step: 0, runs: 1 };
  S.secretary.tut.done = true; S.secretary.found = true; S.secretary.country = true;
  S.secretary.mgrPick = true; S.secretary.draft = true;
  S.guide = { done: {}, open: false, hidden: true, tips: true };
  S.totals.matches = 9; S.money = 250000; S.condition = 95; S.fans = 6400;
  S.events = { pending: null, log: [] }; S.retireAsk = [];
  DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
  const m = document.getElementById('m-sec'); if (m) { m.classList.remove('on'); m.innerHTML = ''; }
  document.body.classList.remove('sec-open');
  return true; }"""

PLAIN = """() => {
  const home = document.querySelector('#screen-home');
  const b = document.querySelector('#screen-home .sec-banner'); if (b) { b.remove(); }
  home.classList.remove('has-brief');
  return true; }"""

BRIEF = """() => {
  const home = document.querySelector('#screen-home');
  home.classList.add('has-brief');
  if (!document.querySelector('#screen-home .sec-banner')) {
    const d = document.createElement('div'); d.className = 'sec-banner'; d.style.minHeight = '30px';
    d.innerHTML = '<div class="sb-face"></div><div class="sb-tx">강준호 감독님 — <b>은퇴 제안</b> 대상 1명</div>' +
                  '<div class="sb-go">보고 보기</div>';
    document.querySelector('#screen-home .lb-toprow').prepend(d);
  }
  return true; }"""

GEO = """() => {
  const q = s => document.querySelector(s);
  const r = e => { if (!e) { return null; } const b = e.getBoundingClientRect();
    return {y: +b.y.toFixed(1), h: +b.height.toFixed(1), b: +b.bottom.toFixed(1), w: +b.width.toFixed(1)}; };
  const lob = q('#screen-home .lobby'), more = q('#screen-home .lobby-more'),
        tiles = q('#screen-home .lb-tiles'), hero = q('#screen-home .lb-hero'), main = q('main');
  const cs = getComputedStyle(lob);
  const vp = {w: innerWidth, h: innerHeight};
  const clip = [];
  document.querySelectorAll('#screen-home .lb-ttl, #screen-home .lb-tile .lb-sub, #screen-home .lb-mini button').forEach(e => {
    if (e.scrollWidth > e.clientWidth + 1) {
      clip.push({t: e.innerText.replace(/\\n/g, ' ').slice(0, 26), sw: e.scrollWidth, cw: e.clientWidth});
    }
  });
  const overflowX = main.scrollWidth > main.clientWidth + 1;
  const R = {lob: r(lob), more: r(more), tiles: r(tiles), hero: r(hero)};
  return {
    vp, hasBrief: q('#screen-home').classList.contains('has-brief'),
    lob: R.lob, more: R.more, tiles: R.tiles, hero: R.hero,
    rows: cs.gridTemplateRows, cols: cs.gridTemplateColumns,
    gap: R.more && R.lob ? +(R.more.y - R.lob.b).toFixed(1) : null,
    underTiles: R.tiles && R.lob ? +(R.lob.b - R.tiles.b).toFixed(1) : null,
    underHero: R.hero && R.lob ? +(R.lob.b - R.hero.b).toFixed(1) : null,
    barIn: R.more ? (R.more.b <= vp.h + 0.5) : null,
    mainScroll: {h: main.scrollHeight, c: main.clientHeight},
    overflowX, clip
  };
}"""


def boot(pg, w, h):
    pg.set_viewport_size({'width': w, 'height': h})
    pg.goto(BASE + 'index.html' + Q)
    pg.wait_for_timeout(1100)
    pg.evaluate(BOOT)
    pg.wait_for_timeout(350)


VIEWS = [(844, 390), (915, 412), (740, 360), (720, 350), (700, 340), (683, 318)]


def main():
    with sync_playwright() as p:
        br = p.chromium.launch(args=['--no-sandbox'])

        if want('ver'):
            ih, sw, mf = rd('index.html'), rd('sw.js'), rd('manifest.webmanifest')
            ck(ih.count('v=129&b=144') >= 80, 'index.html 캐시 버스터 v=129&b=144', ih.count('v=129&b=144'))
            ck('v=128&b=143' not in ih and 'v=128&b=143' not in sw and 'v=128&b=143' not in mf,
               'v=128&b=143 잔재 0', (ih.count('v=128&b=143'), sw.count('v=128&b=143'), mf.count('v=128&b=143')))
            ck("CACHE = 'dot-soccer-v129-20261209-1'" in sw, 'sw 캐시 이름 v129', re.findall(r"dot-soccer-v[\w-]+", sw)[:1])
            ck('index.html?v=129&b=144' in mf, 'manifest start_url v129', re.findall(r'index\.html\?[^"]+', mf)[:1])
            ck('v129' in ih.split('<title>')[1][:260], 'title v129', ih.split('<title>')[1][:90])
            ck('css/v129.css?v=129&b=144' in ih, 'index.html v129.css 로드', 'ok')
            ck('./css/v129.css?v=129&b=144' in sw, 'sw 프리캐시 v129.css', 'ok')
            ck(sw.count('v=129&b=144') >= 75, 'sw 프리캐시 v129 갱신', sw.count('v=129&b=144'))
            css = rd('css/v129.css')
            ck('#screen-home.on' in css and 'flex-direction: column' in css, 'v129.css #screen-home 세로 flex', 'ok')
            ck('grid-template-rows: minmax(0, 1fr)' in css, 'v129.css 로비 1줄 그리드', 'ok')
            ck('align-items: stretch' in css, 'v129.css flex 자식 폭 채움(stretch)', 'ok')
            ck('.lb-mini button { flex: 1 1 auto; }' in css, 'v129.css 미니 버튼 글자 폭 보존', 'ok')
            ck('white-space: nowrap' in css and '.lb-ttl' in css, 'v129.css 타일 제목 1줄 고정', 'ok')
            ck('@media (orientation: portrait)' not in css, 'v129 세로 화면 규칙 미변경(가로 전용 게임)', 'ok')

        if want('home'):
            pg = br.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2, locale='ko-KR')
            hook(pg)
            for vw, vh in VIEWS:
                for brief in (False, True):
                    boot(pg, vw, vh)
                    pg.evaluate(BRIEF if brief else PLAIN)
                    pg.wait_for_timeout(280)
                    d = pg.evaluate(GEO)
                    tag = '%dx%d %s' % (vw, vh, '배너있음' if brief else '배너없음')
                    ck(len(d['rows'].split()) == 1, '[home] %s · 로비 그리드 1줄(빈 줄 0)' % tag, d['rows'])
                    ck(d['underTiles'] is not None and d['underTiles'] <= 0.5,
                       '[home] %s · 타일 아래 빈 띠 0px' % (tag,), 'lobby.b-tiles.b=%s' % d['underTiles'])
                    ck(d['underHero'] <= 0.5, '[home] %s · 히어로 아래 빈 띠 0px' % tag, 'lobby.b-hero.b=%s' % d['underHero'])
                    ck(abs(d['gap'] - 6) <= 0.6, '[home] %s · 로비↔구단정보 간격 = 설계값 6px' % tag, d['gap'])
                    ck(d['barIn'], '[home] %s · 구단 정보 바 화면 안(잘림 0)' % tag, 'bar.b=%s vp.h=%s' % (d['more']['b'], d['vp']['h']))
                    ck(d['mainScroll']['h'] <= d['mainScroll']['c'] + 1, '[home] %s · 세로 스크롤 0' % tag, d['mainScroll'])
                    ck(not d['overflowX'], '[home] %s · 가로 넘침 0' % tag, 'ok')
                    ck(len(d['clip']) == 0, '[home] %s · 텍스트 잘림 0' % tag, d['clip'][:3])
                    if (vw, vh) in ((844, 390), (740, 360), (683, 318)):
                        pg.screenshot(path=os.path.join(SHOTS, '%s-home-%dx%d-%s.png'
                                                        % ('live' if LIVE else 'local', vw, vh, 'brief' if brief else 'plain')))
            pg.close()

        if want('clip'):
            pg = br.new_page(viewport={'width': 740, 'height': 360}, device_scale_factor=2, locale='ko-KR')
            hook(pg)
            for vw, vh in ((844, 390), (740, 360), (683, 318)):
                boot(pg, vw, vh)
                pg.evaluate(PLAIN)
                pg.wait_for_timeout(250)
                c = pg.evaluate("""() => {
                  const ad = [...document.querySelectorAll('#screen-home .lb-mini button')].find(b => /회복/.test(b.innerText));
                  const tt = [...document.querySelectorAll('#screen-home .lb-tile .lb-ttl')];
                  const m = e => e ? {txt: e.innerText.trim(), sw: e.scrollWidth, cw: e.clientWidth,
                                      lines: Math.round(e.getBoundingClientRect().height / parseFloat(getComputedStyle(e).lineHeight || '12')),
                                      h: +e.getBoundingClientRect().height.toFixed(1), lh: getComputedStyle(e).lineHeight} : null;
                  return {ad: m(ad), ttl: tt.map(m)};}""")
                ck(c['ad'] is not None and c['ad']['sw'] <= c['ad']['cw'] + 1,
                   '[clip] %dx%d · 📺 회복 +10 (3/3) 잘림 0' % (vw, vh), c['ad'])
                bad = [t for t in c['ttl'] if t['sw'] > t['cw'] + 1]
                ck(len(bad) == 0, '[clip] %dx%d · 타일 제목 잘림 0' % (vw, vh), [t['txt'] for t in bad] or [t['txt'] for t in c['ttl']])
                one = [t for t in c['ttl'] if t['h'] > 15.5]
                ck(len(one) == 0, '[clip] %dx%d · 타일 제목 한 줄(2줄 접힘 0)' % (vw, vh),
                   [(t['txt'], t['h'], t['lh']) for t in one] or 'h=%s' % c['ttl'][0]['h'])
            pg.close()

        if want('open'):
            pg = br.new_page(viewport={'width': 740, 'height': 360}, device_scale_factor=2, locale='ko-KR')
            hook(pg)
            for vw, vh in ((844, 390), (740, 360), (683, 318)):
                boot(pg, vw, vh)
                pg.evaluate(PLAIN)
                pg.wait_for_timeout(250)
                pg.click('#screen-home .lobby-more .lm-toggle')
                pg.wait_for_timeout(450)
                o = pg.evaluate("""() => {
                  const more = document.querySelector('#screen-home .lobby-more');
                  const body = more.querySelector('.lm-body');
                  const main = document.querySelector('main');
                  const lb = body.getBoundingClientRect(), lob = document.querySelector('#screen-home .lobby').getBoundingClientRect();
                  return {open: more.classList.contains('open'), bodyH: +lb.height.toFixed(1),
                          scrolls: main.scrollHeight > main.clientHeight + 4,
                          overlap: +(lob.bottom - lb.top).toFixed(1),
                          bodyVisible: lb.height > 60 && getComputedStyle(body).display !== 'none'};}""")
                ck(o['open'] and o['bodyVisible'], '[open] %dx%d · 구단 정보 펼침·본문 보임' % (vw, vh), o)
                ck(o['scrolls'], '[open] %dx%d · 펼치면 main 이 스크롤' % (vw, vh), o['scrolls'])
                ck(o['overlap'] <= 0.5, '[open] %dx%d · 로비와 본문 겹침 0' % (vw, vh), '겹침 %s' % o['overlap'])
                if vw == 740:
                    pg.screenshot(path=os.path.join(SHOTS, '%s-home-more-open-%dx%d.png' % ('live' if LIVE else 'local', vw, vh)))
                pg.click('#screen-home .lobby-more .lm-toggle')
                pg.wait_for_timeout(300)
                # 히어로 '스카우팅' 칩 → 시트 펼침 + 해당 카드로 스크롤
                pg.evaluate("""() => { const b = [...document.querySelectorAll('#screen-home .lb-mini button')]
                    .find(x => x.getAttribute('data-to') === 'home-scout'); if (b) b.click(); }""")
                pg.wait_for_timeout(900)
                s2 = pg.evaluate("""() => { const main = document.querySelector('main');
                    const el = document.getElementById('home-scout'); const mr = main.getBoundingClientRect();
                    const er = el ? el.getBoundingClientRect() : null;
                    return {scrollTop: Math.round(main.scrollTop), top: er ? Math.round(er.top - mr.top) : null,
                            open: document.querySelector('#screen-home .lobby-more').classList.contains('open')}; }""")
                ck(s2['open'] and s2['scrollTop'] > 40 and s2['top'] is not None and -4 <= s2['top'] <= 120,
                   '[open] %dx%d · 스카우팅 칩 → 시트 펼침·카드로 스크롤' % (vw, vh), s2)
                pg.evaluate("""() => { const m = document.querySelector('main'); m.scrollTop = 0;
                    const b = document.querySelector('#screen-home .lobby-more.open .lm-toggle'); if (b) b.click(); }""")
                pg.wait_for_timeout(300)
            pg.close()

        if want('ui'):
            pg = br.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2, locale='ko-KR')
            hook(pg)
            for vw, vh in ((844, 390), (740, 360), (683, 318)):
                boot(pg, vw, vh)
                for tab in ('home', 'squad', 'club', 'shop', 'smatch'):
                    pg.evaluate("""(t) => { const b = document.querySelector('.tabbar button[data-tab="' + t + '"]');
                      if (!b) { const b2 = [...document.querySelectorAll('.tabbar button')].find(x => (x.getAttribute('data-tab') || '') === t); if (b2) b2.click(); } else { b.click(); } }""", tab)
                    pg.wait_for_timeout(420)
                    ov = pg.evaluate("""() => { const m = document.querySelector('main');
                      return {ox: m.scrollWidth > m.clientWidth + 1, sw: m.scrollWidth, cw: m.clientWidth}; }""")
                    ck(not ov['ox'], '[ui] %dx%d · %s 탭 가로 넘침 0' % (vw, vh, tab), ov)
                pg.evaluate("""() => { const b = document.querySelector('.tabbar button[data-tab="home"]'); if (b) b.click(); }""")
                pg.wait_for_timeout(300)
            # 세로 회귀
            boot(pg, 390, 844)
            pg.evaluate(PLAIN)
            pg.wait_for_timeout(300)
            d = pg.evaluate(GEO)
            ck(not d['overflowX'], '[ui] 세로 390×844 · 가로 넘침 0', 'ok')
            ck(d['underTiles'] is not None, '[ui] 세로 390×844 · 로비 렌더', d['underTiles'])
            pg.screenshot(path=os.path.join(SHOTS, 'local-home-390x844-plain.png'))
            ck(len(ERRS) == 0, '[ui] 콘솔·페이지·HTTP 오류 0', ERRS[:4])
            pg.close()

        br.close()

    ok = sum(1 for _, o, _ in RES if o)
    print('\n==== %d/%d PASS ====' % (ok, len(RES)))
    if ok != len(RES):
        print('FAIL:', [n for n, o, _ in RES if not o])
    sys.exit(0 if ok == len(RES) else 1)


if __name__ == '__main__':
    main()
