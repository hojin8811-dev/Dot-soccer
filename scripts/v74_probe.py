"""v74 탐침 — 로비 상성 배지/도감/스카우팅 블록 + 경기 중 상성 확인 (로컬).
사용: python3 scripts/v74_probe.py
"""
import os, sys, json, time, subprocess

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:/workspace/.cache/syslibs/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH', '')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('PORT', '8801'))
SHOT = os.path.join(REPO, 'preview/v74')
os.makedirs(SHOT, exist_ok=True)
Q = '?v=74&b=77'
errs = []


def main():
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                           cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.0)
    try:
        with sync_playwright() as pw:
            br = pw.chromium.launch(executable_path='/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome',
                                    args=['--no-sandbox', '--disable-dev-shm-usage'])
            ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                                 is_mobile=True, has_touch=True)
            pg = ctx.new_page()
            pg.on('console', lambda m: errs.append('console: ' + m.text[:200]) if m.type == 'error' else None)
            pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:200]))
            pg.on('response', lambda r: errs.append('http%d %s' % (r.status, r.url)) if r.status >= 400 else None)
            pg.goto('http://127.0.0.1:%d/%s' % (PORT, Q), wait_until='load')
            pg.wait_for_timeout(1500)
            pg.evaluate("() => localStorage.clear()")
            pg.reload(wait_until='load')
            pg.wait_for_timeout(1800)
            pg.evaluate("""() => { const G = DS.game, S = G.state(); S.tut = {done:true,step:0,runs:1}; G.save(); G.renderAll(); G.closeModal(); }""")
            pg.wait_for_timeout(400)
            pg.screenshot(path=os.path.join(SHOT, 'v74_probe_home.png'))
            info = pg.evaluate("""() => {
              const h = document.querySelector('.lb-hero'), mu = document.querySelector('.lb-mu');
              const doc = document.documentElement, main = document.getElementById('main');
              return {
                title: document.title,
                hero: h ? { h: h.clientHeight, sh: h.scrollHeight } : null,
                mu: mu ? { txt: mu.textContent.trim(), cls: mu.className } : null,
                overflowX: doc.scrollWidth - doc.clientWidth,
                mainScroll: main ? main.scrollHeight - main.clientHeight : null,
                tokenScale: (DS.Match && DS.Match.viewState) ? DS.Match.viewState().tokenScale : null
              };
            }""")
            print('HOME', json.dumps(info, ensure_ascii=False))
            pg.click('[data-act="mudex"]', force=True)
            pg.wait_for_timeout(500)
            pg.screenshot(path=os.path.join(SHOT, 'v74_probe_dex.png'))
            dex = pg.evaluate("""() => {
              const rows = document.querySelectorAll('.mu-dex-row');
              const body = document.querySelector('.mu-sheet .sheet-body');
              const first = rows[0] ? rows[0].textContent.trim() : null;
              return { rows: rows.length, first: first, bodyScroll: body ? body.scrollHeight - body.clientHeight : null };
            }""")
            print('DEX', json.dumps(dex, ensure_ascii=False))
            pg.evaluate("() => DS.game.closeModal()")
            pg.wait_for_timeout(200)
            # 스카우팅 카드
            sc = pg.evaluate("""() => { const el = document.querySelector('[data-to="home-scout"]'); if (el) { el.click(); } return !!el; }""")
            pg.wait_for_timeout(700)
            pg.screenshot(path=os.path.join(SHOT, 'v74_probe_scout.png'))
            scout = pg.evaluate("""() => {
              const b = document.querySelector('.mu-block');
              return b ? { txt: b.textContent.replace(/\\s+/g, ' ').trim().slice(0, 220), cls: b.className } : null;
            }""")
            print('SCOUT', json.dumps(scout, ensure_ascii=False), 'clicked', sc)
            # 킥오프
            pg.click('#screen-home [data-act="kickoff"]', force=True)
            pg.wait_for_timeout(2600)
            mu = pg.evaluate("() => { const m = DS.Match.matchupInfo(); return m; }")
            print('MATCH MU', json.dumps(mu, ensure_ascii=False)[:600])
            pg.screenshot(path=os.path.join(SHOT, 'v74_probe_match.png'))
            pg.wait_for_timeout(6000)
            pg.screenshot(path=os.path.join(SHOT, 'v74_probe_match2.png'))
            st = pg.evaluate("() => ({ errs: window.__DS_ERRS || [], phase: DS.Match.phase, mu: DS.Match.matchupInfo() })")
            print('STATE', json.dumps(st, ensure_ascii=False)[:700])
            print('ERRS', json.dumps(errs[:8], ensure_ascii=False))
            br.close()
    finally:
        srv.terminate()


main()
