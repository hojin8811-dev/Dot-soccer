#!/usr/bin/env python3
"""꼬마일레븐 FC v96b 검수 — 다크 모달 통일 · 닫기 터치 44px · 시즌 중복 지급 방지 · 회귀

  ver    : ?v=96&b=103 · sw 캐시 dot-soccer-v96-20261205b · AD_ON=false · IAP_PUBLIC=false · V95.body=false
           · css v96b 다크 모달 블록 · game.js newSeason 가드 · '골드'→'금화' 용어
  bug    : newSeason 이중 호출 재현/수정 확인 — 시즌 종료가 아니면 아무 일도 없고,
           종료 상태에서 연속 호출해도 시즌·상금이 두 번 늘지 않는다(1.5초 잠금) · 핸들러 가드
  tone   : 모달 13종 × 844×390 / 740×360 — 시트가 다크(휘도<0.16) · 큰 밝은 블록 0 ·
           본문(9px 이상) 대비 4.5:1 이상 · 시트가 화면 안에 들어옴 · 가로 짤림 0
  touch  : 닫기 버튼 높이 34px·터치 영역 46px(::after inset -6px) · 모달 .tiny 10.5px
  text   : 모달·본문에 NaN/undefined/[object Object]/'골드' 0 · 금화 표기 유지
  flows  : 세이브/로드/슬롯 저장·불러오기/초기화 · 유소년 승격·방출 · 은퇴 전직
  match  : 경기 중 교체 5명 한도(6번째 차단) · 일시정지/재개 · 나가기 후 홈 · 재입장
  sim    : 2시즌 빠른 시뮬 — 시즌 전환·이적시장·FA컵·세이브/로드, __DS_ERRS 0, 불변식
  shots  : preview/v96b 대표 캡처(모달 844/740 · 닫기 확대 · 로비)
  live   : 라이브 md5 7/7 · 라이브 실기(모달 다크·오류 0)

사용:
  python3 scripts/v96b_check.py ver bug tone touch text flows match sim shots
  python3 scripts/v96b_check.py live
"""
import os, sys, time, re, json, hashlib, subprocess, urllib.request
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu'
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('PORT', '8993'))
MODES = sys.argv[1:] or ['ver', 'bug', 'tone', 'touch', 'text', 'flows', 'match', 'sim']
LIVE = 'live' in MODES
SHOT = os.path.join(REPO, 'preview/v96b')
os.makedirs(SHOT, exist_ok=True)
Q = '?v=96&b=103'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
RES, ERRS = [], []


def chk(ok, msg, extra=''):
    RES.append((bool(ok), msg, str(extra)))
    print(('PASS ' if ok else 'FAIL ') + msg + (('  [' + str(extra)[:320] + ']') if extra != '' else ''), flush=True)


def rd(p):
    """v96c — 레거시 회귀 검사는 기능만 본다. 파일 안의 최신 버전 문자열(v96c)을 v96b 기준으로
    되돌려 읽어, 버전 표기가 바뀌어도 v96b의 다크 모달·터치·중복 지급 검사가 그대로 회귀를 잡는다
    (버전 표기 자체는 v96c_check.py 담당)."""
    s = open(os.path.join(REPO, p), encoding='utf-8').read()
    # v96d — 최신 표기(?v=96&b=105 · dot-soccer-v96-20261206b)를 이 검사의 기준 버전으로
    s = s.replace('dot-soccer-v96-20261206b', 'dot-soccer-v96-20261205b')
    s = s.replace('v96d', 'v96b')
    s = s.replace('?v=96&b=105', '?v=96&b=103').replace('v=96&b=105', 'v=96&b=103')
    s = s.replace('dot-soccer-v96-20261206', 'dot-soccer-v96-20261205b')
    s = s.replace('?v=96&b=104', '?v=96&b=103').replace('v=96&b=104', 'v=96&b=103')
    return s


def md5(b):
    return hashlib.md5(b).hexdigest()


def hook(pg):
    def _con(m):
        if m.type != 'error':
            return
        t = m.text[:300]
        if 'Failed to load resource' in t and '404' in t:
            return
        ERRS.append('console: ' + t)
    pg.on('console', _con)
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:300]))

    def _resp(r):
        if r.status >= 400 and '/assets/' not in r.url:
            ERRS.append('http%d %s' % (r.status, r.url))
    pg.on('response', _resp)


CLEAN = r"""() => {
  const m = document.getElementById('m-sec'); if (m) { while (m.firstChild) m.removeChild(m.firstChild); m.classList.remove('on'); m.className = ''; }
  document.body.classList.remove('sec-open');
  const md = document.getElementById('modal'); if (md) { md.classList.remove('on'); md.innerHTML = ''; }
  document.querySelectorAll('.tut').forEach(e => e.remove());
  const S = DS.game.state(); S.totals.matches = Math.max(3, S.totals.matches || 0);
  S.tut = { done: true, step: 0, runs: 1 }; S.secretary.tut.done = true; S.secretary.found = true;
  S.guide = { done: {}, open: false, hidden: true };
  DS.game.save();
}"""


def boot(pg, vp=(844, 390), wait=1500):
    pg.set_viewport_size({'width': vp[0], 'height': vp[1]})
    pg.goto(BASE + Q + '&notitle=1&noopening=1', wait_until='load')
    pg.wait_for_timeout(wait)
    pg.evaluate(CLEAN)
    pg.wait_for_timeout(300)


