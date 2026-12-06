#!/usr/bin/env python3
"""꼬마일레븐 FC v97b 검수 — 실플레이 불편점 3건(이름표·하프타임 다크·지시 줄) 폴리싱

  ver    : ?v=97&b=107 · sw 캐시 dot-soccer-v97-20261206b · v97b 마커 · b=106 잔재 0
  plate  : 공 소유자 이름표 ↔ 공 비겹침(중계·전체 뷰 × 홈·어웨이 × 위치 스윕)
           · moved(옛 자리였다면 겹쳤던 프레임) > 0 으로 '고치기 전 증상'도 함께 남긴다
  half   : 하프타임 추천서가 다크 에메랄드(패널 휘도 ≤ 0.10 · 크림 잔재 0 · 글자 대비 4.5:1 이상)
           + 선수 교체 패널·첫 경기 코치마크 카드도 같은 톤
  strip  : 우측 `지시` 줄 — 4항목 + `조작 ›` 잘림 0 (4조합 × 844×390 · 740×360)
  regress: v97_check.py 의 ver·pitch·contrast 회귀
  shots  : 대표 스크린샷 3장(preview/v97b, 844×390)
  live   : 배포 후 라이브 md5 7/7 · 실기(버전·오류)

사용:
  python3 scripts/v97b_check.py ver plate half strip
  python3 scripts/v97b_check.py shots
  URL=https://hojin8811-dev.github.io/Dot-soccer/ python3 scripts/v97b_check.py live
"""
import os, sys, json, time, subprocess, hashlib, importlib.util
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu'
from playwright.sync_api import sync_playwright  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


V97 = _load('v97c', os.path.join(HERE, 'v97_check.py'))
CON = _load('v97con', os.path.join(HERE, 'v97_contrast.py'))

PORT = int(os.environ.get('PORT', '9011'))
LIVE = 'live' in sys.argv[1:]
Q = '?v=97&b=107'
BASE = (os.environ.get('URL') or 'https://hojin8811-dev.github.io/Dot-soccer/') if LIVE else 'http://127.0.0.1:%d/' % PORT
MODES = sys.argv[1:] or ['ver', 'plate', 'half', 'strip']
SHOT = os.path.join(REPO, 'preview/v97b')
os.makedirs(SHOT, exist_ok=True)
RES, ERRS = [], []


def chk(ok, msg, extra=''):
    RES.append((bool(ok), msg, str(extra)))
    print(('PASS ' if ok else 'FAIL ') + msg + (('  [' + str(extra)[:320] + ']') if extra != '' else ''), flush=True)


def rd(p):
    return open(os.path.join(REPO, p), encoding='utf-8').read()


def md5(rel):
    return hashlib.md5(open(os.path.join(REPO, rel), 'rb').read()).hexdigest()


def boot(pg, w=844, h=390):
    pg.set_viewport_size({'width': w, 'height': h})
    pg.goto(BASE + Q + '&notitle=1&noopening=1', wait_until='load')
    pg.wait_for_timeout(1500)
    pg.evaluate(V97.CLEAN)
    pg.wait_for_timeout(300)


def kickoff(pg):
    if pg.evaluate("() => !DS.Match.running"):
        pg.evaluate("() => document.querySelector('[data-act=kickoff]').click()")
        pg.wait_for_timeout(2200)


KOREAN = """() => { const B = window.__B;
  const hn = ['조찬영','임석현','김도윤','박서준','이하람','최민결','정우찬','한지호','오세훈','문태양','강윤성'];
  const an = ['서정우','노건우','배시우','황도현','구민재','류재혁','송지훈','양준혁','엄태식','피재민','홍석구'];
  B.lineup.forEach(function (x, i) { x.player.name = hn[i] || x.player.name; });
  B.awayPlayers.forEach(function (x, i) { x.name = an[i] || x.name; });
}"""


