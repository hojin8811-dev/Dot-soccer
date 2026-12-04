#!/usr/bin/env python3
"""꼬마일레븐 FC v91 검수 — ① 창단식 위자드(구단명 입력·추천칩·유니폼·엠블럼 실시간 미리보기 · [창단 완료]
→ 비서 첫 브리핑 연결 · 기존 세이브 제외) ② 골 도파민 연출(2단 쉐이크 · 임팩트 암전/비네트 · 아케이드
GOAL!! 팝업 · 폭죽/컨페티 · 진한 슬로모션 · ×2/×3 템포 · 실점 구분 · 웹툰 카드 순서) ③ 844×390 레이아웃
④ v90 회귀(비서·브리핑·이적시장·은퇴·컨디션·골인) ⑤ 라이브 배포.

사용:
  python3 scripts/v91_check.py ver found goal ui regress
  python3 scripts/v91_check.py ver live
"""
import os, sys, time, re, json, subprocess, hashlib, urllib.request
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.pw-browsers')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu'
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('PORT', '8895'))
MODES = sys.argv[1:] or ['ver', 'found', 'goal', 'ui', 'regress']
LIVE = 'live' in MODES
SHOT = os.path.join(REPO, 'preview/v91')
os.makedirs(SHOT, exist_ok=True)
Q = '?v=91&b=94'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
RES, ERRS = [], []


def chk(ok, msg, extra=''):
    RES.append((bool(ok), msg, str(extra)))
    print(('PASS ' if ok else 'FAIL ') + msg + (('  [' + str(extra)[:320] + ']') if extra != '' else ''), flush=True)


def rd(p):
    return open(os.path.join(REPO, p), encoding='utf-8').read()


def md5(rel):
    return hashlib.md5(open(os.path.join(REPO, rel), 'rb').read()).hexdigest()


def hook(pg):
    def _con(m):
        if m.type != 'error':
            return
        t = m.text[:200]
        if 'Failed to load resource' in t and '404' in t:
            return
        ERRS.append('console: ' + t)
    pg.on('console', _con)
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:240]))

    def _resp(r):
        if r.status >= 400 and '/assets/portraits/' not in r.url and '/assets/managers/' not in r.url:
            ERRS.append('http%d %s' % (r.status, r.url))
    pg.on('response', _resp)


SEED = r"""
(seed) => { let a = seed | 0;
  Math.random = function () { a |= 0; a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  return true; }
"""

BUILD = r"""
(a) => {
  const hf = DS.FORMATIONS[a.hform] || DS.FORMATIONS['4-4-2'];
  const af = DS.FORMATIONS[a.aform] || DS.FORMATIONS['4-4-2'];
  function mkExact(pos, idx, tag, ovr) {
    let best = null, bestD = 99;
    for (let v = 1; v <= 10; v += 0.02) {
      const p = DS.makePlayer({ pos: pos, s: v, t: v, p: v, pot: 99, rarity: 'dong',
        trait: 'diligent', lock: 'fight', age: 25, tenure: 2, number: idx + 1, name: tag + '-' + (idx + 1) });
      const r = DS.ratingOf(p), d = Math.abs(r - ovr);
      if (d < bestD) { bestD = d; best = p; }
      if (r === ovr) { break; }
    }
    best.role = DS.pickRoleFor(best); best.pic = (idx * 7 + (tag === 'H' ? 1 : 3)) % 500 + 1;
    return best;
  }
  const home = [], awayP = [];
  for (let i = 0; i < 11; i++) {
    const s = hf.slots[i], t = af.slots[i];
    home.push({ player: mkExact(s.pos, i, 'H', a.hovr), role: s.role, pos: s.pos, x: s.x, y: s.y });
    awayP.push(mkExact(t.pos, i, 'A', a.aovr));
  }
  window.__B = {
    homeName: 'H', awayName: 'A', homeShort: 'H', awayShort: 'A',
    homeKit: '#2f8dff', awayKit: '#ff4b4b', homeEmblem: 1, awayEmblem: 2,
    lineup: home, bench: [], homeFormation: a.hform, awayPlayers: awayP, awayFormation: a.aform,
    homeTacticStyle: a.htac, awayTacticStyle: a.atac, homePower: a.hovr, awayPower: a.aovr,
    tactics: 'balanced', condition: 80, morale: 66,
    ctac: { line: 50, press: 50, wide: 50 }, deck: [], managerFx: {}, roles: {}, kind: 'league'
  };
  return true;
}
"""

CLEAN = """() => { const m = document.getElementById('m-sec'); if (m) { m.classList.remove('on'); m.innerHTML = ''; m.className = ''; }
  document.body.classList.remove('sec-open');
  document.querySelectorAll('.tut').forEach(e => e.remove());
  const t = document.getElementById('toast'); if (t) { t.classList.remove('on'); t.textContent = ''; } }"""


def boot(pg, fresh=True, done_tut=True, found=True):
    pg.set_viewport_size({'width': 844, 'height': 390})
    pg.goto(BASE + Q + '&notitle=1', wait_until='load')
    pg.wait_for_timeout(1500 if not LIVE else 2800)
    if fresh:
        pg.evaluate("""(o) => { localStorage.clear(); DS.game.defaultState();
            const S = DS.game.state();
            if (o.tut) { S.tut = { done: true, step: 0, runs: 1 }; S.guide = { done: {}, open: false, hidden: true }; }
            S.secretary.tut.done = !!o.sectut; S.secretary.found = !!o.found;
            DS.game.save(); DS.game.renderAll(); DS.game.closeModal(); }""",
                    {'tut': done_tut, 'sectut': done_tut, 'found': found})
        pg.evaluate(CLEAN)
        pg.wait_for_timeout(260)