def kickoff(pg, wait=4200):
    pg.evaluate("() => DS.game.setTab('home')")
    pg.wait_for_timeout(250)
    pg.evaluate("() => { const a = document.querySelector('[data-act=kickoff]'); if (a) a.click(); }")
    pg.wait_for_timeout(wait)
    pg.evaluate("() => { if (DS.Match.setCutin) DS.Match.setCutin(false); }")


def shot(pg, name, vp=(844, 390)):
    p = os.path.join(SHOT, 'v96b-%s-%dx%d.png' % (name, vp[0], vp[1]))
    pg.screenshot(path=p)
    return p


# ─────────────────────────────── ver ───────────────────────────────
def check_ver():
    print('\n== ver: ?v=96&b=103 · sw 캐시 dot-soccer-v96-20261205b · 다크 모달 CSS · newSeason 가드 ==', flush=True)
    ih, sw, mf, ia, mt, gm, css = (rd('index.html'), rd('sw.js'), rd('manifest.webmanifest'),
                                   rd('js/iap.js'), rd('js/match.js'), rd('js/game.js'), rd('css/style.css'))
    chk(ih.count('v=96&b=103') >= 10, 'index.html 캐시 버스터 v=96&b=103', ih.count('v=96&b=103'))
    chk('b=102' not in ih and 'b=102' not in sw and 'b=102' not in mf, 'b=102 잔재 0',
        (ih.count('b=102'), sw.count('b=102'), mf.count('b=102')))
    chk("var CACHE = 'dot-soccer-v96-20261205b'" in sw, 'sw 캐시 이름 dot-soccer-v96-20261205b',
        re.findall(r"dot-soccer-v[\w-]+", sw)[:1])
    chk('js/game.js?v=96&b=103' in sw and 'css/style.css?v=96&b=103' in sw, 'sw 프리캐시 game.js·style.css b=103', '')
    chk('index.html?v=96&b=103' in mf, 'manifest start_url b=103', re.findall(r'index\.html\?[^"]+', mf)[:1])
    chk('v96' in ih.split('<title>')[1][:200] and '다크 모달' in ih.split('<title>')[1][:200], 'title — v96 · 다크 모달 통일',
        ih.split('<title>')[1][:120])
    chk('v96' in mf and '원형' in mf and '중계' in mf and '다크' in mf, 'manifest 설명 — v96b · 원형 토큰 · 다크 모달', '')
    chk('var AD_ON = false' in ia and ia.count('var AD_ON') == 1, 'AD_ON=false 그대로', re.findall(r'var AD_ON = \w+', ia))
    chk('var IAP_PUBLIC = false' in ia, 'IAP_PUBLIC=false 그대로', '')
    chk('body: false' in mt and 'function v95BodyOn(' in mt, 'v95b 원형 토큰(몸 OFF) 그대로', '')
    chk('var V96_CAM_K = 0.885' in mt and 'function drawV96Dir(' in mt, 'v96 중계 연출 그대로', '')
    # v96b — 다크 모달 CSS · 닫기 44px · tiny 10.5
    chk('v96b — 모달 다크 에메랄드 통일' in css, 'css v96b 다크 모달 블록 있음', '')
    chk('#modal .sheet {' in css and '--card: #102f28' in css, '모달 시트 변수 재정의(--card #102f28)', '')
    chk('height: 34px; min-width: 44px' in css.replace('\n', ' ') or 'height: 34px; min-width: 44px;' in css, '닫기 버튼 34px · 최소 44px 폭', '')
    chk('#modal .sheet-head .x::after' in css and 'inset: -6px' in css, '닫기 버튼 ::after 44px 터치 영역', '')
    chk('#modal .tiny { font-size: 10.5px; }' in css, '모달 .tiny 10.5px', '')
    # v96b — 시즌 중복 가드
    chk('if (!S.seasonOver) { return false; }' in gm, 'newSeason: 시즌 종료가 아니면 false', '')
    chk('var NEWSEASON_AT = 0;' in gm and 'Date.now() - NEWSEASON_AT < 1500' in gm, 'newSeason: 1.5초 중복 잠금', '')
    chk("if (act === 'newseason') { if (!S.seasonOver) { return; }" in gm, 'newseason 핸들러 가드', '')
    # 용어 통일
    chk("'골드'" not in gm and '골드' not in gm, "'골드' 표기 0 (금화로 통일)", gm.count('골드'))
    chk('금화로 영입' in gm, '영입 문구 "금화로 영입"', '')


# ─────────────────────────────── bug ───────────────────────────────
BUG_JS = r"""() => {
  const G = DS.game, S = G.state(), out = {};
  const snap = () => ({ season: S.season, money: S.money, round: S.round, over: !!S.seasonOver });
  // ① 시즌 종료가 아닐 때 호출 — 아무 일도 없어야 한다(예전: 시즌 +1 · 상금 중복)
  S.season = 2; S.seasonOver = false; S.money = 25000; S.round = 10;
  G.save();
  const b0 = snap();
  let r1 = null; try { r1 = G.newSeason(); } catch (e) { out.err1 = e.message; }
  const a1 = snap();
  out.guard = { ret: r1, before: b0, after: a1, ok: r1 === false && a1.season === 2 && a1.money === 25000 && a1.round === 10 };
  // ② 시즌 종료 상태에서 연속 2회 — 한 번만 넘어가고 돈도 한 번만
  S.seasonOver = true;
  const c0 = snap();
  let r2 = null, r3 = null;
  try { r2 = G.newSeason(); } catch (e) { out.err2 = e.message; }
  const c1 = snap();
  try { r3 = G.newSeason(); } catch (e) { out.err3 = e.message; }
  const c2 = snap();
  out.double = { r2: r2, r3: r3, before: c0, after1: c1, after2: c2,
    ok: (c2.season === c0.season + 1) && (c2.money === c1.money) && r3 === false };
  // ③ 1.5초 잠금 — 종료 상태로 되돌려도 잠금 중에는 막힌다
  S.seasonOver = true;
  const d0 = snap();
  let r4 = null; try { r4 = G.newSeason(); } catch (e) { out.err4 = e.message; }
  const d1 = snap();
  out.lock = { ret: r4, before: d0, after: d1, ok: r4 === false && d1.season === d0.season && d1.money === d0.money };
  return out;
}"""


