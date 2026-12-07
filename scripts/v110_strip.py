#!/usr/bin/env python3
"""v110 — 성향 7색 비교 스트립(빨주노초파남보).
   실제 게임 칩(.lockchip, css/style.css) 렌더링을 그대로 써서 밝은 배경·어두운 배경 두 줄로 뽑는다.

  python3 scripts/v110_strip.py            # 로컬(844×390 · 390×844 · 1400×760)
  LIVE=1 python3 scripts/v110_strip.py     # 라이브 https://hojin8811-dev.github.io/Dot-soccer
"""
import os, threading, functools, http.server, socketserver

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/pwbrowsers')
os.environ['LD_LIBRARY_PATH'] = '/workspace/work/.syslibs/root/usr/lib/x86_64-linux-gnu:/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu' + (
    ':' + os.environ['LD_LIBRARY_PATH'] if os.environ.get('LD_LIBRARY_PATH') else '')
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CHROME = os.environ.get('CHROME', '/workspace/work/bin/chrome.sh')
PORT = int(os.environ.get('PORT', '8997'))
LIVE = os.environ.get('LIVE') == '1'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer' if LIVE else 'http://127.0.0.1:%d' % PORT
SHOT_DIR = os.path.join(ROOT, 'browser', 'v110')
os.makedirs(SHOT_DIR, exist_ok=True)

# 빨주노초파남보 순서(사용자 지정)
RAINBOW = [['fight', '투지'], ['crea', '창의'], ['bold', '패기'], ['dev', '헌신'],
           ['calm', '냉정'], ['tech', '기교'], ['tune', '화합']]


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


