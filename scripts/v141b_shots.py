#!/usr/bin/env python3
"""v141b 시안/검수 스크린샷 — 마이팀 전술판·터치라인 드로어 (844×390).
  python3 scripts/v141b_shots.py            # 저장소 로컬 서빙
"""
import os, sys, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9295'))
VER = os.environ.get('VER', '141&b=158')
OUT = os.environ.get('OUT', '/workspace/downloads/v141b')
os.makedirs(OUT, exist_ok=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()

BOOT = """() => { localStorage.clear();
  if (DS.I18N && DS.I18N.lang !== 'ko') { DS.I18N.setLang('ko'); }
  DS.game.defaultState();
  const S = DS.game.state();
  S.tut = { done: true, step: 0, runs: 1 };
  S.secretary.tut.done = true; S.secretary.found = true; S.secretary.mgrPick = true; S.secretary.draft = true;
  S.guide = { done: {}, open: false, hidden: true, tips: true };
  S.totals.matches = 9; S.money = 250000; S.condition = 95; S.fans = 6400;
  S.events = { pending: null, log: [] }; S.retireAsk = [];
  DS.game.admin.set(true);
  DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
  const m = document.getElementById('m-sec'); if (m) { m.classList.remove('on'); m.innerHTML = ''; }
  document.body.classList.remove('sec-open');
  const ts = document.getElementById('title-splash'); if (ts) { ts.style.display = 'none'; }
  return true; }"""

ERRS = []


def main():
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        pg = br.new_page()
        pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:300]))
        pg.on('console', lambda m: ERRS.append('console: ' + m.text[:200]) if m.type == 'error' else None)
        pg.set_viewport_size({'width': 844, 'height': 390})
        pg.goto('http://127.0.0.1:%d/index.html?v=%s&notitle=1&noopening=1' % (PORT, VER))
        pg.wait_for_timeout(1200)
        pg.evaluate("""async () => { try {
          const rs = await navigator.serviceWorker.getRegistrations();
          for (const r of rs) { await r.unregister(); }
          const ks = await caches.keys(); for (const k of ks) { await caches.delete(k); }
        } catch (e) {} return true; }""")
        pg.goto('http://127.0.0.1:%d/index.html?v=%s&notitle=1&noopening=1' % (PORT, VER))
        pg.wait_for_timeout(1500)
        pg.evaluate(BOOT)
        pg.wait_for_timeout(400)

        # ── 마이팀 전술판
        pg.evaluate("() => { DS.game.setTab('squad'); DS.mgrOwnsFormation = function () { return true; }; }")
        pg.wait_for_timeout(600)
        for f in ('4-4-2', '4-4-2W', '4-3-3D'):
            ok = pg.evaluate("""(f) => { const S = DS.game.state(); S.formation = f; DS.game.save();
              DS.game.setTab('home'); DS.game.setTab('squad'); return !!DS.FORMATIONS[f]; }""", f)
            pg.wait_for_timeout(700)
            pg.screenshot(path=os.path.join(OUT, 'squad-%s.png' % f))
            info = pg.evaluate("""() => { const p = document.getElementById('pitch-squad'); if (!p) return null;
              const pr = p.getBoundingClientRect();
              const t = [].slice.call(p.querySelectorAll('.tok')).map(function (e) {
                const r = e.getBoundingClientRect(); const nm = e.querySelector('.nm');
                const nr = nm ? nm.getBoundingClientRect() : null;
                return { n: (nm ? nm.innerText : ''), x: Math.round(r.left - pr.left), y: Math.round(r.top - pr.top),
                  nmBottom: nr ? Math.round(nr.bottom - pr.top) : null }; });
              return { w: Math.round(pr.width), h: Math.round(pr.height), toks: t }; }""")
            print(f, ok, info['w'], 'x', info['h'])
            for t in info['toks']:
                flag = 'CLIP' if (t['nmBottom'] is not None and t['nmBottom'] > info['h']) else ''
                print('   ', t['n'], t['x'], t['y'], t['nmBottom'], flag)
        # ── 터치라인 드로어 (경기 중)
        pg.evaluate("() => { DS.game.setTab('home'); }")
        pg.wait_for_timeout(400)
        pg.evaluate("""() => { const b = document.querySelector('[data-act="kickoff"]'); if (b) b.click(); }""")
        pg.wait_for_timeout(1800)
        pg.evaluate("""() => { const b = document.querySelector('[data-act="touchdrawer"]'); if (b) b.click(); }""")
        pg.wait_for_timeout(600)
        pg.screenshot(path=os.path.join(OUT, 'touchline-drawer.png'))
        tb = pg.evaluate("""() => { const d = document.getElementById('m-touch'); if (!d) return null;
          const dr = d.getBoundingClientRect();
          const out = [];
          [].slice.call(d.querySelectorAll('.mt-g')).forEach(function (g) {
            const lb = g.querySelector('.mt-lbl').innerText;
            const bs = [].slice.call(g.querySelectorAll('button')).map(function (b) {
              const r = b.getBoundingClientRect();
              return { t: b.innerText, w: Math.round(r.width), h: Math.round(r.height),
                cut: b.scrollWidth > b.clientWidth + 1 };
            });
            out.push({ lbl: lb, n: bs.length, btns: bs });
          });
          const cs = getComputedStyle(d).backgroundColor, bg = getComputedStyle(d).backgroundImage;
          return { x: Math.round(dr.left), y: Math.round(dr.top), w: Math.round(dr.width), h: Math.round(dr.height),
            bg: cs, img: bg.slice(0, 90), groups: out }; }""")
        print('drawer:', tb['w'], 'x', tb['h'], tb['bg'], tb['img'])
        for g in tb['groups']:
            print('  ', g['lbl'], g['n'], [(b['t'], b['w'], b['cut']) for b in g['btns']])
        print('ERRORS', ERRS[:6])
        br.close()


if __name__ == '__main__':
    main()
