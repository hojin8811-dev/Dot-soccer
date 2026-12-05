import os, time
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu'
from playwright.sync_api import sync_playwright
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/'
Q = '?v=94&b=99&notitle=1&noopening=1'
OUT = 'preview/v94c'
with sync_playwright() as pw:
    b = pw.chromium.launch()
    pg = b.new_page(viewport={'width': 844, 'height': 390})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
    pg.goto(BASE + Q, wait_until='load'); pg.wait_for_timeout(3000)
    # 첫 실행 창단식 위자드 → [나중에] 로 닫고, 비서 브리핑·가이드는 정리 (라이브 실기 화면 확인용)
    pg.evaluate("""() => { const b = [...document.querySelectorAll('#m-sec button')].find(x => (x.textContent || '').indexOf('나중에') >= 0); if (b) b.click(); }""")
    pg.wait_for_timeout(600)
    pg.evaluate("""() => { const m = document.getElementById('m-sec'); if (m) { while (m.firstChild) m.removeChild(m.firstChild); m.classList.remove('on'); m.className = ''; }
      document.body.classList.remove('sec-open');
      const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 }; S.secretary.tut.done = true; S.secretary.found = true;
      S.guide = { done: {}, open: false, hidden: true }; S.totals.matches = Math.max(3, S.totals.matches || 0); DS.game.save(); DS.game.setTab('home'); }""")
    pg.wait_for_timeout(800)
    # 로비(라이브 실기) — 첫 화면에 '구단 정보' 토글까지
    pg.screenshot(path=OUT + '/v94c-live-lobby-844x390.png')
    print('lobby', pg.evaluate("() => { const t=document.querySelector('.lm-toggle'); const r=t&&t.getBoundingClientRect(); return {tog: r?Math.round(r.bottom):null, vh: innerHeight, open: document.querySelector('.lobby-more').classList.contains('open')}; }"))
    pg.evaluate("() => DS.game.setTab('club')"); pg.wait_for_timeout(900)
    pg.screenshot(path=OUT + '/v94c-live-club-844x390.png')
    pg.evaluate("() => DS.game.setTab('smatch')"); pg.wait_for_timeout(900)
    pg.screenshot(path=OUT + '/v94c-live-smatch-844x390.png')
    pg.evaluate("() => DS.game.setTab('home')"); pg.wait_for_timeout(600)
    pg.evaluate("() => { const t = document.getElementById('toast'); t.textContent='컨어디션이 회복되었습니다'; t.classList.add('on'); }")
    pg.wait_for_timeout(300)
    pg.screenshot(path=OUT + '/v94c-live-toast-844x390.png')
    pg.evaluate("() => { const a=document.querySelector('[data-act=kickoff]'); if(a) a.click(); }")
    pg.wait_for_timeout(800)
    pg.screenshot(path=OUT + '/v94c-live-kickoff-844x390.png')
    print('banner', pg.evaluate("() => (document.getElementById('m-banner')||{}).textContent"))
    print('mom', pg.evaluate("() => (document.querySelector('.mom-top b')||{}).textContent"))
    pg.evaluate("() => { if (DS.Match && DS.Match.stop) DS.Match.stop(); }")
    pg.wait_for_timeout(400)
    print('errs', errs[:3])
    b.close()
