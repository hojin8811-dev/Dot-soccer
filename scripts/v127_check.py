#!/usr/bin/env python3
"""v127 검수 — 📖 구단 백과사전(6탭) · 첫 브리핑 뒤 자동 열림 · [? 가이드] 진입 · 로비 하단 빈 띠 0.

  python3 scripts/v127_check.py              # 로컬(127.0.0.1:9158, 저장소 루트 서빙)
  python3 scripts/v127_check.py live         # 라이브(hojin8811-dev.github.io/Dot-soccer)
  DS_ONLY=ver,book python3 scripts/v127_check.py   # 절 단위 실행

  [ver]  버전(?v=127&b=142) · sw CACHE · v127.css 배선·프리캐시 · TITLES 7개 언어 · 옛 v126 잔재 0
  [book] 6탭 존재·전환 · 각 탭 필수 규칙 문구(실제 코드 수치) · 탭 1줄 · 가로 넘침 0 · 스크롤
  [auto] 첫 브리핑 6단계 → 시작 → 📖 자동 오픈 · bookSeen 저장 · 두 번째는 자동으로 안 열림
  [guide] [? 가이드] → 📖 구단 백과사전 열기 단추 → 오픈 · 비서실 단추
  [home] 로비 grid 행 1개(빈 띠 0) · 히어로/타일이 로비 바닥까지 · '구단 정보' 바 겹침 0
  [ui]   844×390 · 740×360 콘솔/HTTP 오류 0 · 홈·백과 가로 넘침 0
캡처: preview/v127/ (저장소에 커밋)
"""
import os, sys, re, functools, http.server, socketserver, threading, json

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/pwbrowsers')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE = len(sys.argv) > 1 and sys.argv[1] == 'live'
PORT = int(os.environ.get('DS_PORT', '9158'))
SHOTS = os.path.join(REPO, 'preview', 'v127')
os.makedirs(SHOTS, exist_ok=True)
Q = '?v=127&b=142&notitle=1&noopening=1'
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
    print(('PASS ' if ok else 'FAIL ') + str(name) + (('  [' + str(detail)[:240] + ']') if detail != '' else ''), flush=True)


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


BOOT_NEW = """() => { localStorage.clear();
  if (DS.I18N && DS.I18N.lang !== 'ko') { DS.I18N.setLang('ko'); }
  DS.game.defaultState();
  const S = DS.game.state();
  S.tut = { done: false, step: 0, runs: 0 };
  S.secretary.tut.done = false; S.secretary.tut.step = 0;
  S.secretary.found = true; S.secretary.country = true; S.secretary.mgrPick = true; S.secretary.draft = true;
  S.guide = { done: {}, open: false, hidden: true, tips: true, bookSeen: 0 };
  S.totals.matches = 0; S.money = 60000;
  DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
  const m = document.getElementById('m-sec'); if (m) { m.classList.remove('on'); m.innerHTML = ''; }
  document.body.classList.remove('sec-open');
  return true; }"""

BOOT_OLD = """() => { localStorage.clear();
  if (DS.I18N && DS.I18N.lang !== 'ko') { DS.I18N.setLang('ko'); }
  DS.game.defaultState();
  const S = DS.game.state();
  S.tut = { done: true, step: 0, runs: 1 };
  S.secretary.tut.done = true; S.secretary.found = true;
  S.secretary.country = true; S.secretary.mgrPick = true; S.secretary.draft = true;
  S.guide = { done: {}, open: false, hidden: true, tips: true };
  S.club.name = '꼬마일레븐 FC'; S.season = 3; S.round = 12; S.money = 250000; S.condition = 95;
  S.totals.matches = 9;
  DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
  const m = document.getElementById('m-sec'); if (m) { m.classList.remove('on'); m.innerHTML = ''; }
  document.body.classList.remove('sec-open'); }"""

