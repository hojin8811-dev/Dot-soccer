#!/usr/bin/env python3
"""v138 가독성 전수 스캔 — 화면·모달마다 '어두운 글씨 / 어두운 배경' 대비를 실제 브라우저에서 잰다.

각 텍스트 요소의 글자색과 유효 배경색(투명하면 조상의 배경)을 실제 렌더 값으로 읽어
WCAG 대비비를 계산하고, 3.0 미만을 보고한다. (18px 이상 큰 글씨는 2.6 미만)
"""
import os, sys, json, subprocess, time
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
LIBS = '/workspace/.libs-chromium'
os.environ['LD_LIBRARY_PATH'] = LIBS + (':' + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v138_probe_fk import REPO, PORT, BASE, Q, boot

SCAN = r"""
() => {
  function parse(c) {
    var m = /rgba?\(([^)]+)\)/.exec(c || '');
    if (!m) { return null; }
    var p = m[1].split(',').map(function (x) { return parseFloat(x); });
    return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 };
  }
  function lum(c) {
    function f(v) { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }
    return 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b);
  }
  function blend(top, bot) {
    var a = top.a;
    return { r: top.r * a + bot.r * (1 - a), g: top.g * a + bot.g * (1 - a), b: top.b * a + bot.b * (1 - a), a: 1 };
  }
  /* gradient 배경은 색 정지점들의 평균색으로 근사한다(배경색만 읽으면 투명으로 보여 오탐) */
  function gradAvg(img) {
    if (!img || img.indexOf('gradient') < 0) { return null; }
    var cols = [], re = /(rgba?\([^)]+\)|#[0-9a-fA-F]{3,6})/g, m;
    while ((m = re.exec(img))) {
      var c = /^#/.test(m[1]) ? (function (h) {
        h = h.replace('#', ''); if (h.length === 3) { h = h[0] + h[0] + h[1] + h[1] + h[2] + h[2]; }
        return { r: parseInt(h.slice(0, 2), 16), g: parseInt(h.slice(2, 4), 16), b: parseInt(h.slice(4, 6), 16), a: 1 };
      })(m[1]) : parse(m[1]);
      if (c) { cols.push(c); }
    }
    if (!cols.length) { return null; }
    var sum = { r: 0, g: 0, b: 0, a: 0 }, i;
    for (i = 0; i < cols.length; i++) { sum.r += cols[i].r; sum.g += cols[i].g; sum.b += cols[i].b; sum.a += cols[i].a; }
    return { r: sum.r / cols.length, g: sum.g / cols.length, b: sum.b / cols.length, a: sum.a / cols.length };
  }
  function effBg(el) {
    var bg = { r: 20, g: 20, b: 20, a: 1 }, stack = [], n = el;
    while (n && n.nodeType === 1) {
      var cs2 = getComputedStyle(n);
      var c = parse(cs2.backgroundColor);
      if (!c || c.a < 0.02) { c = gradAvg(cs2.backgroundImage); }
      if (c && c.a > 0) { stack.push(c); if (c.a >= 0.999) { break; } }
      n = n.parentElement;
    }
    for (var i = stack.length - 1; i >= 0; i--) { bg = blend(stack[i], bg); }
    return bg;
  }
  function path(el) {
    var out = [], n = el, i = 0;
    while (n && n.nodeType === 1 && i < 4) {
      var s = n.tagName.toLowerCase();
      if (n.id) { s += '#' + n.id; }
      else if (n.className && typeof n.className === 'string') { s += '.' + n.className.trim().split(/\s+/).slice(0, 3).join('.'); }
      out.unshift(s); n = n.parentElement; i++;
    }
    return out.join(' > ');
  }
  var res = [], all = document.querySelectorAll('body *'), i;
  for (i = 0; i < all.length; i++) {
    var el = all[i];
    if (el.children.length) { continue; }
    var txt = (el.textContent || '').trim();
    if (!txt || txt.length > 90) { continue; }
    var r = el.getBoundingClientRect();
    if (r.width < 4 || r.height < 4) { continue; }
    var cs = getComputedStyle(el);
    if (cs.visibility === 'hidden' || cs.display === 'none' || parseFloat(cs.opacity) < 0.25) { continue; }
    if (el.offsetParent === null && cs.position !== 'fixed') { continue; }
    var fg = parse(cs.color);
    if (!fg) { continue; }
    var bg = effBg(el);
    if (fg.a < 1) { fg = blend(fg, bg); }
    var L1 = lum(fg), L2 = lum(bg);
    var cr = (Math.max(L1, L2) + 0.05) / (Math.min(L1, L2) + 0.05);
    var fs = parseFloat(cs.fontSize) || 10;
    var lim = fs >= 18 ? 2.6 : 3.0;
    if (cr < lim) {
      res.push({ cr: Math.round(cr * 100) / 100, fs: fs, txt: txt.slice(0, 40),
        fg: cs.color, bg: 'rgb(' + Math.round(bg.r) + ',' + Math.round(bg.g) + ',' + Math.round(bg.b) + ')',
        sel: path(el) });
    }
  }
  res.sort(function (a, b) { return a.cr - b.cr; });
  return res.slice(0, 40);
}
"""

STEPS = [
    ("lobby", "() => { DS.game.setTab('home'); DS.game.renderAll(); var b=document.querySelector('[data-act=lobbyhome]'); if (b && !document.querySelector('.lobby-more.open')) { b.click(); } }"),
    ("squad", "() => { DS.game.setTab('squad'); }"),
    ("club-youth", "() => { DS.game.setTab('club'); var b=document.querySelector('[data-act=clubsub][data-v=youth]'); if (b) { b.click(); } }"),
    ("shop", "() => { DS.game.setTab('shop'); }"),
    ("story-national", "() => { DS.game.v78.openStory('national'); }"),
    ("story-offer", "() => { DS.game.v78.openStory('offer'); }"),
    ("story-youthcallup", "() => { DS.game.v78.openStory('youthcallup'); }"),
    ("retire", "() => { DS.game.closeModal(); DS.game.v80.retireModal(DS.game.state().squad[3].id); }"),
    ("shop-pass", "() => { DS.game.closeModal(); DS.game.v78.forceStory('national'); DS.game.closeModal(); if (DS.IAP) { DS.IAP.open('pass'); } }"),
]

with sync_playwright() as p:
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                           cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.0)
    try:
        br = p.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
        ctx = br.new_context(service_workers='block', viewport={'width': 844, 'height': 390})
        pg = ctx.new_page()
        boot(pg)
        # 관리자 모드 + 자금·유소년
        pg.evaluate("""() => { const S = DS.game.state(); S.money = 90000; DS.game.qa.youthSeed(3);
            S.tut = { done: true, step: 0, runs: 1 }; DS.game.save(); DS.game.renderAll(); }""")
        pg.wait_for_timeout(200)
        for name, js in STEPS:
            try:
                pg.evaluate(js)
            except Exception as e:
                print('!! step fail', name, str(e)[:120], flush=True)
            pg.wait_for_timeout(320)
            rows = pg.evaluate(SCAN)
            print('\n### %s — %d low-contrast' % (name, len(rows)), flush=True)
            for r in rows[:12]:
                print('   %.2f  %-22s %-40s  %s | %s' % (r['cr'], r['fg'], r['txt'], r['bg'], r['sel'][-70:]), flush=True)
        br.close()
    finally:
        srv.terminate()