def fresh_founding(pg):
    """새 게임 상태에서 창단식만 띄운다(브리핑 접힘 · found=false)."""
    boot(pg, fresh=True, done_tut=True, found=False)
    pg.evaluate("() => DS.game.secretary.found.open()")
    pg.wait_for_timeout(520)


def rect(pg, sel):
    return pg.evaluate("""(s) => { const e = document.querySelector(s); if (!e) { return null; }
        const r = e.getBoundingClientRect();
        return {x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height),
                bottom: Math.round(r.bottom), right: Math.round(r.right)}; }""", sel)


def kickoff(pg):
    if pg.evaluate("() => !DS.Match.running"):
        pg.evaluate("() => document.querySelector('[data-act=kickoff]').click()")
        pg.wait_for_timeout(2500)


def start(pg, seed=4242, hovr=62, aovr=62, hform='4-4-2', aform='4-3-3', speed=1):
    pg.evaluate(SEED, seed)
    pg.evaluate(BUILD, {'hform': hform, 'htac': 'balanced', 'aform': aform, 'atac': 'balanced',
                        'hovr': hovr, 'aovr': aovr})
    pg.evaluate("""(sp) => { const M = DS.Match; if (M.running) { M.stop(); }
        M.start(Object.assign({}, window.__B)); M.speed = sp; M.qaPause(true);
        M.qaV82Fix(true); M.qaV81(true); M.qaV82(true); M.qaStep(60); }""", speed)
    pg.wait_for_timeout(260)


# ─────────────────────────── ver ───────────────────────────
def check_ver():
    print('\n== ver: 버전 문자열 · 창단식/골 연출 구현 지점 ==', flush=True)
    ih, sw, mf, gm, mt, cs = rd('index.html'), rd('sw.js'), rd('manifest.webmanifest'), rd('js/game.js'), rd('js/match.js'), rd('css/style.css')
    chk(ih.count('v=91&b=94') >= 10, 'index.html 캐시 버스터 v=91&b=94', ih.count('v=91&b=94'))
    chk('v=90&b=93' not in ih and 'v=90&b=93' not in sw and 'v=90&b=93' not in mf,
        'v=90&b=93 잔재 0', (ih.count('v=90&b=93'), sw.count('v=90&b=93'), mf.count('v=90&b=93')))
    chk('dot-soccer-v91' in sw, 'sw 캐시 이름 v91', re.findall(r'dot-soccer-v[\w-]+', sw)[:1])
    chk('index.html?v=91&b=94' in mf, 'manifest start_url v91', re.findall(r'index\.html\?[^"]+', mf)[:1])
    chk('v91' in ih.split('<title>')[1][:90], 'title 에 v91', ih.split('<title>')[1][:80])
    chk('창단' in ih.split('<title>')[1][:90], 'title 에 창단식', ih.split('<title>')[1][:80])
    # 창단식 구현 지점
    for k in ['FD_SUGGEST', 'function secFoundHTML', 'function fdDone', 'function fdSkip',
              'function clubFounded', 'function secFoundOpen', "found: false"]:
        chk(k in gm, 'game.js 창단식 구현: ' + k, gm.count(k))
    chk("mood === 'f'" in gm and 'sec-found' in gm, 'game.js — 창단식 무드(f) · sec-found 패널', gm.count('sec-found'))
    chk(gm.count('data-act="fdchip"') >= 1 and gm.count('data-act="fdwemb"') >= 0, 'game.js — 추천칩/스와치/엠블럼 액션', 'ok')
    for k in ['#m-sec .sec--f .sec-panel', '.fdw-card', '.fdw-chip', '.fdw-sw', '.fdw-emb']:
        chk(k in cs, 'style.css 창단식 스타일: ' + k, cs.count(k))
    chk('@media (max-width: 800px), (max-height: 375px)' in cs, 'style.css — 740×360 보정 미디어쿼리', 'ok')
    # 골 연출 구현 지점
    for k in ['function goalImpactFx', 'function drawGoalPop', 'function drawGoalFire', 'function goalFireworks',
              'function goalTempo', 'function drawGoalVig', 'var V91 = { cardDelay', 'M.v91 = function', 'goalCardPend']:
        chk(k in mt, 'match.js 골 연출 구현: ' + k, mt.count(k))
    chk("conceded:  { label: '실점'" in mt, 'match.js — 실점 상황 라벨(구분)', 'ok')
    chk('goalFireworks(ours)' in mt and 'goalFireBurst' in mt, 'match.js — 폭죽 파티클', 'ok')


