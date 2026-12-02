#!/usr/bin/env python3
"""v68 검증 — 에메랄드 나이트 스타디움 로비 (벤토 대시보드)

① ver    : index/sw/manifest/css 가 v68(?v=68&b=71) 로 일관 갱신 · v67 잔재 0
② lobby  : 히어로 + 2×2 카드 4장 · 첫 화면 스크롤 0 · 4단계 카드 제거 · 헤더 배지(n/4)
③ guide  : [? 가이드] 배지 → 4단계 모달 · 단계 '열기' → 탭 이동 + 배지 증가 · 완료 표시
④ nav    : 카드 4장 → 마이팀 / 클럽>유소년 / 클럽>기록 / 이적시장 정확히 연결
⑤ kickoff: [⚽ 킥오프] → 경기 진입(body.in-match · Match.running)
⑥ layout : 844×390 · 844×360 · 915×412 넘침 0 · 5탭 넘침 0 · 390×844 회전 안내
⑦ asset  : assets/lobby/*.webp 5종 200 · 10KB↑ · 첫 화면 배경 적용
⑧ shot   : 로비 · 구단 정보(스크롤) · 가이드 모달 · 3해상도
⑨ live   : 라이브 md5 · 버전 · 로비 실확인

사용:
  python3 scripts/v68_check.py [출력폴더] [all|ver|lobby|guide|nav|kickoff|layout|asset|shot|live]
  URL='https://hojin8811-dev.github.io/Dot-soccer/?v=68&b=71' python3 scripts/v68_check.py preview/v68 live
"""
import hashlib, json, os, subprocess, sys, time, urllib.request

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                      '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = os.environ.get('ROOT', '/workspace/ds-v67')
PORT = int(os.environ.get('PORT') or (9700 + (os.getpid() % 200)))
OUT = sys.argv[1] if len(sys.argv) > 1 else f'{ROOT}/preview/v68'
MODE = sys.argv[2] if len(sys.argv) > 2 else 'all'
os.makedirs(OUT, exist_ok=True)
LIVE = os.environ.get('URL')
BASE = LIVE or f'http://127.0.0.1:{PORT}/index.html?v=68&b=71'
TAG = 'v68-live' if LIVE else 'v68'
PAGES = ['index.html', 'js/data.js', 'js/pvp.js', 'js/match.js', 'js/bgm.js', 'js/game.js',
         'css/style.css', 'sw.js', 'manifest.webmanifest']
LOBBY_ASSETS = ['stadium-night', 'locker-tactics', 'youth-night', 'trophy-room', 'transfer-stage']

srv = None
if not LIVE:
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.2)

RESULTS, ERRS, R4 = [], [], []


def ok(name, cond, detail=''):
    RESULTS.append((bool(cond), name, detail))
    print(('PASS ' if cond else 'FAIL ') + name + (' — ' + str(detail) if detail != '' else ''))


def shot(pg, name):
    pg.screenshot(path=f'{OUT}/{name}.png')


def fresh(pg):
    pg.evaluate("""() => { localStorage.clear(); DS.game.closeModal(); if (DS.Match.running) { DS.Match.stop(); }
       DS.game.defaultState(); const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 };
       S.condition = 92; S.morale = 70; DS.game.save(); DS.game.renderAll(); DS.game.closeModal(); }""")
    time.sleep(0.45)


def goto(pg):
    pg.goto(BASE, wait_until='networkidle')
    time.sleep(0.7)


