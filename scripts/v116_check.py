#!/usr/bin/env python3
"""v116 검수 — 가독성(건물 창 12종 대비 전수) · 로비 겹침/잘림/클릭 · 선수 이름 · 마이팀 주급.

  python3 scripts/v116_check.py            # 로컬(127.0.0.1:9077, work/v116-test/ds)
  python3 scripts/v116_check.py live       # 라이브(hojin8811-dev.github.io/Dot-soccer)

로컬 모드에서는 work/v116-test/ds 를 직접 서빙한다(자산 심볼릭 링크 포함).
"""
import os, sys, json

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/pw-browsers')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

LIVE = (len(sys.argv) > 1 and sys.argv[1] == 'live')
BASE = 'https://hojin8811-dev.github.io/Dot-soccer' if LIVE else 'http://127.0.0.1:%d' % int(os.environ.get('DS_PORT', '9077'))
CHROME = '/workspace/.cache/pw-browsers/chromium-1255/chrome-linux64/chrome'
SHOTS = '/workspace/work/v116-test/v116shots'
os.makedirs(SHOTS, exist_ok=True)
if not LIVE:
    # 로컬 모드 — work/v116-test/ds(저장소 사본 + 자산 심볼릭 링크)를 그대로 서빙한다
    import functools, http.server, socketserver, threading
    ROOT = os.environ.get('DS_ROOT', '/workspace/work/v116-test/ds')
    PORT = int(os.environ.get('DS_PORT', '9077'))
    socketserver.TCPServer.allow_reuse_address = True
    _srv = socketserver.TCPServer(("127.0.0.1", PORT), functools.partial(
        http.server.SimpleHTTPRequestHandler, directory=ROOT))
    threading.Thread(target=_srv.serve_forever, daemon=True).start()
TAG = 'LIVE-' if LIVE else ''
SAVE = open('/workspace/work/sim/baseline/B.json').read()
R = []


def ck(name, ok, detail=''):
    R.append((name, bool(ok), detail))
    print(('PASS ' if ok else 'FAIL ') + name + ((' — ' + str(detail)) if detail != '' else ''))


CONTRAST_JS = r"""function parseRGB(s) {
  var m = /rgba?\(([^)]+)\)/.exec(s || '');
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
      var m = /rgba?\([^)]+\)/.exec(st.backgroundImage);
      if (m) { c = parseRGB(m[0]); }
    }
    if (c && c.a > 0.001) { stack.push(c); if (c.a >= 0.999) { break; } }
    e = e.parentElement;
  }
  var out = { r: 8, g: 35, b: 30, a: 1 };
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
  /* filter: brightness() 체인은 글자색을 밝힌다 — 스캔이 실제 화면과 같아지도록 곱해 준다 */
  var k = 1, e2 = el;
  while (e2 && e2.nodeType === 1) {
    var f = getComputedStyle(e2).filter || '';
    var mb = /brightness\(([\d.]+)\)/.exec(f);
    if (mb) { k *= parseFloat(mb[1]); }
    e2 = e2.parentElement;
  }
  if (k !== 1) {
    fg = { r: Math.min(255, fg.r * k), g: Math.min(255, fg.g * k), b: Math.min(255, fg.b * k), a: fg.a };
  }
  /* opacity 체인은 글자를 배경 쪽으로 섞는다 */
  var op = 1, e3 = el;
  while (e3 && e3.nodeType === 1) {
    var o = parseFloat(getComputedStyle(e3).opacity);
    if (!isNaN(o)) { op *= o; }
    e3 = e3.parentElement;
  }
  if (op < 0.999) {
    fg = { r: fg.r * op + bg.r * (1 - op), g: fg.g * op + bg.g * (1 - op), b: fg.b * op + bg.b * (1 - op), a: 1 };
  }
  var a = lum(fg), b = lum(bg);
  var l1 = Math.max(a, b), l2 = Math.min(a, b);
  return { ratio: Math.round(((l1 + 0.05) / (l2 + 0.05)) * 100) / 100,
           fg: 'rgb(' + Math.round(fg.r) + ',' + Math.round(fg.g) + ',' + Math.round(fg.b) + ')',
           bg: 'rgb(' + Math.round(bg.r) + ',' + Math.round(bg.g) + ',' + Math.round(bg.b) + ')' };
}
/* 화면에 실제로 보이는 글줄(자식 텍스트 노드를 가진 요소)만 잰다 */
function scanContrast(rootSel, min) {
  var root = document.querySelector(rootSel);
  if (!root) { return []; }
  var out = [];
  var all = root.querySelectorAll('*');
  for (var i = 0; i < all.length; i++) {
    var e = all[i];
    var own = '';
    for (var n = e.firstChild; n; n = n.nextSibling) { if (n.nodeType === 3) { own += n.nodeValue; } }
    own = own.replace(/\s+/g, ' ').trim();
    if (!own) { continue; }
    /* 이모지·기호만 있는 칸은 글자색 대비가 의미 없다(이모지는 자체 색으로 그려진다) */
    if (!/[0-9A-Za-z가-힣]/.test(own)) { continue; }
    var st = getComputedStyle(e);
    if (st.visibility === 'hidden' || st.display === 'none' || parseFloat(st.opacity) < 0.06) { continue; }
    var r = e.getBoundingClientRect();
    if (r.width < 2 || r.height < 2) { continue; }
    var m = ratio(e);
    if (!m) { continue; }
    if (m.ratio >= min) { continue; }
    var cls = (e.className && e.className.baseVal !== undefined) ? e.className.baseVal : (e.className || '');
    out.push({ ratio: m.ratio, tag: e.tagName.toLowerCase(), cls: String(cls).slice(0, 48),
               text: own.slice(0, 34), fg: m.fg, bg: m.bg,
               box: [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)] });
  }
  out.sort(function (a, b) { return a.ratio - b.ratio; });
  return out;
}
"""
SCAN = "(sel)=>{ " + CONTRAST_JS + " return scanContrast(sel, 4.5); }"