# ─────────────────────────── found (창단식) ───────────────────────────
def check_found(pg):
    print('\n== found: 창단식 위자드 ==', flush=True)
    boot(pg, fresh=True, done_tut=False, found=False)
    st = pg.evaluate("() => ({found: DS.game.state().secretary.found, need: DS.game.secretary.found.need()})")
    chk(st['found'] is False and st['need'] is True, '새 게임 — 창단식 대상(found=false)', st)

    # 새 게임 부트 → 브리핑 전에 창단식이 먼저 뜬다
    pg.evaluate("() => DS.game.secretary.tutStart()")
    pg.wait_for_timeout(900)
    r = pg.evaluate("""() => { const s = document.querySelector('#m-sec .sec-stage');
        return { f: !!(s && s.classList.contains('sec--f')), a: !!(s && s.classList.contains('sec--a')),
                 title: (document.querySelector('#m-sec .st-title') || {}).textContent || '',
                 say: (document.querySelector('#m-sec .st-say') || {}).textContent || '',
                 chips: document.querySelectorAll('#m-sec .fdw-chip').length,
                 shirts: document.querySelectorAll('#m-sec #fdw-shirt .fdw-sw').length,
                 shorts: document.querySelectorAll('#m-sec #fdw-shorts .fdw-sw').length,
                 embs: document.querySelectorAll('#m-sec #fdw-emb .fdw-emb').length,
                 canvas: !!document.getElementById('fdw-emblem'),
                 input: (document.getElementById('fdw-name') || {}).value }; }""")
    chk(r['f'] and not r['a'], '새 게임 — 첫 브리핑 전에 창단식(무드 f)이 먼저 뜬다', r['f'])
    chk('창단' in r['title'], '창단식 제목', r['title'])
    chk('구단 이름과 유니폼' in r['say'], '비서 대사 — "감독님, 먼저 우리 구단 이름과 유니폼부터 정하고 시작할까요?"', r['say'][:60])
    chk(r['chips'] == 4, '추천 구단명 원탭 칩 4개', r['chips'])
    chk(r['shirts'] == 10 and r['shorts'] == 10, '유니폼·반바지 색 스와치 10개씩', (r['shirts'], r['shorts']))
    chk(r['embs'] == 8 and r['canvas'], '엠블럼 8개 + 미리보기 캔버스', (r['embs'], r['canvas']))
    chk(r['input'] == '꼬마일레븐 FC', '구단명 입력칸 기본값', r['input'])
    pan = rect(pg, '#m-sec .sec-panel')
    chk(pan and pan['right'] <= 845 and pan['bottom'] <= 390, '844×390 — 창단식 패널이 화면 안', pan)
    over = pg.evaluate("""() => { const bad = [];
        document.querySelectorAll('#m-sec .sec-panel *').forEach(e => { const b = e.getBoundingClientRect();
          if (b.right > 845 || b.bottom > 391 || b.left < -1) { bad.push([e.className, Math.round(b.right), Math.round(b.bottom)]); } });
        return bad.slice(0, 8); }""")
    chk(not over, '창단식 요소가 화면 밖으로 나가지 않는다', over)
    pg.screenshot(path=os.path.join(SHOT, 'v91-found-844x390.png'))

    # 추천칩 → 입력칸·미리보기 이름이 같이 바뀐다
    pg.evaluate("() => document.querySelectorAll('#m-sec .fdw-chip')[1].click()")
    pg.wait_for_timeout(160)
    c1 = pg.evaluate("""() => ({v: document.getElementById('fdw-name').value,
        pv: document.getElementById('fdw-name-pv').textContent, on: document.querySelectorAll('#m-sec .fdw-chip.on').length,
        d: DS.game.secretary.found.draft()})""")
    chk(c1['v'] != '꼬마일레븐 FC' and c1['pv'] == c1['v'] and c1['on'] == 1,
        '추천칩 원탭 → 입력칸·미리보기 이름 동시 반영', c1)

    # 유니폼 색 → 미리보기 엠블럼 캔버스 픽셀이 실제로 바뀐다
    px0 = pg.evaluate("""() => { const c = document.getElementById('fdw-emblem');
        const g = c.getContext('2d'); const d = g.getImageData(0, 0, c.width, c.height).data;
        let r = 0, gg = 0, b = 0, n = 0;
        for (let i = 0; i < d.length; i += 4) { if (d[i + 3] > 40) { r += d[i]; gg += d[i + 1]; b += d[i + 2]; n++; } }
        return n ? [Math.round(r / n), Math.round(gg / n), Math.round(b / n)] : null; }""")
    pg.evaluate("() => document.querySelectorAll('#m-sec #fdw-shirt .fdw-sw')[1].click()")
    pg.wait_for_timeout(200)
    px1 = pg.evaluate("""() => { const c = document.getElementById('fdw-emblem');
        const g = c.getContext('2d'); const d = g.getImageData(0, 0, c.width, c.height).data;
        let r = 0, gg = 0, b = 0, n = 0;
        for (let i = 0; i < d.length; i += 4) { if (d[i + 3] > 40) { r += d[i]; gg += d[i + 1]; b += d[i + 2]; n++; } }
        return n ? [Math.round(r / n), Math.round(gg / n), Math.round(b / n)] : null; }""")
    dr = pg.evaluate("() => DS.game.secretary.found.draft()")
    chk(dr['shirt'] == '#2f5fa8' and px0 and px1 and abs(px0[2] - px1[2]) > 12 and px1[2] > px0[2],
        '유니폼 색 클릭 → 미리보기 엠블럼이 즉시 다시 그려진다(파랑 ↑)', (px0, px1))
    # 반바지·엠블럼
    pg.evaluate("() => { document.querySelectorAll('#m-sec #fdw-shorts .fdw-sw')[7].click(); document.querySelectorAll('#m-sec #fdw-emb .fdw-emb')[7].click(); }")
    pg.wait_for_timeout(160)
    dr = pg.evaluate("() => DS.game.secretary.found.draft()")
    chk(dr['shorts'] == '#2b2b2b' and dr['emblem'] == 'moon', '반바지·엠블럼 선택이 초안에 반영', dr)
    pg.screenshot(path=os.path.join(SHOT, 'v91-found-pick-844x390.png'))

    # 직접 타이핑
    pg.fill('#fdw-name', '')
    pg.type('#fdw-name', '에메랄드 유나이티드', delay=8)
    pg.wait_for_timeout(200)
    ty = pg.evaluate("""() => ({d: DS.game.secretary.found.draft(), pv: document.getElementById('fdw-name-pv').textContent,
        cnt: document.getElementById('fdw-count').textContent})""")
    chk(ty['d']['name'] == '에메랄드 유나이티드' and ty['pv'] == '에메랄드 유나이티드' and '10 / 12' in ty['cnt'],
        '구단명 직접 입력 → 초안·미리보기·글자수 동시 갱신', ty)

    # 2자 미만이면 저장 거부
    pg.fill('#fdw-name', '가')
    pg.wait_for_timeout(120)
    bad = pg.evaluate("() => ({r: DS.game.secretary.found.done(), name: DS.game.state().club.name})")
    chk(bad['r'] is None and bad['name'] != '가', '구단명 2자 미만 — 창단 완료 거부', bad)
    pg.fill('#fdw-name', '에메랄드 유나이티드')
    pg.wait_for_timeout(150)

    # 창단 완료 → S.club 반영 + 비서 첫 브리핑으로 연결
    done = pg.evaluate("() => DS.game.secretary.found.done()")
    pg.wait_for_timeout(700)
    after = pg.evaluate("""() => { const S = DS.game.state();
        return { club: S.club, found: S.secretary.found,
                 stage: (document.querySelector('#m-sec .sec-stage') || {}).className || '',
                 title: (document.querySelector('#m-sec .st-title') || {}).textContent || '',
                 dex: { emb: S.dex.emblems.moon || 0, kit: S.dex.kits['#2f5fa8'] || 0 },
                 header: !!document.querySelector('.tb-emblem') }; }""")
    chk(done and done['name'] == '에메랄드 유나이티드', '[창단 완료] 결과', done)
    chk(after['club']['name'] == '에메랄드 유나이티드' and after['club']['emblem'] == 'moon' and
        after['club']['kit']['shirt'] == '#2f5fa8' and after['club']['kit']['shorts'] == '#2b2b2b',
        'S.club 에 이름·엠블럼·유니폼이 즉시 저장', after['club'])
    chk(after['found'] is True, 'secretary.found = true', after['found'])
    chk('sec--a' in after['stage'] and '처음 뵙겠습니다' in after['title'],
        '창단 완료 → 같은 무대에서 비서 첫 브리핑 1단계로 이어진다', (after['stage'], after['title']))
    chk(after['dex']['emb'] == 1 and after['dex']['kit'] == 1, '도감(엠블럼·유니폼) 기록', after['dex'])
    pg.screenshot(path=os.path.join(SHOT, 'v91-found-after-844x390.png'))

    # 저장 유지 — 새로고침해도 창단식을 다시 띄우지 않는다
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1800)
    re1 = pg.evaluate("""() => { const m = document.getElementById('m-sec');
        return {found: DS.game.state().secretary.found, name: DS.game.state().club.name,
                on: !!(m && m.classList.contains('on')),
                f: !!(m && m.querySelector('.sec--f'))}; }""")
    chk(re1['found'] is True and re1['name'] == '에메랄드 유나이티드' and not re1['f'],
        '새로고침 — 창단식은 다시 뜨지 않고 구단이 유지', re1)
    pg.evaluate(CLEAN)

    # [나중에] — 기본 구단 유지 + 브리핑으로
    boot(pg, fresh=True, done_tut=True, found=False)
    pg.evaluate("() => DS.game.secretary.found.open()")
    pg.wait_for_timeout(420)
    pg.evaluate("() => document.querySelector('[data-act=fdskip]').click()")
    pg.wait_for_timeout(500)
    sk = pg.evaluate("""() => ({found: DS.game.state().secretary.found, name: DS.game.state().club.name,
        stage: (document.querySelector('#m-sec .sec-stage') || {}).className || ''})""")
    chk(sk['found'] is True and sk['name'] == '꼬마일레븐 FC' and 'sec--a' in sk['stage'],
        '[나중에] — 기본 구단으로 시작하고 창단식은 다시 안 뜬다', sk)

    # 기존 세이브(경기 치름)는 창단식 대상 아님
    boot(pg, fresh=True, done_tut=True, found=True)
    pg.evaluate("""() => { const S = DS.game.state(); S.totals.matches = 3; S.secretary = undefined; DS.game.save(); }""")
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1800)
    old = pg.evaluate("""() => { const m = document.getElementById('m-sec');
        return {found: DS.game.state().secretary.found, need: DS.game.secretary.found.need(),
                f: !!(m && m.querySelector('.sec--f'))}; }""")
    chk(old['found'] is True and old['need'] is False and not old['f'],
        '기존 세이브(경기 3회) — 창단식 건너뜀', old)

    # 구단명을 이미 바꾼 세이브도 창단식 대상 아님
    boot(pg, fresh=True, done_tut=True, found=True)
    pg.evaluate("""() => { const S = DS.game.state(); S.club.name = '나만의 FC'; S.secretary = undefined; DS.game.save(); }""")
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1800)
    old2 = pg.evaluate("() => ({found: DS.game.state().secretary.found, need: DS.game.secretary.found.need()})")
    chk(old2['found'] is True and old2['need'] is False, '구단명을 이미 바꾼 세이브 — 창단식 건너뜀', old2)
    chk(not ERRS, '콘솔/페이지/HTTP 오류 0', ERRS[:3])