# ───────────────────────── ① ver
def m_ver(pg):
    html = pg.content().replace('&amp;', '&')
    for k in ('css/style.css?v=68&b=71', 'js/game.js?v=68&b=71', 'js/match.js?v=68&b=71',
              'manifest.webmanifest?v=68&b=71', 'sw.js?v=68&b=71'):
        ok('ver · ' + k, k in html)
    ok('ver · v67 잔재 0', '?v=67&b=70' not in html, html.count('?v=67&b=70'))
    ok('ver · 타이틀 v68', 'v68' in pg.title(), pg.title())
    sw = open(os.path.join(ROOT, 'sw.js'), encoding='utf-8').read() if not LIVE else urllib.request.urlopen(
        'https://hojin8811-dev.github.io/Dot-soccer/sw.js?x=%d' % time.time()).read().decode('utf-8')
    ok('ver · sw 캐시 v68', 'dot-soccer-v68' in sw)
    man = urllib.request.urlopen((BASE.split('/index.html')[0] + '/manifest.webmanifest') if LIVE
                                 else f'http://127.0.0.1:{PORT}/manifest.webmanifest').read().decode('utf-8')
    ok('ver · manifest 이름/버전', ('v68' in man or '68' in man), man[:60].replace('\n', ' '))
    css = open(os.path.join(ROOT, 'css/style.css'), encoding='utf-8').read()[:200]
    ok('ver · css 헤더 v68', 'v68' in css, css.split('\n')[0][:60])


# ───────────────────────── ② lobby
def m_lobby(pg):
    fresh(pg)
    d = pg.evaluate("""() => {
      const home = document.getElementById('screen-home');
      const hero = document.querySelector('.lb-hero');
      const tiles = [...document.querySelectorAll('.lb-tile')];
      const main = document.getElementById('main');
      const lobby = document.querySelector('.lobby');
      const gd = document.querySelector('#screen-home .gd-card, #screen-home .gd-bar');
      const badge = document.querySelector('.tb-guide .tb-gb');
      const lr = lobby.getBoundingClientRect(), mr = main.getBoundingClientRect();
      return {
        hero: !!hero, heroH: Math.round(hero.getBoundingClientRect().height),
        tiles: tiles.length,
        titles: tiles.map(t => t.querySelector('.lb-ttl').textContent.trim()),
        subs: tiles.map(t => t.querySelector('.lb-sub').textContent.trim()),
        tabs: tiles.map(t => [t.getAttribute('data-act'), t.getAttribute('data-tab'), t.getAttribute('data-sub') || '']),
        guideCard: !!gd, badge: badge ? badge.textContent.trim() : '',
        mainScroll: main.scrollTop, lobbyBottom: Math.round(lr.bottom), mainBottom: Math.round(mr.bottom),
        kickoff: !!document.querySelector('.lb-kickbtn[data-act="kickoff"]'),
        heroBg: getComputedStyle(document.querySelector('.lb-hero-art')).backgroundImage,
        tileBgs: tiles.map(t => getComputedStyle(t.querySelector('.lb-art')).backgroundImage),
        sw: document.documentElement.scrollWidth, iw: innerWidth,
        steps: DS.game.guideSteps().length
      };
    }""")
    ok('lobby · 히어로 존재', d['hero'], d['heroH'])
    ok('lobby · 2×2 카드 4장', d['tiles'] == 4, d['titles'])
    ok('lobby · 카드 제목', d['titles'] == ['나의 팀 · 전술', '유소년 아카데미', '명예의 전당 · 기록', '이적시장 · 스카우트'], d['titles'])
    ok('lobby · 카드 한 줄 요약 有', all(len(s) > 4 for s in d['subs']), d['subs'])
    ok('lobby · 카드 연결(lobbygo)', all(x[0] == 'lobbygo' for x in d['tabs']), d['tabs'])
    ok('lobby · 유소년/기록 서브탭', d['tabs'][1][2] == 'youth' and d['tabs'][2][2] == 'record', d['tabs'])
    ok('lobby · 초보 가이드 흰 박스 제거', not d['guideCard'])
    ok('lobby · 헤더 배지 n/4', d['badge'].endswith('/4'), d['badge'])
    ok('lobby · 첫 화면 스크롤 0', d['mainScroll'] == 0, d['mainScroll'])
    ok('lobby · 히어로가 화면 안', d['lobbyBottom'] <= d['mainBottom'] + 2, (d['lobbyBottom'], d['mainBottom']))
    ok('lobby · 킥오프 CTA', d['kickoff'])
    ok('lobby · 히어로 배경 webp', 'stadium-night.webp' in d['heroBg'], d['heroBg'][:90])
    ok('lobby · 카드 배경 webp 4종', all('.webp' in b for b in d['tileBgs']), [b.split('/')[-1].split('"')[0] for b in d['tileBgs']])
    ok('lobby · 가로 넘침 0', d['sw'] <= d['iw'], (d['sw'], d['iw']))
    ok('lobby · 가이드 4단계 유지', d['steps'] == 4, d['steps'])
    shot(pg, f'{TAG}-lobby-844x390')


