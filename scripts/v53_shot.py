#!/usr/bin/env python3
"""v53 추가 스크린샷 — 구단 탭 하단(연구소·스폰서), 선수 상세 성장 구간, 자리 적성 경고 상세."""
import os, subprocess, sys, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = ('/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                                 '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:'
                                 + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = os.environ.get('ROOT', '/workspace/ds-v53')
OUT = os.environ.get('OUT', f'{ROOT}/preview/v53')
CHROME = '/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome'
PORT = int(os.environ.get('PORT') or (8480 + (os.getpid() % 200)))
URL = f'http://127.0.0.1:{PORT}/index.html?v=53&b=55'
os.makedirs(OUT, exist_ok=True)

srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.0)

try:
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        pg.goto(URL, wait_until='networkidle')
        time.sleep(0.8)
        pg.evaluate("() => { const S = DS.game.state(); S.tut = { done: true }; DS.game.save(); }")
        pg.evaluate('() => { DS.game.setTab("club"); DS.game.viewClub("team"); }')
        time.sleep(0.6)
        # 구단 탭: 전술 연구소 위치까지 스크롤
        # 카드 자체를 잘라 캡처(스크롤 위치와 무관하게 증거가 남는다)
        card = pg.locator('#screen-club .card').filter(has_text='전술 연구소').first
        card.screenshot(path=f'{OUT}/v53-club-team-lab-card.png')
        card2 = pg.locator('#screen-club .card').filter(has_text='스폰서 계약').first
        card2.screenshot(path=f'{OUT}/v53-club-team-sponsor-card.png')
        # 유소년: 멘토링 카드
        pg.evaluate('() => DS.game.viewClub("youth")')
        time.sleep(0.5)
        pg.evaluate("""() => {
          const m = document.getElementById('main');
          m.scrollTop = 0;
        }""")
        time.sleep(0.4)
        pg.screenshot(path=f'{OUT}/v53-club-youth-mentor.png')
        # 선수 상세: 성장 구간(완숙 게이지)
        pg.evaluate("""() => {
          const b = document.querySelector('#screen-club .yth-wrap .pinfo');
          if (b) { b.click(); }
        }""")
        time.sleep(0.6)
        pg.evaluate("""() => {
          const m = document.getElementById('modal');
          const rows = Array.from(m.querySelectorAll('.gr-row'));
          const t = rows.find(r => r.textContent.indexOf('완숙 목표') >= 0);
          if (t) { t.scrollIntoView({ block: 'center' }); }
        }""")
        time.sleep(0.5)
        pg.screenshot(path=f'{OUT}/v53-player-maturity-gauge.png')
        print('extra shots done')
        br.close()
finally:
    pass

# v53 — 구단 탭 슬림화 후 하단(연구소·스폰서) 뷰
try:
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        pg.goto(URL, wait_until='networkidle'); time.sleep(0.7)
        pg.evaluate("() => { const S = DS.game.state(); S.tut = { done: true }; DS.game.save(); DS.game.setTab('club'); DS.game.viewClub('team'); }")
        time.sleep(0.6)
        y = pg.evaluate("""() => {
          const m = document.getElementById('main');
          const cards = Array.from(document.querySelectorAll('#screen-club .card'));
          const c = cards.find(x => (x.querySelector('.card-head') || {}).textContent && x.querySelector('.card-head').textContent.indexOf('전술 연구소') >= 0);
          return c ? c.getBoundingClientRect().top + m.scrollTop - 8 : null;
        }""")
        if y:
            pg.evaluate("(v) => { document.getElementById('main').scrollTop = v; }", y)
            time.sleep(0.6)
        pg.screenshot(path=f'{OUT}/v53-club-team-slim-bottom.png')
        br.close()
finally:
    srv.terminate()