# 겹침 — 양쪽 모두 '가장 가까운 클리핑 조상' 안에 완전히 들어 있는 글자만 본다(잘린 글자는 제외)
OVERLAP_JS = r"""
(rootSel) => {
  const root = document.querySelector(rootSel);
  if (!root) return [];
  const clipped = (e) => {
    let p = e.parentElement;
    while (p && p !== document.body) {
      const st = getComputedStyle(p);
      if (/(hidden|auto|scroll)/.test(st.overflowY) || /(hidden|auto|scroll)/.test(st.overflowX)) {
        const pr = p.getBoundingClientRect(), r = e.getBoundingClientRect();
        if (r.bottom > pr.bottom + 1 || r.right > pr.right + 1 || r.top < pr.top - 1 || r.left < pr.left - 1) { return true; }
      }
      p = p.parentElement;
    }
    return false;
  };
  const els = [];
  root.querySelectorAll('*').forEach(e => {
    let own = '';
    for (let n = e.firstChild; n; n = n.nextSibling) if (n.nodeType === 3) own += n.nodeValue;
    own = own.replace(/\s+/g, ' ').trim();
    if (!own) return;
    const st = getComputedStyle(e);
    if (st.visibility === 'hidden' || st.display === 'none' || parseFloat(st.opacity) < 0.1) return;
    const r = e.getBoundingClientRect();
    if (r.width < 2 || r.height < 2) return;
    if (clipped(e)) return;
    els.push({ e, own, r });
  });
  const out = [];
  for (let i = 0; i < els.length; i++) {
    for (let j = i + 1; j < els.length; j++) {
      const a = els[i], b = els[j];
      if (a.e.contains(b.e) || b.e.contains(a.e)) continue;
      const ox = Math.min(a.r.right, b.r.right) - Math.max(a.r.left, b.r.left);
      const oy = Math.min(a.r.bottom, b.r.bottom) - Math.max(a.r.top, b.r.top);
      if (ox > 2 && oy > 2) {
        const cl = x => (typeof x.className === 'string' ? x.className : '');
        out.push(cl(a.e) + ' | ' + a.own.slice(0, 18) + '  ×  ' + cl(b.e) + ' | ' + b.own.slice(0, 18));
      }
    }
  }
  return out.slice(0, 12);
}
"""