# ───────────────────────── ③ guide
def m_guide(pg):
    fresh(pg)
    pg.evaluate("() => document.querySelector('.tb-guide').click()")
    time.sleep(0.5)
    g = pg.evaluate("""() => {
      const m = document.getElementById('modal');
      const sheet = m.querySelector('.gd-sheet');
      const rows = [...document.querySelectorAll('.gd-step')];
      return { on: m.classList.contains('on'), sheet: !!sheet,
               title: sheet ? sheet.querySelector('.sheet-head b').textContent.trim() : '',
               rows: rows.length,
               texts: rows.map(r => r.querySelector('.gd-tx b').textContent.trim()),
               btns: rows.map(r => [...r.querySelectorAll('button')].map(b => b.textContent.trim())),
               sw: document.documentElement.scrollWidth, iw: innerWidth };
    }""")
    ok('guide · 모달 열림', g['on'] and g['sheet'], g['title'])
    ok('guide · 제목 n/4', '/4' in g['title'], g['title'])
    ok('guide · 4단계 행', g['rows'] == 4, g['texts'])
    ok('guide · 단계 버튼', all(len(b) >= 1 for b in g['btns']), g['btns'])
    ok('guide · 가로 넘침 0', g['sw'] <= g['iw'], (g['sw'], g['iw']))
    shot(pg, f'{TAG}-guide-modal-844x390')
    # ① 단계 '열기' → 마이팀 이동 + 배지 1/4
    pg.evaluate("() => { const b = document.querySelectorAll('.gd-step')[0].querySelector('button'); b.click(); }")
    time.sleep(0.6)
    s = pg.evaluate("""() => ({ tab: DS.game.currentTab(), badge: document.querySelector('.tb-guide .tb-gb').textContent.trim(),
        modal: document.getElementById('modal').classList.contains('on') })""")
    ok('guide · [열기] → 마이팀', s['tab'] == 'squad', s)
    ok('guide · 배지 1/4', s['badge'] == '1/4', s['badge'])
    ok('guide · 이동 후 모달 닫힘', not s['modal'])
    pg.evaluate("() => DS.game.setTab('home')")
    time.sleep(0.5)
    # ③ 단계 '킥오프'는 모달을 닫고 바로 경기로 (v68 — 시트에서 킥오프해도 화면을 가리지 않음)
    pg.evaluate("() => { const g = DS.game.state(); g.guide.done = {}; DS.game.save(); DS.game.renderAll(); }")
    time.sleep(0.3)
    pg.evaluate("() => document.querySelector('.tb-guide').click()")
    time.sleep(0.5)
    pg.evaluate("() => { const rows = [...document.querySelectorAll('.gd-step')]; rows[2].querySelector('button').click(); }")
    time.sleep(2.4)
    k = pg.evaluate("""() => ({ modal: document.getElementById('modal').classList.contains('on'),
        inMatch: document.body.classList.contains('in-match'), running: !!(DS.Match && DS.Match.running) })""")
    ok('guide · [킥오프] → 모달 닫힘 + 경기 진입', (not k['modal']) and k['inMatch'] and k['running'], k)
    pg.evaluate("() => { try { DS.Match.stop(); } catch (e) {} DS.game.setTab('home'); DS.game.closeModal(); }")
    time.sleep(0.6)
    pg.evaluate("() => { const g = DS.game.state(); g.guide.done = {}; DS.game.save(); DS.game.renderAll(); }")
    time.sleep(0.3)

