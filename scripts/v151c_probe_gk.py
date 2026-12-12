#!/usr/bin/env python3
"""v151c GK 계측 — 창단 직후 3번째 GK 가 들어오는 경로 추적."""
import os, json, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9523'))
VER = os.environ.get('VER', '151&b=176')
OUT = os.environ.get('OUT', '/workspace/downloads/v151c')
os.makedirs(OUT, exist_ok=True)
ERRS = []


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT

GK_DUMP = """() => {
  const S = DS.game.state();
  const gk = S.squad.filter(p => p && p.pos === 'GK');
  return { n: S.squad.length, gk: gk.length, names: gk.map(p => p.name + '/' + p.id + '/' + (p.academy ? 'academy' : '') + '/' + (S.lineup.indexOf(p.id) >= 0 ? 'L' : (S.bench || []).indexOf(p.id) >= 0 ? 'B' : '-')),
           ids: S.squad.map(p => p.id).length, dupIds: (function () { const s = {}; let d = 0; S.squad.forEach(p => { if (s[p.id]) d++; s[p.id] = 1; }); return d; })(),
           totals: S.totals && S.totals.matches };
}"""


def click_sel(pg, sel):
    return pg.evaluate("""(sel) => {
      const b = document.querySelector(sel);
      if (!b || !b.getClientRects().length || b.disabled) { return 'missing'; }
      const r = b.getBoundingClientRect();
      const el = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
      if (!el || !(el === b || b.contains(el))) { return 'covered'; }
      b.click(); return 'ok'; }""", sel)


def click_text(pg, words):
    for w in words:
        ok = pg.evaluate("""(w) => {
          const els = Array.from(document.querySelectorAll('button,[data-act]'))
            .filter(b => b.getClientRects().length && !b.disabled);
          const e = els.find(b => ((b.innerText || b.textContent || '')).includes(w));
          if (!e) { return false; }
          e.click(); return true; }""", w)
        if ok:
            return w
    return None


def close_overlays(pg, n=8):
    for _ in range(n):
        st = pg.evaluate("""() => { const out = [];
          ['modal','m-sec','opening'].forEach(function (id) { const e = document.getElementById(id);
            if (e && String(e.className).indexOf('on') >= 0) { out.push(id); } return; });
          const s = document.getElementById('title-splash');
          if (s && String(s.className).indexOf('ts-gone') < 0) { out.push('splash'); }
          return out; }""")
        if not st:
            return True
        if 'opening' in st:
            pg.evaluate("() => { const b = document.getElementById('op-skip'); if (b) b.click(); }")
        elif 'm-sec' in st:
            if click_sel(pg, '[data-act="secclose"]') != 'ok':
                click_text(pg, ['닫기', '확인', '나중에'])
        elif 'modal' in st:
            click_sel(pg, '#modal [data-act="closemodal"]')
        else:
            pg.evaluate("() => { const b = document.getElementById('title-start'); if (b) b.click(); }")
        pg.wait_for_timeout(600)
    return False


def to_lobby(pg):
    pg.goto(BASE + 'index.html?v=%s' % VER, wait_until='load')
    pg.wait_for_timeout(1000)
    pg.evaluate("() => { localStorage.clear(); localStorage.setItem('dot-soccer-lang','ko'); }")
    pg.goto(BASE + 'index.html?v=%s' % VER, wait_until='load')
    pg.wait_for_timeout(2500)
    pg.evaluate("() => { const b = document.getElementById('title-start'); if (b) b.click(); }")
    pg.wait_for_timeout(1600)
    click_sel(pg, 'button[data-act="fdcountry"][data-c="KR"]')
    pg.wait_for_timeout(1400)
    click_sel(pg, 'button[data-act="fddone"]')
    pg.wait_for_timeout(2200)
    for _ in range(10):
        op = pg.evaluate("""() => { const o = document.getElementById('opening'); if (!o) { return false; }
          const s = getComputedStyle(o); return s.display !== 'none' && parseFloat(s.opacity) > 0.05; }""")
        if not op:
            break
        pg.evaluate("() => { const b = document.getElementById('op-skip'); if (b) b.click(); }")
        pg.wait_for_timeout(500)
    for _ in range(20):
        busy = pg.evaluate("""() => { const sec = document.getElementById('m-sec');
          if (sec && String(sec.className).indexOf('on') >= 0) { return true; }
          const m = document.getElementById('modal');
          if (m && String(m.className).indexOf('on') >= 0) { return true; }
          return false; }""")
        if not busy:
            return True
        adv = click_text(pg, ['이 감독님과 시작', '비서 브리핑 듣기', '브리핑', '건너뛰기', '다음', '창단 완료', '확인'])
        if not adv:
            flips = pg.evaluate("""() => { const cs = Array.from(document.querySelectorAll('button[data-act="fddflip"]')).filter(b => b.getClientRects().length && !/\\bon\\b/.test(b.className));
              let n = 0; cs.forEach(b => { b.click(); n += 1; }); return n; }""")
            if flips:
                pg.wait_for_timeout(700)
                pg.evaluate("() => { const b = document.querySelector('button[data-act=\"fddraftdone\"]'); if (b && !b.disabled) { b.click(); } }")
                pg.wait_for_timeout(1000)
        pg.wait_for_timeout(600)
    close_overlays(pg)
    return True


def main():
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--no-sandbox', '--autoplay-policy=no-user-gesture-required'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:160]))
        to_lobby(pg)
        close_overlays(pg)
        pg.wait_for_timeout(700)
        print('1 lobby           :', json.dumps(pg.evaluate(GK_DUMP), ensure_ascii=False))
        # 마이팀 화면에서 GK 로 보이는 카드 수
        click_sel(pg, '[data-act="tab"][data-tab="squad"]')
        pg.wait_for_timeout(900)
        dom = pg.evaluate("""() => {
          const out = [];
          document.querySelectorAll('.sq-token,.bench-card,.bcard,.sq-card,.pcard').forEach(e => {
            const t = (e.innerText || '').replace(/\\s+/g, ' ');
            if (/\\bGK\\b/.test(t)) { out.push(t.slice(0, 40)); }
          });
          return out; }""")
        print('2 myteam GK cards :', json.dumps(dom, ensure_ascii=False)[:500])
        print('  body has GK x', pg.evaluate("() => (document.body.innerText.match(/GK/g) || []).length"))
        # 17명으로 줄이고 새로고침 → padSquadTo18 이 GK 를 넣는가?
        cut = pg.evaluate("""() => {
          const S = DS.game.state();
          const field = S.squad.filter(p => p.pos !== 'GK');
          const victim = field[field.length - 1];
          S.squad = S.squad.filter(p => p.id !== victim.id);
          S.bench = (S.bench || []).filter(id => id !== victim.id);
          DS.game.save();
          return { removed: victim.name + '/' + victim.pos, n: S.squad.length }; }""")
        print('3 cut to 17       :', json.dumps(cut, ensure_ascii=False))
        pg.reload(wait_until='load')
        pg.wait_for_timeout(2600)
        close_overlays(pg)
        print('4 after reload 17 :', json.dumps(pg.evaluate(GK_DUMP), ensure_ascii=False))
        pg.screenshot(path=os.path.join(OUT, 'probe-pad-844x390.png'))
        print('ERRS:', ERRS[:4])
        br.close()


if __name__ == '__main__':
    main()
