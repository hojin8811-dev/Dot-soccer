import os, sys, time, subprocess, json, collections
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu'
from playwright.sync_api import sync_playwright
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 8962
Q = '?v=94&b=99'
CLEAN = open('scripts/v94c_cap.py').read().split('CLEAN = r"""')[1].split('"""')[0]
AUDIT = r"""(sel) => {
  const parse = c => { const m = c.match(/rgba?\(([^)]+)\)/); if (!m) return null;
    const p = m[1].split(',').map(Number); return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 }; };
  const lumOf = c => { const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
    return 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b); };
  const gradAvg = el => { const gi = getComputedStyle(el).backgroundImage;
    if (!gi || gi === 'none') return null;
    const hex = c => { const h = c.replace('#', ''); if (h.length !== 6 && h.length !== 3) return null;
      const f = h.length === 3 ? h.split('').map(x => x + x).join('') : h;
      return { r: parseInt(f.slice(0, 2), 16), g: parseInt(f.slice(2, 4), 16), b: parseInt(f.slice(4, 6), 16), a: 1 }; };
    const cols = (gi.match(/rgba?\([^)]+\)|#[0-9a-fA-F]{3,6}/g) || []).map(c => c[0] === '#' ? hex(c) : parse(c)).filter(Boolean);
    if (!cols.length) return null; let n = 0, r = 0, g = 0, b = 0;
    for (const q of cols) { if (q.a > 0.5) { r += q.r; g += q.g; b += q.b; n++; } }
    return n ? { r: r / n, g: g / n, b: b / n, a: 1 } : null; };
  const bgOf = el => { let e = el;
    while (e) { const cs = getComputedStyle(e); const ga = gradAvg(e); if (ga) return ga;
      const b = parse(cs.backgroundColor);
      if (b && b.a >= 0.85) return b; e = e.parentElement; }
    return { r: 6, g: 26, b: 22, a: 1 }; };
  const root = document.querySelector(sel);
  if (!root) return { missing: sel };
  const out = [];
  const walk = el => {
    for (const n of el.childNodes) {
      if (n.nodeType === 1) {
        const cs = getComputedStyle(n);
        if (cs.display === 'none' || cs.visibility === 'hidden' || +cs.opacity < 0.2) continue;
        if (['CANVAS', 'IMG', 'SCRIPT', 'STYLE', 'SELECT', 'OPTION'].indexOf(n.tagName) >= 0) continue;
        walk(n);
      } else if (n.nodeType === 3) {
        const t = n.textContent.replace(/\s+/g, ' ').trim();
        if (t.length < 1) continue;
        const p = n.parentElement, cs = getComputedStyle(p);
        if (+cs.opacity < 0.3) continue;
        const fg = parse(cs.color); if (!fg) continue;
        let bright = 1;
        for (let e2 = p; e2; e2 = e2.parentElement) { const f2 = getComputedStyle(e2).filter;
          if (f2 && f2 !== 'none') { const m2 = f2.match(/brightness\(([\d.]+)\)/); if (m2) { bright *= parseFloat(m2[1]); break; } } }
        if (bright !== 1) { fg.r = Math.min(255, fg.r * bright); fg.g = Math.min(255, fg.g * bright); fg.b = Math.min(255, fg.b * bright); }
        const bg = bgOf(p);
        const l1 = lumOf(fg), l2 = lumOf(bg);
        const ratio = (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
        const px = parseFloat(cs.fontSize) || 11;
        const bold = (parseInt(cs.fontWeight) || 400) >= 700;
        const need = (px >= 18 || (px >= 14 && bold)) ? 3.0 : 4.5;
        if (ratio < need) out.push({ cls: (p.className || '').toString().slice(0, 34), tag: p.tagName, txt: t.slice(0, 22),
                                     ratio: Math.round(ratio * 100) / 100, need: need, px: px, color: cs.color });
      }
    }
  };
  walk(root);
  const seen = new Set(); const fin = [];
  for (const o of out) { const k = o.cls + '|' + o.color + '|' + o.txt; if (seen.has(k)) continue; seen.add(k); fin.push(o); }
  return { list: fin.slice(0, 25), n: fin.length };
}"""
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=REPO,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(0.9)
targets = [('squad-right', 'squad', '#screen-squad .sq-right'), ('club-team', 'club', '#screen-club'),
           ('shop', 'shop', '#screen-shop'), ('smatch', 'smatch', '#screen-smatch')]
try:
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(viewport={'width': 844, 'height': 390})
        pg.goto('http://127.0.0.1:%d/%s&notitle=1&noopening=1' % (PORT, Q), wait_until='load')
        pg.wait_for_timeout(1500)
        pg.evaluate(CLEAN); pg.wait_for_timeout(250)
        for name, tab, sel in targets:
            pg.evaluate("(t) => DS.game.setTab(t)", tab); pg.wait_for_timeout(500)
            agg = collections.OrderedDict()
            for y in [0, 300, 700, 1200, 1800]:
                pg.evaluate("(y) => { document.querySelector('main').scrollTop = y; }", y); pg.wait_for_timeout(200)
                r = pg.evaluate(AUDIT, sel)
                for o in r.get('list', []):
                    agg.setdefault((o['cls'], o['color'], o['txt']), o)
            print('\n== %s — %d low-contrast' % (name, len(agg)))
            for o in list(agg.values())[:18]:
                print('  %-34s %-22s %-13s %5.2f/%s %4.1fpx' % (o['cls'], o['txt'], o['color'], o['ratio'], o['need'], o['px']))
        # 로비 시트
        pg.evaluate("() => DS.game.setTab('home')"); pg.wait_for_timeout(400)
        pg.evaluate("() => document.querySelector('[data-act=lobbyhome]').click()"); pg.wait_for_timeout(400)
        agg = collections.OrderedDict()
        for y in [0, 400, 900, 1500, 2200]:
            pg.evaluate("(y) => { document.querySelector('main').scrollTop = y; }", y); pg.wait_for_timeout(200)
            r = pg.evaluate(AUDIT, '.lobby-more')
            for o in r.get('list', []):
                agg.setdefault((o['cls'], o['color'], o['txt']), o)
        print('\n== lobby-more — %d low-contrast' % len(agg))
        for o in list(agg.values())[:18]:
            print('  %-34s %-22s %-13s %5.2f/%s %4.1fpx' % (o['cls'], o['txt'], o['color'], o['ratio'], o['need'], o['px']))
        b.close()
finally:
    srv.terminate()