# ───────────────────────── ④ nav
def m_nav(pg):
    fresh(pg)
    cases = [(0, 'squad', ''), (1, 'club', 'youth'), (2, 'club', 'record'), (3, 'shop', '')]
    for i, tab, sub in cases:
        pg.evaluate("(i) => document.querySelectorAll('.lb-tile')[i].click()", i)
        time.sleep(0.6)
        d = pg.evaluate("""() => ({ tab: DS.game.currentTab(),
            sub: (document.querySelector('.club-sub button.on') || {}).textContent || '',
            sw: document.documentElement.scrollWidth, iw: innerWidth })""")
        good = (d['tab'] == tab) and (not sub or (sub == 'youth' and '유소년' in d['sub'])
                                      or (sub == 'record' and '기록' in d['sub']))
        ok(f'nav · 카드 {i + 1} → {tab}{">" + sub if sub else ""}', good, d)
        ok(f'nav · {tab} 가로 넘침 0', d['sw'] <= d['iw'], (d['sw'], d['iw']))
        shot(pg, f'{TAG}-nav-{tab}-844x390')
        pg.evaluate("() => document.querySelector('.tabbar button[data-tab=\"home\"]').click()")
        time.sleep(0.4)


# ───────────────────────── ⑤ kickoff
def m_kickoff(pg):
    fresh(pg)
    pg.evaluate("() => document.querySelector('.lb-kickbtn[data-act=\"kickoff\"]').click()")
    time.sleep(2.4)
    d = pg.evaluate("""() => ({ inMatch: document.body.classList.contains('in-match'),
        running: !!(DS.Match && DS.Match.running), tab: DS.game.currentTab(),
        pitch: !!document.getElementById('m-pitch'), sw: document.documentElement.scrollWidth, iw: innerWidth })""")
    ok('kickoff · 경기 진입', d['inMatch'] and d['running'], d)
    ok('kickoff · 경기 피치 렌더', d['pitch'])
    ok('kickoff · 경기 화면 넘침 0', d['sw'] <= d['iw'], (d['sw'], d['iw']))
    shot(pg, f'{TAG}-match-844x390')
    pg.evaluate("() => { try { DS.Match.stop(); } catch (e) {} DS.game.setTab('home'); }")
    time.sleep(0.6)


