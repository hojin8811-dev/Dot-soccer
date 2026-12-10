#!/usr/bin/env python3
"""v141e — 마이팀 가로 전술판 토큰이 흰 테두리 안에 들어오는지 측정(포메이션 5종 · 844×390).
   토큰의 '보이는 상자'(얼굴 원 + 이름표 + 포지션 배지 + ALL/CAP/★/컨디션 바)를 모두 합쳐
   전술판 흰 사각형(SQ_PADX·SQ_PADY)과 비교한다.
   python3 scripts/v141e_squad.py
"""
import os, functools, http.server, socketserver, threading, json, sys

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9363'))
VER = os.environ.get('VER', '141&b=161')
FORMS = os.environ.get('FORMS', '4-2-2-2W,4-4-2W,4-4-2D,4-3-3W,3-5-2W,4-2-3-1W').split(',')
W, H = int(os.environ.get('VW', '844')), int(os.environ.get('VH', '390'))
OUT = '/workspace/downloads/v141e'
LIVE = os.environ.get('DS_LIVE', '') == '1'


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
  const padX = cr.width * 0.040, padY = cr.height * 0.052;      /* sqBoardBG 의 흰 사각형 */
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
      badges: [...t.querySelectorAll('.tbadge, .tok-vet')].map(b => b.textContent.trim()),
      cx: (r.left + r.width / 2 - pr.left) * kx, cy: (r.top + r.height / 2 - pr.top) * ky, box };
  });
  function ov(a, b) {
    const x = Math.min(a.box.x + a.box.w, b.box.x + b.box.w) - Math.max(a.box.x, b.box.x);
    const y = Math.min(a.box.y + a.box.h, b.box.y + b.box.h) - Math.max(a.box.y, b.box.y);
    return (x > 0 && y > 0) ? Math.round(x * 10) / 10 * Math.round(y * 10) / 10 : 0;
  }
  const overlaps = [];
  for (let i = 0; i < toks.length; i++) for (let j = i + 1; j < toks.length; j++) {
    const o = ov(toks[i], toks[j]); if (o > 0) overlaps.push([toks[i].name, toks[j].name, Math.round(o)]);
  }
  const bad = toks.map(t => ({ name: t.name, pos: t.pos, badges: t.badges,
      out: { l: Math.round((inner.x0 - t.box.x) * 10) / 10, t: Math.round((inner.y0 - t.box.y) * 10) / 10,
             r: Math.round((t.box.x + t.box.w - inner.x1) * 10) / 10, b: Math.round((t.box.y + t.box.h - inner.y1) * 10) / 10 },
      box: { w: Math.round(t.box.w), h: Math.round(t.box.h) }, cx: Math.round(t.cx), cy: Math.round(t.cy) }))
    .filter(o => o.out.l > 0.2 || o.out.t > 0.2 || o.out.r > 0.2 || o.out.b > 0.2);
  return { w: Math.round(cr.width), h: Math.round(cr.height), pw: Math.round(pr.width), ph: Math.round(pr.height),
    inner: { x0: Math.round(inner.x0), y0: Math.round(inner.y0), x1: Math.round(inner.x1), y1: Math.round(inner.y1) },
    toks: toks.map(t => ({ name: t.name, pos: t.pos, badges: t.badges, cx: Math.round(t.cx), cy: Math.round(t.cy),
      box: { w: Math.round(t.box.w), h: Math.round(t.box.h) } })), bad, overlaps };
}"""

with sync_playwright() as pw:
    br = pw.chromium.launch()
    pg = br.new_page(viewport={'width': W, 'height': H})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    pg.goto(BASE + 'index.html?v=%s&notitle=1&noopening=1' % VER)
    pg.wait_for_timeout(2600)
    pg.evaluate(BOOT)
    pg.wait_for_timeout(400)
    tot_bad = tot_over = 0
    for f in FORMS:
        pg.evaluate("""(f) => { const S = DS.game.state(); S.formation = f; DS.game.save();
          DS.game.setTab('home'); DS.game.setTab('squad'); }""", f)
        pg.wait_for_timeout(750)
        m = pg.evaluate(MEASURE)
        print('\n== %s  보드 %dx%d (흰 사각형 %d,%d ~ %d,%d)  토큰 %d' % (f, m['w'], m['h'], m['inner']['x0'], m['inner']['y0'], m['inner']['x1'], m['inner']['y1'], len(m['toks'])))
        for t in m['toks']:
            print('   %-4s %-4s %-10s c=(%4d,%4d) box=%dx%d %s' % (t['pos'], t['name'], ','.join(t['badges']) or '-', t['cx'], t['cy'], t['box']['w'], t['box']['h'], ''))
        if m['bad']:
            tot_bad += len(m['bad'])
            print('   !! 테두리 밖:', json.dumps(m['bad'], ensure_ascii=False))
        if m['overlaps']:
            tot_over += len(m['overlaps'])
            print('   !! 겹침:', m['overlaps'])
        pg.screenshot(path=os.path.join(OUT, 'squad-%s-%dx%d.png' % (f, W, H)))
        pg.screenshot(path=os.path.join(OUT, 'squad-%s-board.png' % f),
                      clip={'x': pg.evaluate("() => document.getElementById('pitch-squad').getBoundingClientRect().left"),
                            'y': pg.evaluate("() => document.getElementById('pitch-squad').getBoundingClientRect().top"),
                            'width': m['pw'], 'height': m['ph']})
    print('\n== 테두리 밖 %d건 · 겹침 %d건 · 오류 %d ==' % (tot_bad, tot_over, len(errs)))
    br.close()
    sys.exit(0 if (tot_bad == 0 and tot_over == 0) else 1)
