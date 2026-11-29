#!/usr/bin/env python3
"""v42 화면 캡처 — 844×390 주요 화면을 한 번에 찍고 레이아웃을 계측한다."""
import os, subprocess, sys, time, json
os.environ['PLAYWRIGHT_BROWSERS_PATH'] = '/workspace/.cache/ms-playwright'
os.environ['LD_LIBRARY_PATH'] = ('/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                                 '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:'
                                 + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright
ROOT = '/workspace/dot-soccer-v42'
OUT = sys.argv[1] if len(sys.argv) > 1 else f'{ROOT}/preview/v42'
PORT = int(os.environ.get('PORT', '8264'))
LIVE = os.environ.get('URL')
URL = LIVE or f'http://127.0.0.1:{PORT}/index.html?v=42&b=44'
TAG = 'v42-live' if LIVE else 'v42'
os.makedirs(OUT, exist_ok=True)
srv = None
if not LIVE:
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.2)

def measure(pg, sel):
    return pg.evaluate("""(sel) => {
      const el = document.querySelector(sel);
      if (!el) return null;
      const m = document.getElementById('main');
      return {h: Math.round(el.getBoundingClientRect().height), scroll: el.scrollHeight,
              mainScroll: m.scrollHeight, view: m.clientHeight,
              overX: el.scrollWidth > el.clientWidth + 1};
    }""", sel)

try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome',
                               args=['--no-sandbox', '--autoplay-policy=no-user-gesture-required'])
        ctx = b.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2)
        pg = ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(URL, wait_until='networkidle')
        time.sleep(1.0)
        # 세팅: 명성·MP·재료·각성·코치가 있는 중반 구단처럼
        pg.evaluate("""() => {
          const g = DS.game.state();
          g.money = 48000; g.fans = 5200; g.v42.rep = 175; g.v42.mp = 14;
          g.v42.items = {book: 9, shard: 7, core: 3};
          g.facilities = {training: 6, medical: 5, shop: 4, fanclub: 3, cafe: 2, academy: 6};
          g.v42.skills = {a1:1, a2:1, d1:1};
          g.v42.formExp = {'4-2-3-1': 26};
          g.v42.deal = {season: 1, key: 'gate'};
          g.v42.coaches = [{id:'c1', name:'차도훈', pos:'ST', group:'FW', ovr:78, potGain:3, lock:'fight', passive:'clutch', season:1}];
          const p = g.squad[0]; p.awaken = 2; p.pass = [{k:'clutch', lv:2},{k:'engine', lv:1}];
          const p2 = g.squad[1]; p2.pass = [{k:'wall', lv:1}, null];
          g.v42.tower = {floor: 4, best: 3, cleared: {1:1,2:1,3:1}, tries: 5};
          g.round = 0; g.v42.contQ = true; g.v42.cont = null;
          DS.game.contInit();
          g.round = 9;
          g.v42.audition = {round: -1, cands: [], picked: null};
          DS.game.rollAudition(true);
          DS.game.save();
        }""")
        pg.evaluate("DS.game.setTab('home')")
        time.sleep(0.5)
        pg.screenshot(path=f'{OUT}/{TAG}-home-top-844x390.png')
        # 대륙 챔피언스·FA컵 카드가 보이는 위치로 스크롤
        pg.evaluate("document.getElementById('main').scrollTop = 300")
        time.sleep(0.35)
        pg.screenshot(path=f'{OUT}/{TAG}-home-cont-844x390.png')
        print('home', measure(pg, '#screen-home'))
        for sub, name in [('team', 'club-team'), ('house', 'club-house'), ('youth', 'club-youth'), ('record', 'club-record')]:
            pg.evaluate(f"DS.game.setTab('club'); DS.game.viewClub('{sub}')")
            time.sleep(0.45)
            pg.screenshot(path=f'{OUT}/{TAG}-{name}-844x390.png')
            print(sub, measure(pg, '#screen-club'))
        # 스킬트리
        pg.evaluate("DS.game.act('skilltree', document.createElement('button'))")
        time.sleep(0.4)
        pg.screenshot(path=f'{OUT}/{TAG}-skilltree-844x390.png')
        # 상세창(각성 + 패시브)
        pg.evaluate("document.querySelector('[data-act=closemodal]') && document.querySelector('[data-act=closemodal]').click()")
        time.sleep(0.2)
        pg.evaluate("DS.game.playerModal(DS.game.state().squad[0])")
        time.sleep(0.5)
        pg.evaluate("const el=document.querySelector('#modal .aw-box'); if (el) el.scrollIntoView({block:'start'});")
        time.sleep(0.2)
        pg.screenshot(path=f'{OUT}/{TAG}-detail-awaken-844x390.png')
        # 패시브 선택
        pg.evaluate("DS.game.act('passslot', (()=>{const b=document.createElement('button');b.setAttribute('data-id',DS.game.state().squad[0].id);b.setAttribute('data-slot','1');return b;})())")
        time.sleep(0.4)
        pg.screenshot(path=f'{OUT}/{TAG}-passive-pick-844x390.png')
        pg.evaluate("document.querySelector('[data-act=closemodal]').click()")
        # S매치 타워
        pg.evaluate("DS.game.setTab('smatch')")
        time.sleep(0.45)
        pg.evaluate("document.getElementById('main').scrollTop = 320")
        time.sleep(0.3)
        pg.screenshot(path=f'{OUT}/{TAG}-smatch-tower-844x390.png')
        # 대륙 대진표
        pg.evaluate("DS.game.setTab('club'); DS.game.viewClub('record'); DS.game.act('contbracket', document.createElement('button'))")
        time.sleep(0.4)
        pg.screenshot(path=f'{OUT}/{TAG}-cont-bracket-844x390.png')
        pg.evaluate("document.querySelector('[data-act=closemodal]').click()")
        # 오디션 카드
        pg.evaluate("DS.game.viewClub('youth')")
        time.sleep(0.4)
        pg.screenshot(path=f'{OUT}/{TAG}-audition-844x390.png')
        # 결과서(v42 정산 블록) 캡처
        pg.evaluate("""() => {
          const g = DS.game.state();
          g.v42.deal = {season: 1, key: 'gate'};
          DS.game.finishMatch({homeScore: 2, awayScore: 1, goals: [], cautions: [], ratings: [],
            shots: {home: 9, away: 4}, passes: 141, tackles: 21, saves: {home: 4, away: 6},
            possession: [56, 44], xg: [1.7, 0.8], half: [1, 0], cards: 2, v40: null,
            mvp: {name: '한지호'}, mvpRating: 7.8},
            {name: '황토 유나이티드', short: '황토', emblem: 'sun', kit: {shirt: '#e0a020', shorts: '#4a3316', trim: '#fdf3d8'}},
            'hwangto', 'league', true, {venueHome: true});
        }""")
        time.sleep(1.3)
        pg.screenshot(path=f'{OUT}/{TAG}-report-top-844x390.png')
        pg.evaluate("const b=document.querySelector('#modal .sheet-body')||document.querySelector('#modal'); if(b) b.scrollTop=300;")
        time.sleep(0.3)
        pg.screenshot(path=f'{OUT}/{TAG}-report-v42-844x390.png')
        print('ERRORS', errs[:4], pg.evaluate("window.__DS_ERRS"))
        b.close()
finally:
    if srv:
        srv.terminate()