# ───────────────────────── ⑥ layout
def m_layout(pg):
    for w, h in ((844, 390), (844, 360), (915, 412)):
        pg.set_viewport_size({'width': w, 'height': h})
        pg.evaluate("() => { localStorage.clear(); DS.game.defaultState(); const S = DS.game.state();"
                    " S.tut = { done: true }; DS.game.save(); DS.game.setTab('home'); }")
        time.sleep(0.6)
        d = pg.evaluate("""() => { const main = document.getElementById('main');
            const lobby = document.querySelector('.lobby').getBoundingClientRect();
            const mr = main.getBoundingClientRect();
            return { sw: document.documentElement.scrollWidth, iw: innerWidth,
                     homeSw: document.getElementById('screen-home').scrollWidth,
                     lobbyBottom: Math.round(lobby.bottom), mainBottom: Math.round(mr.bottom),
                     heroW: Math.round(document.querySelector('.lb-hero').getBoundingClientRect().width),
                     tileH: Math.round(document.querySelector('.lb-tile').getBoundingClientRect().height),
                     rows: [...document.querySelectorAll('.lb-tile')].map(t => Math.round(t.getBoundingClientRect().top)) }; }""")
        ok(f'layout · {w}×{h} 문서 넘침 0', d['sw'] <= d['iw'] and d['homeSw'] <= d['iw'], d['sw'])
        ok(f'layout · {w}×{h} 로비 한 화면', d['lobbyBottom'] <= d['mainBottom'] + 2, (d['lobbyBottom'], d['mainBottom']))
        ok(f'layout · {w}×{h} 2×2 배치', d['rows'][0] == d['rows'][1] and d['rows'][2] == d['rows'][3] and d['rows'][2] > d['rows'][0],
           d['rows'])
        shot(pg, f'{TAG}-lobby-{w}x{h}')
        # 5탭 + 모달 넘침
        for tab in ('smatch', 'squad', 'club', 'shop'):
            pg.evaluate("(t) => DS.game.setTab(t)", tab)
            time.sleep(0.35)
            s = pg.evaluate("() => ({ sw: document.documentElement.scrollWidth, iw: innerWidth })")
            ok(f'layout · {w}×{h} {tab} 넘침 0', s['sw'] <= s['iw'], s)
        pg.evaluate("() => { DS.game.setTab('home'); }")
        time.sleep(0.3)
    pg.set_viewport_size({'width': 390, 'height': 844})
    time.sleep(0.6)
    r = pg.evaluate("() => ({ rot: getComputedStyle(document.getElementById('rotate')).display, "
                    "op: document.getElementById('rotate').classList.contains('on') })")
    ok('layout · 390×844 회전 안내', r['rot'] != 'none' or r['op'], r)
    shot(pg, f'{TAG}-rotate-390x844')
    pg.set_viewport_size({'width': 844, 'height': 390})
    time.sleep(0.4)


# ───────────────────────── ⑦ asset
def m_asset(pg):
    base = BASE.split('/index.html')[0]
    for a in LOBBY_ASSETS:
        try:
            req = urllib.request.urlopen(f'{base}/assets/lobby/{a}.webp?x={int(time.time())}', timeout=20)
            body = req.read()
            ok(f'asset · {a}.webp', req.status == 200 and len(body) > 10000, f'{len(body) // 1024}KB')
        except Exception as e:
            ok(f'asset · {a}.webp', False, str(e)[:80])


# ───────────────────────── ⑧ shot (구단 정보 시트)
def m_shot(pg):
    fresh(pg)
    pg.evaluate("""() => { const b = document.querySelector('.lb-mini button[data-to="home-table"]'); if (b) b.click(); }""")
    time.sleep(1.0)
    d = pg.evaluate("""() => { const m = document.getElementById('main'); const t = document.getElementById('home-table');
        return { scroll: Math.round(m.scrollTop), table: !!t, sw: document.documentElement.scrollWidth, iw: innerWidth,
                 tableTop: t ? Math.round(t.getBoundingClientRect().top) : -1 }; }""")
    ok('shot · [리그 순위표] 링크 스크롤', d['scroll'] > 200 and d['table'], d)
    ok('shot · 스크롤 후 넘침 0', d['sw'] <= d['iw'], (d['sw'], d['iw']))
    shot(pg, f'{TAG}-more-table-844x390')
    pg.evaluate("() => { document.getElementById('main').scrollTop = 0; }")
    time.sleep(0.5)
    # 시즌 종료 히어로도 확인
    pg.evaluate("""() => { const S = DS.game.state(); S.seasonOver = true; DS.game.renderAll(); }""")
    time.sleep(0.6)
    s = pg.evaluate("""() => ({ btn: !!document.querySelector('.lb-kickbtn[data-act="newseason"]'),
        hero: !!document.querySelector('.lb-hero.season') })""")
    ok('shot · 시즌 종료 히어로', s['btn'] and s['hero'], s)
    shot(pg, f'{TAG}-lobby-season-end-844x390')
    pg.evaluate("() => { const S = DS.game.state(); S.seasonOver = false; DS.game.save(); DS.game.renderAll(); }")
    time.sleep(0.4)
    pg.evaluate("() => { document.getElementById('main').scrollTop = 430; }")
    time.sleep(0.5)
    shot(pg, f'{TAG}-more-844x390')