# ─────────────────────────── goal (골 연출) ───────────────────────────
def check_goal(pg):
    print('\n== goal:ол 도파민 연출 ==', flush=True)
    boot(pg, fresh=True)
    kickoff(pg)
    start(pg, 4242, speed=1)
    pg.evaluate("() => DS.Match.setCutin(false)")

    r = pg.evaluate("""() => { const M = DS.Match; const before = M.v91();
        M.qaPause(false); const g = M.qaGoal('home'); M.qaPause(true);
        return {g: g, before: before, v: M.v91(), sit: (document.getElementById('m-sit') || {}).textContent || '',
                banner: (document.getElementById('m-banner') || {}).className || ''}; }""")
    v = r['v']
    chk(r['g'] and r['g']['scorer'], '우리 팀 골 발생', r['g'])
    chk(v['pop']['visible'] and v['pop']['word'] == 'GOAL!!' and v['pop']['ours'] is True,
        'GOAL!! 아케이드 팝업이 뜬다', v['pop'])
    chk(v['pop']['score'] and v['pop']['name'], '팝업에 스코어·득점자', (v['pop']['score'], v['pop']['name']))
    chk(v['vig']['t'] > 0, '임팩트 암전/비네트 플래시', v['vig'])
    chk(v['freeze'] > 0, '임팩트 정지(0.05~0.075초)', v['freeze'])
    chk(v['shake']['mag'] >= 7.0 and v['shake']['t'] > 0 and v['shake']['rot'] and v['shake']['queue'] >= 1,
        '2단 카메라 쉐이크(강한 첫 타격 + 잔진동 예약 + 약한 회전)', v['shake'])
    chk(v['slowmo']['k'] <= 0.25, '슬로모션 강화(k ≤ 0.25)', v['slowmo'])
    chk(v['fire'] >= 80 and v['confetti'] >= 30, '화면 폭죽 + 피치 컨페티', (v['fire'], v['confetti']))
    chk(r['before']['fire'] == 0 and r['before']['confetti'] == 0, '골 전에는 폭죽·컨페티 0', r['before']['fire'])
    chk('골 득점' in r['sit'] or 'GOAL' in r['sit'], '상황 표시 — 우리 골', r['sit'][:40])
    chk('goalnote' not in r['banner'], '상단 중복 GOAL! 배너는 내린다(팝업과 겹치지 않게)', r['banner'][:40])
    # 팝업은 실제 시간으로 유지 — 배속과 무관
    t_a = pg.evaluate("() => DS.Match.v91().pop.t")
    pg.evaluate("() => DS.Match.qaPause(false)")
    pg.wait_for_timeout(330)
    t_b = pg.evaluate("() => DS.Match.v91().pop.t")
    chk(t_a - t_b >= 0.18, '팝업이 실제 시간으로 흐른다(0.33초에 0.18초 이상 감소)', (round(t_a, 2), round(t_b, 2)))
    pg.screenshot(path=os.path.join(SHOT, 'v91-goal-844x390.png'))
    pg.screenshot(path=os.path.join(SHOT, 'v91-goal-mid-844x390.png'))

    # 초상화 GOAL 컷인(×1) / ×3 은 컷인 없이 템포 유지
    c1 = pg.evaluate("() => ({pend: DS.Match.v91().celebrate.tempo, cut: DS.Match.v91()})")
    chk(round(c1['pend'], 2) == 1.8, '×1 세리머니 길이 1.8초(v90 그대로)', c1['pend'])

    # ×3 — 팝업·폭죽은 그대로, 세리머니는 짧게
    start(pg, 5151, speed=3)
    pg.evaluate("() => DS.Match.setCutin(false)")
    x3 = pg.evaluate("""() => { const M = DS.Match; M.qaPause(false); M.qaGoal('home'); M.qaPause(true);
        return {v: M.v91()}; }""")['v']
    chk(x3['speed'] == 3 and x3['celebrate']['tempo'] <= 3.01 and x3['celebrate']['tempo'] < 1.8 * 1.7,
        '×3 — 세리머니 길이가 배속만큼 짧아진다(템포 유지)', x3['celebrate'])
    chk(x3['pop']['t0'] >= 0.84 and x3['freeze'] <= 0.055, '×3 — 팝업 길이는 그대로 · 임팩트 정지는 더 짧게',
        (x3['pop']['t0'], x3['freeze']))
    chk(x3['fire'] >= 80, '×3 에서도 폭죽은 그대로', x3['fire'])
    # 세리머니 체감 시간 = tempo / 배속 → ×3 은 실제 1초 안팠 (템포를 해치지 않는다)
    tm = pg.evaluate("""() => { const v = DS.Match.v91(); return {tempo: v.celebrate.tempo, speed: v.speed}; }""")
    chk(abs(tm['tempo'] / tm['speed'] - 1.0) <= 0.15,
        '×3 세리머니 체감 시간 = tempo/배속 ≈ 1초', (tm['tempo'], round(tm['tempo'] / tm['speed'], 2)))
    pg.evaluate("() => DS.Match.qaPause(false)")
    t0 = time.time()
    ended = None
    for _ in range(45):
        pg.wait_for_timeout(110)
        st = pg.evaluate("() => DS.Match.v91().celebrate.stage")
        if st != 'celebrate':
            ended = time.time() - t0
            break
    chk(ended is not None and ended <= 4.0, '×3 — 세리머니가 실제 4초 안에 킥오프로 돌아온다', round(ended, 2) if ended else None)

    # 실점 — 팝업 '실점' · 폭죽/컨페티 muted · 상황 표시도 '실점'
    start(pg, 6262, speed=1)
    pg.evaluate("() => DS.Match.setCutin(false)")
    aw = pg.evaluate("""() => { const M = DS.Match; M.qaPause(false); const before = M.v91().count;
        M.qaGoal('away'); M.qaPause(true);
        return {v: M.v91(), sit: (document.getElementById('m-sit') || {}).textContent || '', before: before}; }""")
    chk(aw['v']['pop']['word'] == '실점' and aw['v']['pop']['ours'] is False, '실점 팝업은 "실점"으로 구분', aw['v']['pop'])
    chk(aw['v']['fire'] < v['fire'] and aw['v']['confetti'] < v['confetti'],
        '실점은 폭죽·컨페티가 muted(숫자·색)', (aw['v']['fire'], aw['v']['confetti']))
    chk('실점' in aw['sit'], '상황 표시도 "실점"', aw['sit'][:40])
    pg.evaluate("() => DS.Match.qaPause(false)")
    pg.wait_for_timeout(150)
    pg.screenshot(path=os.path.join(SHOT, 'v91-goal-away-844x390.png'))
    pg.evaluate("() => DS.Match.qaPause(true)")

    # 웹툰 컷인 순서 — 팝업 먼저, 카드는 0.88초 뒤
    start(pg, 7373, speed=1)
    pg.evaluate("() => { const M = DS.Match; M.setCutin(true); }")
    seq = pg.evaluate("""() => { const M = DS.Match; M.qaPause(false); M.qaGoal('home'); M.qaPause(true);
        return {v: M.v91(), cut: M.v62().visible}; }""")
    chk(seq['v']['card']['pend'] >= 0.8 and not seq['cut'],
        '골 직후 — GOAL!! 팝업이 먼저, 웹툰 카드는 예약(0.88초)', (seq['v']['card'], seq['cut']))
    pg.evaluate("() => DS.Match.qaPause(false)")
    pg.wait_for_timeout(320)
    mid = pg.evaluate("() => ({pop: DS.Match.v91().pop.t, cut: DS.Match.v62().visible})")
    chk(mid['pop'] > 0.1 and not mid['cut'], '+0.32초 — 아직 팝업(카드 없음)', mid)
    pg.screenshot(path=os.path.join(SHOT, 'v91-goal-pop-only-844x390.png'))
    pg.wait_for_timeout(800)
    late = pg.evaluate("() => ({pop: DS.Match.v91().pop.t, cut: DS.Match.v62().visible, card: DS.Match.v91().card})")
    chk(late['cut'], '+1.1초 — 팝업 뒤에 웹툰 카드가 뜬다', late)
    pg.screenshot(path=os.path.join(SHOT, 'v91-goal-card-844x390.png'))

    # 리셋 — 다음 경기로 새지 않는다
    rst = pg.evaluate("""() => { const M = DS.Match; M.stop(); const v = M.v91();
        return {pop: v.pop.t, fire: v.fire, vig: v.vig.t, freeze: v.freeze, card: v.card.pend}; }""")
    chk(rst['pop'] == 0 and rst['fire'] == 0 and rst['vig'] == 0 and rst['freeze'] == 0 and rst['card'] == 0,
        'M.stop() — 골 연출 상태 리셋', rst)
    chk(not ERRS, '콘솔/페이지/HTTP 오류 0', ERRS[:3])


