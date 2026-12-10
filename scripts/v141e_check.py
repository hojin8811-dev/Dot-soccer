#!/usr/bin/env python3
"""v141e 검수 — 기본(평면) 뷰 투영을 배경 사진 실측에 정합한 결과를 숫자·캡처로 확인.
  ① 사진 앵커(터치라인·좌우 골문 중앙·센터서클·센터라인)와 scr() 오차 ≤3px
  ② 골키퍼가 사진 골문 앞(골대 밑동 중앙)에 서는지 — 화면 거리·골문 폭 안
  ③ 터치라인 안쪽 클램프(위/아래) ④ 골 순간 철렁임·공이 사진 그물로
  ⑤ 가로 전술판 5종 회귀 ⑥ 사선 뷰 회귀 ⑦ 콘솔 오류 0

  python3 scripts/v141e_check.py            # 로컬
  DS_LIVE=1 python3 scripts/v141e_check.py  # 라이브
"""
import os, sys, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9355'))
VER = os.environ.get('VER', '141&b=161')
LIVE = os.environ.get('DS_LIVE', '') == '1'
OUT = '/workspace/downloads/v141e'
os.makedirs(OUT, exist_ok=True)
RES, ERRS = [], []


def ck(ok, name, detail=''):
    RES.append((name, bool(ok), str(detail)))
    print(('PASS ' if ok else 'FAIL ') + name + ('  [' + str(detail)[:320] + ']' if detail != '' else ''), flush=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


BASE = 'https://hojin8811-dev.github.io/Dot-soccer/'
if not LIVE:
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    BASE = 'http://127.0.0.1:%d/' % PORT

BOOT = """() => { localStorage.clear();
  DS.game.defaultState();
  const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 };
  S.secretary.tut.done = true; S.secretary.found = true; S.secretary.mgrPick = true; S.secretary.draft = true;
  S.guide = { done: {}, open: false, hidden: true, tips: true };
  S.totals.matches = 9; S.money = 250000; S.condition = 95; S.fans = 6400;
  S.events = { pending: null, log: [] }; S.retireAsk = []; S.openLegend = { got: 1, seen: 1 };
  DS.game.admin.set(true); DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
  const sec = document.getElementById('m-sec'); if (sec) { sec.classList.remove('on'); sec.innerHTML = ''; }
  const ts = document.getElementById('title-splash'); if (ts) { ts.style.display = 'none'; }
  document.body.classList.remove('sec-open');
  if (DS.I18N && DS.I18N.setLang) { DS.I18N.setLang('ko'); }
  DS.mgrFormationOf = function (m, f) { return f; }; DS.mgrOwnsFormation = function () { return true; };
  return true; }"""

# 사진 원본 px 앵커 → 캔버스 px 로 환산해 scr() 과 대조
ANCHORS = """() => {
  const M = DS.Match, v = M.v141d();
  const sc = v.img.sc, dx = v.img.dx, dy = v.img.dy;
  const cv = (ix, iy) => ({ x: dx + ix * sc, y: dy + iy * sc });
  const f = (k, wx, wy) => { const p = M.qaScr(wx, wy); return { k, x: p.x, y: p.y }; };
  const gL = v.goal.away, gR = v.goal.home;
  return {
    w: v.w, h: v.h, iso: v.iso, img: v.img,
    goalL_mid: { x: (gL.A[0] + gL.B[0]) / 2, y: (gL.A[1] + gL.B[1]) / 2 },
    goalR_mid: { x: (gR.A[0] + gR.B[0]) / 2, y: (gR.A[1] + gR.B[1]) / 2 },
    goalL: gL, goalR: gR,
    far: cv(0, 174), near: cv(0, 466),
    spot: cv(480, 262.5), centerLine: cv(479.5, 262.5),
    farCornerL: cv(153.8, 174), farCornerR: cv(804.3, 174),
    scr: {
      goalL: f('goalL', 50, 154), goalR: f('goalR', 50, 0),
      gkL: f('gkL', 50, 2), gkR: f('gkR', 50, 152),
      spot: f('spot', 50, 77), farL: f('farL', 0, 0), farR: f('farR', 0, 154),
      nearL: f('nearL', 100, 0), nearR: f('nearR', 100, 154),
      midL: f('midL', 0, 77), midR: f('midR', 100, 77),
      cornerFL: f('cFL', 0, 154), cornerFR: f('cFR', 0, 0)
    },
    pad: v.pad, lim: v.lim, net: v.flatNetDraws
  };
}"""

LANE_PROBE = """() => { const info = DS.Match.probe(); const v = DS.Match.v141d();
  const nearY = 466 * v.img.sc + v.img.dy, farY = 174 * v.img.sc + v.img.dy;
  const all = info.home.concat(info.away);
  let worstBot = -1e9, worstTop = -1e9, whoBow = '', whoTop = '', maxXplay = 0, minXplay = 100;
  all.forEach(r => { if (r.gk) return; if (info.phase !== 'play') { return; }
    maxXplay = Math.max(maxXplay, r.x); minXplay = Math.min(minXplay, r.x);
    const bot = r.screen.y + r.tokenR - nearY, top = farY - (r.screen.y - r.tokenR);
    if (bot > worstBot) { worstBot = bot; whoBow = r.name + '@x' + r.x + ' y' + r.screen.y + ' r' + r.tokenR; }
    if (top > worstTop) { worstTop = top; whoTop = r.name + '@x' + r.x; } });
  return { phase: info.phase, maxXplay, minXplay, nearY: Math.round(nearY * 10) / 10, farY: Math.round(farY * 10) / 10,
    worstBot: Math.round(worstBot * 100) / 100, worstTop: Math.round(worstTop * 100) / 100, whoBow, whoTop, lim: v.lim }; }"""

GK_PROBE = """() => { const info = DS.Match.probe(); const v = DS.Match.v141d();
  /* home 팀 GK 는 왼쪽 골문(goal.away) · away 팀 GK 는 오른쪽 골문(goal.home) 을 지킨다 */
  const pairs = [['home', info.home, v.goal.away], ['away', info.away, v.goal.home]];
  const out = [];
  pairs.forEach(([side, list, g]) => {
    const gk = list.find(r => r.gk); if (!gk) { return; }
    const ax = g.B[0], ay = g.B[1], bx = g.A[0], by = g.A[1];
    const dx = bx - ax, dy = by - ay, L2 = dx * dx + dy * dy;
    const t = ((gk.screen.x - ax) * dx + (gk.screen.y - ay) * dy) / L2;
    const px = ax + dx * t, py = ay + dy * t;
    const d = Math.hypot(gk.screen.x - px, gk.screen.y - py);
    out.push({ side, x: gk.x, y: gk.y, sx: gk.screen.x, sy: gk.screen.y,
      t: Math.round(t * 1000) / 1000, d: Math.round(d * 10) / 10, offLine: gk.y,
      mouthMid: [Math.round((ax + bx) / 2 * 10) / 10, Math.round((ay + by) / 2 * 10) / 10] });
  });
  return out; }"""

SQUAD_MEASURE = """() => {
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
    [...t.querySelectorAll('*')].forEach(k => { const b = k.getBoundingClientRect();
      if (!b.width || !b.height) return;
      x0 = Math.min(x0, b.left); y0 = Math.min(y0, b.top); x1 = Math.max(x1, b.right); y1 = Math.max(y1, b.bottom); });
    const box = { x: (x0 - pr.left) * kx, y: (y0 - pr.top) * ky, w: (x1 - x0) * kx, h: (y1 - y0) * ky };
    return { name: (t.querySelector('.nm') || {}).textContent || '', pos: (t.querySelector('.rl') || {}).textContent || '',
      badges: [...t.querySelectorAll('.tbadge, .tok-vet')].map(b => b.textContent.trim()),
      cx: (r.left + r.width / 2 - pr.left) * kx, cy: (r.top + r.height / 2 - pr.top) * ky, box };
  });
  function ov(a, b) {
    const x = Math.min(a.box.x + a.box.w, b.box.x + b.box.w) - Math.max(a.box.x, b.box.x);
    const y = Math.min(a.box.y + a.box.h, b.box.y + b.box.h) - Math.max(a.box.y, b.box.y);
    return (x > 0 && y > 0) ? x * y : 0;
  }
  const overlaps = [];
  for (let i = 0; i < toks.length; i++) for (let j = i + 1; j < toks.length; j++) {
    const o = ov(toks[i], toks[j]); if (o > 0) overlaps.push([toks[i].name, toks[j].name, Math.round(o)]);
  }
  const bad = toks.filter(t => t.box.x < inner.x0 - 0.2 || t.box.y < inner.y0 - 0.2 ||
      t.box.x + t.box.w > inner.x1 + 0.2 || t.box.y + t.box.h > inner.y1 + 0.2)
    .map(t => ({ name: t.name, pos: t.pos, badges: t.badges,
      out: { l: Math.round((inner.x0 - t.box.x) * 10) / 10, t: Math.round((inner.y0 - t.box.y) * 10) / 10,
             r: Math.round((t.box.x + t.box.w - inner.x1) * 10) / 10, b: Math.round((t.box.y + t.box.h - inner.y1) * 10) / 10 } }));
  const gk = toks.filter(t => /GK/.test(t.pos)), fw = toks.filter(t => /ST|CF|LWF|RWF/.test(t.pos));
  return { w: Math.round(cr.width), h: Math.round(cr.height), n: toks.length, overlaps, bad,
    badgeN: toks.filter(t => t.badges.length).length,
    gkX: gk.length ? Math.round(gk[0].cx) : null, minX: Math.round(Math.min(...toks.map(t => t.cx))),
    fwX: fw.length ? Math.max(...fw.map(t => t.cx)) : null, maxX: Math.round(Math.max(...toks.map(t => t.cx))) };
}"""

# ── 창단 첫 감독 모달 문구 (한국어 · 영어) — <b> 하이라이트 유지
MGR_TITLE = """() => { const el = document.querySelector('#m-sec .st-title');
  return el ? { text: el.textContent.replace(/\\s+/g, ' ').trim(), bold: (el.querySelector('b') || {}).textContent || '',
    html: el.innerHTML } : null; }"""

# ── 오픈 선물: 닫기 자동 지급
GIFT_STATE = """() => { const S = DS.game.state();
  return { got: !!(S.openLegend && S.openLegend.got), name: (S.openLegend && S.openLegend.name) || '',
    pic: (S.openLegend && S.openLegend.pic) || 0, pos: (S.openLegend && S.openLegend.pos) || '',
    squad: S.squad.length, legends: S.squad.filter(p => p.openLegend).length,
    open: DS.V135.canShow(), sheet: DS.V135.sheetOpen(),
    toast: (document.getElementById('toast') || {}).textContent || '' }; }"""


with sync_playwright() as pw:
    br = pw.chromium.launch()
    pg = br.new_page(viewport={'width': 844, 'height': 390})
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:240]))
    pg.on('console', lambda m: ERRS.append('console: ' + m.text[:200]) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
    pg.goto(BASE + 'index.html?v=%s&notitle=1&noopening=1' % VER)
    pg.wait_for_timeout(2600)
    pg.evaluate(BOOT)
    pg.wait_for_timeout(400)

    ver = pg.evaluate("""() => { const s = [...document.querySelectorAll('script[src*="match.js"]')].map(e => e.getAttribute('src'))[0];
      return { src: s, man: document.querySelector('link[rel=manifest]').getAttribute('href') }; }""")
    ck('b=161' in ver['src'] and 'b=161' in ver['man'], 'ver: ?v=141&b=161', str(ver))

    # ── 가로 전술판 6종 — 토큰+ALL/CAP/★ 배지+이름표가 모두 흰 테두리 안
    for f in ('4-2-2-2W', '4-4-2W', '4-4-2D', '4-3-3W', '3-5-2W', '4-2-3-1W'):
        pg.evaluate("""(f) => { const S = DS.game.state(); S.formation = f; DS.game.save();
          DS.game.setTab('home'); DS.game.setTab('squad'); }""", f)
        pg.wait_for_timeout(650)
        m = pg.evaluate(SQUAD_MEASURE)
        ck(len(m['bad']) == 0, '⑤ squad %s 토큰·배지·이름표 테두리 안' % f,
           '%dx%d n=%d 배지단 토큰 %d 밖=%s' % (m['w'], m['h'], m['n'], m['badgeN'], m['bad'][:2]))
        ck(len(m['overlaps']) == 0, '⑤ squad %s 토큰 겹침 0' % f, str(m['overlaps'][:2]))
        ck(m['w'] > m['h'] * 2 and m['gkX'] is not None and m['gkX'] <= m['minX'] + 2,
           '⑤ squad %s 가로판(GK 최좌)' % f, 'gkX=%s minX=%s fwX=%s' % (m['gkX'], m['minX'], m['fwX']))
        pg.screenshot(path=os.path.join(OUT, 'squad-%s-844x390.png' % f))

    # ── 평면 경기 시작
    pg.evaluate("""() => { const S = DS.game.state(); S.formation = '4-4-2W'; DS.game.save();
      DS.game.setTab('home'); const b = document.querySelector('[data-act="kickoff"]'); if (b) b.click(); }""")
    pg.wait_for_timeout(2400)
    pg.evaluate("() => { DS.Match.setIso(false); DS.Match.setView('full'); }")
    pg.wait_for_timeout(900)
    pg.evaluate("() => DS.Match.pause()")
    a = pg.evaluate(ANCHORS)
    ck(a['iso'] is False, 'flat: 기본(평면) 뷰', str(a['img']))
    S = a['scr']
    d = lambda p, q: round(((p['x'] - q['x']) ** 2 + (p['y'] - q['y']) ** 2) ** 0.5, 2)
    ck(abs(S['farL']['y'] - a['far']['y']) <= 1.0 and abs(S['farR']['y'] - a['far']['y']) <= 1.0,
       '①-1 위 터치라인 = 사진 174px', 'far y=%.1f(사진 %.1f)' % (S['farL']['y'], a['far']['y']))
    ck(abs(S['nearL']['y'] - a['near']['y']) <= 1.0 and abs(S['nearR']['y'] - a['near']['y']) <= 1.0,
       '①-2 아래 터치라인 = 사진 466px', 'near y=%.1f(사진 %.1f)' % (S['nearL']['y'], a['near']['y']))
    ck(d(S['goalR'], a['goalR_mid']) <= 3.5, '①-3 오른쪽 골문 중앙 = 사진 골대',
       'scr=(%.1f,%.1f) 사진=(%.1f,%.1f) d=%.2f' % (S['goalR']['x'], S['goalR']['y'],
         a['goalR_mid']['x'], a['goalR_mid']['y'], d(S['goalR'], a['goalR_mid'])))
    ck(d(S['goalL'], a['goalL_mid']) <= 3.5, '①-4 왼쪽 골문 중앙 = 사진 골대', 'd=%.2f' % d(S['goalL'], a['goalL_mid']))
    ck(d(S['spot'], a['spot']) <= 3.0, '①-5 킥오프 스팟 = 사진 센터서클 중심', 'scr=(%.1f,%.1f) 사진=(%.1f,%.1f)' % (
        S['spot']['x'], S['spot']['y'], a['spot']['x'], a['spot']['y']))
    ck(abs(S['midL']['x'] - a['centerLine']['x']) <= 3.0 and abs(S['midR']['x'] - a['centerLine']['x']) <= 3.0,
       '①-6 센터라인 = 사진 x=479.5', 'midL=%.1f midR=%.1f 사진=%.1f' % (S['midL']['x'], S['midR']['x'], a['centerLine']['x']))
    ck(d(S['cornerFL'], a['farCornerL']) <= 3.0 and d(S['cornerFR'], a['farCornerR']) <= 3.0,
       '①-7 먼 쪽 코너 = 사진 골라인 끝', 'L d=%.2f R d=%.2f' % (d(S['cornerFL'], a['farCornerL']), d(S['cornerFR'], a['farCornerR'])))

    # ── GK
    gks = pg.evaluate(GK_PROBE)
    for g in gks:
        ck(-0.45 <= g['t'] <= 1.45 and 0 <= g['d'] <= 16, '② GK %s 사진 골문 앞(골라인에서 %.1f유닛)' % (g['side'], g['offLine']),
           'GK화면=(%d,%d) 골문위치 t=%.2f 골라인에서 %.1fpx' % (g['sx'], g['sy'], g['t'], g['d']))
    # GK 존(골라인 2~6유닛 앞)이 사진 골문 '높이'에 놓이는지 — 투영 자체 확인(AI 이동과 무관)
    for side, wy, sgn in (('home', 150.0, 1), ('away', 4.0, -1)):
        q = pg.evaluate("""(a) => { const p = DS.Match.qaScr(a.x, a.y); const v = DS.Match.v141d();
          const g = a.side === 'home' ? v.goal.away : v.goal.home;
          const mx = (g.A[0] + g.B[0]) / 2, my = (g.A[1] + g.B[1]) / 2;
          return { x: Math.round(p.x * 10) / 10, y: Math.round(p.y * 10) / 10,
            dx: Math.round((p.x - mx) * 10) / 10, dy: Math.round((p.y - my) * 10) / 10 }; }""",
                       {'x': 50, 'y': wy, 'side': side})
        ck(abs(q['dy']) <= 3.0 and 5 <= sgn * q['dx'] <= 24, '② GK 존(%s) 이 사진 골문 높이·앞' % side,
           'scr(50,%.0f)=(%.1f,%.1f) 골문중앙 대비 dx=%.1f dy=%.1f' % (wy, q['x'], q['y'], q['dx'], q['dy']))
    pg.evaluate("() => DS.Match.resume()")
    ck(len(gks) == 2, '② GK 2명 모두 확인', '%d명' % len(gks))

    # ── 풀뷰 캡처(카메라 고정) — 골대·센터 정합 육안 확인용
    box = pg.evaluate("""() => { const c = document.getElementById('m-pitch'); const r = c.getBoundingClientRect();
      return { x: r.left, y: r.top, w: r.width, h: r.height }; }""")
    pg.evaluate("(a) => DS.Match.qaCam(a.w / 2, a.h / 2, 1)", {'w': a['w'], 'h': a['h']})
    pg.wait_for_timeout(250)
    pg.screenshot(path=os.path.join(OUT, 'full-844x390.png'))
    for nm, pt in (('goalL', a['goalL_mid']), ('goalR', a['goalR_mid']), ('spot', a['spot'])):
        w, h = (78, 62) if nm != 'spot' else (200, 120)
        x = max(0, min(box['x'] + pt['x'] - w / 2, box['x'] + box['w'] - w))
        y = max(0, min(box['y'] + pt['y'] - h / 2, box['y'] + box['h'] - h))
        pg.screenshot(path=os.path.join(OUT, 'full-%s.png' % nm), clip={'x': x, 'y': y, 'width': w, 'height': h})
    print('   full anchors', {k: (round(v['x'], 1), round(v['y'], 1)) for k, v in a['scr'].items()})

    # ── 방송 뷰(2.3배) 캡처 + GK
    pg.evaluate("() => { DS.Match.resume(); DS.Match.setView('broadcast'); }")
    pg.wait_for_timeout(1200)
    pg.evaluate("() => DS.Match.qaCam(DS.Match.v141d().goal.home.mouthWorld[0] - 30, DS.Match.v141d().goal.home.mouthWorld[1] + 12, 2.3)")
    pg.wait_for_timeout(300)
    pg.screenshot(path=os.path.join(OUT, 'bc-goalR.png'))
    pg.evaluate("() => DS.Match.qaCam(DS.Match.v141d().goal.away.mouthWorld[0] + 30, DS.Match.v141d().goal.away.mouthWorld[1] + 12, 2.3)")
    pg.wait_for_timeout(300)
    pg.screenshot(path=os.path.join(OUT, 'bc-goalL.png'))
    pg.evaluate("() => { DS.Match.qaCam(320, 160, 2.3); DS.Match.setView('broadcast'); }")
    pg.wait_for_timeout(400)
    pg.evaluate("() => DS.Match.qaCam(320, 165, 2.3)")
    pg.wait_for_timeout(200)
    pg.screenshot(path=os.path.join(OUT, 'bc-center.png'))

    # ── 터치라인 클램프 표본
    pg.evaluate("() => DS.Match.resume()")
    worstB = worstT = -1e9
    whoB = whoT = ''
    for i in range(24):
        r = pg.evaluate(LANE_PROBE)
        if r['worstBot'] > -1e8 and r['worstBot'] > worstB: worstB, whoB = r['worstBot'], r['whoBow']
        if r['worstTop'] > -1e8 and r['worstTop'] > worstT: worstT, whoT = r['worstTop'], r['whoTop']
        pg.wait_for_timeout(230)
    ck(worstB <= 0.5, '③ 아래 터치라인 밖 0', 'worst %.2fpx (%s)' % (worstB, whoB))
    ck(worstT <= 0.5, '③ 위 터치라인 밖 0', 'worst %.2fpx (%s)' % (worstT, whoT))
    for nm, xx in (('아래', 100), ('위', 0)):
        e = pg.evaluate("(x) => DS.Match.qaClampX(x)", xx)
        ck(e['botSlack'] >= 0 and e['topSlack'] >= 0, '③ 한계 %s 토큰 원이 라인 안' % nm,
           'x=%.2f pad=%.2f bot=%.2f top=%.2f(풀뷰 bot=%.2f top=%.2f)' % (e['x'], e['pad'], e['botSlack'], e['topSlack'], e['botSlackFull'], e['topSlackFull']))

    # ── 골 순간 철렁임 + 공이 사진 그물로
    pg.evaluate("() => DS.Match.pause()")
    n0 = pg.evaluate("() => DS.Match.v141d().flatNetDraws")
    pg.wait_for_timeout(600)
    n1 = pg.evaluate("() => DS.Match.v141d().flatNetDraws")
    ck(n1 == n0, '④ 평상시 평면 골대 드로잉 0(사진 골대만)', 'draws %d → %d' % (n0, n1))
    fx = pg.evaluate("() => DS.Match.qaNetFx('home')")
    pg.wait_for_timeout(120)
    n2 = pg.evaluate("() => DS.Match.v141d().flatNetDraws")
    ck(n2 > n0, '④ 골 순간 철렁임 드로잉', 'draws=%d' % n2)
    pg.evaluate("() => { DS.Match.resume(); DS.Match.qaGoal('away'); }")
    pg.wait_for_timeout(350)
    pg.screenshot(path=os.path.join(OUT, 'goal-moment.png'))
    pg.evaluate("() => DS.Match.pause()")

    # ── 사선 뷰 회귀
    pg.evaluate("() => { DS.Match.resume(); DS.Match.setIso(true); }")
    pg.wait_for_timeout(1100)
    iso = pg.evaluate("() => DS.Match.isoState()")
    ck(iso['on'] is True, '⑤ 사선 뷰 전환', str(iso['mode']))
    pg.screenshot(path=os.path.join(OUT, 'iso-844x390.png'))
    pg.evaluate("() => { DS.Match.resume(); }")
    pg.wait_for_timeout(1500)
    pg.screenshot(path=os.path.join(OUT, 'iso-play.png'))
    ck(len(ERRS) == 0, '⑦ 콘솔·페이지 오류 0', '; '.join(ERRS[:3]))

    # ══ ⑥ 창단 첫 감독 모달 문구(ko·en) · ⑦ 오픈 선물 닫기 자동 지급 — 새 세이브에서
    pg2 = br.new_page(viewport={'width': 844, 'height': 390})
    pg2.on('pageerror', lambda e: ERRS.append('pageerror2: ' + str(e)[:240]))
    pg2.goto(BASE + 'index.html?v=%s&notitle=1&noopening=1' % VER)
    pg2.evaluate("() => { try { localStorage.clear(); } catch (e) { } }")
    pg2.reload()
    pg2.wait_for_timeout(2800)
    pg2.evaluate("() => DS.I18N.setLang('ko')")
    pg2.wait_for_timeout(400)
    steps = {}
    steps['country'] = pg2.evaluate("""() => { const b = document.querySelector('[data-act="fdcountry"]');
      if (!b) { return false; } b.click(); return true; }""")
    pg2.wait_for_timeout(600)
    pg2.evaluate("""() => { const i = document.getElementById('fdw-name');
      if (i && !String(i.value || '').trim()) { i.value = '꼬마일레븐'; } }""")
    steps['done'] = pg2.evaluate("""() => { const b = document.querySelector('[data-act="fddone"]');
      if (!b) { return false; } b.click(); return true; }""")
    pg2.wait_for_timeout(900)
    tko = pg2.evaluate(MGR_TITLE)
    ck(bool(tko) and '구단주님' in tko['text'] and '초대 감독' in tko['text'],
       '⑥ 창단 첫 감독 모달 제목(한국어)', str(tko and tko['text']))
    ck(bool(tko) and tko['bold'] == '초대 감독', '⑥ 「초대 감독」 하이라이트(<b>) 유지', str(tko and tko['bold']))
    pg2.evaluate("() => DS.I18N.setLang('en')")
    pg2.wait_for_timeout(500)
    ten = pg2.evaluate(MGR_TITLE)
    ten_txt = ((ten or {}).get('text') or '').lower()
    ck('inaugural head coach' in ten_txt and 'owner' in ten_txt,
       '⑥ 창단 첫 감독 모달 제목(영어)', str(ten and ten['text']))
    ck(bool(ten) and ten['bold'] == 'inaugural head coach', '⑥ 영어에서도 하이라이트 유지', str(ten and ten['bold']))
    pg2.evaluate("() => DS.I18N.setLang('ko')")
    pg2.wait_for_timeout(400)
    pg2.screenshot(path=os.path.join(OUT, 'founding-manager-title.png'))

    # 창단식 마무리 → 로비
    steps['mgr'] = pg2.evaluate("""() => { const b = document.querySelector('[data-act="fdmpick"]');
      if (!b) { return false; } b.click(); return true; }""")
    pg2.wait_for_timeout(800)
    steps['draft'] = pg2.evaluate("""() => { const bs = [].slice.call(document.querySelectorAll('[data-act="fddflip"]'));
      bs.forEach(function (b) { b.click(); });
      const b2 = document.querySelector('[data-act="fddraftdone"]'); if (!b2) { return false; } b2.click(); return true; }""")
    pg2.wait_for_timeout(900)
    steps['brief'] = pg2.evaluate("""() => { const b = document.querySelector('[data-act="fdbrief"]');
      if (!b) { return false; } b.click(); return true; }""")
    pg2.wait_for_timeout(700)
    for i in range(16):
        r = pg2.evaluate("""() => { const b = document.querySelector('#m-sec [data-act="sectnext"]');
          if (!b) { return false; } b.click(); return true; }""")
        if not r:
            break
        pg2.wait_for_timeout(480)
    pg2.wait_for_timeout(1600)
    g0 = pg2.evaluate(GIFT_STATE)
    if not g0['sheet']:
        pg2.evaluate("() => DS.V135.open()")
        pg2.wait_for_timeout(400)
        g0 = pg2.evaluate(GIFT_STATE)
    ck(g0['sheet'] is True and g0['got'] is False, '⑦ 오픈 선물 시트 열림(미수령)', str(g0))
    pg2.screenshot(path=os.path.join(OUT, 'gift-open.png'))
    # ① 백드롭 클릭 → 자동 지급
    pg2.evaluate("""() => { const m = document.getElementById('modal'); m.dispatchEvent(new MouseEvent('click', { bubbles: true })); }""")
    pg2.wait_for_timeout(500)
    g1 = pg2.evaluate(GIFT_STATE)
    ck(g1['got'] is True and g1['sheet'] is False, '⑦ 백드롭 클릭 → 자동 지급', str(g1))
    ck(g1['legends'] == 1 and g1['squad'] == g0['squad'] + 1, '⑦ 1군 선수 +1(중복 없음)',
       'squad %d → %d · openLegend %d' % (g0['squad'], g1['squad'], g1['legends']))
    ck('자동' in (g1['toast'] or ''), '⑦ 자동 지급 토스트 안내', g1['toast'])
    r2 = pg2.evaluate("() => DS.V135.open()")
    g2 = pg2.evaluate(GIFT_STATE)
    ck(g2['squad'] == g1['squad'], '⑦ 재오픈 시 중복 지급 없음', 'squad %d' % g2['squad'])
    # ② 닫기(×) → 자동 지급
    pg2.evaluate("() => DS.V135.reset()")
    pg2.wait_for_timeout(250)
    pg2.evaluate("() => DS.V135.open()")
    pg2.wait_for_timeout(350)
    gc0 = pg2.evaluate(GIFT_STATE)
    clicked = pg2.evaluate("""() => { const b = document.querySelector('#modal [data-act="closemodal"]');
      if (!b) { return false; } b.click(); return true; }""")
    pg2.wait_for_timeout(500)
    gc1 = pg2.evaluate(GIFT_STATE)
    ck(clicked and gc0['sheet'] is True and gc1['got'] is True and gc1['sheet'] is False,
       '⑦ 닫기(×)만 눌러도 자동 지급', str(gc1))
    ck(gc1['squad'] == gc0['squad'] + 1, '⑦ × 닫기에서도 선수 +1', 'squad %d → %d' % (gc0['squad'], gc1['squad']))
    # 돌려 놓기(다른 검수에 영향 없게)
    pg2.evaluate("() => DS.V135.reset()")
    print('   founding steps', steps)

    print('\n== %d/%d PASS ==' % (sum(1 for r in RES if r[1]), len(RES)))
    sys.exit(0 if all(r[1] for r in RES) else 1)
