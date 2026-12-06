#!/usr/bin/env python3
"""v97 대비 검사 — 다크 테마에서 글자가 배경에 묻히는 곳(대비 4.5:1 미만)을 화면·모달 전수로 찾는다.

  python3 scripts/v97_contrast.py            # 전 화면·모달 요약
  python3 scripts/v97_contrast.py squad sec  # 특정 화면만
"""
import os, sys, time, subprocess, json, collections
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu'
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('PORT', '9040'))
Q = os.environ.get('Q', '?v=97&b=106')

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
        /* 이모지·기호만 있는 글자는 글자색이 아니라 그림으로 그려지므로 대비 측정에서 뺀다 */
        if (/^[\p{Extended_Pictographic}\uFE0F\u20E3\u200D\s△☆★·•]+$/u.test(t)) continue;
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
        if (ratio < need) out.push({ cls: (p.className || '').toString().slice(0, 40), tag: p.tagName, txt: t.slice(0, 24),
                                     ratio: Math.round(ratio * 100) / 100, need: need, px: px, color: cs.color,
                                     bg: 'rgb(' + Math.round(bg.r) + ',' + Math.round(bg.g) + ',' + Math.round(bg.b) + ')' });
      }
    }
  };
  walk(root);
  const seen = new Set(); const fin = [];
  for (const o of out) { const k = o.cls + '|' + o.color + '|' + o.bg + '|' + o.txt; if (seen.has(k)) continue; seen.add(k); fin.push(o); }
  return { list: fin.slice(0, 40), n: fin.length };
}
"""

CLEAN = r"""() => {
  const m = document.getElementById('m-sec'); if (m) { while (m.firstChild) m.removeChild(m.firstChild); m.className = ''; }
  document.body.classList.remove('sec-open');
  const md = document.getElementById('modal'); if (md) { md.classList.remove('on'); md.innerHTML = ''; }
  document.querySelectorAll('.tut').forEach(e => e.remove());
  localStorage.clear(); DS.game.defaultState();
  const S = DS.game.state(); S.totals.matches = Math.max(3, S.totals.matches || 0);
  S.tut = { done: true, step: 0, runs: 1 }; S.secretary.tut.done = true; S.secretary.found = true;
  S.guide = { done: {}, open: false, hidden: true };
  DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
}"""


def main():
    only = sys.argv[1:]
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                           cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.9)
    total = 0
    try:
        with sync_playwright() as pw:
            b = pw.chromium.launch(args=['--no-sandbox'])
            pg = b.new_page(viewport={'width': 844, 'height': 390})
            pg.goto('http://127.0.0.1:%d/%s&notitle=1&noopening=1' % (PORT, Q), wait_until='load')
            pg.wait_for_timeout(1600)
            pg.evaluate(CLEAN)
            pg.wait_for_timeout(300)

            def audit(name, sel):
                nonlocal total
                agg = collections.OrderedDict()
                for y in [0, 260, 620, 1000, 1500, 2100]:
                    pg.evaluate("(y) => { document.querySelector('main').scrollTop = y; }", y)
                    pg.wait_for_timeout(160)
                    r = pg.evaluate(AUDIT, sel)
                    if r.get('missing'):
                        agg.setdefault(('MISSING', '', sel), {'cls': 'MISSING', 'txt': sel, 'ratio': 0, 'need': 0, 'px': 0, 'color': ''})
                        continue
                    for o in r.get('list', []):
                        agg.setdefault((o['cls'], o['color'], o['bg'], o['txt']), o)
                total += len(agg)
                print('\n== %s — %d low-contrast' % (name, len(agg)), flush=True)
                for o in list(agg.values())[:26]:
                    print('  %-40s %-24s %-14s %-18s %5.2f/%s %4.1fpx'
                          % (o['cls'], o['txt'], o['color'], o.get('bg', ''), o['ratio'], o['need'], o['px']), flush=True)
                return len(agg)

            screens = [
                ('home', 'home', '#screen-home'),
                ('smatch', 'smatch', '#screen-smatch'),
                ('squad', 'squad', '#screen-squad'),
                ('club', 'club', '#screen-club'),
                ('shop', 'shop', '#screen-shop'),
            ]
            for key, tab, sel in screens:
                if only and key not in only:
                    continue
                pg.evaluate("(t) => DS.game.setTab(t)", tab)
                pg.wait_for_timeout(450)
                if key == 'squad':
                    # 마이팀 우측 — 변형 '3-3-1-3W 초공격·2AM' 활성 상태 (호진님 캡처 1)
                    pg.evaluate("""() => { DS.game.state().formation = '3-3-1-3W'; DS.game.save(); DS.game.setTab('squad'); }""")
                    pg.wait_for_timeout(400)
                audit(key, sel)

            if not only or 'sec' in only:
                # 비서실 모달
                pg.evaluate("() => DS.game.setTab('home')")
                pg.wait_for_timeout(350)
                pg.evaluate("() => { DS.game.secretary.state().found = true; DS.game.secretary.open(); }")
                pg.wait_for_timeout(700)
                audit('secretary', '#modal')
                pg.evaluate("() => { const m = document.getElementById('m-sec'); if (m) { m.innerHTML = ''; m.className = ''; } document.body.classList.remove('sec-open'); }")

            if not only or 'shop' in only:
                pg.evaluate("() => { try { DS.game.openShop(); } catch (e) { const b = document.querySelector('[data-act=shop]'); if (b) b.click(); } }")
                pg.wait_for_timeout(600)
                audit('shop-modal', '#modal')
                pg.evaluate("() => DS.game.closeModal()")
                pg.wait_for_timeout(250)

            if not only or 'guide' in only:
                pg.evaluate("() => { try { DS.game.openGuide(); } catch (e) { const b = document.querySelector('[data-act=guide]'); if (b) b.click(); } }")
                pg.wait_for_timeout(600)
                audit('guide', '#modal')
                pg.evaluate("() => DS.game.closeModal()")
                pg.wait_for_timeout(200)
            b.close()
    finally:
        srv.terminate()
    print('\n──── 합계 %d low-contrast ────' % total, flush=True)


if __name__ == '__main__':
    main()
