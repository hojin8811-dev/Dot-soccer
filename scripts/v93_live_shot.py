import os, time
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.pw-browsers')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu'
from playwright.sync_api import sync_playwright

REPO = '/workspace/repos/Dot-soccer'
SHOT = REPO + '/preview/v93'
CLEAN = """() => { const m=document.getElementById('m-sec'); if(m){m.classList.remove('on');m.innerHTML='';m.className='';}
  document.body.classList.remove('sec-open'); const md=document.getElementById('modal'); if(md){md.classList.remove('on'); md.innerHTML='';} }"""

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 844, 'height': 390})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    pg.on('console', lambda m: errs.append(m.text[:160]) if m.type == 'error' and '404' not in m.text and 'Failed to load' not in m.text else None)
    pg.goto('https://hojin8811-dev.github.io/Dot-soccer/?v=93&b=96&notitle=1&noopening=1', wait_until='load')
    pg.wait_for_timeout(3200)
    pg.evaluate("() => { localStorage.clear(); DS.game.defaultState(); const S=DS.game.state(); S.tut={done:true}; S.secretary.tut.done=true; S.secretary.found=true; DS.game.save(); DS.game.renderAll(); DS.game.closeModal(); }")
    pg.wait_for_timeout(400)
    pg.evaluate(CLEAN)
    pg.evaluate("() => document.querySelector('[data-act=kickoff]').click()")
    pg.wait_for_timeout(3000)
    pg.evaluate(CLEAN)
    print('match', pg.evaluate("() => ({run: DS.Match.running, phase: DS.Match.phase})"))
    pg.evaluate("() => { const M=DS.Match; M.qaPause(false); M.debugSetpiece('pk','home'); M.qaPause(true); M.qaStep(200); }")
    pg.wait_for_timeout(500)
    print('pk', pg.evaluate("() => DS.Match.pkState()"))
    pg.evaluate(CLEAN)
    pg.wait_for_timeout(300)
    pg.screenshot(path=SHOT + '/v93-live-pk-844x390.png')
    # 득점 장면
    pg.evaluate("() => DS.Match.pkAim(0.78, 0.68, 0.85)")
    pg.evaluate("() => DS.Match.qaStep(30)")
    pg.evaluate("() => DS.Match.qaPause(false)")
    pg.wait_for_timeout(420)
    pg.screenshot(path=SHOT + '/v93-live-goal-844x390.png')
    print('goal', pg.evaluate("() => ({score:[DS.Match.homeScore, DS.Match.awayScore], pop: DS.Match.v91().pop.word})"))
    pg.evaluate("() => DS.Match.qaPause(true)")
    # 승부차기 무대
    pg.evaluate("""() => { DS.Match.pkFast(1);
        DS.Match.pkShootout({ourShort:'꼬마일레븐', oppShort:'세종', kickers:[{name:'정석현',pk:8},{name:'김기범',pk:7},{name:'서시우',pk:6}], oppRate:0.7, onDone:function(o){ window.__SO=o; }}); }""")
    pg.wait_for_timeout(600)
    pg.screenshot(path=SHOT + '/v93-live-so-844x390.png')
    print('so', pg.evaluate("() => DS.Match.pkState().so"))
    print('errs', errs[:4])
    b.close()
