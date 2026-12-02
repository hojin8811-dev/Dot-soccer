import json, os, subprocess, sys, time
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:/workspace/.cache/syslibs/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH',''))
from playwright.sync_api import sync_playwright
ROOT = os.environ.get('ROOT','/workspace/ds-v71')
PORT = int(os.environ.get('PORT','8931'))
B,BB = os.environ.get('BUILD','71'), os.environ.get('BUST','74')
CHROME='/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome'
OUT = os.path.join(ROOT, os.environ.get('OUT','preview/v71')); os.makedirs(OUT, exist_ok=True)
src = open(os.path.join(ROOT,'scripts','v70_check.py')).read()
BUILD_JS = src.split('BUILD_JS = r"""')[1].split('"""')[0]
SEED_JS  = src.split('SEED_JS = r"""')[1].split('"""')[0]
srv = subprocess.Popen([sys.executable,'-m','http.server',str(PORT),'--bind','127.0.0.1'],cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
time.sleep(1.0)
HIDE = """() => { try { DS.game.closeModal(); } catch (e) {}
  ['m-overlay','m-cutin','m-wcut','m-banner','m-tip'].forEach(function (id) {
    const e = document.getElementById(id); if (e) { e.style.display = 'none'; } }); }"""
try:
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=CHROME)
        ctx = br.new_context(viewport={'width':844,'height':390}, device_scale_factor=2, has_touch=True)
        pg = ctx.new_page(); errs=[]
        pg.on('pageerror', lambda e: errs.append('pageerror:'+str(e)))
        pg.on('console', lambda m: errs.append('console:'+m.text) if m.type=='error' else None)
        pg.goto(f'http://127.0.0.1:{PORT}/index.html?v={B}&b={BB}', wait_until='networkidle')
        time.sleep(1.0)
        pg.evaluate("""() => { localStorage.clear(); DS.game.defaultState();
          const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 }; DS.game.save(); DS.game.renderAll(); }""")
        pg.click('#screen-home [data-act="kickoff"]')
        pg.wait_for_timeout(1600)
        pg.evaluate(BUILD_JS, {'hform':'4-4-2','htac':'balanced','aform':'4-4-2','atac':'balanced','hovr':62,'aovr':62})
        pg.evaluate(SEED_JS, 4242)
        pg.evaluate("() => { const M=DS.Match; if(M.running) M.stop(); M.start(Object.assign({}, window.__B)); M.speed=2; if(M.qaV69) M.qaV69(1); }")
        pg.evaluate(HIDE)
        # 1) 말풍선 — 긴 기술명 + 중복 방지
        pg.evaluate("() => { DS.Match.qaPause(true); DS.Match.debugBubble('↔ 사이드 전환!'); }")
        time.sleep(0.5)
        pg.screenshot(path=f'{OUT}/v71-bubble-long-844x390.png')
        # 2) 공중볼 그림자 분리
        pg.evaluate("() => { DS.Match.debugBallAir(26); }")
        time.sleep(0.4)
        pg.screenshot(path=f'{OUT}/v71-ball-air-844x390.png')
        pg.evaluate("() => { DS.Match.debugBallAir(0); }")
        # 3) 드리블 — 발 앞 공 (연속 3프레임)
        pg.evaluate("() => DS.Match.debugDribble('home')")
        for k in range(3):
            pg.evaluate("() => { for (let i=0;i<18;i++) DS.Match.qaStep(1); }")
            time.sleep(0.2)
            pg.screenshot(path=f'{OUT}/v71-dribble-f{k+1}-844x390.png')
            print('drib', k + 1, json.dumps(pg.evaluate("() => DS.Match.qaCarrierScreen()"), ensure_ascii=False))
        # 4) 박스 수비 — 상대가 우리 박스로
        pg.evaluate("() => { DS.Match.debugDribble('away', 106); for (let i=0;i<55;i++) DS.Match.qaStep(1); }")
        time.sleep(0.2)
        pg.screenshot(path=f'{OUT}/v71-box-def-844x390.png')
        print('def', json.dumps(pg.evaluate("() => { const v=DS.Match.v71(); return {own:v.ownBox.home, block:v.box.boxBlock.home, gk:v.gk.home}; }"), ensure_ascii=False))
        # 5) 박스 공격 — 우리가 상대 박스로 (문전 쇄도)
        pg.evaluate("() => { DS.Match.debugDribble('home', 32); for (let i=0;i<45;i++) DS.Match.qaStep(1); }")
        time.sleep(0.2)
        pg.screenshot(path=f'{OUT}/v71-box-atk-844x390.png')
        print('atk', json.dumps(pg.evaluate("() => { const v=DS.Match.v71(); return {atk:v.atkBox, rush:v.box.boxRush, slots:DS.Match.qaBox().slots}; }"), ensure_ascii=False))
        print('errs', errs[:5])
        br.close()
finally:
    srv.terminate()