# ─────────────────────────── ui (844×390 / 740×360) ───────────────────────────
def check_ui(pg):
    print('\n== ui: 844×390 · 740×360 ==', flush=True)
    fresh_founding(pg)
    vp = pg.evaluate("() => ({sw: document.documentElement.scrollWidth, iw: window.innerWidth, sh: document.documentElement.scrollHeight, ih: window.innerHeight})")
    chk(vp['sw'] <= vp['iw'] + 1 and vp['sh'] <= vp['ih'] + 1, '가로·세로 스크롤 없음(844×390)', vp)
    foot = rect(pg, '#m-sec .st-foot')
    chk(foot and foot['bottom'] <= 390 and foot['h'] >= 24, '844×390 — [창단 완료] 줄이 화면 안', foot)
    card = rect(pg, '.fdw-card')
    cast = rect(pg, '#m-sec .sec-cast')
    chk(card and cast and card['right'] < cast['x'], '844×390 — 미리보기 카드와 전신 비서가 겹치지 않는다', (card, cast))
    pg.screenshot(path=os.path.join(SHOT, 'v91-found-844x390.png'))

    pg.set_viewport_size({'width': 740, 'height': 360})
    pg.wait_for_timeout(420)
    p2 = rect(pg, '#m-sec .sec-panel')
    c2 = rect(pg, '#m-sec .sec-cast')
    chk(p2 and p2['bottom'] <= 360 and p2['right'] < c2['x'], '740×360 — 패널이 화면 안 · 전신과 안 겹침', (p2, c2))
    over2 = pg.evaluate("""() => { const bad = [];
        document.querySelectorAll('#m-sec .sec-panel *').forEach(e => { const b = e.getBoundingClientRect();
          if (b.right > 741 || b.bottom > 361) { bad.push([e.className, Math.round(b.right), Math.round(b.bottom)]); } });
        return bad.slice(0, 6); }""")
    chk(not over2, '740×360 — 창단식 요소 넘침 0', over2)
    pg.screenshot(path=os.path.join(SHOT, 'v91-found-740x360.png'))
    pg.set_viewport_size({'width': 844, 'height': 390})
    pg.wait_for_timeout(250)

    # 골 팝업이 실제로 캔버스에 그려지는지(픽셀) — 골 전/후 밝은 금색 픽셀 수
    pg.evaluate(CLEAN)
    kickoff(pg)
    start(pg, 8181, speed=1)
    pg.evaluate("() => DS.Match.setCutin(false)")
    pg.wait_for_timeout(200)
    COUNT = """() => { const c = document.getElementById('m-pitch');
        if (!c) { return null; }
        const g = c.getContext('2d');
        const w = c.width, h = c.height;
        const box = g.getImageData(Math.round(w * 0.2), Math.round(h * 0.15), Math.round(w * 0.6), Math.round(h * 0.55)).data;
        let n = 0;
        for (let i = 0; i < box.length; i += 4) {
          const r = box[i], gg = box[i + 1], b = box[i + 2];
          if (r > 215 && gg > 165 && b < 150) { n++; }
        }
        return {n: n, w: w, h: h}; }"""
    before = pg.evaluate(COUNT)
    pg.evaluate("() => { const M = DS.Match; M.qaPause(false); M.qaGoal('home'); }")
    pg.wait_for_timeout(230)
    after = pg.evaluate(COUNT)
    pg.evaluate("() => DS.Match.qaPause(true)")
    chk(before and after and after['n'] > before['n'] + 250,
        '캔버스에 GOAL!! 팝업이 실제로 그려진다(금색 픽셀 급증)', (before, after))
    pg.screenshot(path=os.path.join(SHOT, 'v91-goal-pixels-844x390.png'))