def start(pg, seed=4242, on=1):
    pg.evaluate(V97.SEED, seed)
    pg.evaluate(V97.BUILD, {'hform': '4-4-2', 'htac': 'balanced', 'aform': '4-3-3', 'atac': 'balanced',
                            'hovr': 62, 'aovr': 62})
    pg.evaluate(KOREAN)
    pg.evaluate("""(on) => { const M = DS.Match; if (M.running) { M.stop(); }
        M.start(Object.assign({}, window.__B)); M.speed = 1;
        M.qaV96D(on); M.qaPause(true); M.qaV82Fix(true); M.qaV81(true); M.qaV82(true);
        M.qaStep(60); }""", on)
    pg.wait_for_timeout(250)


# ─────────────────────────────── ver ───────────────────────────────
def check_ver():
    print('\n== ver: ?v=97&b=107 · sw dot-soccer-v97-20261206b · v97b 마커', flush=True)
    ih, sw, mf = rd('index.html'), rd('sw.js'), rd('manifest.webmanifest')
    mt, gm, cs = rd('js/match.js'), rd('js/game.js'), rd('css/style.css')
    hd, rdme = rd('HANDOFF.md'), rd('README.md')
    chk(ih.count('v=97&b=107') >= 10, 'index.html 캐시 버스터 v=97&b=107', ih.count('v=97&b=107'))
    chk('b=106' not in ih and 'b=106' not in sw and 'b=106' not in mf, 'b=106 잔재 0',
        (ih.count('b=106'), sw.count('b=106'), mf.count('b=106')))
    chk("var CACHE = 'dot-soccer-v97-20261206b'" in sw, 'sw 캐시 이름 dot-soccer-v97-20261206b', '')
    chk("'dot-soccer-v97-20261206'" not in sw, 'sw 옛 캐시 이름(20261206) 0', '')
    chk('v=97&b=107' in mf, 'manifest start_url·아이콘 v=97&b=107', '')
    chk('var WORLD_H = 154;' in mt, 'v97 구장 유지 — WORLD_H 154', '')
    chk('function ballDrawR' in mt and 'M.v97b = function' in mt, 'match.js — v97b 이름표 측정 훅', '')
    chk('carrierPlate' in mt and "ctx.fillStyle = 'rgba(6,26,22,0.90)'" in mt,
        'match.js — 이름표를 공 뒤로 미루고 판을 0.90 으로', '')
    chk('function touchSummaryHTML' in gm, 'game.js — 지시 두 줄 요약(touchSummaryHTML)', '')
    chk('#m-overlay {' in cs and '.tl-vals' in cs and '.tl-num' in cs, 'css/style.css — v97b 3건 반영', '')
    chk('v97b' in hd and 'v97b' in rdme, 'HANDOFF·README v97b 기록', '')


# ─────────────────────────────── plate ───────────────────────────────
PLATE_SWEEP = r"""async () => {
  const M = DS.Match;
  const next = () => new Promise(r => requestAnimationFrame(() => r()));
  M.qaPause(true);
  if (M.qaV97bReset) { M.qaV97bReset(); }
  const out = [];
  for (const side of ['home', 'away']) {
    let worst = null, moved = 0, n = 0, minGap = null, sample = null;
    for (let i = 0; i < 40; i++) {
      const gy = side === 'home' ? 0 : 154, dir = side === 'home' ? -1 : 1;
      M.qaHoldBall(side, 24 + (i % 5) * 12, gy + dir * (16 + (i % 8) * 6));
      for (let k = 0; k < 5; k++) {
        M.qaStep(2);
        await next();
        const v = M.v97b();
        if (!v.plate) { continue; }
        n += 1;
        if (v.moved > moved) { moved = v.moved; }
        if (minGap === null || v.gap < minGap) { minGap = v.gap; }
        if (!worst || v.overlap > worst.overlap) { worst = { overlap: v.overlap, gap: v.gap, i: i, plate: v.plate, ball: v.ball }; }
        if (!sample && v.gap !== null && v.gap >= 0 && v.gap < 2.6) { sample = { plate: v.plate, ball: v.ball, gap: v.gap }; }
      }
    }
    out.push({ side: side, frames: n, moved: moved, minGap: minGap, worst: worst, sample: sample });
  }
  return out;
}"""


