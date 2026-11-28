#!/usr/bin/env python3
"""v41 화면 캡처 — 844×390에서 새 카드(FA컵·보드진 목표·명예의 전당·시상식·S매치 챌린지·라커룸 이벤트)가
잘리지 않는지 눈으로 확인하기 위한 스크린샷 하네스.

사용: python3 scripts/v41_visual.py [출력폴더]
"""
import json, os, subprocess, sys, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/pw-browsers')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu' + (
    ':' + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = '/workspace/dot-soccer-v18'
CHROME = '/workspace/.cache/pw-browsers/chromium-1255/chrome-linux64/chrome'
PORT = int(os.environ.get('PORT', '8251'))
OUT = sys.argv[1] if len(sys.argv) > 1 else f'{ROOT}/preview/v41'
os.makedirs(OUT, exist_ok=True)
URL = os.environ.get('URL') or f'http://127.0.0.1:{PORT}/index.html?v=41&b=43'
TAG = 'v41-live' if os.environ.get('URL') else 'v41'

srv = None
if not os.environ.get('URL'):
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1)

res = {}
try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=CHROME)
        pg = b.new_page(viewport={'width': 844, 'height': 390})
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        pg.goto(URL, wait_until='load')
        pg.evaluate("localStorage.clear()")
        pg.goto(URL, wait_until='load')
        pg.wait_for_timeout(1500)
        pg.evaluate("""() => { const S = DS.game.state();
          S.tut = { done: true, step: 0, runs: 1 }; S.guide = { done: {}, open: false, hidden: true };
          S.round = 6; S.money = 12000; S.fans = 2400; DS.game.save(); DS.game.renderAll(); }""")
        pg.wait_for_timeout(500)

        # 홈 — FA컵 카드
        pg.evaluate("""() => { const c = document.querySelector('.cup-card'); const m = document.getElementById('main');
          if (c) { m.scrollTop = c.getBoundingClientRect().top - m.getBoundingClientRect().top + m.scrollTop - 8; } }""")
        pg.wait_for_timeout(350)
        res['cupCard'] = pg.evaluate("""() => { const c = document.querySelector('.cup-card'), m = document.getElementById('main');
          const r = c.getBoundingClientRect(), mr = m.getBoundingClientRect();
          return { cardH: Math.round(r.height), inView: r.top >= mr.top - 1 && r.bottom <= mr.bottom + 1,
                   pathChips: document.querySelectorAll('.cup-ch').length, scroll: m.scrollTop }; }""")
        pg.screenshot(path=f'{OUT}/{TAG}-home-cup-card-844x390.png')

        # 라커룸 이벤트 시트
        pg.evaluate("() => { DS.game.forceEvent('fanmeet'); DS.game.renderAll(); }")
        pg.wait_for_timeout(300)
        pg.click('[data-act="eventopen"]')
        pg.wait_for_timeout(400)
        res['event'] = pg.evaluate("""() => { const s = document.querySelector('#modal .sheet-body'), sh = document.querySelector('#modal .sheet');
          return { bodyH: Math.round(s.getBoundingClientRect().height), sh: sh.scrollHeight, ch: sh.clientHeight,
                   opts: document.querySelectorAll('.ev-opt').length }; }""")
        pg.screenshot(path=f'{OUT}/{TAG}-locker-event-844x390.png')
        pg.evaluate("() => { const b = document.querySelector('.ev-opt[data-i=\"0\"]'); if (b) { b.click(); } }")
        pg.wait_for_timeout(400)
        res['modalAfterPick'] = pg.evaluate("() => document.getElementById('modal').className")

        # 클럽 — 보드진 목표 · 트로피 · 명예의 전당
        pg.click('.tabbar [data-act="tab"][data-tab="club"]')
        pg.wait_for_timeout(700)
        res['club'] = pg.evaluate("""() => {
          function box(sel) { const e = document.querySelector(sel); if (!e) { return null; }
            const r = e.getBoundingClientRect(); return { top: Math.round(r.top), h: Math.round(r.height) }; }
          const m = document.getElementById('main');
          return { board: box('.bg-row'), trophy: box('.trophy-card'), hof: box('.hof-nm'),
                   mainScroll: m.scrollHeight - m.clientHeight, colW: Math.round(document.querySelector('.card').getBoundingClientRect().width) }; }""")
        pg.screenshot(path=f'{OUT}/{TAG}-club-top-844x390.png')
        pg.evaluate("""() => { const c = document.querySelector('.trophy-card'); const m = document.getElementById('main');
          if (c) { m.scrollTop = c.getBoundingClientRect().top - m.getBoundingClientRect().top + m.scrollTop - 8; } }""")
        pg.wait_for_timeout(350)
        pg.screenshot(path=f'{OUT}/{TAG}-club-trophy-hof-844x390.png')

        # S매치 — 전적·배지·테마
        pg.click('.tabbar [data-act="tab"][data-tab="smatch"]')
        pg.wait_for_timeout(700)
        pg.evaluate("""() => { DS.game.smatchRecord(true, false, 3, 0, { themeId: 'sm_rookie', weekly: false });
          DS.game.smatchRecord(true, false, 2, 1, { themeId: 'sm_iron', weekly: false }); DS.game.renderAll(); }""")
        pg.wait_for_timeout(350)
        res['smatch'] = pg.evaluate("""() => ({ themes: document.querySelectorAll('.theme-card').length,
          weeklyCard: !!document.querySelector('.theme-card.weekly'), badgesOn: document.querySelectorAll('.bdg.on').length,
          mainScroll: (function(){const m=document.getElementById('main');return m.scrollHeight-m.clientHeight;})() })""")
        pg.screenshot(path=f'{OUT}/{TAG}-smatch-stats-844x390.png')
        pg.evaluate("""() => { const c = document.querySelector('.theme-card'); const m = document.getElementById('main');
          if (c) { m.scrollTop = c.getBoundingClientRect().top - m.getBoundingClientRect().top + m.scrollTop - 8; } }""")
        pg.wait_for_timeout(350)
        pg.screenshot(path=f'{OUT}/{TAG}-smatch-themes-844x390.png')

        # 시즌 결산 시상식 · FA컵 · 보드진 목표 (시즌을 끝까지 결산)
        res['season'] = pg.evaluate("""() => {
          const S = DS.game.state();
          const st = S.lineup.map(id => S.squad.find(p => p.id === id)).filter(Boolean);
          const star = st.slice().sort((a, b) => DS.ratingOf(b) - DS.ratingOf(a))[0];
          S.stats.by[star.id] = { name: star.name, pos: star.pos, g: 28, a: 4, apps: 30, rt: 7.3 * 30, n: 30 };
          let guard = 0;
          while (!S.seasonOver && guard++ < 60) {
            const n = DS.game.cupNext();
            if (n && n.open) { DS.game.cupSim(); }
            DS.game.simRound();
          }
          DS.game.ensureSeasonReview(); DS.game.openSeasonReview();
          return { round: S.round, over: S.seasonOver };
        }""")
        pg.wait_for_timeout(700)
        res['review'] = pg.evaluate("""() => {
          const sh = document.querySelector('#modal .sheet');
          const aw = document.querySelector('.aw-sec');
          return { sheetScroll: sh.scrollHeight - sh.clientHeight, awTop: Math.round(aw.getBoundingClientRect().top),
                   xi: document.querySelectorAll('.aw-pill').length }; }""")
        pg.screenshot(path=f'{OUT}/{TAG}-season-review-top-844x390.png')
        pg.evaluate("""() => { const c = document.querySelector('.aw-sec'), sh = document.getElementById('modal');
          if (c && sh) { sh.scrollTop = c.getBoundingClientRect().top - sh.getBoundingClientRect().top + sh.scrollTop - 8; } }""")
        pg.wait_for_timeout(400)
        pg.screenshot(path=f'{OUT}/{TAG}-season-awards-844x390.png')
        pg.evaluate("""() => { const rows = Array.from(document.querySelectorAll('.rv-sec .rv-h'));
          const target = rows.filter(h => h.textContent.indexOf('보드진') >= 0)[0];
          const sh = document.querySelector('#modal .sheet-body');
          if (target && sh) { sh.scrollTop = target.getBoundingClientRect().top - sh.getBoundingClientRect().top + sh.scrollTop - 8; } }""")
        pg.wait_for_timeout(400)
        pg.screenshot(path=f'{OUT}/{TAG}-season-board-cup-844x390.png')

        # FA컵 대진표
        pg.evaluate("() => DS.game.act('cupbracket')")
        pg.wait_for_timeout(450)
        res['bracket'] = pg.evaluate("""() => { const w = document.querySelector('.bk-wrap');
          return { cols: document.querySelectorAll('.bk-col').length, wW: w ? Math.round(w.scrollWidth) : 0,
                   wC: w ? Math.round(w.clientWidth) : 0, sh: w ? w.scrollHeight - w.clientHeight : 0 }; }""")
        pg.screenshot(path=f'{OUT}/{TAG}-cup-bracket-844x390.png')

        res['errs'] = errs[:4]
        try:
            res['dsErrs'] = pg.evaluate("() => (window.__DS_ERRS || []).slice(0, 4)")
        except Exception:
            res['dsErrs'] = None
        b.close()
finally:
    if srv:
        srv.terminate()
print(json.dumps(res, ensure_ascii=False, indent=1))