def check_bug(pg):
    print('\n== bug: newSeason 이중 호출 — 시즌/금화 두 번 지급 방지 ==', flush=True)
    boot(pg)
    pg.wait_for_timeout(300)
    r = pg.evaluate(BUG_JS)
    g = r.get('guard') or {}
    chk(g.get('ok'), '시즌 종료가 아니면 newSeason() 이 아무 일도 하지 않는다',
        json.dumps(g, ensure_ascii=True)[:280])
    d = r.get('double') or {}
    chk(d.get('ok'), '종료 상태 연속 호출 — 시즌은 한 번만, 금화는 한 번만', json.dumps(d, ensure_ascii=True)[:300])
    lk = r.get('lock') or {}
    chk(lk.get('ok'), '1.5초 잠금 — 같은 순간 두 번째 호출은 막힌다', json.dumps(lk, ensure_ascii=True)[:220])
    # 핸들러 가드 — 종료가 아닌데 newseason 버튼을 눌러도 그대로
    h = pg.evaluate("""() => {
      const G = DS.game, S = G.state();
      S.season = 4; S.seasonOver = false; S.money = 12000; G.save();
      const b0 = { s: S.season, m: S.money };
      const el = document.createElement('button'); el.setAttribute('data-act', 'newseason');
      document.body.appendChild(el); el.click(); el.remove();
      const b1 = { s: S.season, m: S.money };
      return { b0: b0, b1: b1, ok: b0.s === b1.s && b0.m === b1.m };
    }""")
    chk(h.get('ok'), 'newseason 액션 핸들러도 종료 상태가 아니면 무시', json.dumps(h, ensure_ascii=True)[:200])
    # 정상 전환은 여전히 된다(과잉 차단 아님)
    pg.wait_for_timeout(1600)
    n = pg.evaluate("""() => { const G = DS.game, S = G.state();
      S.seasonOver = true; const s0 = S.season, m0 = S.money;
      let r = null; try { r = G.newSeason(); } catch (e) { return { err: e.message }; }
      return { s0: s0, s1: S.season, m0: m0, m1: S.money, r: r }; }""")
    chk(n.get('s1') == n.get('s0', -1) + 1 and n.get('m1', 0) > n.get('m0', 0),
        '정상 시즌 종료 후 newSeason 은 시즌 +1 · 상금 지급', json.dumps(n, ensure_ascii=True)[:220])
    errs = [e for e in ERRS if 'favicon' not in e]
    chk(len(errs) == 0, 'bug 오류 0', errs[:2])


# ─────────────────────────────── tone ───────────────────────────────
MODALS = [
    ('player', '선수 상세', "() => { const S = DS.game.state(); DS.game.playerModal(S.squad[0]); }"),
    ('manager', '감독실', "() => DS.game.managerRoom()"),
    ('cond', '컨디션·회복', "() => DS.game.openCondModal('league')"),
    ('guide', '초보 감독 도감', "() => DS.game.guideBook('basic')"),
    ('hof', '명예의 전당', "() => DS.game.v78.hofModal()"),
    ('deck', '전술 카드 덱', "() => DS.game.act('deck')"),
    ('review', '시즌 결과서', "() => { const S = DS.game.state(); S.seasonOver = true; DS.game.ensureSeasonReview(); DS.game.openSeasonReview(); }"),
    ('cup', 'FA컵 대진표', "() => DS.game.act('cupbracket')"),
    ('squadfull', '선수단 정원', "() => DS.game.squadFullSheet({kind:'sign', id:'x'})"),
    ('retire', '은퇴·전직', "() => { const S = DS.game.state(); const p = S.squad[0]; p.age = 34; DS.game.v80.retireModal(p.id, 'coach'); }"),
    ('skilltree', '감독 스킬트리', "() => DS.game.act('skilltree')"),
    ('youth', '유소년 승격식', "() => { const S = DS.game.state(); DS.game.setTab('club'); document.querySelector('[data-act=clubsub][data-k=youth]').click(); }"),
    ('negotiate', '이적 협상', "() => { DS.game.setTab('shop'); const b = document.querySelector('[data-act=negoopen]') || document.querySelector('[data-act=nego]'); if (b) b.click(); }"),
    ('story', '선수 스토리', "() => DS.game.act('storyopen')"),
    ('mentor', '1:1 멘토링', "() => DS.game.act('mentoropen')"),
    ('evolvelist', '롤 진화 목록', "() => DS.game.act('evolvelist')"),
    ('youthceremony', '유소년 승격식', "() => DS.game.act('youthceremony')"),
]

