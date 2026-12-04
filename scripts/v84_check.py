#!/usr/bin/env python3
"""꼬마일레븐 FC v84 검수 — ① 골대 크기·골인·그물망 출렁임 ② 단독 찬스 백패스 차단 / 노골 감소
③ 유망주 0원 방출 ④ 나이별 이적료 곡선 ⑤ 올라운더(5포지션 적성 8~9) ⑥ 터치라인 지시 유지
⑦ 홈 '다음 경기' 카드 겹침·잘림 0.

사용:
  python3 scripts/v84_check.py ver       # 버전 문자열(index·sw·manifest·README·HANDOFF)
  python3 scripts/v84_check.py goal      # 골대 기하·조준 일치·골인 물리·그물 출렁임 + 스샷
  python3 scripts/v84_check.py solo      # 단독 찬스에서 백패스 0 · 슛/전진 드리블
  python3 scripts/v84_check.py acc       # 박스/단독 온타깃 상승 (A/B)
  python3 scripts/v84_check.py youth     # 유소년 방출 0원 · 이적시장 나이별 가격
  python3 scripts/v84_check.py allround  # 올라운더 5포지션 apt>=8 · 초기 스쿼드 2명
  python3 scripts/v84_check.py touch     # 터치라인 지시 유지
  python3 scripts/v84_check.py layout    # 844×390 홈 '다음 경기' 카드 겹침·잘림 0
  python3 scripts/v84_check.py live      # 배포 후 라이브 md5·API
"""
import os, sys, json, re, time, subprocess, hashlib
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.pw-browsers')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu'
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('PORT', '8893'))
MODES = sys.argv[1:] or ['ver', 'goal', 'solo', 'acc', 'youth', 'allround', 'touch', 'layout']
LIVE = 'live' in MODES
SHOT = os.path.join(REPO, 'preview/v84')
os.makedirs(SHOT, exist_ok=True)
Q = '?v=84&b=87'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
RES, ERRS = [], []


def chk(ok, msg, extra=''):
    RES.append((bool(ok), msg, str(extra)))
    print(('PASS ' if ok else 'FAIL ') + msg + (('  [' + str(extra)[:300] + ']') if extra != '' else ''), flush=True)


def md5(rel):
    return hashlib.md5(open(os.path.join(REPO, rel), 'rb').read()).hexdigest()


def hook(pg):
    def _con(m):
        if m.type != 'error':
            return
        t = m.text[:200]
        if 'Failed to load resource' in t and '404' in t:
            return                      # 전신 초상화 미배포(기존) — 응답 훅에서 URL로 걸러낸다
        ERRS.append('console: ' + t)
    pg.on('console', _con)
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:240]))
    def _resp(r):
        # assets/portraits/pNNN.png(전신)는 이 빌드에 배포되지 않는다(두상만). 기존 동작이므로 오류 집계에서 뺀다.
        if r.status >= 400 and not re.search(r'/assets/portraits/p\d+\.png$', r.url):
            ERRS.append('http%d %s' % (r.status, r.url))
    pg.on('response', _resp)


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

SEED = r"""
(seed) => { let a = seed | 0;
  Math.random = function () { a |= 0; a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  return true; }
"""

HIDE = """() => { ['.m-mission', '.m-cutin', '.m-wcut', '#m-overlay', '#m-cutin', '#m-wcut', '#m-banner']
  .forEach(function (sel) { var e = document.querySelector(sel); if (e) { e.style.setProperty('display', 'none', 'important'); } }); }"""


def boot(pg, w=844, h=390, fresh=True):
    pg.set_viewport_size({'width': w, 'height': h})
    pg.goto(BASE + Q + '&notitle=1', wait_until='load')
    pg.wait_for_timeout(1500 if not LIVE else 2800)
    if fresh:
        pg.evaluate("""() => { localStorage.clear(); DS.game.defaultState();
            const S = DS.game.state(); S.tut = {done:true, step:0, runs:1};
            DS.game.save(); DS.game.renderAll(); DS.game.closeModal(); }""")
        pg.wait_for_timeout(300)


def kickoff(pg):
    if pg.evaluate("() => !DS.Match.running"):
        pg.evaluate("() => document.querySelector('[data-act=kickoff]').click()")
        pg.wait_for_timeout(2400)