HIT = r"""
(sel) => {
  const el = document.querySelector('#screen-home ' + sel);
  if (!el) return { miss: 1 };
  const r = el.getBoundingClientRect();
  const t = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2);
  return { box: [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)],
           top: t ? (t.tagName + '.' + (typeof t.className === 'string' ? t.className : '')) : 'null',
           ok: !!(t && (t === el || el.contains(t))) };
}
"""


def open_hub(pg, key):
    pg.evaluate("()=>{try{DS.game.closeModal();}catch(e){}}")
    pg.wait_for_timeout(150)
    pg.evaluate("(k)=>{const e=document.querySelector('[data-hub=\\\"' + k + '\\\"]'); if(e) e.click();}", key)
    pg.wait_for_timeout(700)


with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=CHROME)
    ctx = b.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
    pg = ctx.new_page()
    errs, bad = [], []
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:220]))
    pg.on('console', lambda m: errs.append('console: ' + m.text[:160]) if m.type == 'error' else None)
    pg.on('response', lambda r: bad.append(f'{r.status} {r.url}') if r.status >= 400 else None)

    # ── [1] 이름 복구(시즌 15 세이브) ──
    pg.goto(BASE + '/privacy.html', wait_until='domcontentloaded')
    pg.evaluate("()=>localStorage.clear()")
    pg.evaluate("(t)=>{localStorage.setItem('dot-soccer-v3-save',t);localStorage.setItem('dot-soccer-active-slot','1');localStorage.setItem('dot-soccer-lang','ko');}", SAVE)
    pg.goto(BASE + '/index.html?notitle=1&noopening=1&v=116&b=131', wait_until='domcontentloaded')
    pg.wait_for_timeout(4200)
    try:
        pg.evaluate("()=>{DS.game.closeModal();}")
    except Exception:
        pass
    pg.wait_for_timeout(300)
    nm = pg.evaluate("""()=>{
      const S = DS.game.state();
      const raw = JSON.parse(localStorage.getItem('dot-soccer-v3-save'));
      const bad = n => /^[가-힣]{2} [가-힣]$/.test(n || '');
      let cnt = 0, street = [];
      (function walk(o, p) {
        if (!o || typeof o !== 'object') return;
        for (const k in o) { const v = o[k];
          if (typeof v === 'string' && bad(v)) { cnt++; if (street.length < 3) street.push(p + '.' + k + '=' + v); }
          else if (v && typeof v === 'object') walk(v, p + '.' + k); }
      })(raw, '');
      return { fix: raw.nameFix, bad: cnt, street,
        squad: S.squad.map(p => p.name),
        three: S.squad.filter(p => /^[가-힣]{3}$/.test(p.name)).length,
        youth: (S.youth && S.youth.intake ? S.youth.intake.map(p => p.name) : []),
        hof: (S.hof || []).slice(0, 3).map(p => p.name) };
    }""")
    ck('이름 이전 플래그 nameFix=116', nm['fix'] == 116, nm['fix'])
    ck('저장본에 "이름 성" 이름 0 (시즌15 세이브)', nm['bad'] == 0, nm['street'])
    ck('1군 18명 전원 3글자 한국 이름', nm['three'] == len(nm['squad']), nm['squad'][:6])
    ck('유소년 이름 3글자', all(len(x) == 3 for x in nm['youth']), nm['youth'])
    ck('명전 이름 3글자', all(len(x) == 3 for x in nm['hof']), nm['hof'])

    # ── [2] 건물 창 12종: 대비 4.5 미만 0 · 겹침 0 ──
    pg.evaluate("()=>DS.game.setTab('club')")
    pg.wait_for_timeout(800)
    total_low, total_ov = 0, 0
    for key in ['club:tactics', 'club:medical', 'club:youth', 'club:training', 'club:hof', 'club:office']:
        open_hub(pg, key)
        low = []
        for step in range(3):
            pg.evaluate("""(step)=>{
              const m=document.getElementById('modal');
              const c=Array.from(m.querySelectorAll('*')).filter(e=>/(auto|scroll)/.test(getComputedStyle(e).overflowY)&&e.scrollHeight-e.clientHeight>8);
              c.sort((a,b)=>(b.scrollHeight-b.clientHeight)-(a.scrollHeight-a.clientHeight));
              if(!c.length) return; const e=c[0]; e.scrollTop=Math.round((e.scrollHeight-e.clientHeight)*step/2);
            }""", step)
            pg.wait_for_timeout(280)
            low += pg.evaluate(SCAN, '#modal')
        seen, uniq = set(), []
        for r in low:
            k = (r['cls'], r['text'], r['ratio'])
            if k in seen:
                continue
            seen.add(k)
            uniq.append(r)
        ov = pg.evaluate(OVERLAP_JS, '#modal')
        total_low += len(uniq)
        total_ov += len(ov)
        ck('건물 창 %s — 대비 4.5:1 미만 0' % key.split(':')[1], len(uniq) == 0,
           [(r['ratio'], r['cls'][:16], r['text'][:14]) for r in uniq[:4]])
        ck('건물 창 %s — 글자 겹침 0' % key.split(':')[1], len(ov) == 0, ov[:3])
        pg.screenshot(path=os.path.join(SHOTS, 'v116-%s%s-844x390.png' % (TAG, key.split(':')[1])))
    for key in ['smatch:stadium', 'smatch:arena', 'smatch:hall', 'shop:nego', 'shop:scout', 'shop:out']:
        pg.evaluate("()=>DS.game.setTab('smatch')" if key.startswith('smatch') else "()=>DS.game.setTab('shop')")
        pg.wait_for_timeout(600)
        open_hub(pg, key)
        low = pg.evaluate(SCAN, '#modal')
        ov = pg.evaluate(OVERLAP_JS, '#modal')
        total_low += len(low)
        total_ov += len(ov)
        ck('건물 창 %s — 대비 4.5:1 미만 0' % key.split(':')[1], len(low) == 0,
           [(r['ratio'], r['cls'][:16], r['text'][:14]) for r in low[:3]])
        ck('건물 창 %s — 글자 겹침 0' % key.split(':')[1], len(ov) == 0, ov[:2])
        pg.screenshot(path=os.path.join(SHOTS, 'v116-%s%s-844x390.png' % (TAG, key.split(':')[1])))
    ck('건물 창 12종 합계 — 저대비 0', total_low == 0, total_low)
    ck('건물 창 12종 합계 — 겹침 0', total_ov == 0, total_ov)

    # ── [3] 마이팀: 주급 칩이 잘리지 않는가 · 네 칸 스크롤 0 ──
    pg.evaluate("()=>{try{DS.game.closeModal();}catch(e){}}")
    pg.evaluate("()=>DS.game.setTab('squad')")
    pg.wait_for_timeout(900)
    sq = pg.evaluate("""()=>{
      const left = document.querySelector('#screen-squad .sq-left').getBoundingClientRect();
      const wage = document.querySelector('#screen-squad .sq-wage');
      const wr = wage.getBoundingClientRect();
      const mode = document.querySelector('#screen-squad .sq-mode').getBoundingClientRect();
      const right = document.querySelector('#screen-squad .sq-right');
      const pane = document.querySelector('#screen-squad [data-act="sqpane"]');
      return { wageRight: Math.round(wr.right), leftRight: Math.round(left.right), modeRight: Math.round(mode.right),
               wageText: wage.textContent.trim(), wageScroll: wage.scrollWidth, wageClient: wage.clientWidth,
               rightScroll: right ? right.scrollHeight - right.clientHeight : 0,
               panes: document.querySelectorAll('[data-act="sqpane"]').length };
    }""")
    ck('마이팀 주급 칩이 좌측 칸 안에 들어옴(잘림 0)',
       sq['wageRight'] <= sq['leftRight'] + 1 and sq['wageScroll'] <= sq['wageClient'] + 1,
       sq)
    ck('마이팀 우측 패널 스크롤 0 · 네 칸', sq['rightScroll'] <= 0 and sq['panes'] == 4, sq)
    pg.screenshot(path=os.path.join(SHOTS, 'v116-%ssquad-844x390.png' % TAG))

    # ── [4] 공식전 로비: 뷰포트 3종 겹침·잘림·클릭 ──
    for (W, H) in [(844, 390), (740, 340), (900, 420)]:
        ctx2 = b.new_context(viewport={'width': W, 'height': H}, locale='ko-KR')
        p2 = ctx2.new_page()
        e2 = []
        p2.on('pageerror', lambda e: e2.append(str(e)[:160]))
        p2.goto(BASE + '/privacy.html', wait_until='domcontentloaded')
        p2.evaluate("()=>localStorage.clear()")
        p2.goto(BASE + '/index.html?notitle=1&noopening=1&v=116&b=131', wait_until='domcontentloaded')
        p2.wait_for_timeout(3400)
        p2.evaluate("()=>{try{DS.game.secretary.found.skip();}catch(e){}}")
        p2.wait_for_timeout(900)
        p2.evaluate("""()=>{const sk=document.querySelector('#m-sec [data-act="sectskip"]'); if(sk) sk.click();
          const s=document.getElementById('m-sec'); if(s){s.classList.remove('on'); s.style.display='none';}
          try{const S=DS.game.state(); S.tut={done:true,step:0,runs:1}; S.secretary.tut={done:true,step:0,runs:1}; S.secretary.hide=99; DS.game.save(); DS.game.renderAll();}catch(x){}}""")
        p2.wait_for_timeout(700)
        ov = p2.evaluate(OVERLAP_JS, '#screen-home')
        ck('로비 %dx%d — 글자 겹침 0' % (W, H), len(ov) == 0, ov[:3])
        # 잘림: 히어로 안 요소가 카드 밖으로 나갔는지
        clip = p2.evaluate("""()=>{
          const hero = document.querySelector('#screen-home .lb-hero').getBoundingClientRect();
          const out = [];
          document.querySelectorAll('#screen-home .lb-hero-in > *, #screen-home .lb-hero-copy > *').forEach(e => {
            const r = e.getBoundingClientRect();
            if (r.width < 2) return;
            if (r.bottom > hero.bottom + 1 || r.right > hero.right + 1) out.push((e.className || e.tagName) + ' ' + Math.round(r.bottom) + '>' + Math.round(hero.bottom));
          });
          return out;
        }""")
        ck('로비 %dx%d — 히어로 내용이 카드 밖으로 안 나감' % (W, H), len(clip) == 0, clip[:3])
        hits = {}
        for sel in ['.lb-kickbtn', '.lb-cond', '.lb-tile.t-squad', '.lb-tile.t-youth', '.lb-tile.t-record', '.lb-tile.t-market', '.lm-toggle']:
            hits[sel] = p2.evaluate(HIT, sel)
        allok = all(h.get('ok') for h in hits.values())
        ck('로비 %dx%d — 킥오프·체력·타일4·구단정보 클릭 가능' % (W, H), allok,
           {k: (v.get('ok'), v.get('top')) for k, v in hits.items() if not v.get('ok')})
        ck('로비 %dx%d — 콘솔 오류 0' % (W, H), len(e2) == 0, e2[:2])
        p2.screenshot(path=os.path.join(SHOTS, 'v116-%slobby-%dx%d.png' % (TAG, W, H)))
        ctx2.close()

    # ── [5] 콘솔/HTTP ──
    hard = [e for e in errs if 'Failed to load resource' not in e]
    ck('콘솔 pageerror/오류 0', len(hard) == 0, hard[-3:])
    badf = [x for x in bad if '/icons/' not in x and 'mangomarket' not in x and 'badge.svg' not in x and 'gtm' not in x]
    ck('HTTP 4xx/5xx 0(외부 배지·아이콘 제외)', len(badf) == 0, badf[-4:])
    b.close()

ok = sum(1 for x in R if x[1])
print('\n== v116 요약 %d/%d PASS ==' % (ok, len(R)))
print('shots', SHOTS)
sys.exit(0 if ok == len(R) else 1)