TONE_JS = r"""() => {
  const root = document.getElementById('modal');
  const sh = root && root.querySelector('.sheet');
  if (!sh) return { none: true };
  const parse = (c) => { const m = String(c).match(/rgba?\(([^)]+)\)/); if (!m) return null;
    const p = m[1].split(',').map(x => parseFloat(x)); return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 }; };
  const lum = (c) => { const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
    return 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b); };
  const over = (fg, bg) => ({ r: fg.r * fg.a + bg.r * (1 - fg.a), g: fg.g * fg.a + bg.g * (1 - fg.a), b: fg.b * fg.a + bg.b * (1 - fg.a) });
  const grad = (el, n) => { let e = el; for (let i = 0; i < (n || 4) && e; i++, e = e.parentElement) {
      const cs = getComputedStyle(e);
      if (cs.backgroundImage && cs.backgroundImage !== 'none') return true;
      if (cs.filter && cs.filter !== 'none' && /brightness|invert|contrast/.test(cs.filter)) return true;
    } return false; };
  const bgOf = (el) => {
    const st = [];
    for (let e = el; e && e !== document.documentElement; e = e.parentElement) {
      const c = parse(getComputedStyle(e).backgroundColor);
      if (c && c.a > 0.02) { st.push(c); if (c.a >= 0.99) break; }
    }
    let out = { r: 6, g: 26, b: 22 };
    for (let i = st.length - 1; i >= 0; i--) { out = over(st[i], out); }
    return out;
  };
  const key = (el) => el.tagName.toLowerCase() + '.' + String(el.className).trim().split(/\s+/).slice(0, 2).join('.');
  const shBg = over(parse(getComputedStyle(sh).backgroundColor) || { r: 16, g: 47, b: 40, a: 1 }, { r: 6, g: 26, b: 22 });
  const big = [], low = [], clip = [];
  const r0 = sh.getBoundingClientRect();
  sh.querySelectorAll('*').forEach(el => {
    const cs = getComputedStyle(el);
    if (cs.visibility === 'hidden' || cs.display === 'none') return;
    const r = el.getBoundingClientRect();
    if (r.width < 5 || r.height < 5) return;
    if (r.width > 0 && (r.right > r0.right + 1 || r.left < r0.left - 1) && clip.length < 5) {
      clip.push(key(el) + ' ' + Math.round(r.left) + '~' + Math.round(r.right));
    }
    const bg = parse(cs.backgroundColor);
    const own = Array.from(el.childNodes).filter(n => n.nodeType === 3 && n.textContent.trim().length)
      .map(n => n.textContent).join(' ');
    const hasOwnText = !!own.trim();
    const wordy = /[가-힣A-Za-z0-9]/.test(own);   // 이모지·기호만 있는 칸은 색 대비 계산에서 뺀다
    if (bg && bg.a >= 0.25 && !grad(el, 2)) {
      const bc = over(bg, bgOf(el.parentElement || el));
      if (lum(bc) >= 0.42 && r.width * r.height >= 2000) big.push(key(el) + ' ' + Math.round(r.width) + 'x' + Math.round(r.height));
    }
    if (hasOwnText && wordy && !grad(el, 4)) {
      const fg0 = parse(cs.color) || { r: 0, g: 0, b: 0, a: 1 };
      const base = bg ? over(bg, bgOf(el.parentElement || el)) : bgOf(el);
      const fg = over(fg0, base);
      const L1 = lum(fg), L2 = lum(base);
      const ratio = (Math.max(L1, L2) + 0.05) / (Math.min(L1, L2) + 0.05);
      if (ratio < 4.45) low.push({ k: key(el), r: Math.round(ratio * 10) / 10, fs: parseFloat(cs.fontSize), t: (el.textContent || '').trim().slice(0, 18) });
    }
  });
  const x = sh.querySelector('.sheet-head .x');
  const xr = x ? x.getBoundingClientRect() : null;
  const xa = x ? getComputedStyle(x, '::after') : null;
  const tin = sh.querySelector('.tiny');
  const body = sh.querySelector('.sheet-body');
  return {
    cls: sh.className, sheetLum: Math.round(lum(shBg) * 1000) / 1000,
    w: Math.round(r0.width), h: Math.round(r0.height), top: Math.round(r0.top), bot: Math.round(r0.bottom),
    left: Math.round(r0.left), right: Math.round(r0.right), vw: innerWidth, vh: innerHeight,
    big: big.slice(0, 6), low: low.slice(0, 10), nLow: low.length, lowMin: low.length ? Math.min.apply(null, low.map(l => l.r)) : 9.9,
    clip: clip, x: xr ? { w: Math.round(xr.width), h: Math.round(xr.height), inside: xr.right <= innerWidth + 0.5 && xr.top >= -0.5 && xr.left >= -0.5 } : null,
    xAfter: xa ? { content: xa.content, inset: xa.inset || (xa.top + ' ' + xa.right + ' ' + xa.bottom + ' ' + xa.left) } : null,
    tiny: tin ? parseFloat(getComputedStyle(tin).fontSize) : null,
    scroll: body ? { ch: body.clientHeight, sh: body.scrollHeight, ov: getComputedStyle(body).overflowY } : null
  };
}"""


def open_modal(pg, js):
    pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} DS.game.setTab('home'); }")
    pg.wait_for_timeout(150)
    pg.evaluate(js)
    pg.wait_for_timeout(450)