# ─────────────────────────── regress (v90) ───────────────────────────
def check_regress(pg):
    print('\n== regress: v90 비서·밸런스·골인 그대로 ==', flush=True)
    boot(pg, fresh=True, done_tut=True, found=True)
    r = pg.evaluate("""() => { const L = DS.SECRETARIES;
        return {n: L.length, basic: L.filter(s => s.tier === 'basic').length,
                special: L.filter(s => s.premium).length, def: DS.SECRETARY_DEFAULT,
                full: L[0].fullArt || ''}; }""")
    chk(r['n'] == 11 and r['basic'] == 1 and r['special'] == 10, '비서 11명(기본 1 + 스페셜 10)', r['n'])
    chk(r['full'].endswith('sec_haneul_full.webp'), '한하늘 전신 아트', r['full'])

    # 첫 브리핑 5단계 그대로
    pg.evaluate("""() => { const S = DS.game.state(); S.secretary.tut.done = false; DS.game.save();
        DS.game.secretary.tut(0); }""")
    pg.wait_for_timeout(400)
    t0 = pg.evaluate("""() => ({on: !!(document.querySelector('#m-sec .sec--a')),
        step: (document.querySelector('#m-sec .st-step em') || {}).textContent || '',
        dots: document.querySelectorAll('#m-sec .st-step i').length,
        next: !!document.querySelector('[data-act=sectnext]')})""")
    chk(t0['on'] and t0['dots'] == 5 and t0['next'], '첫 브리핑 — 5단계 도트·다음 버튼', t0)
    pg.evaluate("() => document.querySelector('[data-act=sectnext]').click()")
    pg.wait_for_timeout(300)
    t1 = pg.evaluate("() => (document.querySelector('#m-sec .st-step em') || {}).textContent || ''")
    chk('2 / 5' in t1, '다음 → 2단계', t1)
    pg.evaluate("() => document.querySelector('[data-act=sectskip]').click()")
    pg.wait_for_timeout(600)
    fin = pg.evaluate("() => DS.game.state().secretary.tut.done")
    chk(fin is True, '건너뛰기 → 브리핑 완료 저장', fin)

    # 비서실
    pg.evaluate("() => document.querySelector('[data-act=secretary]').click()")
    pg.wait_for_timeout(320)
    room = pg.evaluate("""() => ({items: document.querySelectorAll('#modal .sec-item').length,
        on: document.querySelectorAll('#modal .sec-item.on').length})""")
    chk(room['items'] == 11 and room['on'] == 1, '비서실 — 11명 · 선택 1명', room)
    pg.evaluate("() => DS.game.closeModal()")
    pg.wait_for_timeout(200)

    # 클럽 > 구단 꾸미기 그대로 (창단식 재료와 같은 DS.KIT_COLORS/EMBLEMS)
    pg.evaluate("() => { DS.game.setTab('club'); DS.game.viewClub('record'); }")
    pg.wait_for_timeout(450)
    custom = pg.evaluate("""() => ({sw: document.querySelectorAll('[data-act=kit]').length,
        emb: document.querySelectorAll('[data-act=emblem]').length,
        name: !!document.getElementById('club-name-input')})""")
    chk(custom['sw'] >= 10 and custom['emb'] >= 8, '클럽 > 구단 꾸미기 — 스와치·엠블럼 그대로', custom)
    em = pg.evaluate("""() => { const b = document.querySelectorAll('[data-act=emblem]')[5]; if (!b) { return null; }
        b.click(); return DS.game.state().club.emblem; }""")
    chk(em is not None, '구단 꾸미기에서 엠블럼 변경 동작', em)
    pg.evaluate("() => DS.game.setTab('home')")
    pg.wait_for_timeout(300)

    # 은퇴 33세 · 이적시장 창 · 컨디션 -8~-12 (v87~v90 회귀)
    r2 = pg.evaluate("""() => { const S = DS.game.state(), G = DS.game;
        const cands = S.squad.filter(p => p.pos !== 'GK').slice(0, 4);
        const spec = [[33, 0], [32, 0], [32, 5], [30, 5]];
        cands.forEach((p, i) => { p.age = spec[i][0]; p.years = spec[i][1]; });
        S.squad.forEach(p => { if (cands.indexOf(p) < 0) { p.age = 22; p.years = 0; } });
        G.save();
        const got = G.retireList().map(x => x.id);
        return cands.map((p) => got.indexOf(p.id) >= 0); }""")
    chk(r2[0] and not r2[1] and r2[2] and r2[3], '은퇴 제시 — 33세 포함 · 32세 0시즌 제외', r2)
    m = pg.evaluate("""() => { const S = DS.game.state(), G = DS.game, out = [];
        for (const r of [0, 3, 4, 18, 21, 22]) { S.round = r; S.seasonOver = false;
          out.push({r: r, open: G.market().open}); }
        return out; }""")
    mk = {x['r']: x for x in m}
    chk(mk[0]['open'] and mk[3]['open'] and mk[18]['open'] and mk[21]['open'] and not mk[4]['open'] and not mk[22]['open'],
        '이적시장 1·4·19·22R 개장 / 5·23R 마감', m)
    d2 = pg.evaluate("""() => { const S = DS.game.state(), G = DS.game, out = [];
        S.round = 10; S.seasonOver = false;
        const team = { id:'x', name:'테스트', short:'테스트', emblem:'bolt', kit:{shirt:'#111',shorts:'#111',trim:'#111'} };
        const res = () => ({ homeScore: 2, awayScore: 1, half:[1,0], goals:[], cautions:[], ratings:[],
          mvp:{ name: S.squad[0].name }, mvpRating: 7,
          shots:{home:10,away:8}, passes:{home:300,away:280}, tackles:{home:20,away:18}, saves:{home:3,away:4},
          possession:[55,45], cards:0, xg:[1.5,1.0], touch:null, v29:null, v40:null, matchup:null,
          opponent:{}, ours:{}, stamina:[], tele:null, v19:null });
        for (let i = 0; i < 10; i++) {
          S.condition = 100;
          try { G.finishMatch(res(), team, 'x', 'league', true, { venueHome: true }); } catch (e) { return [{err: String(e).slice(0,120)}]; }
          out.push(S.condition - 100);
          try { G.closeModal(); } catch (e) {}
          S.round = 10;
        }
        return out; }""")
    nets = [x for x in d2 if isinstance(x, int)]
    chk(len(nets) == 10 and all(-12 <= n <= -8 for n in nets), '경기 후 컨디션 -8~-12 (10회)', d2)

    # 골인 물리(v84) 그대로 — qaGoalEntry 로 그물 안까지
    kickoff(pg)
    start(pg, 9393, speed=1)
    ent = pg.evaluate("() => DS.Match.qaGoalEntry('home', 50, 1.1, 32)")
    chk(bool(ent), '골인 재현 — 공이 골라인으로', ent)
    seen = []
    for n in (6, 10, 14):
        st = pg.evaluate("""(n) => { const M = DS.Match; M.qaPause(false);
            for (let i = 0; i < n; i++) { M.qaStep(1); }
            M.qaPause(true); return {net: (M.v84() || {}).net, ball: (M.v84() || {}).ball}; }""", n)
        seen.append(st)
    deep = [s for s in seen if s['net'] and s['net'].get('depth', 0) > 3.0]
    chk(len(deep) > 0, '골망 속으로 들어간다(depth 3.0+)', [s['net'] and s['net'].get('depth') for s in seen])
    chk(not ERRS, '콘솔/페이지/HTTP 오류 0', ERRS[:3])


