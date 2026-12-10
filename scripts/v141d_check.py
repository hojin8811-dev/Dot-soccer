#!/usr/bin/env python3
"""v141d 검수 — ①평면 골대 중복 0(상시 드로잉 0) ②골 순간 철렁임이 사진 골대 위 ③터치라인 clamp
   ④가로 전술판(겹침·잘림 0) ⑤사선 뷰 회귀
  python3 scripts/v141d_check.py            # 로컬
  DS_LIVE=1 python3 scripts/v141d_check.py  # 라이브
"""
import os, sys, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9337'))
VER = os.environ.get('VER', '141&b=160')
LIVE = os.environ.get('DS_LIVE', '') == '1'
OUT = '/workspace/downloads/v141d'
os.makedirs(OUT, exist_ok=True)
RES, ERRS = [], []


def ck(ok, name, detail=''):
    RES.append((name, bool(ok), str(detail)))
    print(('PASS ' if ok else 'FAIL ') + name + ('  [' + str(detail)[:300] + ']' if detail != '' else ''), flush=True)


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
  S.totals.matches = 9; S.money = 250000; S.condition = 95;
  S.events = { pending: null, log: [] }; S.retireAsk = []; S.openLegend = { got: 1, seen: 1 };
  DS.game.admin.set(true); DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
  const sec = document.getElementById('m-sec'); if (sec) { sec.classList.remove('on'); sec.innerHTML = ''; }
  const ts = document.getElementById('title-splash'); if (ts) { ts.style.display = 'none'; }
  document.body.classList.remove('sec-open');
  if (DS.I18N && DS.I18N.setLang) { DS.I18N.setLang('ko'); }
  DS.mgrFormationOf = function (m, f) { return f; }; DS.mgrOwnsFormation = function () { return true; };
  return true; }"""

SQUAD_MEASURE = """() => { const p = document.getElementById('pitch-squad');
  const pr = p.getBoundingClientRect();
  const r = el => { const b = el.getBoundingClientRect(); return { x: b.left - pr.left, y: b.top - pr.top, w: b.width, h: b.height }; };
  const toks = [...p.querySelectorAll('.tok')].map(t => ({ u: +t.getAttribute('data-u'), v: +t.getAttribute('data-v'),
    box: r(t), ring: r(t.querySelector('.ring')), nm: r(t.querySelector('.nm')),
    name: (t.querySelector('.nm') || {}).textContent || '', pos: (t.querySelector('.rl') || {}).textContent || '' }));
  function ov(a, b) { const x = Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x);
    const y = Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y); return (x > 0 && y > 0) ? Math.round(x) * Math.round(y) : 0; }
  const out = [];
  for (let i = 0; i < toks.length; i++) for (let j = i + 1; j < toks.length; j++) {
    const o = ov(toks[i].ring, toks[j].ring), o2 = ov(toks[i].nm, toks[j].ring) + ov(toks[j].nm, toks[i].ring);
    if (o > 0 || o2 > 0) out.push({ a: toks[i].name, b: toks[j].name, face: o, name: o2 });
  }
  const outBox = toks.filter(t => t.box.x < -1 || t.box.y < -1 || t.box.x + t.box.w > pr.width + 1 || t.box.y + t.box.h > pr.height + 1).length;
  const gk = toks.filter(t => /GK/.test(t.pos)), fw = toks.filter(t => /ST|CF/.test(t.pos));
  return { w: Math.round(pr.width), h: Math.round(pr.height), n: toks.length, overlaps: out, outBox,
    gkX: gk.length ? Math.round(gk[0].box.x + gk[0].box.w / 2) : null,
    fwX: fw.length ? Math.max(...fw.map(t => t.box.x + t.box.w / 2)) : null,
    minX: Math.min(...toks.map(t => t.box.x + t.box.w / 2)),
    maxX: Math.max(...toks.map(t => t.box.x + t.box.w / 2)) }; }"""

LANE_PROBE = """() => { const info = DS.Match.probe(); const v = DS.Match.v141d();
  const nearY = 466 * v.img.sc + v.img.dy, farY = 180 * v.img.sc + v.img.dy;
  const all = info.home.concat(info.away);
  let worstBot = -1e9, worstTop = -1e9, whoBow = '', whoTop = '', maxXplay = 0, minXplay = 100, setN = 0;
  all.forEach(r => { if (r.gk) return;
    if (info.phase !== 'play') { setN += 1; return; }
    maxXplay = Math.max(maxXplay, r.x); minXplay = Math.min(minXplay, r.x);
    const bot = r.screen.y + r.tokenR - nearY, top = farY - (r.screen.y - r.tokenR);
    if (bot > worstBot) { worstBot = bot; whoBow = r.name + '@x' + r.x + ' y' + r.screen.y + ' r' + r.tokenR; }
    if (top > worstTop) { worstTop = top; whoTop = r.name + '@x' + r.x; } });
  return { phase: info.phase, setN, maxXplay, minXplay, nearY: Math.round(nearY * 10) / 10, farY: Math.round(farY * 10) / 10, worstBot, worstTop, whoBow, whoTop,
    maxX: Math.max(...all.map(r => r.x)), minX: Math.min(...all.map(r => r.x)),
    lim: v.lim }; }"""

with sync_playwright() as pw:
    br = pw.chromium.launch()
    pg = br.new_page(viewport={'width': 844, 'height': 390})
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:240]))
    pg.on('console', lambda m: ERRS.append('console: ' + m.text[:200]) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
    pg.goto(BASE + 'index.html?v=%s&notitle=1&noopening=1' % VER)
    pg.wait_for_timeout(2600)
    pg.evaluate(BOOT)
    pg.wait_for_timeout(400)

    # ── 1. 버전
    ver = pg.evaluate("""() => { const sw = navigator.serviceWorker;
      const s = [...document.querySelectorAll('script[src*="match.js"]')].map(e => e.getAttribute('src'))[0];
      return { src: s, man: document.querySelector('link[rel=manifest]').getAttribute('href'),
        title: document.title }; }""")
    ck(ver['src'].find('b=160') > 0, 'ver: index 스크립트 b=160', ver['src'])
    ck(ver['man'].find('b=160') > 0, 'ver: manifest b=160', ver['man'])

    # ── 4. 가로 전술판
    for f in ('4-4-2W', '4-4-2D', '4-3-3W', '3-5-2W', '4-2-3-1W'):
        pg.evaluate("""(f) => { const S = DS.game.state(); S.formation = f; DS.game.save();
          DS.game.setTab('home'); DS.game.setTab('squad'); }""", f)
        pg.wait_for_timeout(650)
        m = pg.evaluate(SQUAD_MEASURE)
        ck(len(m['overlaps']) == 0 and m['outBox'] == 0, 'squad %s 겹침·잘림 0' % f,
           'n=%d %dx%d overlaps=%s outBox=%d' % (m['n'], m['w'], m['h'], m['overlaps'][:2], m['outBox']))
        ck(m['gkX'] is not None and m['gkX'] <= m['minX'] + 2 and m['fwX'] >= m['maxX'] - 2,
           'squad %s 가로 방향(왼 GK → 오른 FW)' % f,
           'gkX=%s minX=%s fwX=%s maxX=%s' % (m['gkX'], m['minX'], m['fwX'], m['maxX']))
        ck(m['w'] > m['h'] * 2, 'squad %s 판이 가로로 넓다' % f, '%dx%d' % (m['w'], m['h']))
        pg.screenshot(path=os.path.join(OUT, 'squad-%s-844x390.png' % f))

    # ── 2·3. 평면 경기
    pg.evaluate("""() => { const S = DS.game.state(); S.formation = '4-4-2W'; DS.game.save();
      DS.game.setTab('home'); const b = document.querySelector('[data-act="kickoff"]'); if (b) b.click(); }""")
    pg.wait_for_timeout(2400)
    pg.evaluate("() => { DS.Match.setIso(false); }")
    pg.wait_for_timeout(900)
    v = pg.evaluate("() => DS.Match.v141d()")
    ck(v['iso'] is False and v['img']['sc'] > 0, 'flat: 기본 뷰 진입', str(v['img']))
    n0 = v['flatNetDraws']
    pg.wait_for_timeout(1500)
    v2 = pg.evaluate("() => DS.Match.v141d()")
    ck(v2['flatNetDraws'] == n0, 'flat: 평상시 골대 드로잉 0', 'draws %d → %d' % (n0, v2['flatNetDraws']))
    ck(abs(v['lim']['xMax'] - 95.4) < 0.6 and abs(v['pad']['top'] - 4.04) < 0.6, 'flat: 터치라인 여유 계산',
       'top=%.2f xMax=%.2f' % (v['pad']['top'], v['lim']['xMax']))
    pg.evaluate("() => DS.Match.pause()")
    pg.wait_for_timeout(150)
    pg.screenshot(path=os.path.join(OUT, 'flat-full-844x390.png'))
    pg.screenshot(path=os.path.join(OUT, 'flat-goal-home.png'), clip={'x': 585, 'y': 160, 'width': 60, 'height': 45})
    pg.screenshot(path=os.path.join(OUT, 'flat-goal-away.png'), clip={'x': 0, 'y': 160, 'width': 60, 'height': 45})
    pg.evaluate("() => DS.Match.resume()")
    pg.wait_for_timeout(200)

    # ── 3. 터치라인: 실경기 표본 + 강제 최대
    worstB, worstT, probes = -1e9, -1e9, []
    whoBow = whoTop = ''
    for i in range(26):
        r = pg.evaluate(LANE_PROBE)
        probes.append(r)
        worstB = max(worstB, r['worstBot'])
        worstT = max(worstT, r['worstTop'])
        if r['worstBot'] > -1e8: whoBow = r['whoBow']
        if r['worstTop'] > -1e8: whoTop = r['whoTop']
        pg.wait_for_timeout(220)
    ck(worstB <= 0.5, 'lane: 아래 터치라인 밖 0 (방송 뷰·인플레이)', 'worst bottom %.2fpx (%s)' % (worstB, whoBow))
    ck(worstT <= 0.5, 'lane: 위 터치라인 밖 0 (방송 뷰·인플레이)', 'worst top %.2fpx (%s)' % (worstT, whoTop))
    ck(probes[-1]['maxXplay'] <= 95.6 and probes[-1]['minXplay'] >= 3.5, 'lane: 인플레이 x 범위', 'x %.2f~%.2f' % (probes[-1]['minXplay'], probes[-1]['maxXplay']))
    print('   lim', probes[-1]['lim'], 'nearY', probes[-1]['nearY'], 'farY', probes[-1]['farY'], 'phase', probes[-1]['phase'])

    # ── 3b. 끝까지 밀어붙였을 때(클램프 한계) 토큰 원이 라인 안인지
    for nm, xx in (('아래(터치라인 쪽)', 100), ('위(반대 터치라인 쪽)', 0)):
        e = pg.evaluate("(x) => DS.Match.qaClampX(x)", xx)
        ck(e['botSlack'] >= 0 and e['topSlack'] >= 0, 'lane 한계 %s: 방송 뷰 토큰 원이 라인 안' % nm,
           'x=%.2f y=%.1f pad=%.2f far=%.1f near=%.1f bot=%.2f top=%.2f (풀뷰 bot=%.2f top=%.2f)'
           % (e['x'], e['y'], e['pad'], e['far'], e['near'], e['botSlack'], e['topSlack'], e['botSlackFull'], e['topSlackFull']))

    # ── 3c. 골 순간 철렁임 (사진 골대 좌표)
    fx = pg.evaluate("() => DS.Match.qaNetFx('home')")
    pg.wait_for_timeout(120)
    pg.screenshot(path=os.path.join(OUT, 'flat-net-home-fx.png'), clip={'x': 585, 'y': 160, 'width': 60, 'height': 45})
    v3 = pg.evaluate("() => DS.Match.v141d()")
    ck(v3['flatNetDraws'] > 0, 'flat: 골 순간 철렁임 드로잉', 'draws=%d' % v3['flatNetDraws'])
    pg.evaluate("() => { DS.Match.qaGoal('away'); }")
    pg.wait_for_timeout(300)
    pg.screenshot(path=os.path.join(OUT, 'flat-goal-live.png'))

    # ── 5. 사선 회귀
    pg.evaluate("() => { DS.Match.setIso(true); }")
    pg.wait_for_timeout(900)
    iso = pg.evaluate("() => DS.Match.isoState()")
    ck(iso['on'] is True, 'iso: 사선 뷰 전환', str(iso['mode']))
    pg.screenshot(path=os.path.join(OUT, 'iso-full-844x390.png'))
    ck(len(ERRS) == 0, '콘솔·페이지 오류 0', '; '.join(ERRS[:3]))

    print('\n== %d/%d PASS ==' % (sum(1 for r in RES if r[1]), len(RES)))
    br.close()