HOME_MEA = """() => {
  const q = s => document.querySelector(s);
  const r = e => e ? e.getBoundingClientRect() : null;
  const lob = q('.lobby'), hero = q('.lb-hero'), tiles = q('.lb-tiles'), tg = q('.lm-toggle');
  const out = {};
  out.rows = lob ? getComputedStyle(lob).gridTemplateRows : '';
  out.lobby = r(lob) ? { t:+r(lob).top.toFixed(1), h:+r(lob).height.toFixed(1), b:+r(lob).bottom.toFixed(1) } : null;
  out.hero = r(hero) ? { h:+r(hero).height.toFixed(1), b:+r(hero).bottom.toFixed(1) } : null;
  out.tiles = r(tiles) ? { h:+r(tiles).height.toFixed(1), b:+r(tiles).bottom.toFixed(1) } : null;
  out.toggle = r(tg) ? { t:+r(tg).top.toFixed(1) } : null;
  out.emptyBand = (lob && hero) ? +(lob.getBoundingClientRect().bottom - hero.getBoundingClientRect().bottom).toFixed(1) : null;
  out.gapToggle = (lob && tg) ? +(tg.getBoundingClientRect().top - lob.getBoundingClientRect().bottom).toFixed(1) : null;
  out.overlap = (tiles && tg) ? +(tiles.getBoundingClientRect().bottom - tg.getBoundingClientRect().top).toFixed(1) : null;
  out.vw = innerWidth; out.vh = innerHeight;
  out.docOverflow = Math.round(document.documentElement.scrollWidth - innerWidth);
  return out;
}"""

TAB_TEXT = {'grow': ['잠재력', '각성', '12×(단계+1)', '68~78', '50%'],
            'trait': ['7각', '투지', '화합', '올라운더', '×1.05'],
            'tactic': ['1.28', '2.40', '교체', '전술 연구소', '특훈 코스'],
            'club': ['600', '60원', '게이트', '420,000', '구단주'],
            'tour': ['48,000', '승급', '전용 오라', '클럽 월드컵', '1부'],
            'youth': ['U-18', '1~4라운드', '19~22', '은퇴식', '유저 대전']}

BOOK_STATE = """() => {
  const m = document.getElementById('modal');
  const sb = m && m.querySelector('.sheet-body');
  const body = m && m.querySelector('.bk-body');
  const tabs = m ? [...m.querySelectorAll('.bk-tab')] : [];
  return {
    open: !!(m && String(m.className).indexOf('on') >= 0),
    title: m && m.querySelector('.sheet-head b') ? m.querySelector('.sheet-head b').textContent : '',
    tabCount: tabs.length,
    tabLabels: tabs.map(t => t.textContent.trim()),
    tabRows: [...new Set(tabs.map(t => Math.round(t.getBoundingClientRect().top)))].length,
    bodyOverflow: body ? Math.round(body.scrollWidth - body.clientWidth) : -1,
    scrollable: sb ? Math.round(sb.scrollHeight - sb.clientHeight) : -1,
    tips: !!(m && m.querySelector('[data-act="tiptoggle"]')),
    html: body ? body.innerText : ''
  };
}"""


SCOUT_JS = """() => {
  const mk = (n, pos, ovr, opts) => {
    const p = { id:'t'+n, name:'선수'+n, pos:pos, rarity:'geum', age:24, level:5, s:7,t:7,p:7, pot:90,
      lock:(opts&&opts.lock)||'fight', trait:(opts&&opts.trait)||'clutch', role:pos, foot:(opts&&opts.foot)||'R' };
    p.stats = { atk: ovr, def: ovr, spd: (opts&&opts.spd)||ovr };
    return p;
  };
  const build = (fkey, fn) => DS.FORMATIONS[fkey].slots.map((s,i) => s.pos==='GK' ? mk(i,'GK',85,{}) : fn(i,s));
  const A = build('4-3-3', (i,s) => mk(i, s.pos, i>=8?95:(i>=5?80:70), { lock: i>=8?'crea':'tune', trait: i>=8?'gale':'artist', foot: i>=7?'L':'R' }));
  const B = build('4-4-2', (i,s) => mk(i, s.pos, 78, { lock:'tune', trait:'artist', foot:'R' }));
  const C = build('4-2-4', (i,s) => mk(i, s.pos, (s.pos==='LWF'||s.pos==='RWF')?96:((s.pos==='ST'||s.pos==='CF')?88:74), { lock:(s.pos==='LWF'||s.pos==='RWF')?'crea':'tune', trait:(s.pos==='LWF'||s.pos==='RWF')?'gale':'artist', foot:(s.pos==='LWF')?'L':'R' }));
  const D = build('4-4-2W', (i,s) => mk(i, s.pos, 90, { lock:'crea', trait:'gale', foot: (s.x<50?'L':'R') }));
  const run = (o, k) => { const r = DS.scoutReport({ formation:o.f, style:o.s, players:o.p, managerName:'M'+k, teamId:'T'+k });
    return { lanes:r.lanes, main:r.mainLane, tips:r.tips, op:r.op }; };
  return { a: run({f:'4-3-3', s:'wingplay', p:A}, 'a'), b: run({f:'4-4-2', s:'tikitaka', p:B}, 'b'),
           c: run({f:'4-2-4', s:'wingplay', p:C}, 'c'), d: run({f:'4-4-2W', s:'wingplay', p:D}, 'd') };
}"""