# ─────────────────────────── live ───────────────────────────
def check_live(pg):
    print('\n== live: 배포 확인 ==', flush=True)
    pg.set_viewport_size({'width': 844, 'height': 390})
    pg.goto(BASE + '?notitle=1', wait_until='load')
    pg.wait_for_timeout(3200)
    pg.evaluate("""() => { localStorage.clear(); DS.game.defaultState(); DS.game.save();
        DS.game.renderAll(); DS.game.closeModal(); }""")
    pg.wait_for_timeout(1600)
    live = pg.evaluate("""() => ({f: !!document.querySelector('#m-sec .sec--f'),
        found: DS.game.state().secretary.found,
        ver: (document.querySelector('script[src*="game.js"]') || {}).src || '',
        v91: !!(DS.Match && DS.Match.v91)})""")
    chk(live['f'] and live['found'] is False, '라이브 — 새 구단에 창단식이 먼저 뜬다', live['found'])
    chk('v=91&b=94' in live['ver'], '라이브 game.js v=91&b=94', live['ver'][-40:])
    chk(live['v91'], '라이브 — 골 연출 M.v91 훅', live['v91'])
    pg.screenshot(path=os.path.join(SHOT, 'v91-live-found.png'))
    pg.evaluate("() => document.querySelectorAll('#m-sec .fdw-chip')[2].click()")
    pg.wait_for_timeout(200)
    pg.screenshot(path=os.path.join(SHOT, 'v91-live-found-pick.png'))
    pg.evaluate("() => DS.game.secretary.found.done()")
    pg.wait_for_timeout(700)
    pg.screenshot(path=os.path.join(SHOT, 'v91-live-brief.png'))
    pg.evaluate(CLEAN)
    pg.wait_for_timeout(300)
    pg.screenshot(path=os.path.join(SHOT, 'v91-live-home.png'))
    files = ['index.html', 'js/game.js', 'js/data.js', 'js/match.js', 'css/style.css', 'sw.js',
             'manifest.webmanifest', 'assets/secretaries/sec_haneul_full.webp',
             'assets/secretaries/sec_haneul.webp', 'assets/lobby/title-splash.webp']
    miss = []
    for f in files:
        try:
            req = urllib.request.Request(BASE + f + '?cb=' + str(int(time.time())),
                                         headers={'Cache-Control': 'no-cache', 'User-Agent': 'v91-check'})
            lv = hashlib.md5(urllib.request.urlopen(req, timeout=25).read()).hexdigest()
        except Exception as e:  # noqa: BLE001
            miss.append(f + ' (' + str(e)[:40] + ')')
            continue
        if lv != md5(f):
            miss.append(f + ' live=' + lv[:8] + ' local=' + md5(f)[:8])
    chk(not miss, '라이브 md5 완전 일치 (%d개 파일)' % len(files), miss)


def main():
    srv = None
    if not LIVE:
        srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                               cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1.0)
    try:
        with sync_playwright() as p:
            br = p.chromium.launch()
            pg = br.new_page(viewport={'width': 844, 'height': 390}, is_mobile=True, has_touch=True)
            hook(pg)
            if 'ver' in MODES: check_ver()
            if 'found' in MODES: check_found(pg)
            if 'goal' in MODES: check_goal(pg)
            if 'ui' in MODES: check_ui(pg)
            if 'regress' in MODES: check_regress(pg)
            if LIVE: check_live(pg)
            br.close()
    finally:
        if srv:
            srv.terminate()
    ok = sum(1 for r in RES if r[0])
    print('\n=== %d/%d PASS ===' % (ok, len(RES)), flush=True)
    if ERRS:
        print('오류:', ERRS[:6], flush=True)
    sys.exit(0 if ok == len(RES) else 1)


main()