def check_plate(pg):
    print('\n== plate: 공 소유자 이름표 ↔ 공 비겹침 (중계·전체 × 홈·어웨이)', flush=True)
    boot(pg)
    kickoff(pg)
    start(pg)
    for view in ('broadcast', 'full'):
        pg.evaluate("(v) => DS.Match.setView(v)", view)
        pg.wait_for_timeout(300)
        rows = pg.evaluate(PLATE_SWEEP)
        for r in rows:
            tag = '%s/%s' % (view, r['side'])
            chk(r['frames'] > 60, tag + ' — 이름표 프레임 수집', r['frames'])
            chk(r['worst'] is not None and r['worst']['overlap'] == 0,
                tag + ' — 이름표 ∩ 공 = 0', r['worst'] and ('overlap %s · gap %s' % (r['worst']['overlap'], r['worst']['gap'])))
            chk(r['moved'] > 0, tag + ' — 옛 자리였다면 겹쳤던 프레임(고친 증거)', r['moved'])
            chk(r['minGap'] is not None and r['minGap'] >= 0,
                tag + ' — 공 아래 끝 ↔ 이름표 위 여백 ≥ 0px', r['minGap'])
            if r['sample']:
                pl, b = r['sample']['plate'], r['sample']['ball']
                chk(pl['w'] > 8 and pl['h'] > 3 and pl['lb'] >= 2.9,
                    tag + ' — 이름표 크기(가독성 유지)', '%sx%s · 글자 %spx' % (pl['w'], pl['h'], pl['lb']))
                print('   sample %s · %s(%.1f,%.1f %.1fx%.1f) 공(%.1f,%.1f r%.2f) gap %.2f'
                      % (tag, pl['short'], pl['x'], pl['y'], pl['w'], pl['h'], b['x'], b['y'], b['r'], r['sample']['gap']), flush=True)
    ERRS.extend(V97.ERRS)


# ─────────────────────────────── half ───────────────────────────────
HALF_OPEN = r"""() => {
  const M = DS.Match;
  let n = 0;
  while (!M.halftime && M.running && n < 40) { M.qaStep(300); n += 1; }
  return { half: !!M.halftime, panel: !!document.querySelector('#m-overlay .adv-panel'),
           rows: document.querySelectorAll('#m-overlay .adv-row').length };
}"""

LUM = r"""(sel) => {
  const el = document.querySelector(sel); if (!el) return null;
  const parse = c => { const m = c.match(/rgba?\(([^)]+)\)/); if (!m) return null;
    const p = m[1].split(',').map(Number); return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 }; };
  const lum = c => { const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
    return 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b); };
  const hex = c => { const h = c.replace('#', ''); const f = h.length === 3 ? h.split('').map(x => x + x).join('') : h;
    return { r: parseInt(f.slice(0, 2), 16), g: parseInt(f.slice(2, 4), 16), b: parseInt(f.slice(4, 6), 16) }; };
  const cs = getComputedStyle(el);
  const gi = cs.backgroundImage;
  let cols = (gi.match(/rgba?\([^)]+\)|#[0-9a-fA-F]{3,6}/g) || []).map(c => c[0] === '#' ? hex(c) : parse(c)).filter(Boolean);
  if (!cols.length) { const b = parse(cs.backgroundColor); cols = b && b.a > 0.5 ? [b] : []; }
  if (!cols.length) { return { lum: null, bg: 'none' }; }
  let n = 0, r = 0, g = 0, b2 = 0;
  for (const q of cols) { if ((q.a == null ? 1 : q.a) > 0.5) { r += q.r; g += q.g; b2 += q.b; n++; } }
  if (!n) { return { lum: null, bg: 'none' }; }
  return { lum: Math.round(lum({ r: r / n, g: g / n, b: b2 / n }) * 1000) / 1000,
           bg: 'rgb(' + Math.round(r / n) + ',' + Math.round(g / n) + ',' + Math.round(b2 / n) + ')' };
}"""