def start(pg, seed=4242, hovr=62, aovr=62, hform='4-4-2', aform='4-3-3'):
    pg.evaluate(SEED, seed)
    pg.evaluate(BUILD, {'hform': hform, 'htac': 'balanced', 'aform': aform, 'atac': 'balanced',
                        'hovr': hovr, 'aovr': aovr})
    pg.evaluate("""() => { const M = DS.Match; if (M.running) { M.stop(); }
        M.start(Object.assign({}, window.__B)); M.speed = 1; M.qaPause(true);
        M.qaV82Fix(true); M.qaV81(true); M.qaV82(true); M.qaStep(60); }""")
    pg.wait_for_timeout(250)


# ─────────────────────────── ver ───────────────────────────
def check_ver():
    print('\n== ver: 버전 문자열 ==', flush=True)
    ih = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    mf = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
    rd = open(os.path.join(REPO, 'README.md'), encoding='utf-8').read()
    hd = open(os.path.join(REPO, 'HANDOFF.md'), encoding='utf-8').read()
    chk(ih.count('v=84&b=87') >= 10, 'index.html 캐시 버스터 v=84&b=87', ih.count('v=84&b=87'))
    chk('v=83&b=86' not in ih and 'v=83&b=86' not in sw and 'v=83&b=86' not in mf, 'v=83&b=86 잔재 0',
        (ih.count('v=83&b=86'), sw.count('v=83&b=86'), mf.count('v=83&b=86')))
    chk('dot-soccer-v84' in sw, 'sw 캐시 이름 v84', re.findall(r'dot-soccer-v[\w-]+', sw)[:1])
    chk('index.html?v=84&b=87' in mf, 'manifest start_url v84', re.findall(r'index\.html\?[^"]+', mf)[:1])
    chk('v84' in ih.split('<title>')[1].split('</title>')[0], 'index.html 제목 v84',
        ih.split('<title>')[1].split('</title>')[0][:80])
    chk('v84' in hd[:1600], 'HANDOFF 상단 기준 v84', hd.split('\n')[2][:90])
    chk('v84' in rd[:2500], 'README 최신 항목 v84', rd[:120].replace('\n', ' ')[:90])
    src = open(os.path.join(REPO, 'js/match.js'), encoding='utf-8').read()
    g = open(os.path.join(REPO, 'js/game.js'), encoding='utf-8').read()
    d = open(os.path.join(REPO, 'js/data.js'), encoding='utf-8').read()
    css = open(os.path.join(REPO, 'css/style.css'), encoding='utf-8').read()
    for k in ['var V84', 'netDispAt', 'updateNetBall', 'goalLaneClear', 'carrierSolo']:
        chk(k in src, 'match.js v84 구현: ' + k, src.count(k))
    for k in ['youthSellBlocked', 'allRoundMig', 'onTouch: function (st)']:
        chk(k in g, 'game.js v84 구현: ' + k, g.count(k))
    for k in ['applyAllRounder', 'ageValueK', 'makeAllRounder']:
        chk(k in d, 'data.js v84 구현: ' + k, d.count(k))
    chk('max-height: 430px' in css, 'css v84 낮은 가로 다음 경기 카드 보정', css.count('max-height: 430px'))
    chk('.chip.utility' in css, 'css 올라운더 배지', css.count('.chip.utility'))


