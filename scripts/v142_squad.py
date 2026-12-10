#!/usr/bin/env python3
"""v142 — 마이팀 가로 전술판 '같은 줄 = 같은 x' 검수.
   포메이션 6종 × 해상도(844×390 · 740×360 · 915×412 · 1024×460)에서
     ① 같은 줄(앵커 깊이 data-u 가 같은 선수) 토큰 중심 x 편차(px)
     ② 위/아래 대칭 쌍의 중앙선 거리 차
     ③ 토큰 겹침 ④ 흰 테두리 밖
   를 잰다.  python3 scripts/v142_squad.py
"""
import os, functools, http.server, socketserver, threading, json, sys

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9381'))
VER = os.environ.get('VER', '142&b=162')
FORMS = os.environ.get('FORMS', '4-2-2-2W,4-4-2W,4-4-2D,4-3-3W,3-5-2W,4-2-3-1W').split(',')
SIZES = [tuple(int(x) for x in s.split('x')) for s in os.environ.get('SIZES', '844x390,740x360,915x412,1024x460').split(',')]
OUT = os.environ.get('OUT', '/workspace/downloads/v142')
os.makedirs(OUT, exist_ok=True)
LIVE = os.environ.get('DS_LIVE', '') == '1'
SHOTS = os.environ.get('SHOTS', '1') == '1'