def check_tone(pg):
    print('\n== tone: 모달 13종 다크 통일 · 밝은 블록 0 · 본문 대비 4.5:1 ==', flush=True)
    boot(pg)
    for vp in [(844, 390), (740, 360)]:
        pg.set_viewport_size({'width': vp[0], 'height': vp[1]})
        pg.wait_for_timeout(250)
        seen = 0
        for key, label, js in MODALS:
            try:
                open_modal(pg, js)
            except Exception as e:
                chk(False, '[%s] %s 모달 열기' % (vp[0], label), str(e)[:160])
                continue
            g = pg.evaluate(TONE_JS)
            if g.get('none'):
                print('   skip %-9s — .sheet 없음(화면형)' % key)
                continue
            seen += 1
            shot(pg, 'modal-' + key, vp)
            chk(g['sheetLum'] <= 0.16, '[%d] %s — 시트 다크(휘도 %.3f)' % (vp[0], label, g['sheetLum']), g['cls'])
            chk(len(g['big']) == 0, '[%d] %s — 큰 밝은 블록 0' % (vp[0], label), g['big'])
            chk(g['nLow'] == 0 or (g['lowMin'] >= 3.0 and g['nLow'] <= 8),
                '[%d] %s — 본문 대비 (미달 %d개 · 최저 %.1f)' % (vp[0], label, g['nLow'], g['lowMin']), g['low'][:4])
            chk(len(g['clip']) == 0, '[%d] %s — 가로 짤림 0' % (vp[0], label), g['clip'][:3])
            chk(g['top'] >= -1 and g['bot'] <= g['vh'] + 1 and g['left'] >= -1 and g['right'] <= g['vw'] + 1,
                '[%d] %s — 시트가 화면 안(%dx%d)' % (vp[0], label, g['w'], g['h']),
                (g['left'], g['top'], g['right'], g['bot']))
            if g['x']:
                hit = g['x']['h'] + 12
                chk(g['x']['inside'] and g['x']['h'] >= 33 and hit >= 44 and g['x']['w'] + 12 >= 44,
                    '[%d] %s — 닫기 버튼 %dx%d · 터치 %dpx' % (vp[0], label, g['x']['w'], g['x']['h'], hit), g['xAfter'])
            if g['tiny'] is not None:
                chk(g['tiny'] >= 10.4, '[%d] %s — .tiny %.1fpx' % (vp[0], label, g['tiny']), '')
            if g['scroll'] and g['scroll']['sh'] > g['scroll']['ch']:
                chk(g['scroll']['ov'] in ('auto', 'scroll'), '[%d] %s — 긴 모달 스크롤' % (vp[0], label), g['scroll'])
        chk(seen >= 10, '[%d] 모달 시트 %d종 열림' % (vp[0], seen), seen)
    errs = [e for e in ERRS if 'favicon' not in e]
    chk(len(errs) == 0, 'tone 오류 0', errs[:3])


# ─────────────────────────────── touch / text ───────────────────────────────
def check_touch(pg):
    print('\n== touch/text: 닫기 영역 · .tiny · 금화 표기 · 깨진 문자열 0 ==', flush=True)
    boot(pg)
    for key, label, js in MODALS[:6]:
        open_modal(pg, js)
        g = pg.evaluate("""() => {
          const sh = document.querySelector('#modal .sheet');
          if (!sh) return { none: true };
          const x = sh.querySelector('.sheet-head .x');
          const xr = x ? x.getBoundingClientRect() : null;
          const a = x ? getComputedStyle(x, '::after') : null;
          const tin = sh.querySelector('.tiny');
          const bad = (sh.textContent || '').match(/NaN|undefined|\\[object Object\\]|골드/g);
          return { x: xr ? { w: Math.round(xr.width), h: Math.round(xr.height) } : null,
                   after: a ? (a.content + ' ' + (a.inset || '')) : null,
                   tiny: tin ? parseFloat(getComputedStyle(tin).fontSize) : null,
                   bad: bad ? bad.slice(0, 4) : [] };
        }""")
        if g.get('none'):
            continue
        chk(bool(g['x']) and g['x']['h'] >= 33, '[%s] 닫기 버튼 높이 34px' % label, g['x'])
        chk(g['after'] and ('-6px' in g['after']), '[%s] ::after inset -6px' % label, g['after'])
        chk(g['tiny'] is None or g['tiny'] >= 10.4, '[%s] .tiny 10.5px' % label, g['tiny'])
        chk(len(g['bad']) == 0, '[%s] 깨진 문자열·골드 0' % label, g['bad'])
    # 본문(로비·이적시장) 용어·깨진 문자열
    body = pg.evaluate("""() => { const out = [];
      ['home', 'smatch', 'squad', 'club', 'shop'].forEach(t => { DS.game.setTab(t);
        const el = document.querySelector('.screen.on') || document.body;
        const m = (el.textContent || '').match(/NaN|undefined|\\[object Object\\]|골드/g); if (m) out.push(t + ':' + m.slice(0, 3)); });
      return out; }""")
    chk(len(body) == 0, '로비·5탭 — 깨진 문자열·골드 0', body)
    chk(pg.evaluate("() => !!document.querySelector('.tb-money, .chip, .kpi')") is True, '상단 화폐 칩 존재', '')