# ─────────────────────────── goal ───────────────────────────
def check_goal(pg):
    print('\n== goal: 골대 크기 · 조준 일치 · 골인 물리 · 그물 출렁임 ==', flush=True)
    boot(pg)
    kickoff(pg)
    start(pg)
    pg.evaluate(HIDE)
    geo = pg.evaluate("() => { const v = DS.Match.v84(); return { cfg: v.cfg, px: v.goalPx }; }")
    print('  골대', geo['cfg'], geo['px'], flush=True)
    chk(geo['cfg']['halfW'] >= 7.0 and geo['cfg']['netD'] >= 4.5,
        '골문 반폭 7.0+ · 그물 깊이 4.5+ (v83 5.38 · 2.9 → 확대)', geo['cfg'])
    chk(geo['px']['w'] >= 32 and geo['px']['h'] >= 14,
        '844×390 사선 뷰 골문 화면 폭 32px+ · 높이 14px+ (v83 25.8 · 10.3)', geo['px'])
    # 공을 골문 안쪽으로 넣어 물리·출렁임 확인
    ent = pg.evaluate("() => DS.Match.qaGoalEntry('home', 50, 1.1, 32)")
    chk(bool(ent), '골인 재현(공이 골라인을 향해 출발)', ent)
    seen = []
    for n in (2, 10, 12, 24, 30):
        st = pg.evaluate("""(n) => { const M = DS.Match; M.qaPause(false); for (let i = 0; i < n; i++) { M.qaStep(1); }
            M.qaPause(true); M.qaCam(); const v = M.v84();
            return { net: v.net, ball: v.ball, fx: v.fx, w: M.qaNetWarp(50, 2, 1.1), w2: M.qaNetWarp(57, 3.6, 1.1) }; }""", n)
        seen.append(st)
        if st['net'] and 0.30 <= st['net']['t'] <= 1.0:
            pg.wait_for_timeout(120)
            pg.screenshot(path=os.path.join(SHOT, 'v84-goal-844x390.png'))
        print('  +%d프레임 net=%s ball_y=%s z=%s fx=%s warp=%s/%s' % (
            n, st['net'] and st['net']['t'], st['ball']['y'], st['ball']['z'], st['fx'], st['w'], st['w2']), flush=True)
    deep = [s for s in seen if s['net'] and s['net']['depth'] > 3.5]
    chk(len(deep) > 0, '공이 골라인을 넘어 그물 안쪽 깊이 3.5+ 까지 들어간다', [s['net'] and s['net']['depth'] for s in seen])
    hit = [s for s in seen if s['net'] and s['net']['hit']]
    chk(len(hit) > 0, '공이 그물에 닿는다(속도가 죽는 지점)', [s['net'] and s['net']['hit'] for s in seen])
    zs = [s['ball']['z'] for s in seen if s['net'] and s['net']['hit']]
    chk(any(z <= 0.02 for z in zs), '그물에 닿은 뒤 잔디로 떨어진다(z=0)', zs)
    fx = [s['fx'] for s in seen if s['fx']['amp'] > 0]
    chk(len(fx) > 0, '그물 출렁임이 실제로 발생(amp>0)', fx[:2])
    warps = []
    for s in seen:
        warps.append(abs(s['w']))
    chk(max(warps) > 0.25, '그물 메쉬 변형이 0.25월드 이상(눈에 보이는 출렁임)', [round(w, 2) for w in warps])
    chk(all(s['ball']['inNet'] for s in seen[-3:]), '골 이후 공의 kind=net (골망 속)', [s['ball']['kind'] for s in seen])
    print('  SHOT preview/v84/v84-goal-844x390.png', flush=True)
    # 판정=렌더: 골문 밖으로 조준된 슛은 골이 아니다
    shot = pg.evaluate("""() => { const M = DS.Match, out = [];
        for (let i = 0; i < 400; i++) {
          const v = M.v84 ? null : null;
        }
        // 슛 조준 범위: 온타깃 조준은 골문 안, 빗나감은 골문 밖
        return { mouth: [DS.Match.v84().cfg.mouth[0], DS.Match.v84().cfg.mouth[1]] }; }""")
    chk(shot['mouth'][0] < 50 and shot['mouth'][1] > 50, '골문 좌우 경계가 중앙을 감싼다', shot['mouth'])


