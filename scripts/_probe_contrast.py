#!/usr/bin/env python3
"""v113 대비 측정 — 하프타임 팀 토크 선택지 · 주간 디비전 미션 행의 실제 WCAG 대비.

  python3 scripts/_probe_contrast.py           # 로컬
  python3 scripts/_probe_contrast.py live      # 라이브

계산은 브라우저 안에서: 글자색(color) vs 실제 배경(투명하면 부모로 거슬러 올라가 합성).
"""
import os, sys, json, threading, functools, http.server, socketserver
os.environ['LD_LIBRARY_PATH'] = '/workspace/work/.syslibs/root/usr/lib/x86_64-linux-gnu:/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu'
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/dot-soccer-v113'
CHROME = '/workspace/work/bin/chrome.sh'
PORT = 9051
LIVE = (len(sys.argv) > 1 and sys.argv[1] == 'live')
BASE = 'https://hojin8811-dev.github.io/Dot-soccer' if LIVE else 'http://127.0.0.1:%d' % PORT


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


if not LIVE:
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(("127.0.0.1", PORT), functools.partial(Q, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()

CONTRAST_JS = """
function parseRGB(s) {
  var m = /rgba?\\(([^)]+)\\)/.exec(s || '');
  if (!m) { return null; }
  var p = m[1].split(',').map(function (x) { return parseFloat(x); });
  return { r: p[0], g: p[1], b: p[2], a: (p.length > 3 ? p[3] : 1) };
}
function lum(c) {
  var f = function (v) { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
  return 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b);
}
function effBg(el) {
  var e = el, stack = [];
  while (e && e.nodeType === 1) {
    var st = getComputedStyle(e);
    var c = parseRGB(st.backgroundColor);
    if ((!c || c.a < 0.001) && /gradient/.test(st.backgroundImage || '')) {
      /* 그라데이션 버튼은 첫 색 정지점으로 근사한다 */
      var m = /rgba?\([^)]+\)/.exec(st.backgroundImage);
      if (m) { c = parseRGB(m[0]); }
    }
    if (c && c.a > 0.001) { stack.push(c); if (c.a >= 0.999) { break; } }
    e = e.parentElement;
  }
  var out = { r: 8, g: 35, b: 30, a: 1 };   /* 바닥: 본체 배경 */
  for (var i = stack.length - 1; i >= 0; i--) {
    var t = stack[i];
    out = { r: out.r + (t.r - out.r) * t.a, g: out.g + (t.g - out.g) * t.a, b: out.b + (t.b - out.b) * t.a, a: 1 };
  }
  return out;
}
function ratio(el) {
  var fg = parseRGB(getComputedStyle(el).color);
  var bg = effBg(el);
  if (!fg) { return null; }
  var a = lum(fg), b = lum(bg);
  var l1 = Math.max(a, b), l2 = Math.min(a, b);
  return { ratio: Math.round(((l1 + 0.05) / (l2 + 0.05)) * 100) / 100,
           fg: 'rgb(' + Math.round(fg.r) + ',' + Math.round(fg.g) + ',' + Math.round(fg.b) + ')',
           bg: 'rgb(' + Math.round(bg.r) + ',' + Math.round(bg.g) + ',' + Math.round(bg.b) + ')' };
}
"""
MEASURE = "(sel)=>{ " + CONTRAST_JS + """
  return [].map.call(document.querySelectorAll(sel), function (e) {
    var r = ratio(e);
    return { sel: sel, text: (e.innerText || '').replace(/\\n/g, ' ').slice(0, 30), ratio: r && r.ratio, fg: r && r.fg, bg: r && r.bg };
  });
}"""

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=CHROME)
    ctx = b.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
    pg = ctx.new_page()
    pg.goto(BASE + '/index.html?notitle=1&noopening=1', wait_until='domcontentloaded')
    pg.wait_for_timeout(3000)
    pg.evaluate("()=>{try{DS.game.secretary.found.open();DS.game.secretary.found.skip();}catch(e){}}")
    pg.wait_for_timeout(1300)
    pg.evaluate("()=>{var b=document.querySelector('#m-sec [data-act=\"sectskip\"]'); if(b) b.click();}")
    pg.wait_for_timeout(500)
    pg.evaluate("""()=>{var S=DS.game.state();S.tut={done:true,step:0,runs:1};S.secretary.hide=99;S.secretary.tut={done:true,step:0,runs:1};
      S.squad.forEach(p=>p.cond=100);S.condition=100;DS.game.save();DS.game.renderAll();}""")
    pg.wait_for_timeout(400)

    # ① 하프타임 팀 토크
    pg.evaluate("()=>{var e=document.querySelector('[data-act=\"kickoff\"]'); if(e) e.click();}")
    pg.wait_for_timeout(3300)
    pg.evaluate("()=>DS.Match.qaToHalf()")
    pg.wait_for_timeout(700)
    talk = []
    for sel in ['#modal .wk-talk .wk-tb b', '#modal .wk-talk .wk-tb em', '#modal .wk-lead', '#modal .wk-foot span']:
        talk += pg.evaluate(MEASURE, sel)
    print('\n[① 하프타임 팀 토크]')
    for r in talk:
        print('  %5s  %-28s %s on %s' % (r['ratio'], r['text'], r['fg'], r['bg']))

    # ② 주간 디비전 상세
    pg.evaluate("()=>{try{DS.game.closeModal();}catch(e){}}")
    pg.evaluate("""()=>{var S=DS.game.state(); S.wkdiv=DS.V113.default(Date.now()); S.wkdiv.pts=22; S.wkdiv.w=7; S.wkdiv.d=1; S.wkdiv.l=3;
      S.wkdiv.gf=11; S.wkdiv.ga=8; S.wkdiv.cs=1; S.wkdiv.claim={w3:true}; DS.game.save(); DS.game.renderAll(); DS.game.qa.v113.open();}""")
    pg.wait_for_timeout(700)
    div = []
    for sel in ['#modal .wk-m-tx b', '#modal .wk-m-tx em', '#modal .wk-step b', '#modal .wk-step em', '#modal .wk-record span', '#modal .wk-note', '#modal .wk-hero-l span', '#modal .wk-claim']:
        div += pg.evaluate(MEASURE, sel)
    print('\n[② 주간 디비전 상세]')
    for r in div:
        print('  %5s  %-28s %s on %s' % (r['ratio'], r['text'], r['fg'], r['bg']))

    # ③ 정산 시트
    pg.evaluate("""()=>{var S=DS.game.state(),V=DS.V113; S.wkdiv.start=V.weekStart(Date.now())-7*86400000; V.ensure(S);
      S.wkdiv.settle.seen=false; DS.game.qa.v113.settleSheet();}""")
    pg.wait_for_timeout(600)
    st = []
    for sel in ['#modal .wk-s-row span', '#modal .wk-s-row b', '#modal .wk-s-hero span']:
        st += pg.evaluate(MEASURE, sel)
    print('\n[③ 주간 정산]')
    for r in st:
        print('  %5s  %-28s %s on %s' % (r['ratio'], r['text'], r['fg'], r['bg']))
    b.close()