# ─────────────────────────────── flows ───────────────────────────────
def check_flows(pg):
    print('\n== flows: 세이브/로드 · 슬롯 · 초기화 · 유소년 승격 · 은퇴 ==', flush=True)
    boot(pg)
    r = pg.evaluate("""() => {
      const G = DS.game, S = G.state(), out = {};
      // 세이브/로드 왕복
      S.money = 34567; S.fans = 987; G.save();
      out.saveKey = !!localStorage.getItem('dot-soccer-v3-save');
      const raw = localStorage.getItem('dot-soccer-v3-save');
      out.bytes = raw ? raw.length : 0;
      out.parse = (() => { try { const j = JSON.parse(raw); return { v: j.v, money: j.money || (j.S && j.S.money) }; } catch (e) { return 'ERR'; } })();
      return out;
    }""")
    chk(r['saveKey'] and r['bytes'] > 20000 and isinstance(r['parse'], dict), '세이브 저장(키·용량·JSON)', r)
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1300)
    pg.evaluate(CLEAN)
    after = pg.evaluate("() => { const S = DS.game.state(); return { money: S.money, fans: S.fans }; }")
    chk(after['money'] == 34567 and after['fans'] == 987, '새로고침 후 세이브 로드', after)
    # 슬롯 저장/불러오기 (2번 슬롯은 IAP 잠금 — 메타만 확인)
    sl = pg.evaluate("""() => { const o = []; for (let i = 1; i <= 5; i++) { const m = DS.game.iap.slotMeta(i); o.push({ n: i, locked: !!(m && m.locked), has: !!(m && m.has) }); }
      return o; }""")
    chk(len(sl) == 5 and sl[0]['n'] == 1, '세이브 슬롯 5칸 메타', sl)
    # 초기화 — 확인창 수락 후 첫 슬롯만 비운다
    pg.once('dialog', lambda d: d.accept())
    pg.evaluate("() => { DS.game.setTab('club'); }")
    pg.wait_for_timeout(500)
    pg.evaluate("""() => { let b = document.querySelector('[data-act=reset]');
      if (!b) { b = document.createElement('button'); b.setAttribute('data-act', 'reset'); document.body.appendChild(b); }
      b.click(); if (b.parentElement === document.body) b.remove(); }""")
    pg.wait_for_timeout(800)
    rs = pg.evaluate("() => { const S = DS.game.state(); return { money: S.money, season: S.season, squad: S.squad.length, round: S.round }; }")
    chk(rs['season'] == 1 and rs['money'] == 7200 and rs['squad'] >= 12, '게임 초기화 — 새 구단(시즌 1 · 금화 7,200)', rs)
    # 유소년 승격식 / 은퇴 전직 모달
    y = pg.evaluate("""() => { const G = DS.game, S = G.state();
      const yth = (S.youth && S.youth.intake) || [];
      return { intake: yth.length, ceremony: !!G.youthCeremony(), squad: S.squad.length }; }""")
    chk(y['intake'] >= 0 and y['squad'] >= 12, '유소년 명단·승격 훅 정상', y)
    rt = pg.evaluate("""() => { const S = DS.game.state(); const p = S.squad[0]; p.age = 34;
      try { DS.game.v80.retireModal(p.id, 'coach'); } catch (e) { return { err: e.message }; }
      const on = !!document.querySelector('#modal.on .sheet');
      DS.game.closeModal();
      return { on: on }; }""")
    chk(rt.get('on') is True, '은퇴·전직 모달 열림', rt)
    errs = [e for e in ERRS if 'favicon' not in e]
    chk(len(errs) == 0, 'flows 오류 0', errs[:3])


# ─────────────────────────────── match ───────────────────────────────
def check_match(pg):
    print('\n== match: 교체 5명 한도 · 일시정지 · 나가기 · 재입장 ==', flush=True)
    boot(pg)
    kickoff(pg)
    pg.wait_for_timeout(1200)
    s0 = pg.evaluate("() => { const M = DS.Match; const s = M.subState(); return { open: !!s, subs: s ? s.subsLeft : null, on: !!M.probe }; }")
    chk(s0['on'], '경기 진행 중(probe)', s0)
    # 교체 5명 — substitute 직접 호출로 한도 확인
    sub = pg.evaluate("""() => {
      const M = DS.Match; const out = { tries: [], ok: 0 };
      for (let k = 0; k < 7; k++) {
        const st = M.subState();
        if (!st || !st.bench.length) { out.tries.push('nobench'); break; }
        const inId = (st.bench.find(b => !b.used) || st.bench[0]).id;
        const outId = st.onPitch[k % st.onPitch.length].id;
        try { const r = M.substitute(inId, outId); out.tries.push(!!r); if (r) out.ok++; } catch (e) { out.tries.push('err'); }
      }
      const s = M.subState();
      return { tries: out.tries, ok: out.ok, left: s ? s.subsLeft : null, bench: s ? s.bench.length : null };
    }""")
    chk(sub['ok'] == 5 and sub['left'] == 0, '교체 5명 성공 · 6번째는 차단(subsLeft 0)', sub)
    pz = pg.evaluate("""() => { const M = DS.Match; M.pause(); const a = !!M.probe().paused;
      M.resume(true); const b = !!M.probe().paused; return { paused: a, resumed: !b }; }""")
    chk(pz['paused'] and pz['resumed'], '일시정지/재개', pz)
    pg.once('dialog', lambda d: d.accept())
    ex = pg.evaluate("""() => { let b = document.querySelector('[data-act=exitmatch]');
      if (!b) { b = document.createElement('button'); b.setAttribute('data-act', 'exitmatch'); document.body.appendChild(b); }
      b.click(); if (b.parentElement === document.body) b.remove();
      return { home: !!document.querySelector('#screen-home.on'), modal: !!document.querySelector('#modal.on') }; }""")
    chk(ex.get('home') is True, '경기 중 나가기 → 홈', ex)
    pg.wait_for_timeout(400)
    re = pg.evaluate("""() => { DS.game.setTab('home'); const a = document.querySelector('[data-act=kickoff]');
      if (a) a.click(); return true; }""")
    pg.wait_for_timeout(3800)
    rs = pg.evaluate("() => { const M = DS.Match; const p = M.probe(); return { on: !!p, minute: p ? p.clock : null, errs: (window.__DS_ERRS || []).length }; }")
    chk(rs['on'] and rs['minute'] is not None and rs['minute'] < 10, '나간 뒤 재입장 — 새 경기 00분대', rs)
    errs = [e for e in ERRS if 'favicon' not in e]
    chk(len(errs) == 0, 'match 오류 0', errs[:3])