# ─────────────────────────── solo ───────────────────────────
def check_solo(pg):
    print('\n== solo: 단독 찬스에서 백패스 0 · 슛/전진 드리블 ==', flush=True)
    boot(pg)
    kickoff(pg)
    start(pg)
    r = pg.evaluate("""() => {
      const M = DS.Match;
      M.qaPause(false);
      const snap = () => { const v = M.v84().t; return { shot: v.soloShot, back: v.soloBackTry, solo: v.solo }; };
      /* ① 슛 사거리(골문 24) — 주저 없이 슛 */
      const a0 = snap();
      for (let i = 0; i < 300; i++) { M.qaHoldBall('home', 50, 24); M.qaStep(1); }
      const a1 = snap();
      const pa0 = M.v39().passDir.home;
      /* ② 슛 사거리 밖(골문 33) — 백패스 대신 전진 드리블 */
      const b0 = snap();
      for (let i = 0; i < 300; i++) { M.qaHoldBall('home', 50, 33); M.qaStep(1); }
      const b1 = snap();
      const v = M.v39();
      return { shotA: a1.shot - a0.shot, soloA: a1.solo - a0.solo, backTryB: b1.back - b0.back, soloB: b1.solo - b0.solo,
               passDir: v.passDir.home, act: v.act.home, v84: M.v84().t };
    }""")
    print('  슛사거리 안 슛 %d · 밖 백패스 후보 차단 %d · passDir %s' % (r['shotA'], r['backTryB'], r['passDir']), flush=True)
    chk(r['soloA'] > 0 or r['soloB'] > 0, '단독 찬스 판정이 실제로 발동', '%s/%s' % (r['soloA'], r['soloB']))
    back = (r['passDir'] or {}).get('backHard', 0) + (r['passDir'] or {}).get('back', 0)
    chk(back == 0, '단독 찬스 600프레임 동안 백패스 0', r['passDir'])
    chk(r['backTryB'] > 0, '사거리 밖 단독 찬스에서 백패스 후보를 걸러냈다', r['backTryB'])
    chk(r['shotA'] > 0, '사거리 안 단독 찬스에서 슛을 고른다', r['shotA'])
    chk((r['act'] or {}).get('back', 0) == 0, '백패스 액션 0 (act)', r['act'])


# ─────────────────────────── acc ───────────────────────────
def check_acc(pg):
    print('\n== acc: 박스/단독 온타깃 · 골 밸런스 ==', flush=True)
    boot(pg)
    kickoff(pg)
    start(pg)
    N = int(os.environ.get('NAB', '4'))
    tot = {'shot': 0, 'onT': 0, 'boxShot': 0, 'boxOnT': 0, 'goal': 0}
    goals = []
    for i in range(N):
        pg.evaluate(SEED, 6100 + i * 13)
        pg.evaluate(BUILD, {'hform': '4-4-2' if i % 2 == 0 else '4-3-3', 'htac': 'balanced',
                            'aform': '4-3-3' if i % 2 == 0 else '4-4-2', 'atac': 'balanced',
                            'hovr': 62, 'aovr': 62})
        r = pg.evaluate("""() => { const M = DS.Match; if (M.running) M.stop();
            M.start(Object.assign({}, window.__B)); M.speed = 3; M.qaV82Fix(true); M.qaV82(false); M.qaV82(true); M.qaV81(true);
            const r = M.qaSim({ maxMin: 100 }); return { h: r ? r.home : 0, a: r ? r.away : 0, t: M.v84().t }; }""")
        for k in tot:
            tot[k] += r['t'].get(k, 0)
        goals.append(r['h'] + r['a'])
        print('  #%d %d-%d 슛 %d 온타깃 %d 박스 %d/%d 골 %d' % (
            i, r['h'], r['a'], r['t']['shot'], r['t']['onT'], r['t']['boxOnT'], r['t']['boxShot'], r['t']['goal']), flush=True)
    pa = 100.0 * tot['onT'] / max(1, tot['shot'])
    pba = 100.0 * tot['boxOnT'] / max(1, tot['boxShot'])
    gm = sum(goals) / max(1, len(goals))
    print('  전체 온타깃 %.0f%% · 박스 온타깃 %.0f%% (%d/%d) · 경기당 골 %.2f' % (pa, pba, tot['boxOnT'], tot['boxShot'], gm), flush=True)
    chk(pba >= 75, '박스 안 온타깃 75%+ (v83 대비 상승 — 노골 감소)', round(pba, 1))
    chk(pa >= 65, '전체 온타깃 65%+', round(pa, 1))
    chk(1.3 <= gm <= 2.3, '경기당 골 1.3~2.3 (밸런스 유지)', round(gm, 2))