class Hd(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(Hd, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
BOOT = open(os.path.join(REPO, 'scripts', 'v141e_check.py'), encoding='utf-8').read().split('BOOT = """')[1].split('"""')[0]

MEASURE = """() => {
  const p = document.getElementById('pitch-squad');
  const pr = p.getBoundingClientRect();
  const cv = document.getElementById('pitch-bg');
  const cr = cv.getBoundingClientRect();
  const padX = cr.width * 0.040, padY = cr.height * 0.052;
  const inner = { x0: padX, y0: padY, x1: cr.width - padX, y1: cr.height - padY };
  const kx = cr.width / pr.width, ky = cr.height / pr.height;
  const toks = [...p.querySelectorAll('.tok')].map(t => {
    const r = t.getBoundingClientRect();
    let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    [...t.querySelectorAll('*')].forEach(k => {
      const b = k.getBoundingClientRect();
      if (!b.width || !b.height) return;
      x0 = Math.min(x0, b.left); y0 = Math.min(y0, b.top);
      x1 = Math.max(x1, b.right); y1 = Math.max(y1, b.bottom);
    });
    const box = { x: (x0 - pr.left) * kx, y: (y0 - pr.top) * ky, w: (x1 - x0) * kx, h: (y1 - y0) * ky };
    return { name: (t.querySelector('.nm') || {}).textContent || '', pos: (t.querySelector('.rl') || {}).textContent || '',
      u: Number(t.getAttribute('data-u')), v: Number(t.getAttribute('data-v')),
      scale: Number(String(t.style.transform).replace(/.*scale\\(([-\\d.]+)\\).*/, '$1')) || 1,
      cx: (r.left + r.width / 2 - pr.left) * kx, cy: (r.top + r.height / 2 - pr.top) * ky, box };
  });
  function ov(a, b) {
    const x = Math.min(a.box.x + a.box.w, b.box.x + b.box.w) - Math.max(a.box.x, b.box.x);
    const y = Math.min(a.box.y + a.box.h, b.box.y + b.box.h) - Math.max(a.box.y, b.box.y);
    return (x > 0 && y > 0) ? x * y : 0;
  }
  const overlaps = [];
  for (let i = 0; i < toks.length; i++) for (let j = i + 1; j < toks.length; j++) {
    const o = ov(toks[i], toks[j]); if (o > 6) overlaps.push([toks[i].name, toks[j].name, Math.round(o)]);
  }
  /* 같은 줄 = data-u 가 같은 선수 */
  const rows = {};
  toks.forEach(t => { const k = t.u.toFixed(3); (rows[k] = rows[k] || []).push(t); });
  const rowInfo = Object.keys(rows).map(k => {
    const list = rows[k].slice().sort((a, b) => a.cy - b.cy);
    const xs = list.map(t => t.cx);
    return { u: Number(k), n: list.length, dev: Math.round((Math.max(...xs) - Math.min(...xs)) * 10) / 10,
      pos: list.map(t => t.pos), names: list.map(t => t.name), cx: xs.map(x => Math.round(x)),
      cy: list.map(t => Math.round(t.cy)), scale: list.map(t => Math.round(t.scale * 100) / 100) };
  });
  const bad = toks.map(t => ({ name: t.name, pos: t.pos,
      out: { l: Math.round((inner.x0 - t.box.x) * 10) / 10, t: Math.round((inner.y0 - t.box.y) * 10) / 10,
             r: Math.round((t.box.x + t.box.w - inner.x1) * 10) / 10, b: Math.round((t.box.y + t.box.h - inner.y1) * 10) / 10 } }))
    .filter(o => o.out.l > 0.2 || o.out.t > 0.2 || o.out.r > 0.2 || o.out.b > 0.2);
  const mid = (inner.y0 + inner.y1) / 2;
  const sym = [];   /* 대칭 쌍 — data-v 가 1-v 인 두 선수의 중앙선 거리 차 */
  for (let i = 0; i < toks.length; i++) for (let j = i + 1; j < toks.length; j++) {
    if (Math.abs(toks[i].u - toks[j].u) > 0.002) continue;
    if (Math.abs((toks[i].v + toks[j].v) - 1) > 0.02) continue;
    sym.push({ pair: [toks[i].pos, toks[j].pos], d: Math.round(Math.abs(Math.abs(mid - toks[i].cy) - Math.abs(toks[j].cy - mid)) * 10) / 10 });
  }
  return { w: Math.round(cr.width), h: Math.round(cr.height), n: toks.length,
    devMax: rowInfo.reduce((m, r) => Math.max(m, r.dev), 0), rows: rowInfo,
    overlaps, bad, sym, dbg: (DS.game && DS.game.v142squad) || null };
}"""

with sync_playwright() as pw:
    br = pw.chromium.launch()
    fails = []
    for (W, H) in SIZES:
        pg = br.new_page(viewport={'width': W, 'height': H})
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        pg.goto(BASE + 'index.html?v=%s&notitle=1&noopening=1&lang=ko' % VER)
        pg.wait_for_timeout(2600)
        pg.evaluate(BOOT)
        pg.wait_for_timeout(400)
        for f in FORMS:
            pg.evaluate("""(f) => { const S = DS.game.state(); S.formation = f; DS.game.save();
              DS.game.setTab('home'); DS.game.setTab('squad'); }""", f)
            pg.wait_for_timeout(800)
            m = pg.evaluate(MEASURE)
            devs = ['%s:%s(n%d)' % (r['pos'], r['dev'], r['n']) for r in m['rows'] if r['dev'] > 0.6]
            print('%-9s %dx%d  토큰%2d  줄x편차 최대 %4.1f  겹침 %d  테두리밖 %d  대칭오차 %s  %s' % (
                f, W, H, m['n'], m['devMax'], len(m['overlaps']), len(m['bad']),
                max([s['d'] for s in m['sym']] or [0]), ('줄어긋남 ' + ','.join(devs)) if devs else ''))
            if m['overlaps']:
                print('     겹침:', m['overlaps'][:4])
            if m['bad']:
                print('     밖:', json.dumps(m['bad'][:3], ensure_ascii=False))
            if m['devMax'] > 0.6 or m['overlaps'] or m['bad']:
                fails.append((f, W, H, m['devMax'], len(m['overlaps']), len(m['bad'])))
            if SHOTS and (W, H) in ((844, 390), (740, 360)):
                pg.screenshot(path=os.path.join(OUT, 'squad-%s-%dx%d.png' % (f, W, H)))
                box = pg.evaluate("() => { const r = document.getElementById('pitch-squad').getBoundingClientRect(); return {x: r.left, y: r.top, width: r.width, height: r.height}; }")
                pg.screenshot(path=os.path.join(OUT, 'squad-%s-%dx%d-board.png' % (f, W, H)), clip=box)
        print('  오류', errs[:3])
        pg.close()
    br.close()
    print('\n== FAIL %d ==' % len(fails), fails[:8])
    sys.exit(0 if not fails else 1)
