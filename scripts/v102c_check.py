"""v102c 대비 측정 하네스 — 모달(.sheet) 속 글자의 실제 렌더 픽셀 대비를 잰다.

① 창단식 3단계를 실제 클릭으로 통과 → 라이브와 같은 세이브 상태
② 화면별 시트를 열어 가며 모든 글자 요소의 color vs 배경 픽셀 대비(WCAG) 측정
③ 4.5:1(큰 글자 3:1) 미만을 리포트 + 캡처
"""
import os, sys, tempfile, threading, functools, http.server, socketserver, json, time
from collections import Counter
from playwright.sync_api import sync_playwright
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = tempfile.mkdtemp(prefix='v102c-qa-')  # 검수 산출물은 저장소 밖 임시 폴더로
PORT = 8905
W, H = 844, 390


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


def serve():
    h = functools.partial(Q, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", PORT), h)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


COLLECT = r"""() => {
  const root = document.querySelector('#modal .sheet');
  if (!root) return null;
  const out = [];
  for (const el of root.querySelectorAll('*')) {
    let txt = '';
    for (const n of el.childNodes) if (n.nodeType === 3) txt += n.nodeValue;
    txt = txt.trim();
    if (!txt) continue;
    const cs = getComputedStyle(el);
    if (cs.visibility === 'hidden' || cs.display === 'none' || +cs.opacity < 0.2) continue;
    const r = el.getBoundingClientRect();
    if (r.width < 4 || r.height < 4 || r.bottom < 0 || r.top > innerHeight) continue;
    out.push({ i: out.length,
      sel: el.tagName.toLowerCase() + (el.className ? '.' + String(el.className).trim().replace(/\s+/g, '.') : ''),
      text: txt.slice(0, 26), color: cs.color, fs: parseFloat(cs.fontSize), fw: cs.fontWeight,
      mult: (function () {
        let m = 1, o = 1, e = el;
        while (e && e !== root) {
          const s = getComputedStyle(e);
          const f = s.filter || '';
          const mm = f.match(/brightness\(([\d.]+)\)/);
          if (mm) m *= parseFloat(mm[1]);
          o *= parseFloat(s.opacity || 1);
          e = e.parentElement;
        }
        return Math.round(m * o * 100) / 100;
      })(),
      x: r.left, y: r.top, w: r.width, h: r.height });
  }
  return out;
}"""

HIDE_TEXT = r"""() => {
  const root = document.querySelector('#modal .sheet');
  let n = 0;
  for (const el of root.querySelectorAll('*')) {
    let has = false;
    for (const nd of el.childNodes) if (nd.nodeType === 3 && nd.nodeValue.trim()) { has = true; break; }
    if (!has) continue;
    el.style.setProperty('color', 'transparent', 'important');
    el.style.setProperty('-webkit-text-fill-color', 'transparent', 'important');
    el.style.setProperty('text-shadow', 'none', 'important');
    el.setAttribute('data-v102c', '1');
    n++;
  }
  return n;
}"""

RESTORE_TEXT = r"""() => {
  const root = document.querySelector('#modal .sheet');
  if (!root) return;
  for (const el of root.querySelectorAll('[data-v102c]')) {
    el.style.removeProperty('color');
    el.style.removeProperty('-webkit-text-fill-color');
    el.style.removeProperty('text-shadow');
    el.removeAttribute('data-v102c');
  }
}"""


def lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4


def lum(rgb):
    return 0.2126 * lin(rgb[0]) + 0.7152 * lin(rgb[1]) + 0.0722 * lin(rgb[2])


def ratio(a, b):
    la, lb = lum(a), lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def parse_rgb(s):
    v = s[s.find('(') + 1:s.rfind(')')].split(',')
    rgb = tuple(int(float(x)) for x in v[:3])
    a = float(v[3]) if len(v) > 3 else 1.0
    return rgb, a


def _shot(page, name):
    path = os.path.join(OUT, name + '.png')
    page.screenshot(path=path)
    return path


def bg_sample(img, box):
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    x0 = max(0, min(img.width - 1, x0)); y0 = max(0, min(img.height - 1, y0))
    x1 = max(x0 + 1, min(img.width, x1)); y1 = max(y0 + 1, min(img.height, y1))
    crop = img.crop((x0, y0, x1, y1)).convert('RGB')
    px = list(crop.getdata())
    if not px:
        return (0, 0, 0)
    c = Counter((r >> 3, g >> 3, b >> 3) for (r, g, b) in px)
    (qr, qg, qb), _ = c.most_common(1)[0]
    return (min(255, qr << 3 | 4), min(255, qg << 3 | 4), min(255, qb << 3 | 4))


def text_color(normal, bgimg, box):
    """글자만 남긴 두 장(원본 / 글자 투명)의 차이로 '실제로 그려진 글자 색'을 얻는다.
    filter: brightness() · 인라인 색 · 그라데이션 배경까지 그대로 반영된다."""
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    x0 = max(0, min(normal.width - 1, x0)); y0 = max(0, min(normal.height - 1, y0))
    x1 = max(x0 + 1, min(normal.width, x1)); y1 = max(y0 + 1, min(normal.height, y1))
    a = list(normal.crop((x0, y0, x1, y1)).convert('RGB').getdata())
    b = list(bgimg.crop((x0, y0, x1, y1)).convert('RGB').getdata())
    if not a:
        return None
    diffs = [abs(p[0] - q[0]) + abs(p[1] - q[1]) + abs(p[2] - q[2]) for p, q in zip(a, b)]
    mx = max(diffs)
    if mx < 40:
        return None  # 글자가 실제로 그려지지 않았다(가려짐 등) — 판단 보류
    sel = [p for p, d in zip(a, diffs) if d >= mx * 0.75]
    if not sel:
        return None
    n = len(sel)
    return (sum(p[0] for p in sel) // n, sum(p[1] for p in sel) // n, sum(p[2] for p in sel) // n)


def audit(page, tag, report, shot_name=None):
    items = page.evaluate(COLLECT)
    if items is None:
        return None
    normal = Image.open(_shot(page, f'_tx_{tag}'))
    page.evaluate(HIDE_TEXT)
    page.wait_for_timeout(90)
    bgimg = Image.open(_shot(page, f'_bg_{tag}'))
    page.evaluate(RESTORE_TEXT)
    if shot_name:
        page.screenshot(path=os.path.join(OUT, shot_name))
    bad = []
    for it in items:
        rgb, alpha = parse_rgb(it['color'])
        if alpha < 0.15:
            continue
        box = (it['x'] + 2, it['y'] + 2, it['x'] + max(3, it['w'] - 2), it['y'] + max(3, it['h'] - 2))
        bg = bg_sample(bgimg, box)
        mult = it.get('mult') or 1
        if mult != 1:
            rgb = tuple(min(255, int(c * mult)) for c in rgb)
        tc = rgb
        r = ratio(tc, bg)
        large = it['fs'] >= 18 or (it['fs'] >= 14 and int(it['fw'] or 400) >= 700)
        need = 3.0 if large else 4.5
        if r < need:
            bad.append({**it, 'bg': bg, 'ratio': round(r, 2), 'need': need, 'tc': list(tc)})
    bad.sort(key=lambda x: x['ratio'])
    report[tag] = {'count': len(items), 'bad': bad}
    print(f'  [{tag}] 글자 {len(items)}개 · 저대비 {len(bad)}개')
    for x in bad[:10]:
        print(f"     {x['ratio']:>5}:1 {x['sel'][:44]:<44} {x['text'][:16]!r} {x.get('tc')} on {x['bg']} {x['fs']}px")
    return bad


def _ensure_out():
    os.makedirs(OUT, exist_ok=True)


def main():
    _ensure_out()
    srv = serve()
    report = {}
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": W, "height": H}, device_scale_factor=1, is_mobile=True, has_touch=True)
        page = ctx.new_page()
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)))
        page.goto(f"http://127.0.0.1:{PORT}/index.html?notitle=1&noopening=1")
        page.wait_for_timeout(2200)

        def close():
            page.evaluate("""() => { const b = document.querySelector('#modal .sheet-head .x'); if (b) b.click(); else document.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape'})); }""")
            page.wait_for_timeout(260)

        def click(js):
            try:
                return page.evaluate(js)
            except Exception as e:
                return 'err:' + str(e)[:60]

        # 창단식 3단계 통과
        for _ in range(24):
            r = page.evaluate("""() => {
              const sec = document.getElementById('m-sec');
              if (!sec || !sec.classList.contains('on')) return 'none';
              const q = (a) => sec.querySelector('[data-act="'+a+'"]');
              if (q('fddone')) { q('fddone').click(); return 'club'; }
              if (q('fdmpick')) { q('fdmpick').click(); return 'mgr'; }
              const un = Array.from(sec.querySelectorAll('.fdd-card')).filter(c => !c.classList.contains('on'));
              if (un.length) { un[0].click(); return 'flip'; }
              const fd = document.getElementById('fdd-done');
              if (fd && !fd.hasAttribute('disabled')) { fd.click(); return 'draftdone'; }
              if (q('fdbrief')) return 'ready';
              return 'stuck';
            }""")
            page.wait_for_timeout(550)
            if r in ('ready', 'none', 'stuck'):
                break
        page.wait_for_timeout(1500)
        print('opening:', json.dumps(page.evaluate("() => DS.game.v102c.opening()"), ensure_ascii=False))
        page.evaluate("() => { if (document.getElementById('opening').classList.contains('on')) window.__DS_OPENING_HIDE(); }")
        page.wait_for_timeout(400)
        # 창단 완료 카드 → 비서 브리핑(감사 대상 아님) → 닫고 로비
        page.evaluate("() => { const b=document.querySelector('#m-sec [data-act=\"fdbrief\"]'); if(b)b.click(); }")
        page.wait_for_timeout(900)
        page.evaluate("() => { const b=document.querySelector('#m-sec [data-act=\"secclose\"]'); if(b)b.click(); }")
        page.wait_for_timeout(500)

        # ① 제보된 두 모달
        page.evaluate("() => document.querySelector('.tb-chip.tb-guide').click()")
        page.wait_for_timeout(650)
        audit(page, 'B01-guide-sheet', report, 'shot-guide-sheet.png')
        page.evaluate("() => document.querySelector('#modal [data-act=\"guidebook\"]').click()")
        page.wait_for_timeout(600)
        audit(page, 'B02-guide-book', report)
        close()

        for k in ['media', 'fine', 'camp', 'refund', 'slump', 'revival']:
            page.evaluate("(k) => DS.game.v102c.event(k)", k)
            page.wait_for_timeout(600)
            audit(page, 'B03-event-' + k, report, 'shot-event-%s.png' % k)
            close()

        # ② 화면별 시트 전수 스윕
        SAFE = {
            'home': ['mudex', 'deck', 'retirelist', 'divview', 'cupbracket'],
            'squad': ['player', 'mgrmodal', 'rolesheet', 'evolvelist', 'ctac', 'deck'],
            'club': ['player', 'mgrmodal', 'skilltree', 'mgrform', 'research', 'trainmenu', 'deal'],
            'shop': ['player', 'item'],
            'smatch': ['tower', 'challenge', 'pvpmycode', 'pvprival', 'smatchticket'],
        }
        for tab, acts in SAFE.items():
            page.evaluate("(t) => document.querySelector('#tabbar [data-tab=\"'+t+'\"]').click()", tab)
            page.wait_for_timeout(700)
            for act in acts:
                n = page.evaluate("(a) => document.querySelectorAll('#screen-"+tab+" [data-act=\"'+a+'\"]').length", act)
                for idx in range(min(n, 2)):
                    ok = page.evaluate("""(arg) => {
                      const [t, a, i] = arg;
                      const els = Array.from(document.querySelectorAll('#screen-'+t+' [data-act="'+a+'"]'));
                      if (!els[i]) return false;
                      els[i].click(); return true;
                    }""", [tab, act, idx])
                    page.wait_for_timeout(650)
                    on = page.evaluate("() => { const m=document.getElementById('modal'); return m.classList.contains('on'); }")
                    if on:
                        audit(page, f'S-{tab}-{act}-{idx}', report)
                        close()
                    page.wait_for_timeout(150)

        print('ERRS', errs[:6])
        b.close()
    srv.shutdown()
    with open(os.path.join(OUT, 'contrast-report.json'), 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=1)
    total = sum(v['count'] for v in report.values())
    bad = sum(len(v['bad']) for v in report.values())
    print(f'\n== 총 {len(report)}개 시트 · 글자 {total}개 · 저대비 {bad}개 ==')


main()