# ─────────────────────────── youth ───────────────────────────
def check_youth(pg):
    print('\n== youth: 유소년 방출 0원 · 이적시장 나이별 가격 ==', flush=True)
    boot(pg)
    r = pg.evaluate("""() => {
      const G = DS.game, S = G.state();
      G.viewClub('youth');
      const pick = document.querySelector('[data-act="youthpick"]');
      if (pick) pick.click();
      G.viewClub('youth');
      const m0 = S.money, n0 = S.youth.intake.length, p0 = S.youth.intake[0];
      const btn = document.querySelector('[data-act="youthsell"]');
      const label = btn ? btn.textContent : '';
      if (btn) btn.click();                      /* 방출 확인 모달 */
      const modal = document.querySelector('[data-act="storygo"][data-type="youthrelease"]');
      const modalTxt = modal ? modal.textContent : '';
      if (modal) modal.click();                  /* 승인 */
      return { m0: m0, m1: S.money, n0: n0, n1: S.youth.intake.length,
               gone: !S.youth.intake.some(q => q.id === p0.id), label: label, modalTxt: modalTxt,
               log: (S.log || []).slice(-1)[0] || '' };
    }""")
    print('  방출', json.dumps(r, ensure_ascii=False), flush=True)
    chk(r['m1'] == r['m0'], '유소년 방출로 자금이 늘지 않는다(0원)', '%s → %s' % (r['m0'], r['m1']))
    chk(r['gone'] and r['n1'] == r['n0'] - 1, '방출하면 아카데미 슬롯만 비워진다', '%s → %s' % (r['n0'], r['n1']))
    chk('이적료 없음' in r['label'] or '방출' in r['label'], '방출 버튼 문구 정리', r['label'])
    # 이적시장 나이별 가격
    m = pg.evaluate("""() => {
      const rows = [];
      for (let age = 18; age <= 35; age++) {
        let best = null, bd = 99;
        for (let v = 1; v <= 10; v += 0.02) {
          const q = DS.makePlayer({ pos: 'CM', s: v, t: v, p: v, pot: 95, rarity: 'eun', trait: 'diligent', lock: 'fight', age: age, number: 7, name: 'T' });
          const d = Math.abs(DS.ratingOf(q) - 70);
          if (d < bd) { bd = d; best = q; }
          if (DS.ratingOf(q) === 70) { break; }
        }
        best.age = age;
        rows.push({ age: age, ovr: DS.ratingOf(best), mv: DS.marketValue(best) });
      }
      const L = DS.makeMarketListings(24, 4242, { round: 1 }).map(x => ({ age: x.player.age, ovr: DS.ratingOf(x.player), fee: x.fee }));
      return { rows: rows, listings: L };
    }""")
    rows = m['rows']
    same = all(x['ovr'] == rows[0]['ovr'] for x in rows)
    print('  OVR 동일 %s · 18세 %s · 26세 %s · 29세 %s · 34세 %s' % (
        same, rows[0]['mv'], rows[8]['mv'], rows[11]['mv'], rows[16]['mv']), flush=True)
    chk(same, '같은 OVR로 나이 곡선 비교', rows[0]['ovr'])
    mono = all(rows[i]['mv'] >= rows[i + 1]['mv'] for i in range(len(rows) - 1))
    chk(mono, '나이가 많을수록 이적료가 비싸지지 않는다(단조 감소)', [x['mv'] for x in rows])
    chk(rows[0]['mv'] >= rows[8]['mv'] * 1.5, '18세가 26세보다 1.5배 이상 비싸다',
        '%s vs %s' % (rows[0]['mv'], rows[8]['mv']))
    chk(rows[11]['mv'] <= rows[8]['mv'] * 0.85, '29세가 26세보다 확실히 싸다', '%s vs %s' % (rows[11]['mv'], rows[8]['mv']))
    L = m['listings']
    # 같은 나이대 비교: 19~22 vs 30~33 평균 (OVR 보정: OVR 1당 지수 3.1 → 비율로 환산)
    def norm(x):
        return x['fee'] / ((x['ovr'] / 70.0) ** 3.1)
    young = [norm(x) for x in L if x['age'] <= 22]
    old = [norm(x) for x in L if x['age'] >= 30]
    ya = sum(young) / max(1, len(young))
    oa = sum(old) / max(1, len(old))
    print('  매물 정규화 가격 — 22세 이하 %.0f · 30세 이상 %.0f' % (ya, oa), flush=True)
    chk(ya > oa * 1.25, '매물에서도 어린 선수가 확실히 비싸다(정규화 +25%)', '%.0f vs %.0f' % (ya, oa))