if not LIVE:
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(("127.0.0.1", PORT), functools.partial(Q, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()

BUILD = r"""
async (args) => {
  var order = args.order, layout = args.layout, big = args.big;
  var wait = (ms) => new Promise(r => setTimeout(r, ms));
  for (var k = 0; k < 80 && !(window.DS && DS.V109 && DS.LOCKER && DS.LOCKER.length === 7); k++) { await wait(150); }
  var L = {};
  (DS.LOCKER || []).forEach(function (x) { L[x.key] = x; });
  function chip(key) {
    var o = L[key] || { color: '#888', name: key };
    return '<span class="lockchip" style="--lc:' + o.color + '"><i>' + DS.V109.iconOf(key) + '</i>' + o.name + '</span>';
  }
  function meta(key) {
    var o = L[key] || { color: '#888' };
    return '<span class="meta"><span class="dot" style="background:' + o.color + '"></span>' +
      '<code>' + o.color.toUpperCase() + '</code></span>';
  }
  function row(cls, bigRow) {
    var isStack = (layout === 'stack');
    var inner = order.map(function (o) {
      return (isStack ? '<div class="li">' : '<div class="it">') + chip(o[0]) + meta(o[0]) + '</div>';
    }).join('');
    return '<div class="row ' + cls + (isStack ? ' stack' : '') + (bigRow ? ' big' : '') + '">' + inner + '</div>';
  }
  var R = row;
  var html = '' +
    '<div class="st-hd">v110 · 성향 7색 — <b>빨 · 주 · 노 · 초 · 파 · 남 · 보</b></div>' +
    '<div class="st-sub">실제 게임 칩(.lockchip) 그대로 · 헥스는 js/data.js LOCKER + js/v107.js LOCK_ADD 값</div>' +
    '<div class="lbl">어두운 배경 (게임 화면) · 크게</div>' + R('dark', true) +
    '<div class="lbl">어두운 배경 · 실제 크기 8.5px</div>' + R('dark small', false) +
    '<div class="lbl">밝은 배경 · 실제 크기(대비 확인용, 게임엔 없음)</div>' + R('light small', false) +
    '<div class="foot">게임 화면 배경은 전부 어두운 초록(#0f2f28 계열) — 왼쪽부터 빨강 투지 → 보라 화합까지 색상환을 한 바퀴 돈다.</div>';
  var d = document.createElement('div');
  d.id = 'v110strip';
  d.innerHTML = html;
  document.body.appendChild(d);
  var css = document.createElement('style');
  css.textContent = `
  #v110strip{position:fixed;inset:0;z-index:999999;background:#061a16;color:#eaf4e2;
    font-family:var(--font);padding:10px 14px;box-sizing:border-box;overflow:hidden;}
  #v110strip .st-hd{font-size:15px;font-weight:900;letter-spacing:-.2px;}
  #v110strip .st-hd b{color:#c8f169;}
  #v110strip .st-sub{font-size:9px;color:rgba(233,244,221,.55);margin-top:2px;}
  #v110strip .lbl{font-size:8.5px;font-weight:800;color:rgba(233,244,221,.5);margin:8px 0 3px;letter-spacing:.2px;}
  #v110strip .row{display:grid;grid-template-columns:repeat(7,1fr);gap:6px;align-items:center;
    padding:7px 9px;border-radius:10px;}
  #v110strip .row.dark{background:#0f2f28;border:1px solid rgba(255,255,255,.06);}
  #v110strip .row.light{background:#fbf9f2;border:1px solid #e4ddcb;}
  #v110strip .row.big .lockchip{font-size:15px;padding:3px 9px;border-radius:10px;gap:4px;}
  #v110strip .row.big .lockchip i{font-size:14px;}
  #v110strip .row.big .meta code{font-size:10px;}
  #v110strip .it{display:flex;flex-direction:column;align-items:center;gap:3px;min-width:0;}
  #v110strip .meta{display:flex;align-items:center;gap:4px;}
  #v110strip .dot{width:9px;height:9px;border-radius:3px;display:inline-block;}
  #v110strip code{font-size:8.5px;font-weight:800;letter-spacing:.2px;color:rgba(233,244,221,.8);font-family:ui-monospace,monospace;}
  #v110strip .row.light code{color:#5c6b62;}
  /* 세로(390×844) — 한 줄에 한 색 */
  #v110strip .row.stack{grid-template-columns:1fr;gap:5px;}
  #v110strip .foot{margin-top:8px;font-size:8.5px;color:rgba(233,244,221,.45);line-height:1.45;}
  @media (max-aspect-ratio: 1/1){
    #v110strip{padding:12px 14px;}
    #v110strip .st-hd{font-size:16px;}
    #v110strip .st-sub{font-size:9.5px;}
    #v110strip .lbl{margin-top:12px;font-size:9.5px;}
    #v110strip .row.stack{gap:7px;padding:9px 10px;}
    #v110strip .row.stack.big .lockchip{font-size:15px;padding:3px 10px;}
    #v110strip .foot{margin-top:14px;font-size:9.5px;}
  }
  #v110strip .li{display:flex;align-items:center;justify-content:space-between;gap:8px;}
  #v110strip .row.stack.big .lockchip{font-size:17px;padding:4px 12px;border-radius:11px;gap:5px;}
  #v110strip .row.stack.big .lockchip i{font-size:15px;}
  #v110strip .row.stack.big .meta code{font-size:11px;}
  `;
  document.head.appendChild(css);
  await wait(350);
  return (DS.LOCKER || []).map(function (x) { return x.key + ':' + x.color; });
}
"""

JOBS = [(844, 390, 'grid', '00-strip-844x390', 2, False),
        (390, 844, 'stack', '00-strip-390x844', 2, False),
        (1400, 760, 'grid', '00-strip-1400x760', 1, False),
        (844, 390, 'grid', '00-strip-844x390-tight', 2, True)]

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=CHROME)
    errs = []
    for (w, h, layout, name, dsf, tight) in JOBS:
        ctx = b.new_context(viewport={'width': w, 'height': h}, locale='ko-KR', device_scale_factor=dsf)
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        pg.goto(BASE + '/index.html?notitle=1&noopening=1&lang=ko', wait_until='domcontentloaded')
        pg.wait_for_timeout(2400)
        try:
            pg.eval_on_selector("#m-sec [data-act='sectskip']", "e=>e.click()")
        except Exception:
            pass
        pg.wait_for_timeout(400)
        cols = pg.evaluate(BUILD, {'order': RAINBOW, 'layout': layout, 'big': True})
        pg.wait_for_timeout(500)
        path = os.path.join(SHOT_DIR, (('LIVE-' if LIVE else '') + name) + '.png')
        if tight:
            pg.evaluate("""()=>{var e=document.getElementById('v110strip');
              e.style.position='absolute'; e.style.inset='auto'; e.style.left='0'; e.style.right='0';
              e.style.top='0'; e.style.paddingBottom='14px';}""")
            pg.wait_for_timeout(250)
            pg.query_selector('#v110strip').screenshot(path=path)
        else:
            pg.screenshot(path=path)
        print('[shot]', path, cols)
        ctx.close()
    b.close()
print('pageerror:', errs[:3])