CREAM = r"""(sel) => {
  const out = [];
  const parse = c => { const m = c.match(/rgba?\(([^)]+)\)/); if (!m) return null;
    const p = m[1].split(',').map(Number); return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 }; };
  const root = document.querySelector(sel); if (!root) return ['missing'];
  root.querySelectorAll('*').forEach(el => {
    const cs = getComputedStyle(el);
    const b = parse(cs.backgroundColor);
    if (b && b.a > 0.5 && b.r > 200 && b.g > 195 && b.b > 180) { out.push('bg ' + (el.className || el.tagName)); }
    const gi = cs.backgroundImage;
    if (gi && /251,\s*249,\s*242|247,\s*244,\s*231|242,\s*237,\s*221/.test(gi)) { out.push('grad ' + (el.className || el.tagName)); }
  });
  return out.slice(0, 12);
}"""


def check_half(pg, w=844, h=390):
    print('\n== half: 하프타임 추천서 다크 에메랄드 통일 (%dx%d)' % (w, h), flush=True)
    boot(pg, w, h)
    kickoff(pg)
    st = pg.evaluate(HALF_OPEN)
    chk(st['half'] and st['panel'], '%dx%d — 하프타임 추천서 열림' % (w, h), st)
    if not st['panel']:
        return
    lum = pg.evaluate(LUM, '#m-overlay .adv-panel')
    chk(lum and lum['lum'] is not None and lum['lum'] <= 0.10,
        '%dx%d — 패널 배경 다크(휘도 ≤ 0.10)' % (w, h), lum)
    cream = pg.evaluate(CREAM, '#m-overlay')
    chk(not cream, '%dx%d — 크림/양피지 잔재 0' % (w, h), cream)
    agg = {}
    for y in [0, 200, 420]:
        pg.evaluate("(y) => { const p = document.querySelector('#m-overlay .adv-panel'); if (p) p.scrollTop = y; }", y)
        pg.wait_for_timeout(160)
        r = pg.evaluate(CON.AUDIT, '#m-overlay .adv-panel')
        for o in (r or {}).get('list', []):
            agg[(o['cls'], o['color'], o['bg'], o['txt'])] = o
    chk(len(agg) == 0, '%dx%d — 추천서 글자 대비 4.5:1 미달 0건' % (w, h), len(agg))
    for o in list(agg.values())[:8]:
        print('   LOW %-26s %-18s %-20s %5.2f/%s %4.1fpx' % (o['cls'], o['txt'], o['color'], o['ratio'], o['need'], o['px']), flush=True)
    chk(pg.evaluate("() => !!document.querySelector('#m-overlay .adv-tip')"), '%dx%d — 초보 전술 팁 박스' % (w, h), '')
    chk(pg.evaluate("() => !!document.querySelector('#m-overlay .tt-box')"), '%dx%d — 후반 한마디 카드' % (w, h), '')
    chk(pg.evaluate("() => document.querySelectorAll('#m-overlay .adv-row').length >= 1"),
        '%dx%d — 추천 행 카드' % (w, h), pg.evaluate("() => document.querySelectorAll('#m-overlay .adv-row').length"))
    btns = pg.evaluate("""() => ['advstart','advsubs'].map(function (a) {
        const b = document.querySelector('#m-overlay [data-act="' + a + '"]');
        if (!b) return null; const r = b.getBoundingClientRect(); return { a: a, w: Math.round(r.width), h: Math.round(r.height) }; })""")
    chk(all(b and b['w'] > 60 and b['h'] >= 26 for b in btns), '%dx%d — 후반 시작/직접 교체 버튼' % (w, h), btns)
    ov = pg.evaluate("""() => { const p = document.querySelector('#m-overlay .adv-panel');
        return p ? { sw: p.scrollWidth, cw: p.clientWidth, sh: p.scrollHeight, ch: p.clientHeight } : null; }""")
    chk(ov and ov['sw'] <= ov['cw'] + 1, '%dx%d — 가로 넘침 0' % (w, h), ov)
    # 선수 교체 패널도 같은 톤
    pg.evaluate("() => { const b = document.querySelector('#m-overlay [data-act=\"advsubs\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(450)
    lum2 = pg.evaluate(LUM, '#m-overlay .sub-panel')
    chk(lum2 and lum2['lum'] is not None and lum2['lum'] <= 0.10, '%dx%d — 선수 교체 패널도 다크' % (w, h), lum2)
    agg2 = {}
    r2 = pg.evaluate(CON.AUDIT, '#m-overlay .sub-panel')
    for o in (r2 or {}).get('list', []):
        agg2[(o['cls'], o['color'], o['bg'], o['txt'])] = o
    chk(len(agg2) == 0, '%dx%d — 교체 패널 글자 대비 4.5:1 미달 0건' % (w, h), len(agg2))
    for o in list(agg2.values())[:8]:
        print('   LOW %-26s %-18s %-20s %5.2f/%s %4.1fpx' % (o['cls'], o['txt'], o['color'], o['ratio'], o['need'], o['px']), flush=True)


# ─────────────────────────────── strip ───────────────────────────────
STRIP = r"""() => {
  const out = {};
  const sets = [
    { mentality: 'balanced', pressing: 'normal', line: 'standard', focus: 'balance' },
    { mentality: 'allout', pressing: 'high', line: 'high', focus: 'right' },
    { mentality: 'defensive', pressing: 'low', line: 'deep', focus: 'left' },
    { mentality: 'attacking', pressing: 'high', line: 'standard', focus: 'center' }
  ];
  for (const s of sets) {
    for (const k of ['mentality', 'pressing', 'line', 'focus']) {
      const b = document.querySelector('#m-touch button[data-k="' + k + '"][data-v="' + s[k] + '"]');
      if (b) { b.click(); }
    }
    const strip = document.querySelector('.tl-strip'), ch = document.getElementById('m-tl-chips');
    const num = ch.querySelector('.tl-num'), val = ch.querySelector('.tl-vals'), go = document.querySelector('.tl-go');
    const sr = strip.getBoundingClientRect(), gr = go.getBoundingClientRect();
    out[s.mentality + '/' + s.pressing + '/' + s.line + '/' + s.focus] = {
      vals: val.textContent, num: num.textContent,
      numCut: num.scrollWidth > num.clientWidth, valCut: val.scrollWidth > val.clientWidth,
      chCut: ch.scrollWidth > ch.clientWidth,
      goIn: gr.right <= sr.right + 0.5 && gr.width >= 18,
      goTxt: go.textContent.trim(),
      h: Math.round(sr.height), y1: Math.round(num.getBoundingClientRect().height),
      y2: Math.round(val.getBoundingClientRect().height)
    };
  }
  return out;
}"""


def check_strip(pg, w=844, h=390):
    print('\n== strip: 우측 `지시` 줄 4항목 + `조작 ›` 잘림 0 (%dx%d)' % (w, h), flush=True)
    boot(pg, w, h)
    kickoff(pg)
    start(pg)
    rows = pg.evaluate(STRIP)
    for k, v in rows.items():
        chk(not v['numCut'] and not v['valCut'] and not v['chCut'], '%dx%d %s — 말줄임 0' % (w, h, k),
            '%s / %s' % (v['num'], v['vals']))
        chk(v['goIn'] and '조작' in v['goTxt'], '%dx%d %s — 조작 › 온전' % (w, h, k), v['goTxt'])
        parts = v['vals'].split('·')
        chk(len(parts) == 4 and all(len(p) >= 2 for p in parts), '%dx%d %s — 4항목 표시' % (w, h, k), v['vals'])
        chk(v['y1'] + v['y2'] <= v['h'], '%dx%d %s — 두 줄이 스트립 높이 안' % (w, h, k),
            '%s+%s/%s' % (v['y1'], v['y2'], v['h']))
    side = pg.evaluate("""() => { const s = document.querySelector('.m-side');
        return { h: Math.round(s.getBoundingClientRect().height), sh: s.scrollHeight,
                 acts: !!document.querySelector('.m-acts [data-act=subs]') }; }""")
    chk(side['sh'] <= side['h'] + 1, '%dx%d — 사이드바 세로 넘침 0(선수 교체 안 잘림)' % (w, h), side)


# ─────────────────────────────── shots ───────────────────────────────
def check_shots(pg):
    print('\n== shots: 대표 캡처 3장 (844×390)', flush=True)
    # ① 공 소유자 이름표 인플레이
    boot(pg)
    kickoff(pg)
    start(pg)
    pg.evaluate("""() => { const M = DS.Match; if (M.qaCut) { M.qaCut(0); }
      ['.m-cutin', '#m-cutin', '.m-wcut', '#m-wcut', '#m-banner'].forEach(function (s) {
        const e = document.querySelector(s); if (e) { e.style.setProperty('display', 'none', 'important'); } }); }""")
    pg.evaluate("(v) => DS.Match.setView(v)", 'broadcast')
    pg.wait_for_timeout(250)
    got = pg.evaluate("""async () => {
      const M = DS.Match; const next = () => new Promise(r => requestAnimationFrame(() => r()));
      M.qaPause(true);
      let best = null;
      for (let i = 0; i < 40; i++) {
        M.qaHoldBall('away', 38 + (i % 4) * 7, 74 + (i % 6) * 8);
        M.qaStep(2); await next();
        const v = M.v97b();
        if (v.plate && v.gap !== null && v.gap < 1.6 && v.plate.y > 70 && v.plate.y < 250) {
          return { plate: v.plate, ball: v.ball, gap: v.gap };
        }
        if (v.plate) { best = { plate: v.plate, ball: v.ball, gap: v.gap }; }
      }
      return best;
    }""")
    print('  ①', got, flush=True)
    pg.wait_for_timeout(200)
    pg.screenshot(path=os.path.join(SHOT, 'v97b-nameplate-844x390.png'))
    print('  SHOT preview/v97b/v97b-nameplate-844x390.png', flush=True)
    if got and got.get('plate'):
        try:
            from PIL import Image
            pl, bl = got['plate'], got['ball']
            im = Image.open(os.path.join(SHOT, 'v97b-nameplate-844x390.png'))
            cxp = int((pl['x'] + pl['w'] / 2))
            cyp = int(pl['y'] + 32)            # 캔버스는 상단바 32px 아래
            box = (max(0, cxp - 60), max(0, cyp - 46), min(im.width, cxp + 60), min(im.height, cyp + 46))
            im.crop(box).resize(((box[2] - box[0]) * 4, (box[3] - box[1]) * 4), Image.LANCZOS).save(
                os.path.join(SHOT, 'v97b-nameplate-zoom.png'))
            print('  SHOT preview/v97b/v97b-nameplate-zoom.png (4배 확대)', flush=True)
        except Exception as e:  # noqa: BLE001
            print('  zoom skip', e, flush=True)
    # ② 다크 하프타임 모달
    boot(pg)
    kickoff(pg)
    st = pg.evaluate(HALF_OPEN)
    pg.wait_for_timeout(500)
    pg.screenshot(path=os.path.join(SHOT, 'v97b-halftime-844x390.png'))
    print('  SHOT preview/v97b/v97b-halftime-844x390.png', flush=True)
    chk(st['panel'], 'shots — 하프타임 추천서 캡처', st['rows'])
    # ③ 지시 줄
    boot(pg)
    kickoff(pg)
    start(pg)
    pg.evaluate("""() => { for (const k of ['mentality','pressing','line','focus']) {
        const v = { mentality: 'allout', pressing: 'high', line: 'high', focus: 'right' }[k];
        const b = document.querySelector('#m-touch button[data-k=\"' + k + '\"][data-v=\"' + v + '\"]'); if (b) b.click(); } }""")
    pg.wait_for_timeout(300)
    pg.screenshot(path=os.path.join(SHOT, 'v97b-tacstrip-844x390.png'))
    print('  SHOT preview/v97b/v97b-tacstrip-844x390.png', flush=True)


# ─────────────────────────────── regress ───────────────────────────────
def check_regress():
    print('\n== regress: scripts/v97_check.py ver·pitch·contrast', flush=True)
    env = dict(os.environ, PORT='9012')
    for mode in ['ver', 'pitch', 'contrast']:
        p = subprocess.run([sys.executable, os.path.join(HERE, 'v97_check.py'), mode],
                           cwd=REPO, env=env, capture_output=True, text=True, timeout=900)
        tail = (p.stdout or '').strip().splitlines()
        last = tail[-1] if tail else ''
        fails = [l for l in tail if l.startswith('FAIL')]
        chk(p.returncode == 0, 'v97_check %s 회귀' % mode, last + (' | ' + ' / '.join(fails[:3]) if fails else ''))


# ─────────────────────────────── live ───────────────────────────────
def check_live(pg):
    print('\n== live: %s?v=97&b=107' % BASE, flush=True)
    for rel in ['index.html', 'css/style.css', 'js/match.js', 'js/game.js', 'js/data.js', 'sw.js', 'manifest.webmanifest']:
        r = pg.request.get(BASE + rel + '?cb=' + str(int(time.time())))
        body = r.body()
        chk(hashlib.md5(body).hexdigest() == md5(rel), '라이브 md5 %s' % rel,
            hashlib.md5(body).hexdigest()[:8] + ' / ' + md5(rel)[:8])
    pg.goto(BASE + Q + '&notitle=1&noopening=1', wait_until='load')
    pg.wait_for_timeout(2500)
    v = pg.evaluate("() => ({ v: (document.querySelector('script[src*=\"game.js\"]') || {}).src || '', errs: (window.__DS_ERRS || []).length })")
    chk('b=107' in v['v'], '라이브 ?v=97&b=107 로드', v['v'][-30:])
    pg.evaluate(V97.CLEAN)
    kickoff(pg)
    st = pg.evaluate(HALF_OPEN)
    lum = pg.evaluate(LUM, '#m-overlay .adv-panel') if st['panel'] else None
    chk(st['panel'] and lum and lum['lum'] is not None and lum['lum'] <= 0.10, '라이브 하프타임 추천서 다크', lum)
    pg.screenshot(path=os.path.join(SHOT, 'v97b-live-halftime-844x390.png'))
    print('  SHOT preview/v97b/v97b-live-halftime-844x390.png', flush=True)
    errs = pg.evaluate("() => (window.__DS_ERRS || []).slice(0, 4)")
    chk(not errs, '라이브 __DS_ERRS 0', errs)


def main():
    srv = None
    if not LIVE:
        srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                               cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(0.9)
    try:
        with sync_playwright() as pw:
            b = pw.chromium.launch(args=['--no-sandbox'])
            ctx = b.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=1,
                                service_workers='block')
            pg = ctx.new_page()
            V97.hook(pg)
            for m in MODES:
                if m == 'ver':
                    check_ver()
                elif m == 'plate':
                    check_plate(pg)
                elif m == 'half':
                    check_half(pg)
                    check_half(pg, 740, 360)
                elif m == 'strip':
                    check_strip(pg)
                    check_strip(pg, 740, 360)
                elif m == 'shots':
                    check_shots(pg)
                elif m == 'live':
                    check_live(pg)
                elif m == 'regress':
                    check_regress()
            b.close()
    finally:
        if srv:
            srv.terminate()
    for e in V97.ERRS[:6]:
        print('  ERR', e)
    bad = [r for r in RES if not r[0]]
    print('\n──── %d/%d PASS ────' % (len(RES) - len(bad), len(RES)))
    for ok, msg, extra in bad[:20]:
        print('FAIL', msg, extra[:200])
    sys.exit(0 if not bad else 1)


if __name__ == '__main__':
    main()