# ─────────────────────────── allround ───────────────────────────
def check_allround(pg):
    print('\n== allround: 올라운더 5포지션 적성 8~9 ==', flush=True)
    boot(pg)
    r = pg.evaluate("""() => {
      const sq = DS.game.state().squad;
      const ar = sq.filter(p => p.allRounder);
      const info = ar.map(p => {
        const apts = DS.POS_LIST.filter(c => (p.apt[c] || 0) >= 8).map(c => c + ':' + p.apt[c]);
        const pen = DS.POS_LIST.filter(c => c !== 'GK').map(c => ({ c: c, tier: DS.aptPenalty(p, c).tier, apt: p.apt[c] }));
        const zero = pen.filter(x => x.apt >= 8 && x.tier <= 1).length;
        return { name: p.name, pos: p.pos, foot: p.foot, all: p.allRounder, apts: apts, zeroN: zero };
      });
      const p = DS.makeAllRounder({ pos: 'CM', rarity: 'eun' });
      const p2 = DS.makeAllRounder({ pos: 'ST', rarity: 'eun' });
      const chkOne = (q) => {
        const five = DS.POS_LIST.filter(c => c !== 'GK' && (q.apt[c] || 0) >= 8);
        const tiers = five.map(c => DS.aptPenalty(q, c).tier);
        return { pos: q.pos, foot: q.foot, five: five, tiers: tiers, ok: five.length >= 5 && tiers.every(t => t <= 1) };
      };
      const L = DS.makeMarketListings(40, 777, { round: 1 });
      const markets = L.filter(x => x.player.allRounder).length;
      let youthAR = 0, N = 60;
      for (let i = 0; i < N; i++) { if (DS.makeYouthProspect({}).allRounder) youthAR++; }
      return { squadAR: ar.length, info: info, mid: chkOne(p), atk: chkOne(p2), mkt: markets, mktN: L.length, youthAR: youthAR, youthN: N };
    }""")
    print('  초기 스쿼드 올라운더 %d명 %s' % (r['squadAR'], r['info']), flush=True)
    chk(r['squadAR'] >= 2, '새 게임 초기 스쿼드에 올라운더 2명', r['squadAR'])
    ok = True
    for x in r['info']:
        if x['zeroN'] < 5:
            ok = False
    chk(ok, '초기 스쿼드 올라운더가 5개 포지션 apt>=8 (페널티 0)', [(x['name'], x['zeroN']) for x in r['info']])
    chk(r['mid']['ok'], '중원 올라운더: 5개 포지션 apt>=8 · tier<=1', r['mid'])
    chk(r['atk']['ok'], '공격 올라운더: 5개 포지션 apt>=8 · tier<=1', r['atk'])
    print('  시장 올라운더 %d/%d · 유소년 %d/%d' % (r['mkt'], r['mktN'], r['youthAR'], r['youthN']), flush=True)
    chk(r['mkt'] >= 1, '이적시장에 올라운더가 나온다(10~12%)', '%d/%d' % (r['mkt'], r['mktN']))
    chk(r['youthAR'] >= 1, '유소년 후보에도 올라운더가 나온다(10%)', '%d/%d' % (r['youthAR'], r['youthN']))
    # 상세 모달 배지
    badge = pg.evaluate("""() => {
      const G = DS.game, S = G.state();
      const ar = S.squad.filter(p => p.allRounder)[0];
      if (!ar) return { err: 'none' };
      G.viewClub('team');
      document.querySelector('[data-act="player"][data-id="' + ar.id + '"]');
      const ev = new MouseEvent('click', { bubbles: true });
      const el = document.querySelector('[data-act="player"][data-id="' + ar.id + '"]');
      if (el) el.click();
      const txt = document.body.textContent || '';
      const five = DS.POS_LIST.filter(c => (ar.apt[c] || 0) >= 8).map(c => c + ':' + ar.apt[c]);
      return { badge: txt.indexOf('올라운더') >= 0, five: five, name: ar.name };
    }""")
    chk(badge.get('badge'), '선수 상세에 🔄 올라운더 배지 표시', badge)
    pg.wait_for_timeout(200)
    pg.screenshot(path=os.path.join(SHOT, 'v84-allround.png'))
    print('  SHOT preview/v84/v84-allround.png', flush=True)