def read_book(pg):
    return pg.evaluate(BOOK_STATE)


def main():
    with sync_playwright() as p:
        br = p.chromium.launch()

        if want('ver'):
            ih, sw, mf, i18 = rd('index.html'), rd('sw.js'), rd('manifest.webmanifest'), rd('js/i18n.js')
            v127 = rd('css/v127.css')
            ck(ih.count('v=127&b=142') >= 70, 'index.html 캐시 버스터 v=127&b=142', ih.count('v=127&b=142'))
            ck('v=126&b=141' not in ih and 'v=126&b=141' not in sw and 'v=126&b=141' not in mf,
               'v=126&b=141 잔재 0', (ih.count('v=126&b=141'), sw.count('v=126&b=141'), mf.count('v=126&b=141')))
            ck("CACHE = 'dot-soccer-v127-20261209-1'" in sw, 'sw 캐시 이름 v127', re.findall(r"dot-soccer-v[\w-]+", sw)[:1])
            ck('index.html?v=127&b=142' in mf, 'manifest start_url v127', re.findall(r'index\.html\?[^"]+', mf)[:1])
            ck('v127' in ih.split('<title>')[1][:200], 'title v127', ih.split('<title>')[1][:90])
            ck('css/v127.css?v=127&b=142' in ih, 'index.html v127.css 로드', 'ok')
            ck("./css/v127.css?v=127&b=142" in sw, 'sw 프리캐시 v127.css', 'ok')
            ck(sw.count('v=127&b=142') >= 75, 'sw 프리캐시 v127 갱신', sw.count('v=127&b=142'))
            ck(i18.count('v127') >= 7, 'i18n TITLES 7개 언어 v127', i18.count('v127'))
            ck('구단 백과사전' in ih, 'index title/desc에 백과사전', 'ok')
            ck('#screen-home .lobby { grid-template-rows: minmax(0, 1fr); }' in v127, 'v127.css 로비 행 1개 수정', 'ok')
            ck('.bk-tabs' in v127 and '.bk-card' in v127 and '.bk-tr' in v127, 'v127.css 백과사전 스타일', 'ok')
            gm = rd('js/game.js')
            ck('BOOK_TABS' in gm and gm.count("{ k: 'grow'") >= 1 and "'tour'" in gm and "'youth'" in gm,
               'game.js 백과사전 6탭 정의', 'ok')
            ck('var firstBook = !g.bookSeen' in gm, 'secTutFinish 자동 열림 플래그', 'ok')
            ck('📖 구단 백과사전 열기' in gm, '[? 가이드] 진입 단추 문구', 'ok')
            ck('guideSheet' in gm and '📖 구단 백과사전</button>' in gm, '가이드 시트/비서실 단추', 'ok')

        if want('book'):
            pg = br.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2)
            hook(pg)
            pg.goto(BASE + 'index.html' + Q)
            pg.wait_for_timeout(900)
            pg.evaluate(BOOT_OLD)
            pg.wait_for_timeout(400)
            st = pg.evaluate("() => DS.game.v127book('grow')")
            pg.wait_for_timeout(300)
            bs = read_book(pg)
            ck(bs['open'] and '구단 백과사전' in bs['title'], '백과사전 모달 열림', bs['title'])
            ck(bs['tabCount'] == 6, '탭 6개', bs['tabLabels'])
            ck(bs['tabRows'] == 1, '탭 바 한 줄(줄바꿈 0)', bs['tabRows'])
            ck(bs['bodyOverflow'] == 0, '첫 탭(body) 가로 넘침 0', bs['bodyOverflow'])
            ck(bs['scrollable'] > 0, '본문 세로 스크롤 가능', bs['scrollable'])
            ck(bs['tips'], '하단 승부처 팁 토글 유지', 'ok')
            for k, words in TAB_TEXT.items():
                tab = pg.evaluate("(k) => { const b=[...document.querySelectorAll('.bk-tab')].find(x=>x.dataset.t===k); if(!b) return null; b.click(); return k; }", k)
                pg.wait_for_timeout(220)
                bs = read_book(pg)
                miss = [w for w in words if w not in bs['html']]
                ck(tab == k and not miss, '탭 [%s] 전환·내용' % k, ('missing=' + str(miss)) if miss else 'ok')
                ck(bs['bodyOverflow'] == 0 and bs['tabRows'] == 1, '탭 [%s] 넘침 0 · 탭바 1줄' % k,
                   (bs['bodyOverflow'], bs['tabRows']))
                pg.screenshot(path=os.path.join(SHOTS, 'v127-book-%s-844x390.png' % k))
            # 세로 스크롤 끝까지 내려 하단 토글이 보이는지
            pg.evaluate("() => { const sb=document.querySelector('#modal .sheet-body'); if (sb) sb.scrollTop = sb.scrollHeight; }")
            pg.wait_for_timeout(200)
            pg.screenshot(path=os.path.join(SHOTS, 'v127-book-youth-bottom-844x390.png'))
            pg.close()

        if want('auto'):
            pg = br.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2)
            hook(pg)
            pg.goto(BASE + 'index.html' + Q)
            pg.wait_for_timeout(900)
            pg.evaluate(BOOT_NEW)
            pg.wait_for_timeout(400)
            pg.evaluate("() => DS.game.secretary.tut(5)")
            pg.wait_for_timeout(350)
            ck(pg.locator('#m-sec.on').count() == 1, '첫 브리핑 마지막 단계 열림', 'ok')
            txt = pg.locator('#m-sec').inner_text()
            ck('시작' in txt, '마지막 단추 = 시작', txt[-40:].replace('\n', ' '))
            pg.screenshot(path=os.path.join(SHOTS, 'v127-brief-last-844x390.png'))
            pg.locator('[data-act="sectnext"]').first.click()
            pg.wait_for_timeout(900)
            bs = read_book(pg)
            ck(bs['open'] and '구단 백과사전' in bs['title'], '첫 브리핑 종료 → 📖 백과사전 자동 오픈', bs['title'])
            ck(bs['tabCount'] == 6, '자동 오픈 탭 6개', bs['tabCount'])
            ck(pg.locator('#m-sec.on').count() == 0, '비서 무대 닫힘', pg.locator('#m-sec.on').count())
            pg.screenshot(path=os.path.join(SHOTS, 'v127-auto-open-844x390.png'))
            ck(pg.evaluate("() => DS.game.v127state().bookSeen") is True, 'bookSeen 저장', 'ok')
            # 닫고 두 번째 브리핑 → 자동으로 안 열림
            pg.locator('#modal [data-act="closemodal"]').first.click()
            pg.wait_for_timeout(300)
            pg.evaluate("() => { const S=DS.game.state(); S.secretary.tut.done=false; DS.game.save(); DS.game.secretary.tut(5); }")
            pg.wait_for_timeout(400)
            pg.locator('[data-act="sectnext"]').first.click()
            pg.wait_for_timeout(900)
            bs = read_book(pg)
            ck(not bs['open'], '두 번째 브리핑 뒤에는 자동으로 안 열림', bs['title'])
            # 옛 세이브(bookSeen 없음) → 자동 열림 안 함 (이미 튜토리얼 끝)
            pg.evaluate(BOOT_NEW)
            pg.evaluate("() => { const S=DS.game.state(); S.guide.bookSeen=0; DS.game.save(); DS.game.secretary.tut(0); }")
            pg.wait_for_timeout(350)
            pg.locator('[data-act="sectskip"]').first.click()
            pg.wait_for_timeout(900)
            bs = read_book(pg)
            ck(bs['open'], '건너뛰기로 끝내도 백과사전 열림(처음 1회)', bs['title'])
            pg.close()

        if want('guide'):
            pg = br.new_page(viewport={'width': 740, 'height': 360}, device_scale_factor=2)
            hook(pg)
            pg.goto(BASE + 'index.html' + Q)
            pg.wait_for_timeout(900)
            pg.evaluate(BOOT_OLD)
            pg.wait_for_timeout(400)
            pg.evaluate("() => { DS.game.state().guide.bookSeen = 1; DS.game.save(); }")
            # 상단 [? 가이드] 칩 → 가이드 시트 → 백과사전 단추
            pg.evaluate("() => document.querySelector('.tb-guide').click()")
            pg.wait_for_timeout(350)
            sheet = pg.locator('#modal').inner_text()
            ck('📖 구단 백과사전 열기' in sheet, '가이드 시트에 📖 백과사전 열기 단추', sheet[:80].replace('\n', ' '))
            pg.screenshot(path=os.path.join(SHOTS, 'v127-guide-sheet-740x360.png'))
            pg.locator('#modal [data-act="guidebook"]').first.click()
            pg.wait_for_timeout(350)
            bs = read_book(pg)
            ck(bs['open'] and bs['tabCount'] == 6, '가이드 시트 → 백과사전 진입', bs['title'])
            pg.screenshot(path=os.path.join(SHOTS, 'v127-book-guide-entry-740x360.png'))
            # 비서실 단추
            pg.locator('#modal [data-act="closemodal"]').first.click()
            pg.wait_for_timeout(200)
            pg.evaluate("() => DS.game.secretary.open()")
            pg.wait_for_timeout(300)
            ck('📖 구단 백과사전' in pg.locator('#modal').inner_text(), '비서실에 📖 백과사전 단추', 'ok')
            pg.close()

        if want('home'):
            for w, h in [(844, 390), (740, 360)]:
                pg = br.new_page(viewport={'width': w, 'height': h}, device_scale_factor=2)
                hook(pg)
                pg.goto(BASE + 'index.html' + Q)
                pg.wait_for_timeout(900)
                pg.evaluate(BOOT_OLD)
                pg.wait_for_timeout(500)
                m = pg.evaluate(HOME_MEA)
                rows = [x for x in m['rows'].split(' ') if x]
                ck(len(rows) == 1, '%dx%d 로비 grid 행 1개(빈 띠 0)' % (w, h), m['rows'])
                ck(m['emptyBand'] is not None and abs(m['emptyBand']) <= 1.0,
                   '%dx%d 히어로/타일이 로비 바닥까지' % (w, h), m['emptyBand'])
                ck(m['gapToggle'] is not None and 0 <= m['gapToggle'] <= 10,
                   '%dx%d 로비 ↔ 구단 정보 바 간격 0~10px' % (w, h), m['gapToggle'])
                ck(m['overlap'] is not None and m['overlap'] <= 0, '%dx%d 타일 ↔ 구단 정보 겹침 0' % (w, h), m['overlap'])
                ck(m['docOverflow'] <= 0, '%dx%d 홈 가로 넘침 0' % (w, h), m['docOverflow'])
                pg.screenshot(path=os.path.join(SHOTS, 'v127-home-%dx%d.png' % (w, h)))
                pg.close()

        if want('scout'):
            pg = br.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2)
            hook(pg)
            pg.goto(BASE + 'index.html' + Q)
            pg.wait_for_timeout(900)
            pg.evaluate(BOOT_OLD)
            pg.wait_for_timeout(400)
            res = pg.evaluate(SCOUT_JS)
            a, b, c = res['a'], res['b'], res['c']
            ck(a['main'] != 'center' and (a['lanes']['left'] + a['lanes']['right']) > a['lanes']['center'],
               '윙어 강한 4-3-3 측면 전술 → 좌우 비중이 중앙보다 높다', a['lanes'])
            ck(b['main'] == 'center' and b['lanes']['center'] > max(b['lanes']['left'], b['lanes']['right']),
               '4-4-2 티키타카 → 중앙 비중 최다', b['lanes'])
            ck(c['main'] in ('left', 'right') and (c['lanes']['left'] + c['lanes']['right']) > c['lanes']['center'],
               '4-2-4 윙 2 + 측면 전술 → 측면 비중이 중앙보다 높다', c['lanes'])
            ck(len({tuple(x['lanes'].values()) for x in res.values()}) == 4, '네 구성의 좌·중·우 비중이 모두 다르다',
               [x['lanes'] for x in res.values()])
            d = res['d']
            ck(d['main'] in ('left', 'right') and (d['lanes']['left'] + d['lanes']['right']) > d['lanes']['center'],
               '4-4-2W(윙백·윙어 두 줄) → 측면 비중이 중앙보다 높다', d['lanes'])
            ck(len({x['op'] for x in res.values()}) >= 3, '포메이션별 운영 문구가 모두 다르다', [x['op'] for x in res.values()])
            ck(all(len(x['tips']) == 3 for x in res.values()), '팁 3줄(운영·전술·경계) — slice(0,2) 없음',
               [len(x['tips']) for x in res.values()])
            ck(all(x['tips'][2].startswith('경계') for x in res.values()), '3번째 줄 = 핵심 경계 선수 저격', [x['tips'][2][:18] for x in res.values()])
            ck(len({x['tips'][1] for x in res.values()}) >= 1 and len({x['tips'][0] for x in res.values()}) == 4,
               '전개 팁이 구성마다 다르다', [x['tips'][0][:22] for x in res.values()])
            ui = pg.evaluate("""() => { const t = document.querySelector('.lm-toggle'); if (t) t.click();
              const sc = document.querySelector('#home-scout');
              return sc ? { ops: !!sc.querySelector('.sc-ops'), star: !!sc.querySelector('.sc-starline'),
                            tips: sc.querySelectorAll('.sc-tips li').length, laneOn: sc.querySelectorAll('.sc-lane.on').length,
                            text: sc.querySelector('.sc-ops') ? sc.querySelector('.sc-ops').innerText : '' } : null; }""")
            ck(ui and ui['ops'] and ui['star'], '홈 스카우팅 카드에 운영 줄·루트별 주력 선수', ui)
            ck(ui and ui['tips'] == 3 and ui['laneOn'] == 1, '홈 스카우팅 팁 3줄 · 주 루트 1개 강조', ui)
            pg.wait_for_timeout(300)
            sc = pg.locator('#home-scout')
            if sc.count():
                sc.scroll_into_view_if_needed()
                pg.wait_for_timeout(250)
                sc.screenshot(path=os.path.join(SHOTS, 'v127-scout-844x390.png'))
            pg.close()

        if want('ui'):
            for w, h in [(844, 390), (740, 360)]:
                pg = br.new_page(viewport={'width': w, 'height': h}, device_scale_factor=2)
                hook(pg)
                pg.goto(BASE + 'index.html' + Q)
                pg.wait_for_timeout(900)
                pg.evaluate(BOOT_OLD)
                pg.wait_for_timeout(400)
                for k in TAB_TEXT:
                    pg.evaluate("(k) => DS.game.v127book(k)", k)
                    pg.wait_for_timeout(180)
                    bs = read_book(pg)
                    ck(bs['bodyOverflow'] == 0 and bs['tabRows'] == 1 and bs['scrollable'] >= 0,
                       '%dx%d 탭[%s] 가로 넘침 0 · 스크롤 정상' % (w, h, k),
                       (bs['bodyOverflow'], bs['tabRows'], bs['scrollable']))
                    if w == 740:
                        pg.screenshot(path=os.path.join(SHOTS, 'v127-book-%s-740x360.png' % k))
                pg.close()
            ck(not ERRS, '콘솔·HTTP 오류 0', ERRS[:4])

        br.close()

    ok = sum(1 for _, o, _ in RES if o)
    print('\n==== %d/%d PASS ====' % (ok, len(RES)), flush=True)
    if ERRS:
        print('ERRORS:', ERRS[:8], flush=True)
    sys.exit(0 if ok == len(RES) else 1)


if __name__ == '__main__':
    main()