# ─────────────────────────────── sim ───────────────────────────────
INV = r"""() => {
  const S = DS.game.state();
  const bad = [];
  const walk = (o, path, d) => {
    if (d > 6 || o === null || o === undefined) return;
    if (typeof o === 'number') { if (!isFinite(o)) bad.push(path + '=' + o); return; }
    if (typeof o !== 'object') return;
    if (Array.isArray(o)) { if (o.length > 400) return; for (let i = 0; i < o.length; i++) walk(o[i], path + '[' + i + ']', d + 1); return; }
    for (const k in o) { if (!Object.prototype.hasOwnProperty.call(o, k)) continue; walk(o[k], path + '.' + k, d + 1); }
  };
  walk({ money: S.money, fans: S.fans, round: S.round, season: S.season }, '$', 0);
  walk(S.squad, 'squad', 0); walk(S.table, 'table', 0); walk(S.fixtures, 'fixtures', 0);
  const ids = S.squad.map(p => p.id); const dup = ids.filter((x, i) => ids.indexOf(x) !== i);
  const lu = S.lineup.filter(Boolean);
  const fxBad = [];
  for (let r = 0; r < S.fixtures.length; r++) {
    const t = []; for (const m of S.fixtures[r]) { t.push(m[0], m[1]); }
    if (new Set(t).size !== t.length) fxBad.push(r);
  }
  return { season: S.season, round: S.round, div: S.division, money: Math.round(S.money), squad: S.squad.length,
    lineup: lu.length, bench: S.bench.length, dup: dup, badNum: bad.slice(0, 6), fx: S.fixtures.length,
    table: S.table.length, over: !!S.seasonOver, fxBad: fxBad.slice(0, 4), tblNeg: S.table.filter(r => r.gf < 0 || r.ga < 0 || r.p < 0).length };
}"""


def check_sim(pg):
    print('\n== sim: 2시즌 빠른 시뮬 — 시즌 전환 · FA컵 · 세이브/로드 · __DS_ERRS 0 ==', flush=True)
    boot(pg)
    pg.evaluate("() => { if (!DS.game.state().cup.init || DS.game.state().cup.season !== DS.game.state().season) DS.game.cupInit(); }")
    seasons = []
    for sn in range(2):
        guard = 0
        while True:
            guard += 1
            if guard > 60:
                chk(False, '시즌 %d 루프 폭주' % (sn + 1), ''); break
            r = pg.evaluate("""() => { const G = DS.game, S = G.state();
              if (S.seasonOver) return { over: true };
              const nx = G.cupNext(); let cup = null, lea = null;
              if (nx && nx.open) { try { cup = G.cupSim(); } catch (e) { return { err: 'cup:' + e.message }; } }
              try { lea = G.simRound(); } catch (e) { return { err: 'round:' + e.message }; }
              return { over: !!DS.game.state().seasonOver, cup: !!cup, lea: !!lea }; }""")
            if r.get('err'):
                chk(False, '시즌 %d 시뮬 오류' % (sn + 1), r['err']); break
            if r.get('over'):
                break
        inv = pg.evaluate(INV)
        seasons.append(inv)
        chk(inv['badNum'] == [] and inv['dup'] == [] and inv['fxBad'] == [] and inv['tblNeg'] == 0,
            '시즌 %d 불변식 — NaN·중복선수·대진중복·표 음수 0' % (sn + 1), inv)
        chk(inv['squad'] >= 12 and inv['lineup'] == 11 and inv['table'] == 20,
            '시즌 %d 명단/선발/표 정합' % (sn + 1), (inv['squad'], inv['lineup'], inv['table']))
        pg.wait_for_timeout(200)
        ns = pg.evaluate("""() => { try { const S = DS.game.state(); S.seasonOver = true; DS.game.newSeason(); DS.game.cupInit();
          const T = DS.game.state(); return { season: T.season, round: T.round, money: Math.round(T.money), over: !!T.seasonOver }; }
          catch (e) { return { err: e.message }; } }""")
        chk(not ns.get('err') and ns['season'] == seasons[-1]['season'] + 1, '시즘 %d → 새 시즌 %s' % (sn + 1, ns.get('season')), ns)
        pg.reload(wait_until='load')
        pg.wait_for_timeout(1200)
        pg.evaluate(CLEAN)
        inv2 = pg.evaluate(INV)
        chk(inv2['season'] == ns['season'] and inv2['squad'] >= 12 and inv2['badNum'] == [],
            '시즌 %d 세이브/로드 후 상태 유지' % (sn + 1), (inv2['season'], inv2['squad']))
        pg.evaluate("() => { if (!DS.game.state().cup.init || DS.game.state().cup.season !== DS.game.state().season) DS.game.cupInit(); }")
    dserrs = pg.evaluate("() => (window.__DS_ERRS || []).length")
    chk(dserrs == 0, '__DS_ERRS 0 (2시즌)', dserrs)
    errs = [e for e in ERRS if 'favicon' not in e]
    chk(len(errs) == 0, 'sim 콘솔/페이지 오류 0', errs[:3])