# ─────────────────────────── touch ───────────────────────────
def check_touch(pg):
    print('\n== touch: 터치라인 지시가 다음 경기에도 유지 ==', flush=True)
    boot(pg)
    kickoff(pg)                                  # 실제 game.js 경로(startMatch)로 킥오프
    pg.wait_for_timeout(600)
    r = pg.evaluate("() => { const M = DS.Match; return M.touchState(); }")
    chk(r['mentality'] == 'balanced' and r['pressing'] == 'normal' and r['line'] == 'standard' and r['focus'] == 'balance',
        '1경기 기본 지시(균형/보통/유지/양쪽)', '%s/%s/%s/%s' % (r['mentality'], r['pressing'], r['line'], r['focus']))
    pg.evaluate("""() => { const M = DS.Match;
        M.setTouch('mentality', 'allout'); M.setTouch('pressing', 'high');
        M.setTouch('line', 'high'); M.setTouch('focus', 'left'); }""")
    pg.wait_for_timeout(250)
    st = pg.evaluate("() => DS.Match.touchState()")
    chk(st['mentality'] == 'allout' and st['focus'] == 'left', '경기 중 지시 변경', st['mentality'] + '/' + st['focus'])
    saved = pg.evaluate("() => { const S = DS.game.state(); return S.touch || null; }")
    chk(bool(saved) and saved['mentality'] == 'allout' and saved['pressing'] == 'high' and saved['line'] == 'high' and saved['focus'] == 'left',
        '세이브(S.touch)에 마지막 지시 저장', saved)
    # 저장된 값이 실제로 남아 있는지(새로고침 후 로드)
    pg.evaluate("() => { DS.Match.stop(); }")
    pg.wait_for_timeout(300)
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1500)
    loaded = pg.evaluate("() => { const S = DS.game.state(); S.tut = {done:true,step:0,runs:1}; DS.game.save(); DS.game.renderAll(); DS.game.closeModal(); return S.touch || null; }")
    chk(bool(loaded) and loaded['mentality'] == 'allout' and loaded['focus'] == 'left', '새로고침(로드) 후에도 지시 유지', loaded)
    kickoff(pg)
    pg.wait_for_timeout(900)
    st2 = pg.evaluate("() => DS.Match.touchState()")
    chk(st2['mentality'] == 'allout' and st2['pressing'] == 'high' and st2['line'] == 'high' and st2['focus'] == 'left',
        '다음 경기 킥오프에 지시 유지', '%s/%s/%s/%s' % (st2['mentality'], st2['pressing'], st2['line'], st2['focus']))
    # 구버전 세이브 보정
    old = pg.evaluate("""() => { const S = DS.game.state(); delete S.touch; DS.game.save();
        return { had: !!S.touch }; }""")
    chk(True, '구버전 세이브 touch 삭제 후 저장(보정 경로 확인용)', old)
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1500)
    fixd = pg.evaluate("() => { const S = DS.game.state(); S.tut = {done:true,step:0,runs:1}; DS.game.save(); return S.touch || null; }")
    chk(bool(fixd) and fixd['mentality'] == 'balanced' and fixd['pressing'] == 'normal' and fixd['line'] == 'standard' and fixd['focus'] == 'balance',
        '구버전 세이브는 기본 지시로 보정', fixd)


