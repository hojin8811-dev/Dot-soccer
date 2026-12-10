#!/usr/bin/env python3
"""v141d 라이브 캡처 — 평면(기본) 경기 · 골 순간 그물 철렁임 · 가로 전술판 · 사선 회귀 (844×390)."""
import os

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

OUT = '/workspace/downloads/v141d'
os.makedirs(OUT, exist_ok=True)
URL = 'https://hojin8811-dev.github.io/Dot-soccer/index.html?v=141&b=160&notitle=1&noopening=1'

BOOT = """() => { localStorage.clear();
  DS.game.defaultState();
  const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 };
  S.secretary.tut.done = true; S.secretary.found = true; S.secretary.mgrPick = true; S.secretary.draft = true;
  S.guide = { done: {}, open: false, hidden: true, tips: true };
  S.totals.matches = 9; S.money = 250000; S.condition = 95; S.fans = 6400;
  S.events = { pending: null, log: [] }; S.retireAsk = []; S.openLegend = { got: 1, seen: 1 };
  DS.game.admin.set(true); DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
  const sec = document.getElementById('m-sec'); if (sec) { sec.classList.remove('on'); sec.innerHTML = ''; }
  const ts = document.getElementById('title-splash'); if (ts) { ts.style.display = 'none'; }
  document.body.classList.remove('sec-open');
  if (DS.I18N && DS.I18N.setLang) { DS.I18N.setLang('ko'); }
  DS.mgrFormationOf = function (m, f) { return f; }; DS.mgrOwnsFormation = function () { return true; };
  return true; }"""

errs = []
with sync_playwright() as pw:
    br = pw.chromium.launch()
    pg = br.new_page(viewport={'width': 844, 'height': 390})
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:200]))
    pg.on('console', lambda m: errs.append('console: ' + m.text[:160]) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
    pg.goto(URL)
    pg.wait_for_timeout(2600)
    print('ver', pg.evaluate("() => ({ src: [...document.querySelectorAll('script[src*=\"match.js\"]')][0].getAttribute('src'),"
                             " sw: !!navigator.serviceWorker.controller })"))
    pg.evaluate(BOOT)
    pg.wait_for_timeout(400)

    # ① 가로 전술판 4-4-2W
    pg.evaluate("""() => { const S = DS.game.state(); S.formation = '4-4-2W'; DS.game.save();
      DS.game.setTab('home'); DS.game.setTab('squad'); }""")
    pg.wait_for_timeout(900)
    pg.screenshot(path=os.path.join(OUT, 'live-squad-horiz.png'))

    # ② 평면(기본) 경기 — 상단 뷰 토글이 '기본'인 상태
    pg.evaluate("""() => { DS.game.setTab('home'); const b = document.querySelector('[data-act="kickoff"]'); if (b) b.click(); }""")
    pg.wait_for_timeout(2400)
    # 사용자처럼 버튼을 눌러 '기본'으로 (상단 버튼 표시까지 같이 바뀐다)
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"isotoggle\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(700)
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"viewmode\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(900)
    print('hud', pg.evaluate("() => { const i = document.getElementById('m-iso'), v = document.getElementById('m-view');"
                             " return { iso: i && i.textContent.trim(), isoOn: !!(i && i.classList.contains('on')),"
                             " view: v && v.textContent.trim() }; }"))
    pg.evaluate("() => DS.Match.pause()")
    pg.wait_for_timeout(200)
    print('flat', pg.evaluate("() => DS.Match.v141d()"))
    pg.screenshot(path=os.path.join(OUT, 'live-flat-match.png'))
    pg.evaluate("() => DS.Match.resume()")
    pg.wait_for_timeout(300)

    # ③ 골 순간 그물 철렁임 — ①과 같은 프레이밍(전체·정지)에서 그물이 철렁이는 프레임
    pg.evaluate("() => DS.Match.resume()")
    pg.wait_for_timeout(250)
    pg.evaluate("() => DS.Match.qaNetFx('home')")
    pg.wait_for_timeout(380)
    pg.evaluate("() => DS.Match.pause()")
    pg.wait_for_timeout(120)
    pg.screenshot(path=os.path.join(OUT, 'live-flat-net.png'))
    pg.screenshot(path=os.path.join(OUT, 'live-flat-net-zoom.png'), clip={'x': 560, 'y': 140, 'width': 90, 'height': 70})
    print('net', pg.evaluate("() => ({ draws: DS.Match.v141d().flatNetDraws })"))
    pg.evaluate("() => DS.Match.resume()")
    pg.wait_for_timeout(600)

    # ③b 실제 골 — 공이 사진 그물 안으로
    print('goal', pg.evaluate("() => DS.Match.qaGoal('home')"))
    pg.wait_for_timeout(300)
    pg.screenshot(path=os.path.join(OUT, 'live-flat-goal-real.png'))
    print('goalBall', pg.evaluate("() => DS.Match.qaDrawBall()"))
    pg.wait_for_timeout(3400)

    # ④ 사선 회귀
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"isotoggle\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(500)
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"viewmode\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(1100)
    print('hud2', pg.evaluate("() => { const i = document.getElementById('m-iso'), v = document.getElementById('m-view');"
                              " return { iso: i && i.textContent.trim(), view: v && v.textContent.trim() }; }"))
    pg.screenshot(path=os.path.join(OUT, 'live-iso-match.png'))
    print('iso', pg.evaluate("() => DS.Match.isoState()"))
    print('errs', errs[:3])
    br.close()