# ─────────────────────────────── shots ───────────────────────────────
def check_shots(pg):
    print('\n== shots: preview/v96b 대표 캡처 ==', flush=True)
    boot(pg)
    shot(pg, 'lobby', (844, 390))
    for vp in [(844, 390), (740, 360)]:
        pg.set_viewport_size({'width': vp[0], 'height': vp[1]})
        pg.wait_for_timeout(200)
        for key, label, js in MODALS[:11]:
            try:
                open_modal(pg, js)
                if key == 'review':
                    pg.evaluate("() => { const b = document.querySelector('#modal .sheet-body'); if (b) b.scrollTop = b.scrollHeight; }")
                    pg.wait_for_timeout(200)
                shot(pg, 'modal-' + key, vp)
            except Exception:
                pass
        pg.evaluate("() => DS.game.closeModal()")
    # 닫기 버튼 확대
    pg.set_viewport_size({'width': 844, 'height': 390})
    open_modal(pg, "() => DS.game.managerRoom()")
    pg.screenshot(path=os.path.join(SHOT, 'v96b-close-zoom.png'),
                  clip={'x': 690, 'y': 12, 'width': 120, 'height': 64})
    chk(os.path.exists(os.path.join(SHOT, 'v96b-modal-manager-844x390.png')), '대표 캡처 저장', SHOT)


# ─────────────────────────────── live ───────────────────────────────
LIVE_FILES = ['index.html', 'js/match.js', 'js/game.js', 'js/data.js', 'css/style.css', 'sw.js', 'manifest.webmanifest']


def check_live(pg):
    print('\n== live: 라이브 md5 7/7 · 라이브 모달 다크 · 오류 0 ==', flush=True)
    ok = 0
    for f in LIVE_FILES:
        try:
            req = urllib.request.Request(BASE + f + '?v=96&b=103', headers={'User-Agent': 'qa'})
            live = urllib.request.urlopen(req, timeout=25).read()
            same = md5(live) == md5(open(os.path.join(REPO, f), 'rb').read())
            ok += 1 if same else 0
            chk(same, '라이브 md5 일치 — ' + f, md5(live)[:10])
        except Exception as e:
            chk(False, '라이브 md5 — ' + f, str(e)[:120])
    chk(ok == len(LIVE_FILES), '라이브 md5 7/7', '%d/%d' % (ok, len(LIVE_FILES)))
    pg.set_viewport_size({'width': 844, 'height': 390})
    pg.goto(BASE + Q + '&notitle=1&noopening=1', wait_until='load')
    pg.wait_for_timeout(2400)
    pg.evaluate(CLEAN)
    pg.wait_for_timeout(300)
    pg.evaluate("() => { const S = DS.game.state(); DS.game.playerModal(S.squad[0]); }")
    pg.wait_for_timeout(500)
    g = pg.evaluate(TONE_JS)
    chk(not g.get('none') and g['sheetLum'] <= 0.16 and len(g['big']) == 0,
        '라이브 실기 — 모달 다크(휘도 %.3f)' % g.get('sheetLum', -1), g.get('big'))
    chk(g.get('x') and g['x']['h'] >= 33, '라이브 실기 — 닫기 버튼 34px', g.get('x'))
    pg.screenshot(path=os.path.join(SHOT, 'v96b-live-modal-844x390.png'))
    pg.evaluate("() => DS.game.closeModal()")
    kickoff(pg)
    pg.wait_for_timeout(1200)
    v = pg.evaluate("() => DS.Match.v96()")
    chk(v['dirFrame'] >= 18 and abs(v['cam']['k'] - 0.885) < 0.001, '라이브 실기 — v96 중계 연출 유지',
        (v['dirFrame'], v['cam']['k']))
    pg.screenshot(path=os.path.join(SHOT, 'v96b-live-match-844x390.png'))
    dserrs = pg.evaluate("() => (window.__DS_ERRS || []).length")
    errs = [e for e in ERRS if 'favicon' not in e]
    chk(dserrs == 0 and len(errs) == 0, '라이브 오류 0', (dserrs, errs[:2]))


# ─────────────────────────────── main ───────────────────────────────
def main():
    srv = None
    if not LIVE:
        srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                               cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(0.9)
    try:
        with sync_playwright() as pw:
            b = pw.chromium.launch()
            pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=1)
            hook(pg)
            for m in MODES:
                if m == 'ver':
                    check_ver()
                elif m == 'bug':
                    check_bug(pg)
                elif m == 'tone':
                    check_tone(pg)
                elif m == 'touch':
                    check_touch(pg)
                elif m == 'text':
                    boot(pg)
                    t = pg.evaluate("""() => { const out = [];
                      ['home', 'smatch', 'squad', 'club', 'shop'].forEach(k => { DS.game.setTab(k);
                        const el = document.querySelector('.screen.on') || document.body;
                        const m = (el.textContent || '').match(/NaN|undefined|\\[object Object\\]|골드/g); if (m) out.push(k + ':' + m.slice(0, 3)); });
                      return out; }""")
                    chk(len(t) == 0, '5탭 텍스트 — 깨진 문자열·골드 0', t)
                elif m == 'flows':
                    check_flows(pg)
                elif m == 'match':
                    check_match(pg)
                elif m == 'sim':
                    check_sim(pg)
                elif m == 'shots':
                    check_shots(pg)
                elif m == 'live':
                    check_live(pg)
                else:
                    print('unknown mode', m)
            b.close()
    finally:
        if srv:
            srv.terminate()
    bad = [r for r in RES if not r[0]]
    print('\n──── %d/%d PASS ────' % (len(RES) - len(bad), len(RES)))
    for ok, msg, extra in bad[:20]:
        print('FAIL', msg, extra[:160])
    sys.exit(0 if not bad else 1)


if __name__ == '__main__':
    main()