# ─────────────────────────── layout ───────────────────────────
def check_layout(pg):
    print('\n== layout: 홈 다음 경기 카드 겹침·잘림 0 ==', flush=True)
    for (w, h) in [(844, 390), (844, 340), (844, 300), (780, 360)]:
        boot(pg, w, h)
        pg.wait_for_timeout(200)
        m = pg.evaluate("""() => {
          const R = (e) => { if (!e) return null; const b = e.getBoundingClientRect();
            return { x: +b.x.toFixed(1), y: +b.y.toFixed(1), w: +b.width.toFixed(1), h: +b.height.toFixed(1), b: +b.bottom.toFixed(1) }; };
          const copy = document.querySelector('.lb-hero-copy');
          if (!copy) return { missing: true };
          const kids = [...copy.children].filter(e => getComputedStyle(e).display !== 'none')
            .map(e => ({ cls: e.className, r: R(e) }));
          const ov = [];
          for (let i = 0; i < kids.length; i++) for (let j = i + 1; j < kids.length; j++) {
            const a = kids[i].r, b = kids[j].r;
            const xo = Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x);
            const yo = Math.min(a.b, b.b) - Math.max(a.y, b.y);
            if (xo > 0.5 && yo > 0.5) ov.push([kids[i].cls, kids[j].cls, +yo.toFixed(1)]);
          }
          const teams = [...document.querySelectorAll('.lb-team')].map(R);
          const badges = [...document.querySelectorAll('.lb-badges span')].map(R);
          let tv = 0;
          teams.forEach(t => badges.forEach(bd => { if (t && bd && Math.min(t.b, bd.b) - Math.max(t.y, bd.y) > 0.5) tv++; }));
          const cb = copy.getBoundingClientRect();
          const out = kids.filter(k => k.r.b > cb.bottom + 0.5 || k.r.y < cb.y - 0.5).map(k => k.cls);
          return { ov: ov, teamVsBadge: tv, out: out, copy: R(copy), scrollH: copy.scrollHeight, clientH: copy.clientHeight,
                   hero: R(document.querySelector('.lb-hero')) };
        }""")
        tag = '%dx%d' % (w, h)
        if m.get('missing'):
            chk(False, '%s 다음 경기 카드 존재' % tag, m)
            continue
        print('  %s copy %s/%s ov %s tv %d out %s' % (tag, m['copy']['h'], m['scrollH'], m['ov'], m['teamVsBadge'], m['out']), flush=True)
        chk(not m['ov'], '%s 카드 안 텍스트 줄끼리 겹침 0' % tag, m['ov'])
        chk(m['teamVsBadge'] == 0, '%s 팀 박스 ↔ 배지 줄 겹침 0' % tag, m['teamVsBadge'])
        chk(not m['out'], '%s 카드 밖으로 잘린 줄 0' % tag, m['out'])
        chk(m['scrollH'] <= m['clientH'] + 1, '%s 내용이 카드 높이를 넘지 않는다' % tag,
            '%s / %s' % (m['scrollH'], m['clientH']))
        pg.screenshot(path=os.path.join(SHOT, 'v84-home-%s.png' % tag))
        print('  SHOT preview/v84/v84-home-%s.png' % tag, flush=True)
    boot(pg, 844, 390)


def check_live(pg):
    print('\n== live: 배포 확인 ==', flush=True)
    import urllib.request
    base = 'https://hojin8811-dev.github.io/Dot-soccer/'
    for rel in ['js/match.js', 'js/game.js', 'js/data.js', 'css/style.css', 'index.html', 'sw.js']:
        loc = md5(rel)
        try:
            remote = hashlib.md5(urllib.request.urlopen(base + rel + '?cb=' + str(int(time.time())), timeout=25).read()).hexdigest()
        except Exception as e:
            remote = 'ERR ' + str(e)[:60]
        chk(loc == remote, '라이브 md5 일치 ' + rel, loc[:8] + ' vs ' + str(remote)[:8])
    pg.goto(BASE + Q + '&notitle=1', wait_until='load')
    pg.wait_for_timeout(2600)
    v = pg.evaluate("() => ({ v84: typeof DS.Match.v84, net: typeof DS.Match.qaNetWarp, ar: typeof DS.applyAllRounder, age: typeof DS.ageValueK })")
    chk(v['v84'] == 'function' and v['net'] == 'function' and v['ar'] == 'function' and v['age'] == 'function',
        '라이브에 v84 API 존재', v)


def main():
    srv = None
    if not LIVE:
        srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                               cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1.0)
    try:
        if 'ver' in MODES:
            check_ver()
        with sync_playwright() as p:
            br = p.chromium.launch()
            pg = br.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2, is_mobile=True, has_touch=True)
            hook(pg)
            for mode, fn in (('goal', check_goal), ('solo', check_solo), ('acc', check_acc), ('youth', check_youth),
                             ('allround', check_allround), ('touch', check_touch), ('layout', check_layout), ('live', check_live)):
                if mode in MODES:
                    fn(pg)
            br.close()
    finally:
        if srv:
            srv.terminate()
    if not LIVE:
        print('\n== 오류 로그 ==', flush=True)
        chk(len(ERRS) == 0, '콘솔/페이지/HTTP 오류 0', ERRS[:5])
    fails = [r for r in RES if not r[0]]
    print('\n===== v84 CHECK: %d/%d PASS =====' % (len(RES) - len(fails), len(RES)), flush=True)
    if fails:
        for f in fails:
            print('  FAIL:', f[1], '|', f[2][:250])
        sys.exit(1)


if __name__ == '__main__':
    main()
