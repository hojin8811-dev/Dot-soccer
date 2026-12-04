import os, json, hashlib
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu'
from playwright.sync_api import sync_playwright

LIVE = 'https://hojin8811-dev.github.io/Dot-soccer/'
errs = []
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path='/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell', args=['--no-sandbox'])
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, is_mobile=True, has_touch=True)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errs.append('pageerror ' + str(e)[:160]))
    pg.on('console', lambda m: errs.append('console ' + m.text[:160]) if m.type == 'error' else None)
    pg.on('response', lambda r: errs.append('http%d %s' % (r.status, r.url)) if r.status >= 400 else None)
    # 1) 타이틀 + 배지 (라이브)
    pg.goto(LIVE + '?v=78&b=81', wait_until='load')
    pg.wait_for_timeout(2800)
    title = pg.evaluate("""() => { const a = document.getElementById('title-badge'); const s = document.getElementById('title-splash');
      const r = a ? a.getBoundingClientRect() : null;
      return { state: window.__DS_TITLE_STATE, badge: !!a, w: r ? Math.round(r.width) : 0, h: r ? Math.round(r.height) : 0,
               img: a ? a.querySelector('img').naturalWidth : 0, href: a ? a.getAttribute('href') : '' }; }""")
    print('TITLE', json.dumps(title, ensure_ascii=False))
    pg.screenshot(path='preview/v78/v78-live-title.png')
    pg.evaluate("() => window.__DS_SKIP_TITLE()")
    pg.wait_for_timeout(1200)
    pg.screenshot(path='preview/v78/v78-live-lobby.png')

    # 2) 옛 세이브(v77 형식: p.form 없음 · S.v78 없음) 호환
    old = pg.evaluate("""() => {
      const G = DS.game, S = G.state();
      S.squad.forEach(p => { delete p.form; });
      delete S.v78;
      G.save();
      return { squad: S.squad.length, hasV78: !!S.v78 };
    }""")
    pg.reload(wait_until='load')
    pg.wait_for_timeout(2600)
    pg.evaluate("() => window.__DS_SKIP_TITLE ? window.__DS_SKIP_TITLE() : 0")
    pg.wait_for_timeout(900)
    back = pg.evaluate("""() => { const S = DS.game.state(); const G = DS.game;
      return { v78: !!S.v78, forms: S.squad.filter(p => p.form && typeof p.form.v === 'number').length, squad: S.squad.length,
               hof: G.v78.hofPlan().rows.length, home: !!document.querySelector('#screen-home .lb-hero') }; }""")
    print('OLDSAVE', json.dumps(back, ensure_ascii=False))
    pg.screenshot(path='preview/v78/v78-live-oldsave-home.png')

    # 3) 라이브 폼 드라마 + 올스타 모달 캡처
    pg.evaluate("""() => { const G = DS.game, S = G.state();
      S.lineup.filter(Boolean).forEach((id, i) => G.v78.setForm(id, i % 3 === 0 ? 88 : (i % 3 === 1 ? 58 : 30)));
      G.save(); G.setTab('club'); G.viewClub('team'); }""")
    pg.wait_for_timeout(700)
    pg.evaluate("() => { const b = Array.from(document.querySelectorAll('.band, .card-head')).find(x => /선수 기복/.test(x.textContent)); if (b) b.scrollIntoView({block: 'center'}); }")
    pg.wait_for_timeout(300)
    pg.screenshot(path='preview/v78/v78-live-club-form.png')
    pg.evaluate("() => { DS.game.v78.hofModal(); }")
    pg.wait_for_timeout(700)
    pg.screenshot(path='preview/v78/v78-live-hof.png')
    pg.evaluate("() => DS.game.closeModal()")
    # 4) 라이브 유소년 콜업 모달 + 일러스트 로드
    pg.evaluate("""() => { const G = DS.game, S = G.state(); const it = S.youth.intake[0];
      if (it) G.v78.openStory('youthcallup', it.id); }""")
    pg.wait_for_timeout(1200)
    mi = pg.evaluate("() => { const h = document.querySelector('.story-hero img'); return { w: h ? h.naturalWidth : 0, h: h ? h.naturalHeight : 0, title: document.querySelector('.sheet-head b').textContent }; }")
    print('STORY MODAL', json.dumps(mi, ensure_ascii=False))
    pg.screenshot(path='preview/v78/v78-live-story.png')
    print('ERRS', len(errs), errs[:4])
    br.close()
