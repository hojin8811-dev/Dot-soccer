#!/usr/bin/env python3
"""v140c 검수·캡처 — 비서 5포즈 순환 + 흰 공백 0 + 844×390 라이브 화면.

  python3 scripts/v140c_shots.py            # 로컬
  DS_LIVE=1 python3 scripts/v140c_shots.py  # 라이브(GitHub Pages)
"""
import os, functools, http.server, socketserver, threading, json

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9166'))
LIVE = os.environ.get('DS_LIVE') == '1'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
OUT = os.environ.get('DS_OUT', '/workspace/downloads/v140c')
TAG = 'live' if LIVE else 'local'
os.makedirs(OUT, exist_ok=True)


def serve():
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=REPO)
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(('127.0.0.1', PORT), h)
    srv.RequestHandlerClass.log_message = lambda *a, **k: None
    threading.Thread(target=srv.serve_forever, daemon=True).start()


SEED = """() => {
  var S = DS.game.state(); S.money = 5000;
  var x = DS.game.secretary.state(); if (x.tut) x.tut.done = true;
  x.found = true; x.mgrPick = true; x.draft = true;
  if (S.totals && !(S.totals.matches > 0)) S.totals.matches = 1;
  S.lastReport = { roundLabel: '12라운드', homeScore: 2, awayScore: 0, awayName: '항구 유나이티드',
    goals: [{ min: 37, who: '차도훈' }], possession: [55, 45], xg: [1.6, 0.8], shots: [13, 7],
    mvp: { name: '차도훈' }, mvpRating: 8.4 };
  S.lastResult = { homeName: '꼬마일레븐 FC', awayName: '항구 유나이티드', gf: 2, ga: 0, mvp: '차도훈', mvpRating: 8.4, reward: 2400 };
  DS.game.save(); DS.game.renderAll();
}"""

CLOSE = "() => { var o = document.getElementById('m-sec'); if (o) { o.className = ''; o.innerHTML = ''; } var m=document.getElementById('modal'); if(m){m.classList.remove('on'); m.innerHTML='';} }"

# 화면에 선 전신 컷을 실제로 <img> 로 읽어 크기·투명도까지 확인
PROBE = """(src) => new Promise(function (res) {
  var im = new Image();
  im.onload = function () {
    var c = document.createElement('canvas'); c.width = im.naturalWidth; c.height = im.naturalHeight;
    var g = c.getContext('2d'); g.drawImage(im, 0, 0);
    var d = g.getImageData(0, 0, c.width, c.height).data, n = c.width * c.height, t = 0, w = 0;
    for (var i = 0; i < d.length; i += 4) {
      if (d[i + 3] === 0) t++;
      else if (d[i] >= 248 && d[i + 1] >= 248 && d[i + 2] >= 248) w++;
    }
    res({ ok: true, w: c.width, h: c.height, transparent: t, white: w, whitePct: +(w / n * 100).toFixed(2) });
  };
  im.onerror = function () { res({ ok: false }); };
  im.src = src;
})"""


def main():
    if not LIVE:
        serve()
    files = json.load(open(os.path.join(REPO, 'v140c_work', 'files.json')))
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(viewport={'width': 844, 'height': 390}, locale='ko-KR')
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        pg.on('console', lambda m: errs.append('console:' + m.text[:160]) if m.type == 'error' else None)
        pg.goto(BASE + '?v=140&b=156&notitle=1&noopening=1', wait_until='load')
        pg.wait_for_timeout(1800)
        print('title =', pg.title()[:80])
        # ── 60장 로드 확인
        bad = []
        for f in files:
            r = pg.evaluate(PROBE, ('https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT) + f)
            if not r['ok'] or r['w'] < 200:
                bad.append((f, r))
            print('%-30s %s' % (f, r))
        print('이미지 실패', len(bad), bad[:4])
        pg.evaluate(SEED)
        pg.wait_for_timeout(500)
        # ── 비서 12명 × 5포즈 순환 확인 + 대표 캡처 4장
        pick = ['sec_haneul', 'sec_yunseul', 'sec_harin', 'sec_segyeong', 'sec_chaerin', 'sec_somi']
        seen = {}
        for i, sid in enumerate(pick):
            pg.evaluate(CLOSE)
            got = pg.evaluate("""(id) => { var x = DS.game.secretary.state();
                if (x.unlocked.indexOf(id) < 0) { x.unlocked.push(id); }
                x.id = id; DS.game.save(); return DS.game.secretary.cur().id; }""", sid)
            print('  pick ->', sid, got)
            seq = []
            for k in range(5):
                pg.evaluate(CLOSE)
                pg.wait_for_timeout(120)
                opened = pg.evaluate("() => { try { return DS.game.secretary.brief(); } catch (e) { return 'ERR ' + e.message; } }")
                pg.wait_for_timeout(420)
                src = pg.evaluate("() => { var i = document.querySelector('#m-sec .sec-cast'); return i ? i.getAttribute('src') : ''; }")
                seq.append(src.split('/')[-1])
                if k in (0, 3) and i < 2:
                    pg.screenshot(path=os.path.join(OUT, 'v140c-%s-%d-%s-pose%d-844x390.png' % (TAG, i + 1, sid, k)))
                if i == 3 and k == 4:
                    pg.screenshot(path=os.path.join(OUT, 'v140c-%s-4-sergeyong-pose4-844x390.png' % TAG))
            seen[sid] = seq
            print(sid, '->', seq)
        # ── 로비·클럽 화면 캡처
        pg.evaluate(CLOSE)
        pg.evaluate("() => { var e = document.querySelector('[data-act=\\\"tab\\\"][data-tab=\\\"club\\\"]'); if (e) e.click(); }")
        pg.wait_for_timeout(700)
        pg.screenshot(path=os.path.join(OUT, 'v140c-%s-5-club-844x390.png' % TAG))
        print('errors', len(errs), errs[:6])
        json.dump({'seen': seen, 'errors': errs, 'bad': bad}, open(os.path.join(REPO, 'v140c_work', 'shots_%s.json' % TAG), 'w'), ensure_ascii=False, indent=1)
        b.close()


if __name__ == '__main__':
    main()