# ───────────────────────── ⑨ live
def m_live(pg):
    fresh(pg)
    ok('live · URL v68', 'v=68&b=71' in pg.url, pg.url)
    ok('live · 타이틀 v68', 'v68' in pg.title(), pg.title())
    d = pg.evaluate("""() => ({ tiles: document.querySelectorAll('.lb-tile').length,
        guide: !!document.querySelector('.tb-guide .tb-gb'),
        gd: !!document.querySelector('#screen-home .gd-card'),
        hero: !!document.querySelector('.lb-hero'),
        bgs: [...document.querySelectorAll('.lb-art, .lb-hero-art')].map(e => getComputedStyle(e).backgroundImage).filter(b => b !== 'none').length,
        sw: document.documentElement.scrollWidth, iw: innerWidth })""")
    ok('live · 로비 벤토', d['tiles'] == 4 and d['hero'] and d['guide'] and not d['gd'], d)
    ok('live · 배경 5장 적용', d['bgs'] >= 5, d['bgs'])
    ok('live · 넘침 0', d['sw'] <= d['iw'], (d['sw'], d['iw']))
    shot(pg, f'{TAG}-lobby-{inner_w(pg)}x{inner_h(pg)}')
    md5 = pg.evaluate("""async () => { const out = {};
      for (const p of ['index.html','js/data.js','js/pvp.js','js/match.js','js/bgm.js','js/game.js','css/style.css','sw.js']) {
        const r = await fetch(p + '?x=' + Date.now()); const b = await r.arrayBuffer();
        const h = await crypto.subtle.digest('SHA-256', b);
        out[p] = [...new Uint8Array(h)].slice(0, 8).map(x => x.toString(16).padStart(2, '0')).join('');
      } return out; }""")
    ok('live · 9파일 응답', len(md5) == 8, list(md5.keys()))
    print('live md5', json.dumps(md5, ensure_ascii=False))


def inner_w(pg):
    return pg.evaluate("() => innerWidth")


def inner_h(pg):
    return pg.evaluate("() => innerHeight")


ALL = {'ver': m_ver, 'lobby': m_lobby, 'guide': m_guide, 'nav': m_nav, 'kickoff': m_kickoff,
       'layout': m_layout, 'asset': m_asset, 'shot': m_shot, 'live': m_live}

try:
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, has_touch=True)
        pg = ctx.new_page()
        pg.on('console', lambda m: ERRS.append('console:' + m.text) if (m.type == 'error' and '404' not in m.text) else None)
        pg.on('pageerror', lambda e: ERRS.append('pageerror:' + str(e)))
        pg.on('response', lambda r: R4.append(f'{r.status} {r.url}') if (r.status >= 400 and '/assets/portraits/' not in r.url
                                                              and '/icons/' not in r.url) else None)
        goto(pg)
        if MODE == 'all':
            order = ['ver', 'lobby', 'guide', 'nav', 'kickoff', 'layout', 'asset', 'shot']
        elif MODE == 'live':
            order = ['live']
        else:
            order = [MODE]
        for name in order:
            print(f'\n== {name} ==')
            ALL[name](pg)
        if MODE != 'live':
            ok('공통 · 콘솔 error 0', ERRS == [], ERRS[:4])
            ok('공통 · pageerror 0', not any(e.startswith('pageerror') for e in ERRS), ERRS[:4])
            ok('공통 · HTTP 4xx/5xx 0', R4 == [], R4[:4])
        br.close()
finally:
    if srv:
        srv.terminate()

p = sum(1 for r in RESULTS if r[0]); n = len(RESULTS)
print(f'\n=== v68 {MODE}: {p}/{n} PASS' + ('' if p == n else ' — FAIL 있음') + ' ===')
for good, name, det in RESULTS:
    if not good:
        print('  FAIL', name, det)
sys.exit(0 if p == n else 1)
