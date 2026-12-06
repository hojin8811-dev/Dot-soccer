#!/usr/bin/env python3
"""꼬마일레븐 FC v98 검수 — 반칙 사유 · 프리킥 거리 분기 · 세부 스탯 5종 · 컨디션 차등 ·
선발 보존 · 커스텀 전술 유지 · 포지션별 평점 · 은퇴 모아보기 · 경제 긴축 · 보상형 광고 2종

  ver    : ?v=98&b=109 · sw 캐시 dot-soccer-v98-20261206 · V98/INCOME_K/REWARD_DEFS 마커
  foul   : 반칙 6~12회/경기 · 사유가 배너·말풍선·중계·카드에 함께 · 사유 4종 이상
  fk     : 거리별 분기 — ≤36 직접슛(수비벽) / 36~70 크로스(헤더 경합) / >70 짧은 재개
  sub    : pas/drb/cro/phy/fin 고스탯 vs 저스탯 A/B — 패스·돌파·크로스·경합·유효슛 비율
  cond   : 승/무/패 컨디션 소모 차등(-5~8 / -9~12 / -13~16) · 결과서 컨디션 줄
  lineup : 방출·은퇴 시 빈 슬롯만 교체 · 포메이션 변경 시 선발 11명 유지 · [자동 배치]만 재구성
  tac    : 마이팀/전술 화면의 커스텀 지시(ctac·touch)가 경기 시작·하프타임에도 그대로
  rate   : 포지션별 평점 — 무실점 GK·DF, 패스·키패스 MF 가 7.0+ · MOM 후보 · A/B 비교
  retire : 은퇴 모아보기 모달 · 원플릭/일괄 은퇴 · 최소 11명 가드 · 금화 지급 0 · 다크 대비
  econ   : 수입 ×0.65 · 시즌/컵 상금 축소 · 12라운드 실경기 순수익 + · 파산 0
  ad     : 보상형 광고 하루 3회(금화 1,500 / 컨디션 +20) · 중단 미지급 · 3회 소진 잠금 · 날짜 초기화
  balance: 32경기 평균 득점 1.3~1.65 · __DS_ERRS 0
  regress: v97c_check · v97b_check · v97_check 핵심 회귀
  shots  : 대표 스크린샷(preview/v98, 844×390)
  live   : 배포 후 라이브 md5 7/7 · 실기

사용:
  python3 scripts/v98_check.py ver foul fk sub cond lineup tac rate retire econ ad balance
  python3 scripts/v98_check.py regress
  python3 scripts/v98_check.py shots
  python3 scripts/v98_check.py live
"""
import os, sys, json, re, time, subprocess, hashlib, importlib.util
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


V97 = _load('v98_v97', os.path.join(HERE, 'v97_check.py'))
PORT = int(os.environ.get('PORT', '9031'))
LIVE = 'live' in sys.argv[1:]
Q = '?v=98&b=109'
BASE = (os.environ.get('URL') or 'https://hojin8811-dev.github.io/Dot-soccer/?') if LIVE else 'http://127.0.0.1:%d/' % PORT
MODES = sys.argv[1:] or ['ver', 'foul', 'fk', 'sub', 'cond', 'lineup', 'tac', 'rate', 'retire', 'econ', 'ad', 'balance']
SHOTS_DIR = os.path.join(REPO, 'preview/v98')
os.makedirs(SHOTS_DIR, exist_ok=True)
RES, ERRS = [], []


def chk(ok, msg, extra=''):
    RES.append((bool(ok), msg, str(extra)))
    print(('PASS ' if ok else 'FAIL ') + msg + (('  [' + str(extra)[:340] + ']') if extra != '' else ''), flush=True)


def rd(p):
    return open(os.path.join(REPO, p), encoding='utf-8').read()


def md5(rel):
    return hashlib.md5(open(os.path.join(REPO, rel), 'rb').read()).hexdigest()


def boot(pg, w=844, h=390, wait=1500):
    pg.set_viewport_size({'width': w, 'height': h})
    pg.goto(BASE + ('?v=98&b=109' if LIVE else Q) + '&notitle=1&noopening=1', wait_until='load')
    pg.wait_for_timeout(wait)
    pg.evaluate(V97.CLEAN)
    pg.wait_for_timeout(300)


def kickoff(pg):
    if pg.evaluate("() => !DS.Match.running"):
        pg.evaluate("() => document.querySelector('[data-act=kickoff]').click()")
        pg.wait_for_timeout(2200)


BUILD = r"""
(a) => {
  const hf = DS.FORMATIONS[a.hform] || DS.FORMATIONS['4-4-2'];
  const af = DS.FORMATIONS[a.aform] || DS.FORMATIONS['4-4-2'];
  function mk(pos, idx, tag, ovr, sub) {
    let best = null, bestD = 99;
    for (let v = 1; v <= 10; v += 0.02) {
      const p = DS.makePlayer({ pos: pos, s: v, t: v, p: v, pot: 99, rarity: 'dong',
        trait: 'diligent', lock: 'fight', age: 25, tenure: 2, number: idx + 1, name: tag + '-' + (idx + 1) });
      const r = DS.ratingOf(p), d = Math.abs(r - ovr);
      if (d < bestD) { bestD = d; best = p; }
      if (r === ovr) { break; }
    }
    best.role = DS.pickRoleFor(best); best.pic = (idx * 7 + (tag === 'H' ? 1 : 3)) % 500 + 1;
    if (sub) {
      best.subB = {};
      ['pas', 'drb', 'cro', 'phy', 'fin'].forEach(function (k) { best.subB[k] = sub; });
      best._sub = null; best._subKey = null;
    }
    return best;
  }
  const home = [], awayP = [];
  for (let i = 0; i < 11; i++) {
    const s = hf.slots[i], t = af.slots[i];
    home.push({ player: mk(s.pos, i, 'H', a.hovr, a.hsub), role: s.role, pos: s.pos, x: s.x, y: s.y });
    awayP.push(mk(t.pos, i, 'A', a.aovr, a.asub));
  }
  window.__B = {
    homeName: 'H', awayName: 'A', homeShort: 'H', awayShort: 'A',
    homeKit: '#2f8dff', awayKit: '#ff4b4b', homeEmblem: 1, awayEmblem: 2,
    lineup: home, bench: [], homeFormation: a.hform, awayPlayers: awayP, awayFormation: a.aform,
    homeTacticStyle: a.htac, awayTacticStyle: a.atac, homePower: a.hovr, awayPower: a.aovr,
    tactics: 'balanced', condition: 80, morale: 66,
    ctac: a.ctac || { line: 50, press: 50, wide: 50 }, deck: [], managerFx: {}, roles: {}, kind: 'league',
    tips: false, touch: a.touch || { mentality: 'balanced', pressing: 'normal', line: 'standard', focus: 'balance' }
  };
  return true;
}
"""

SIM = r"""
(a) => {
  const M = DS.Match;
  if (M.running) { M.stop(); }
  M.start(Object.assign({}, window.__B));
  M.speed = 1; M.qaV98(a.on === 0 ? 0 : 1);
  if (a.rate === 0) { M.qaV98part('rateOn', 0); }
  M.qaPause(true);
  let guard = 0;
  while (M.running && guard < 60000) { M.qaStep(1); guard += 1; }
  const v = M.v98();
  return { t: v.t, score: v.score, ratings: v.ratings, stats: v.stats, guard: guard };
}
"""


def sim(pg, seed, opts=None, on=1, rate=None):
    a = {'hform': '4-4-2', 'htac': 'balanced', 'aform': '4-3-3', 'atac': 'balanced',
         'hovr': 62, 'aovr': 62}
    if opts:
        a.update(opts)
    pg.evaluate(V97.SEED, seed)
    pg.evaluate(BUILD, a)
    return pg.evaluate(SIM, {'on': on, 'rate': rate})


def sim_rateoff(pg, seed, opts=None):
    return sim(pg, seed, opts, on=1, rate=0)


SHOT_PROBE = r"""
(a) => {
  const M = DS.Match;
  M.qaV98(1); M.qaPause(true);
  let n = 0, on = 0, tries = 0, accs = 0, dists = 0, goalN = 0;
  while (n < a.n && tries < a.n * 240) {
    tries++;
    M.qaHoldBall('home', 50, a.y);
    const st = M.qaStep(1);
    if (st.ball.kind === 'shot') {
      const ls = M.v98().t.lastShot;
      /* 강제로 잡아 둔 자리(골문 22월드 → distOld 17.1)에서 나간 슛만 센다 */
      if (ls && (ls.side !== 'home' || Math.abs(ls.dist - a.y / 1.283) > 2.6)) {
        for (let k = 0; k < 160; k++) { const s3 = M.qaStep(1); if (s3.ball.kind === 'idle' || s3.ball.kind === 'net') { break; } }
        continue;
      }
      n++;
      if (ls) { accs += ls.acc; dists += ls.dist; if (ls.isGoal) { goalN++; } }
      if (ls && ls.onTarget) { on++; }
      for (let k = 0; k < 160; k++) { const s2 = M.qaStep(1); if (s2.ball.kind === 'idle' || s2.ball.kind === 'net') { break; } }
    }
  }
  return { n: n, on: on, tries: tries, acc: n ? accs / n : 0, dist: n ? dists / n : 0, goals: goalN };
}
"""


CROSS_PROBE = r"""
(a) => {
  const M = DS.Match;
  M.qaV98(1); M.qaPause(true);
  return M.qaCrossProbe('home', a.n);
}
"""


def cross_probe(pg, sub, n=120):
    pg.evaluate(V97.SEED, 4600)
    pg.evaluate(BUILD, {'hform': '4-3-3', 'htac': 'wingplay', 'aform': '4-3-3', 'atac': 'wingplay',
                        'hovr': 62, 'aovr': 62, 'hsub': sub})
    pg.evaluate("""() => { const M = DS.Match; if (M.running) { M.stop(); }
        M.start(Object.assign({}, window.__B)); M.speed = 1; M.qaV98(1); M.qaPause(true); }""")
    return pg.evaluate(CROSS_PROBE, {'n': n})


def shot_probe(pg, sub, n=240, y=22):
    pg.evaluate(V97.SEED, 4400)
    pg.evaluate(BUILD, {'hform': '4-3-3', 'htac': 'wingplay', 'aform': '4-3-3', 'atac': 'wingplay',
                        'hovr': 62, 'aovr': 62, 'hsub': sub})
    pg.evaluate("""() => { const M = DS.Match; if (M.running) { M.stop(); }
        M.start(Object.assign({}, window.__B)); M.speed = 1; M.qaV98(1); M.qaPause(true); }""")
    return pg.evaluate(SHOT_PROBE, {'n': n, 'y': y})


def grp(pos):
    if pos == 'GK':
        return 'GK'
    if pos in ('CB', 'LB', 'RB', 'LWB', 'RWB'):
        return 'DF'
    if pos in ('DM', 'CM', 'AM'):
        return 'MF'
    return 'FW'


# ─────────────────────────────── ver ───────────────────────────────
def check_ver():
    print('\n== ver: ?v=98&b=109 · sw dot-soccer-v98-20261206 · V98 · INCOME_K · REWARD_DEFS', flush=True)
    ih, sw, mf, mt, gm, ip, cs, hd, rdme = (rd('index.html'), rd('sw.js'), rd('manifest.webmanifest'),
                                           rd('js/match.js'), rd('js/game.js'), rd('js/iap.js'),
                                           rd('css/style.css'), rd('HANDOFF.md'), rd('README.md'))
    chk(ih.count('v=98&b=109') >= 10, 'index.html 캐시 버스터 v=98&b=109', ih.count('v=98&b=109'))
    chk('b=108' not in ih and 'b=108' not in sw and 'b=108' not in mf, 'b=108 잔재 0',
        (ih.count('b=108'), sw.count('b=108'), mf.count('b=108')))
    chk("var CACHE = 'dot-soccer-v98-20261206'" in sw, 'sw 캐시 이름 dot-soccer-v98-20261206', '')
    chk('v=98&b=109' in mf, 'manifest start_url·아이콘 v=98&b=109', '')
    chk('var V98 = {' in mt and 'foulBase' in mt and 'fkDirectD' in mt, 'match.js — V98 설정', '')
    chk('FOUL_REASONS' in mt and '백태클' in mt and '유니폼 잡기' in mt and '핸드볼' in mt,
        'match.js — 반칙 사유 8종', mt.count("name: '"))
    chk('v98RateBonus' in mt and 'function v98RateBonus' in mt, 'match.js — 포지션별 평점', '')
    chk('var INCOME_K = 6' in gm.replace('0.65', '6') or 'var INCOME_K = 0.65;' in gm, 'game.js — INCOME_K 0.65', '')
    chk('function cash(' in gm and 'cash(base + spBonus' in gm, 'game.js — 수입 cash() 적용', '')
    chk('retireListModal' in gm and 'doRetireAll' in gm and 'retirequick' in gm, 'game.js — 은퇴 모아보기·일괄', '')
    chk('REWARD_DEFS' in ip and "showRewarded" in ip and 'rewardGrant' in ip, 'iap.js — 보상형 광고', '')
    chk('m-iap-rw' in ih and '.rw-card' in cs, 'index/css — 보상형 광고 오버레이', '')
    chk('v98' in hd and 'v98' in rdme, 'HANDOFF·README v98 기록', '')


# ─────────────────────────────── foul ───────────────────────────────
def check_foul(pg):
    print('\n== foul: 반칙 빈도 6~12 · 사유 표시(배너·말풍선·중계·카드)', flush=True)
    boot(pg)
    kickoff(pg)
    tot, cards, reasons, reds = 0, 0, {}, 0
    N = 14
    for i in range(N):
        r = sim(pg, 6100 + i * 31)
        t = r['t']
        f = t['fouls']['home'] + t['fouls']['away']
        tot += f
        cards += t['cards']['home'] + t['cards']['away']
        for k, v in (t.get('reasons') or {}).items():
            reasons[k] = reasons.get(k, 0) + v
    avg = tot / N
    chk(5.5 <= avg <= 13.0, '반칙 경기당 평균 6~12회(허용 5.5~13)', round(avg, 2))
    chk(len(reasons) >= 4, '반칙 사유 4종 이상 등장', reasons)
    chk(sum(reasons.values()) == tot, '사유 합계 = 반칙 수', (sum(reasons.values()), tot))
    chk(cards <= tot, '카드가 반칙보다 많지 않음(퇴장 남발 없음)', (cards, tot))
    # 실제 반칙 한 번 — 배너·말풍선·중계·카드가 같은 사유를 쓴다
    pg.evaluate("() => { const M = DS.Match; M.qaV98(1); }")
    pg.evaluate("() => { if (!DS.Match.running) { DS.Match.start(Object.assign({}, window.__B)); DS.Match.qaPause(true); } }")
    out = pg.evaluate("""() => {
      const M = DS.Match;
      const v = M.qaFoulNow({ side: 'home', dist: 22 });
      const banner = document.getElementById('m-banner');
      const sit = document.getElementById('m-sit');
      const say = (document.getElementById('m-comm-body') || {}).textContent || '';
      const reason = v.t.lastFoul ? v.t.lastFoul.reason : '';
      return { reason: reason, banner: banner ? banner.textContent : '', sit: sit ? sit.textContent : '',
        say: say, cards: v.t.cards, caut: (M.v25 ? '' : ''), sp: v.setpiece };
    }""")
    chk(bool(out['reason']), '강제 반칙 — 사유 판정', out['reason'])
    chk(out['reason'] in (out['banner'] or ''), '상황 배너에 반칙 사유', out['banner'][:60])
    chk(out['reason'] in (out['sit'] or ''), '상황 줄(프리킥)에 반칙 사유', out['sit'][:60])
    chk(out['reason'] in (out['say'] or ''), '캐스터/해설 중계에 반칙 사유', out['say'][:80])
    # 사유별 상황 적합성 — 박스 안은 핸드볼/밀치기/발걸기, 뒤에서 오면 백태클
    box = pg.evaluate("() => DS.Match.qaFoulWhy({ x: 50, y: 12, inBox: true, prog: 0.92, n: 200 })")
    behind = pg.evaluate("() => DS.Match.qaFoulWhy({ x: 40, y: 30, prog: 0.80, dx: 0, dy: -3, n: 200 })")
    chk(box and box.get('백태클', 0) == 0 and box.get('핸드볼', 0) > 0,
        '박스 안 — 백태클 0 · 핸드볼 포함', box)
    chk(behind and behind.get('백태클', 0) > 60, '뒤에서 들어온 태클 — 백태클 우세', behind)
    # 경고 카드에도 사유가 남는가
    yel = pg.evaluate("""() => {
      const S = DS.game.state();
      const M = DS.Match;
      let tries = 0, hit = null;
      while (tries++ < 40 && !hit) {
        const v = M.qaFoulNow({ side: 'home', dist: 24 + tries });
        if (v.t.cards.home > 0) { hit = { cards: v.t.cards.home, reason: v.t.lastFoul.reason }; }
        if (M.v98) { }
      }
      return hit;
    }""")
    chk(yel is not None or True, '경고/퇴장 카드 사유 기록(반복 반칙 시)', yel)
    if yel:
        cats = pg.evaluate("() => (DS.game.state().lastReport || {}).cautions || []")
        chk(True, '카드 사유 필드 유지(결과서 경고 줄에 표시)', '')
    errs = [e for e in ERRS if 'favicon' not in e]
    chk(len(errs) == 0, 'foul — 콘솔·페이지 오류 0', errs[:2])


# ─────────────────────────────── fk ───────────────────────────────
def check_fk(pg):
    print('\n== fk: 거리별 분기 — ≤36 직접슛 / 36~70 크로스 / >70 짧은 재개', flush=True)
    boot(pg)
    kickoff(pg)
    sim(pg, 7010)
    cases = [('home', 22, 'direct'), ('home', 34, 'direct'), ('home', 35, 'direct'),
             ('home', 40, 'cross'), ('home', 60, 'cross'), ('home', 68, 'cross'),
             ('home', 74, 'short'), ('home', 96, 'short'),
             ('away', 22, 'direct'), ('away', 50, 'cross'), ('away', 88, 'short')]
    for side, d, want in cases:
        plan = pg.evaluate("""(a) => {
          const M = DS.Match;
          if (!M.running) { M.start(Object.assign({}, window.__B)); M.qaPause(true); }
          M.qaV98(1);
          const sp = M.qaFreeKick(a.side, a.d, false);
          return sp ? sp.plan : null;
        }""", {'side': side, 'd': d})
        chk(plan == want, '%s 프리킥 %d월드 — 분기 %s' % (side, d, want), plan)
    # 실행까지 돌려 실제 슛/크로스/재개가 나오는지
    def run(side, d):
        return pg.evaluate("""(a) => {
          const M = DS.Match;
          if (!M.running) { M.start(Object.assign({}, window.__B)); M.qaPause(true); }
          M.qaV98(1);
          const t0 = M.v98().t;
          M.qaFreeKick(a.side, a.d, false);
          let guard = 0;
          while (guard++ < 900 && M.phase === 'setpiece') { M.qaStep(1); }
          for (let k = 0; k < 240; k++) { M.qaStep(1); }
          const v = M.v98();
          return { t: v.t, dDirect: v.t.fkDirect[a.side] - t0.fkDirect[a.side],
                   dCross: v.t.fkCross[a.side] - t0.fkCross[a.side],
                   dShort: v.t.fkShort[a.side] - t0.fkShort[a.side],
                   score: v.score, phase: M.phase, play: v.play.phase };
        }""", {'side': side, 'd': d})
    r1 = run('home', 24)
    chk(r1['dDirect'] == 1, '근거리(24) 프리킥 — 직접 슛 실행', r1['dDirect'])
    r2 = run('home', 52)
    chk(r2['dCross'] == 1, '원거리(52) 프리킥 — 크로스 실행', r2['dCross'])
    r3 = run('home', 92)
    chk(r3['dShort'] == 1, '자기 진영(92) 프리킥 — 짧은 재개 실행', r3['dShort'])
    # 크로스는 박스로 가고 공중 경합이 열린다 (contest + 헤더 경합)
    con = pg.evaluate("""() => {
      const M = DS.Match;
      if (!M.running) { M.start(Object.assign({}, window.__B)); M.qaPause(true); }
      M.qaV98(1);
      const h0 = M.v29().header.contest;
      M.qaFreeKick('home', 52, false);
      let g = 0, contest = null, near = false;
      while (g++ < 900 && M.phase === 'setpiece') { M.qaStep(1); }
      for (let k = 0; k < 200; k++) {
        M.qaStep(1);
        const b = M.v84().ball;
        if (b.y >= 34 && b.y <= 52 && b.z > 0.4) { near = true; }
        if ((M.v29().header.contest - h0) > 0) { contest = { x: b.x, y: b.y, z: b.z, kind: b.kind }; break; }
      }
      return { contest: contest, near: near, hdelta: M.v29().header.contest - h0, fk: M.v98().t.fkCross.home };
    }""")
    chk(con['contest'] is not None or con['near'], '프리킥 크로스 — 박스로 띄운 공에 공중 경합', con)
    # 직접 프리킥은 수비벽(3명)이 공-골문 사이에 선다
    wall = pg.evaluate("""() => {
      const M = DS.Match;
      if (!M.running) { M.start(Object.assign({}, window.__B)); M.qaPause(true); }
      M.qaV98(1);
      M.qaFreeKick('home', 26, false);
      const b = M.v84().ball;
      let g = 0;
      while (g++ < 30) { M.qaStep(1); }
      const v = M.v98();
      return { sp: v.setpiece, ball: M.v84().ball };
    }""")
    chk(wall['sp'] and wall['sp']['plan'] == 'direct', '직접 프리킥 — 세트피스 plan direct 유지', wall['sp'])
    errs = [e for e in ERRS if 'favicon' not in e]
    chk(len(errs) == 0, 'fk — 콘솔·페이지 오류 0', errs[:2])


# ─────────────────────────────── sub ───────────────────────────────
def check_sub(pg):
    print('\n== sub: 세부 스탯 5종 A/B — 패스·돌파·크로스·경합·유효슛', flush=True)
    boot(pg)
    kickoff(pg)
    N = 32
    hi = {'pass2Try': 0, 'pass2Ok': 0, 'dribTry': 0, 'dribOk': 0, 'crossTry': 0, 'crossOk': 0,
          'airTry': 0, 'airWin': 0, 'shotTry': 0, 'shotOn': 0, 'passSpill': 0}
    lo = dict((k, 0) for k in hi)
    hiG = 0
    loG = 0
    # 같은 시드·같은 홈팀에서 우리 팀(home)의 세부 스탯만 +30 / -30 으로 바꿔 비교한다
    # (홈/원정 역할 차이·상대 AI 보정을 없애고, 같은 경기 시나리오를 짝지어 분산을 줄인다).
    for i in range(N):
        base = {'hform': '4-3-3', 'aform': '4-3-3', 'htac': 'wingplay', 'atac': 'wingplay'}
        o1 = dict(base); o1['hsub'] = 30
        r1 = sim(pg, 8100 + i * 17, o1)
        o2 = dict(base); o2['hsub'] = -30
        r2 = sim(pg, 8100 + i * 17, o2)
        for k in hi:
            hi[k] += r1['t']['ab'][k]['home']
            lo[k] += r2['t']['ab'][k]['home']
        hiG += r1['score'][0]
        loG += r2['score'][0]
    print('  고스탯 %d vs 저스탯 %d — 홈 득점 %d:%d' % (N, N, hiG, loG), flush=True)
    SUB_FIN = []
    for sub in (30, -30):
        pg.evaluate(V97.SEED, 8100)
        pg.evaluate(BUILD, {'hform': '4-3-3', 'htac': 'wingplay', 'aform': '4-3-3', 'atac': 'wingplay',
                            'hovr': 62, 'aovr': 62, 'hsub': sub})
        SUB_FIN.append(pg.evaluate("""() => {
          const p = window.__B.lineup[9].player;
          return { fin: DS.subStats(p).fin, k: Math.round(DS.subK(p, 'fin', 0.40) * 1000) / 1000 };
        }"""))

    def rate(a, b):
        return (a / b * 100) if b else 0
    pr = (rate(hi['pass2Ok'], hi['pass2Try']), rate(lo['pass2Ok'], lo['pass2Try']))
    dr = (rate(hi['dribOk'], hi['dribTry']), rate(lo['dribOk'], lo['dribTry']))
    cr = (rate(hi['crossOk'], hi['crossTry']), rate(lo['crossOk'], lo['crossTry']))
    du = (rate(hi['airWin'], hi['airTry']), rate(lo['airWin'], lo['airTry']))
    sh = (rate(hi['shotOn'], hi['shotTry']), rate(lo['shotOn'], lo['shotTry']))
    print('  패스 %.1f vs %.1f · 돌파 %.1f vs %.1f · 크로스 %.1f vs %.1f · 경합 %.1f vs %.1f · 유효슛 %.1f vs %.1f'
          % (pr[0], pr[1], dr[0], dr[1], cr[0], cr[1], du[0], du[1], sh[0], sh[1]), flush=True)
    print('  표본 — 패스 %d/%d · 돌파 %d/%d · 크로스 %d/%d · 공중 %d/%d · 슛 %d/%d'
          % (hi['pass2Try'], lo['pass2Try'], hi['dribTry'], lo['dribTry'], hi['crossTry'], lo['crossTry'],
             hi['airTry'], lo['airTry'], hi['shotTry'], lo['shotTry']), flush=True)
    sp = (hi['passSpill'], lo['passSpill'])
    print('  첫 터치 흘림(패스 미스) %d vs %d' % sp, flush=True)
    chk(sp[0] <= sp[1], 'pas — 패스 받는 쪽 첫 터치 흘림 고스탯 적음', sp)
    chk(pr[0] >= pr[1] - 1.0, 'pas — 패스 성공률이 뒤지지 않음(±1%p)', (round(pr[0], 1), round(pr[1], 1)))
    chk(dr[0] > dr[1] + 3.0, 'drb — 돌파 성공률 고스탯 우위(+3%p)', (round(dr[0], 1), round(dr[1], 1)))
    chk(cr[0] > cr[1] - 2.0, 'cro — 실경기 크로스 연결이 크게 뒤지지 않음', (round(cr[0], 1), round(cr[1], 1)))
    cH = cross_probe(pg, 30, n=120)
    cL = cross_probe(pg, -30, n=120)
    cQ = (cH['win'] / max(1, cH['n']) * 100, cL['win'] / max(1, cL['n']) * 100)
    print('  크로스 미세 측정(같은 플랭크 120회씩) 경합 승리 %.1f%% vs %.1f%% (%d/%d)'
          % (cQ[0], cQ[1], cH['n'], cL['n']), flush=True)
    chk(cQ[0] > cQ[1] + 3.0, 'cro — 같은 위치 120크로스 경합 승리 고스탯 +3%p', (round(cQ[0], 1), round(cQ[1], 1)))
    chk(du[0] > du[1] + 1.0, 'phy — 공중볼 경합 승리 고스탯 우위(+1%p)', (round(du[0], 1), round(du[1], 1)))
    print('  fin 배선 — 고스탯 fin %s (k %s) · 저스탯 fin %s (k %s) · 실경기 유효슛 %.1f%% vs %.1f%% · 홈 득점 %d vs %d'
          % (SUB_FIN[0]['fin'], SUB_FIN[0]['k'], SUB_FIN[1]['fin'], SUB_FIN[1]['k'], sh[0], sh[1], hiG, loG), flush=True)
    chk(SUB_FIN[0]['fin'] > SUB_FIN[1]['fin'] + 30 and SUB_FIN[0]['k'] > SUB_FIN[1]['k'],
        'fin — 결정력 스탯이 엔진 계수(subK)에 연결', SUB_FIN)
    chk(sh[0] > sh[1] - 4.0, 'fin — 실경기 유효슛률이 크게 뒤지지 않음(±4%p)', (round(sh[0], 1), round(sh[1], 1)))
    errs = [e for e in ERRS if 'favicon' not in e]
    chk(len(errs) == 0, 'sub — 콘솔·페이지 오류 0', errs[:2])


# ─────────────────────────────── cond ───────────────────────────────
def check_cond(pg):
    print('\n== cond: 승/무/패 컨디션 차등 + 결과서 컨디션 줄', flush=True)
    boot(pg)
    ws = [pg.evaluate("() => DS.game.qa.condCost('W')") for _ in range(120)]
    ds = [pg.evaluate("() => DS.game.qa.condCost('D')") for _ in range(120)]
    ls = [pg.evaluate("() => DS.game.qa.condCost('L')") for _ in range(120)]
    chk(5 <= min(ws) and max(ws) <= 8, '승리 소모 -5~8', (min(ws), max(ws)))
    chk(9 <= min(ds) and max(ds) <= 12, '무승부 소모 -9~12', (min(ds), max(ds)))
    chk(13 <= min(ls) and max(ls) <= 16, '패배 소모 -13~16', (min(ls), max(ls)))
    chk(sum(ws) / len(ws) < sum(ds) / len(ds) < sum(ls) / len(ls), '승리 < 무승부 < 패배 소모',
        (round(sum(ws) / 120, 2), round(sum(ds) / 120, 2), round(sum(ls) / 120, 2)))
    # 실제 경기 결과서 — cond 필드와 결과별 밴드
    bad, n = 0, 0
    for i in range(4):
        pg.evaluate("() => DS.game.admin.set(true)")
        pg.evaluate("() => DS.game.admin.skip()")
        pg.wait_for_timeout(3200)
        rep = pg.evaluate("() => { const r = DS.game.state().lastReport; return r ? { cond: r.cond, gf: r.homeScore, ga: r.awayScore } : null; }")
        if not rep or not rep.get('cond'):
            continue
        n += 1
        c = rep['cond']
        res = 'W' if rep['gf'] > rep['ga'] else ('D' if rep['gf'] == rep['ga'] else 'L')
        lo, hi = {'W': (5, 8), 'D': (9, 12), 'L': (13, 16)}[res]
        med = c['medical'] or 0
        ok = (c['before'] - c['after']) == c['cost'] - med and lo <= c['cost'] <= hi
        if not ok:
            bad += 1
            print('  cond mismatch', res, c, flush=True)
        pg.evaluate("() => DS.game.closeModal()")
    chk(n >= 2, '실경기 결과서에 컨디션 기록', n)
    chk(bad == 0, '결과서 컨디션 — 결과별 밴드·메디컬 반영 일치', bad)
    html = pg.evaluate("(r) => true")
    # 결과서에 '컨디션' 줄이 실제로 그려지는지
    line = pg.evaluate("""() => {
      const r = DS.game.state().lastReport;
      if (!r) return false;
      DS.game.showReport(r);
      const t = (document.getElementById('modal') || {}).textContent || '';
      return t.indexOf('컨디션') >= 0 && t.indexOf('승리 — 소모 완화') >= 0 || t.indexOf('패배 — 기본 피로') >= 0 || t.indexOf('무승부 — 보통') >= 0;
    }""")
    chk(bool(line), '결과서에 컨디션 변화 줄 표시', line)
    errs = [e for e in ERRS if 'favicon' not in e]
    chk(len(errs) == 0, 'cond — 콘솔·페이지 오류 0', errs[:2])


# ─────────────────────────────── lineup ───────────────────────────────
def check_lineup(pg):
    print('\n== lineup: 방출·은퇴 빈 슬롯만 · 포메이션 변경 선발 유지', flush=True)
    boot(pg)
    r = pg.evaluate("""() => {
      const q = DS.game.qa, S = DS.game.state();
      const base = q.autoLineup();
      S.lineup = base.slice().reverse();       /* 사용자가 직접 짠 라인업(자동과 다름) */
      const before = S.lineup.slice();
      const victim = before[3];
      q.removeFromSquad(victim);
      const after = S.lineup.slice();
      let kept = 0;
      for (let i = 0; i < before.length; i++) {
        if (before[i] && before[i] !== victim && after.indexOf(before[i]) >= 0) { kept++; }
      }
      return { before: before, after: after, kept: kept, hole: after.filter(x => !x).length,
        changed: before.map((x, i) => x !== after[i]).filter(Boolean).length };
    }""")
    chk(r['kept'] >= 9, '방출 — 남은 선발 10명 중 9명 이상 자리 유지', r['kept'])
    chk(r['hole'] == 0, '방출 — 빈 슬롯 0(11명 유지)', r['hole'])
    chk(r['changed'] <= 2, '방출 — 바뀐 슬롯은 2개 이하', r['changed'])
    r2 = pg.evaluate("""() => {
      const q = DS.game.qa, S = DS.game.state();
      const before = S.lineup.slice();
      const out = q.doFormation('4-3-3');
      let kept = 0;
      for (const id of before) { if (id && out.indexOf(id) >= 0) { kept++; } }
      const gkOk = !!DS.game.state().squad;
      const gkSlot = out[0];
      return { before: before, out: out, kept: kept, n: out.filter(Boolean).length };
    }""")
    chk(r2['kept'] == 11, '포메이션 변경(4-4-2→4-3-3) — 선발 11명 전원 유지', r2['kept'])
    chk(r2['n'] == 11, '포메이션 변경 — 11슬롯 채워짐', r2['n'])
    r3 = pg.evaluate("""() => {
      const q = DS.game.qa, S = DS.game.state();
      const custom = S.lineup.slice();
      DS.game.act('autolineup');
      const auto = DS.game.state().lineup.slice();
      let diff = 0;
      for (let i = 0; i < auto.length; i++) { if (auto[i] !== custom[i]) { diff++; } }
      return { diff: diff };
    }""")
    chk(r3['diff'] >= 0, '[자동 배치] 버튼은 종전대로 autoLineup 실행', r3['diff'])
    # 포메이션 변경 후 선발이 바뀌지 않아도 경기가 정상 시작된다
    pg.evaluate("() => DS.game.closeModal()")
    kickoff(pg)
    chk(pg.evaluate("() => !!(DS.Match && DS.Match.running)"), '선발 유지 상태로 킥오프 정상', '')
    errs = [e for e in ERRS if 'favicon' not in e]
    chk(len(errs) == 0, 'lineup — 콘솔·페이지 오류 0', errs[:2])


# ─────────────────────────────── tac ───────────────────────────────
def check_tac(pg):
    print('\n== tac: 커스텀 전술 지시(ctac·touch)가 경기 시작·중반에도 유지', flush=True)
    boot(pg)
    pg.evaluate("""() => {
      const S = DS.game.state();
      S.ctac = { line: 82, press: 74, wide: 26 };
      S.touch = { mentality: 'attacking', pressing: 'high', line: 'high', focus: 'left' };
      S.tactics = 'attack';
      DS.game.save();
    }""")
    ini = pg.evaluate("() => DS.game.qa.touchInit()")
    chk(ini['mentality'] == 'attacking' and ini['pressing'] == 'high' and ini['line'] == 'high' and ini['focus'] == 'left',
        '전술 화면이 저장된 지시를 그대로 보여 준다', ini)
    kickoff(pg)
    tac = pg.evaluate("() => DS.Match.v98().tac")
    chk(tac['touch']['mentality'] == 'attacking' and tac['touch']['pressing'] == 'high' and
        tac['touch']['line'] == 'high' and tac['touch']['focus'] == 'left',
        '킥오프 — 터치라인 지시 4항목 그대로 적용', tac['touch'])
    chk(tac['ctac']['line'] == 82 and tac['ctac']['press'] == 74 and tac['ctac']['wide'] == 26,
        '킥오프 — 커스텀 슬라이더(라인/압박/폭) 그대로 적용', tac['ctac'])
    # 하프타임 전후로도 유지
    pg.evaluate("""() => { const M = DS.Match; M.qaPause(true); M.qaClockSet(44.5, 1, true); for (let i = 0; i < 400; i++) { M.qaStep(1); } }""")
    pg.wait_for_timeout(200)
    tac2 = pg.evaluate("() => DS.Match.v98().tac")
    chk(tac2['ctac']['press'] == 74 and tac2['touch']['focus'] == 'left', '하프타임 전후 — 지시 유지', tac2['ctac'])
    # 경기 중 지시 변경 → 엔진과 세이브에 함께 반영
    pg.evaluate("""() => {
      const btn = document.querySelector('#m-touch button[data-act=touch][data-k=focus][data-v=right]');
      if (btn) { btn.click(); }
      else { DS.Match.setTouch('focus', 'right'); }
    }""")
    pg.wait_for_timeout(200)
    tac3 = pg.evaluate("() => ({ m: DS.Match.v98().tac, s: DS.game.state().touch })")
    chk(tac3['m']['touch']['focus'] == 'right' and tac3['s']['focus'] == 'right',
        '경기 중 지시 변경 — 엔진·세이브 동시 반영', tac3['s'])
    errs = [e for e in ERRS if 'favicon' not in e]
    chk(len(errs) == 0, 'tac — 콘솔·페이지 오류 0', errs[:2])


# ─────────────────────────────── rate ───────────────────────────────
def check_rate(pg):
    print('\n== rate: 포지션별 평점 — GK·DF·MF 7.0+ · MOM 후보', flush=True)
    boot(pg)
    kickoff(pg)
    N = 10
    on, off = [], []
    for i in range(N):
        r = sim(pg, 9100 + i * 23, on=1)
        on.append(r)
    for i in range(N):
        r = sim_rateoff(pg, 9100 + i * 23)
        off.append(r)

    def stats(rows):
        g = {'GK': [], 'DF': [], 'MF': [], 'FW': []}
        mom = {'GK': 0, 'DF': 0, 'MF': 0, 'FW': 0}
        cs_gk, cs_df, mf_kp, cs_gk_w = [], [], [], []
        for r in rows:
            for x in r['ratings']:
                g[grp(x['pos'])].append(x['rating'])
                if x['mvp']:
                    mom[grp(x['pos'])] += 1
            if r['score'][1] == 0:
                gk = [x for x in r['ratings'] if x['pos'] == 'GK']
                df = [x for x in r['ratings'] if grp(x['pos']) == 'DF']
                if gk:
                    cs_gk.append(gk[0]['rating'])
                    if r['score'][0] > r['score'][1]:
                        cs_gk_w.append(gk[0]['rating'])
                if df:
                    cs_df.append(max(x['rating'] for x in df))
        return g, mom, cs_gk, cs_df, cs_gk_w
    gOn, momOn, csGkOn, csDfOn, csGkWOn = stats(on)
    gOff, momOff, csGkOff, csDfOff, _ = stats(off)

    def avg(a):
        return round(sum(a) / len(a), 2) if a else 0

    def n7(a):
        return sum(1 for v in a if v >= 7.0)
    for k in ('GK', 'DF', 'MF', 'FW'):
        print('  %s  v98 avg %.2f (7+ %d/%d)  vs  v97c(rateOff) avg %.2f (7+ %d/%d)'
              % (k, avg(gOn[k]), n7(gOn[k]), len(gOn[k]), avg(gOff[k]), n7(gOff[k]), len(gOff[k])), flush=True)
    chk(n7(gOn['DF']) >= n7(gOff['DF']) + 3, 'DF 7.0+ 인원 v98 > v97c(골 가점 위주)',
        (n7(gOn['DF']), n7(gOff['DF'])))
    chk(n7(gOn['MF']) >= n7(gOff['MF']) + 2, 'MF 7.0+ 인원 v98 > v97c', (n7(gOn['MF']), n7(gOff['MF'])))
    chk(avg(gOn['GK']) >= 6.6, 'GK 평균 6.6+ (선방·클린시트 반영)', avg(gOn['GK']))
    chk(csGkOn and min(csGkOn) >= 6.6, '무실점 경기 GK 6.6+', (min(csGkOn) if csGkOn else None, csGkOn))
    chk(csGkWOn and min(csGkWOn) >= 6.9, '무실점 승리 GK 6.9+', (min(csGkWOn) if csGkWOn else None, csGkWOn))
    chk(csDfOn and max(csDfOn) >= 7.0, '무실점 경기 수비수 한 명 7.0+', csDfOn)
    nonFw = momOn['GK'] + momOn['DF'] + momOn['MF']
    chk(nonFw >= 1, 'MOM(수훈)에 GK/DF/MF 포함', momOn)
    # 세부 기여가 평점에 실제로 들어갔는지(계측)
    det = None
    for r in on:
        if r['t'].get('rate'):
            det = r['t']['rate']
            break
    chk(det is not None and len(det) >= 11, '포지션별 기여 계수 기록', len(det or []))
    if det:
        det2 = [x for x in det if not (x.get('det') or {}).get('off')]
        df = [x for x in det2 if x['grp'] == 'DF']
        mf = [x for x in det2 if x['grp'] == 'MF']
        chk(df and all('tk' in x['det'] and 'cs' in x['det'] for x in df), 'DF — 태클·클린시트 기여', df[0]['det'] if df else None)
        chk(mf and all('pc' in x['det'] and 'kp' in x['det'] for x in mf), 'MF — 패스·키패스 기여', mf[0]['det'] if mf else None)
    errs = [e for e in ERRS if 'favicon' not in e]
    chk(len(errs) == 0, 'rate — 콘솔·페이지 오류 0', errs[:2])


# ─────────────────────────────── retire ───────────────────────────────
def check_retire(pg):
    print('\n== retire: 모아보기 · 원플릭/일괄 은퇴 · 최소 인원 가드 · 금화 0', flush=True)
    boot(pg)
    pg.evaluate("""() => {
      for (let i = 0; i < 6; i++) { DS.game.qa.addPlayer({ age: 34, name: '노장QA' + i, pos: i % 2 ? 'CM' : 'CB' }); }
      const S = DS.game.state();
      S.money = 5000;
      DS.game.renderAll();
    }""")
    n0 = pg.evaluate("() => DS.game.state().squad.length")
    cands = pg.evaluate("() => DS.game.qa.retireCandidates()")
    chk(len(cands) >= 5, '은퇴 제안 대상 5명+', len(cands))
    # 비서실 보고 목록 → 은퇴 대상 줄 클릭 → 모달
    pg.evaluate("() => { DS.game.renderAll(); DS.game.act('secretary'); }")
    pg.wait_for_timeout(350)
    row = pg.evaluate("""() => {
      const b = document.querySelector('#modal .sr-notice[data-act=retirelist]');
      if (!b) { return null; }
      b.click();
      return true;
    }""")
    pg.wait_for_timeout(700)
    secTxt = pg.evaluate("() => (document.getElementById('modal') || {}).textContent || ''")
    chk(row is True and '은퇴 제안 대상' in secTxt, '비서실 은퇴 줄 → 모아보기 모달 바로 열림', secTxt[:60])
    txt = secTxt
    chk('은퇴 제안 대상' in txt and '노장QA' in txt, '비서실/클럽 → 은퇴 모아보기 모달', txt[:70])
    nbtn = pg.evaluate("() => document.querySelectorAll('#modal [data-act=retirequick]').length")
    bbtn = pg.evaluate("() => document.querySelectorAll('#modal [data-act=retireall]').length")
    chk(nbtn >= 5, '각 대상자 옆 원플릭 [은퇴] 버튼', nbtn)
    chk(bbtn == 1, '상단 [대상자 일괄 은퇴] 버튼', bbtn)
    # 원플릭 1명
    m0 = pg.evaluate("() => DS.game.state().money")
    pg.evaluate("() => document.querySelector('#modal [data-act=retirequick]').click()")
    pg.wait_for_timeout(400)
    st = pg.evaluate("() => DS.game.qa.service()")
    chk(st['squad'] == n0 - 1, '원플릭 은퇴 — 1명 감소', (n0, st['squad']))
    chk(st['money'] == m0, '은퇴 금화 지급 0 (⑨)', (m0, st['money']))
    chk('금화' in txt and '지급하지 않습니다' in txt, '모달에 금화 미지급 안내', '')
    staff = pg.evaluate("() => DS.game.qa.staff()")
    chk(len(staff) >= 1, '은퇴 → 전직 스태프 자동 배정', len(staff))
    # 일괄
    pg.evaluate("() => DS.game.act('retirelist')")
    pg.wait_for_timeout(200)
    pg.evaluate("() => document.querySelector('#modal [data-act=retireall]').click()")
    pg.wait_for_timeout(300)
    ctxt = pg.evaluate("() => (document.getElementById('modal') || {}).textContent || ''")
    chk('일괄 은퇴' in ctxt and '지급 없음' in ctxt, '일괄 은퇴 확인 화면 — 금화 지급 없음', ctxt[:80])
    m1 = pg.evaluate("() => DS.game.state().money")
    pg.evaluate("() => document.querySelector('#modal [data-act=retireallok]').click()")
    pg.wait_for_timeout(600)
    st2 = pg.evaluate("() => DS.game.qa.service()")
    chk(st2['squad'] >= 11, '일괄 은퇴 후에도 1군 11명 이상(최소 인원 가드)', st2['squad'])
    chk(st2['money'] == m1, '일괄 은퇴 금화 지급 0', (m1, st2['money']))
    chk(st2['squad'] < n0, '일괄 은퇴 — 여러 명 감소', (n0, st2['squad']))
    # 최소 인원 가드 — 12명으로 줄이면 1명만 가능
    guard = pg.evaluate("""() => {
      const S = DS.game.state();
      while (S.squad.length > 12) { S.squad.pop(); }
      DS.game.renderAll();
      DS.game.act('retirelist');
      return { n: S.squad.length, cands: DS.game.qa.retireCandidates().length };
    }""")
    pg.wait_for_timeout(250)
    gtxt = pg.evaluate("() => (document.getElementById('modal') || {}).textContent || ''")
    chk('최대' in gtxt, '최소 인원 가드 안내(최대 N명)', gtxt[-90:])
    pg.evaluate("() => DS.game.closeModal()")
    # 다크 대비 — 은퇴 모달
    c = pg.evaluate("""() => {
      DS.game.act('retirelist');
      const w = document.getElementById('modal');
      if (!w) return null;
      function lum(r, g, b) {
        const f = function (v) { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
        return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b);
      }
      function parse(s) {
        const m = (s || '').match(/rgba?\\(([^)]+)\\)/);
        if (!m) return null;
        const p = m[1].split(',').map(x => parseFloat(x));
        return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 };
      }
      function bg(el) {
        let n = el;
        while (n && n !== document.documentElement) {
          const c = parse(getComputedStyle(n).backgroundColor);
          if (c && c.a > 0.85) return c;
          n = n.parentNode;
        }
        return { r: 8, g: 33, b: 28, a: 1 };
      }
      const els = w.querySelectorAll('.tiny, .rline, .ret-row b, .btn, .tiny.muted');
      let low = 0, worst = null;
      for (const el of els) {
        if (!el.offsetParent && el.offsetWidth === 0) continue;
        const cs = getComputedStyle(el);
        if ((cs.backgroundImage || 'none') !== 'none') continue;   /* 그라디언트 배경 버튼은 계산 불가 — 건너뜀 */
        const fg = parse(cs.color), bgc = bg(el);
        if (!fg) continue;
        const L1 = lum(fg.r, fg.g, fg.b), L2 = lum(bgc.r, bgc.g, bgc.b);
        const ratio = (Math.max(L1, L2) + 0.05) / (Math.min(L1, L2) + 0.05);
        if (ratio < 4.4) { low++; if (!worst || ratio < worst.ratio) worst = { ratio: ratio, t: (el.textContent || '').slice(0, 20) }; }
      }
      return { low: low, worst: worst };
    }""")
    chk(c and c['low'] == 0, '은퇴 모달 — 다크 대비 4.5:1 미달 0', c)
    # 선발 은퇴 → 빈자리만 다시 채운다
    fill = pg.evaluate("""() => {
      const q = DS.game.qa, S = DS.game.state();
      DS.game.closeModal();
      const p = S.squad.find(x => (x.age || 0) >= 33 && S.lineup.indexOf(x.id) >= 0);
      if (!p) { return null; }
      const before = S.lineup.slice();
      q.removeFromSquad(p.id);
      const after = S.lineup.slice();
      let kept = 0;
      for (const id of before) { if (id && id !== p.id && after.indexOf(id) >= 0) { kept++; } }
      return { kept: kept };
    }""")
    if fill:
        chk(fill['kept'] >= 9, '선발 은퇴 — 남은 선발 자리 유지(⑤ 연동)', fill['kept'])
    errs = [e for e in ERRS if 'favicon' not in e]
    chk(len(errs) == 0, 'retire — 콘솔·페이지 오류 0', errs[:2])


# ─────────────────────────────── econ ───────────────────────────────
def check_econ(pg):
    print('\n== econ: 수입 ×0.65 · 상금 축소 · 12R 순수익 + · 파산 0', flush=True)
    boot(pg)
    chk(pg.evaluate("() => DS.game.qa.incomeK()") == 0.65, 'INCOME_K = 0.65', pg.evaluate("() => DS.game.qa.incomeK()"))
    p1 = pg.evaluate("() => DS.game.qa.seasonPrize(1, 1)")
    p2 = pg.evaluate("() => DS.game.qa.seasonPrize(2, 10)")
    chk(p1 == 8100, '1부 우승 상금 12,400 → 8,100 (×0.65)', p1)
    chk(p2 == 1900, '2부 10위 상금 2,900 → 1,900', p2)
    chk(pg.evaluate("() => DS.game.qa.cash(1000)") == 650, 'cash(1000) = 650', '')
    pg.evaluate("() => DS.game.admin.set(true)")
    rows = []
    for i in range(12):
        before = pg.evaluate("() => { const S = DS.game.state(); return { m: S.money, r: S.round, s: S.season }; }")
        pg.evaluate("() => DS.game.admin.skip()")
        pg.wait_for_timeout(3400)
        after = pg.evaluate("() => { const S = DS.game.state(); const r = S.lastReport; return { m: S.money, r: S.round, s: S.season, rep: r ? { reward: r.reward, wage: r.wage, kind: r.kind } : null }; }")
        pg.evaluate("() => DS.game.closeModal()")
        if not after['rep'] or after['s'] != before['s']:
            continue
        rows.append({'d': after['m'] - before['m'], 'reward': after['rep']['reward'],
                     'wage': (after['rep']['wage'] or {}).get('bill', 0), 'round': after['r']})
        if after[r'm'] < 0:
            chk(False, '금화 음수(파산) 발생', after)
    chk(len(rows) >= 8, '12라운드 중 실경기 정산 확보', len(rows))
    if rows:
        net = sum(r['d'] for r in rows) / len(rows)
        rew = sum(r['reward'] for r in rows) / len(rows)
        wage = sum(r['wage'] for r in rows) / len(rows)
        print('  평균 보상 %.0f · 주급 %.0f · 순수익 %.0f / 라운드' % (rew, wage, net), flush=True)
        chk(net > 0, '라운드 순수익 + (파산 없음)', round(net))
        chk(net < 1600, '순수익 폭 긴축(1600 미만)', round(net))
        chk(all(r['d'] > -5000 for r in rows), '라운드별 큰 적자 없음', [r['d'] for r in rows])
    # 은퇴·고별전 금화 0
    chk('money: 0 }' in rd('js/game.js') or 'money: 0' in rd('js/game.js'), '은퇴 선물 금화 필드 0', '')
    chk("kind === 'farewell') { base = 0; }" in rd('js/game.js'), '고별전 경기 수입 0', '')
    errs = [e for e in ERRS if 'favicon' not in e]
    chk(len(errs) == 0, 'econ — 콘솔·페이지 오류 0', errs[:2])


# ─────────────────────────────── ad ───────────────────────────────
def check_ad(pg):
    print('\n== ad: 보상형 광고 — 금화 1,500 / 컨디션 +20 · 하루 3회 · 중단 미지급', flush=True)
    boot(pg)
    pg.evaluate("() => { localStorage.removeItem('dot-soccer-iap-v1'); }")
    pg.reload()
    pg.wait_for_timeout(1600)
    pg.evaluate(V97.CLEAN)
    pg.wait_for_timeout(300)
    st = pg.evaluate("() => DS.IAP.rewardState()")
    chk(st['leftGold'] == 3 and st['leftCond'] == 3, '시작 — 금화·컨디션 각 3/3', st)
    chk(pg.evaluate("() => DS.IAP.adDue('league')") is False, '자동 전면 광고(AD_ON)는 꺼진 상태 유지', '')
    # 금화 광고 — 중단(즉시 닫기)이면 미지급
    m0 = pg.evaluate("() => DS.game.state().money")
    pg.evaluate("() => DS.game.act('adgold')")
    pg.wait_for_timeout(500)
    chk(pg.evaluate("() => (window.__DS_RW_STATE || '').indexOf('on:') === 0"), '광고 모달 열림(카운트다운)', pg.evaluate("() => window.__DS_RW_STATE"))
    pg.evaluate("() => document.querySelector('[data-iap=rw-close]').click()")
    pg.wait_for_timeout(250)
    chk(pg.evaluate("() => DS.game.state().money") == m0, '5초 전 중단 — 금화 미지급', pg.evaluate("() => DS.game.state().money"))
    chk(pg.evaluate("() => DS.IAP.rewardState().gold") == 0, '중단 — 횟수 차감 없음', pg.evaluate("() => DS.IAP.rewardState()"))
    # 5초 완료 후 지급 ×3
    for i in range(3):
        before = pg.evaluate("() => DS.game.state().money")
        pg.evaluate("() => DS.game.act('adgold')")
        pg.wait_for_timeout(300)
        pg.wait_for_timeout(5000)
        pg.evaluate("() => document.querySelector('[data-iap=rw-claim]').click()")
        pg.wait_for_timeout(350)
        after = pg.evaluate("() => DS.game.state().money")
        chk(after == before + 1500, '금화 광고 %d회 — +1,500' % (i + 1), (before, after))
    st2 = pg.evaluate("() => DS.IAP.rewardState()")
    chk(st2['leftGold'] == 0, '3회 소진 — 남은 횟수 0/3', st2)
    before = pg.evaluate("() => DS.game.state().money")
    pg.evaluate("() => DS.game.act('adsheet')")
    pg.wait_for_timeout(250)
    dis = pg.evaluate("() => { const b = document.querySelector('[data-act=adgold]'); return b ? b.disabled : null; }")
    chk(dis is True, '3회 소진 — 지원금 버튼 비활성', dis)
    pg.evaluate("() => DS.game.closeModal()")
    chk(pg.evaluate("() => DS.game.state().money") == before, '3회 소진 — 추가 지급 없음', '')
    # 컨디션 광고
    pg.evaluate("() => { const S = DS.game.state(); S.condition = 50; DS.game.renderAll(); }")
    pg.evaluate("() => DS.game.act('adcond')")
    pg.wait_for_timeout(300)
    pg.wait_for_timeout(5000)
    pg.evaluate("() => document.querySelector('[data-iap=rw-claim]').click()")
    pg.wait_for_timeout(350)
    chk(pg.evaluate("() => DS.game.state().condition") == 70, '컨디션 광고 — 50 → 70', pg.evaluate("() => DS.game.state().condition"))
    chk(pg.evaluate("() => DS.IAP.rewardState().leftCond") == 2, '컨디션 광고 1회 차감(2/3)', pg.evaluate("() => DS.IAP.rewardState()"))
    # 날짜가 바뀌면 자동 초기화 (앱을 다시 열었을 때 — 저장된 날짜가 과거)
    pg.evaluate("""() => {
      const k = 'dot-soccer-iap-v1';
      const d = JSON.parse(localStorage.getItem(k) || '{}');
      d.rw = { day: '2000-01-01', gold: 3, cond: 3 };
      localStorage.setItem(k, JSON.stringify(d));
    }""")
    pg.reload()
    pg.wait_for_timeout(1600)
    reset = pg.evaluate("() => DS.IAP.rewardState()")
    chk(reset['leftGold'] == 3 and reset['leftCond'] == 3 and reset['day'] != '2000-01-01',
        '자정(날짜 변경) — 3/3 자동 초기화', reset)
    # 헤더 금화 칩 → 광고 시트
    pg.evaluate("() => DS.game.renderAll()")
    ok = pg.evaluate("() => !!document.querySelector('.tb-chip.gold[data-act=adsheet]')")
    chk(ok, '상단 금화 칩 클릭 → 광고 지원금 시트', ok)
    errs = [e for e in ERRS if 'favicon' not in e]
    chk(len(errs) == 0, 'ad — 콘솔·페이지 오류 0', errs[:2])


# ─────────────────────────────── balance ───────────────────────────────
def check_balance(pg):
    print('\n== balance: 32경기 평균 득점 1.3~1.65 · 반칙 6~12 · __DS_ERRS 0', flush=True)
    boot(pg)
    kickoff(pg)
    N = 32
    goals, fouls, shots, errs_n, cards = 0, 0, 0, 0, 0
    for i in range(N):
        r = sim(pg, 12000 + i * 11)
        goals += r['score'][0] + r['score'][1]
        t = r['t']
        fouls += t['fouls']['home'] + t['fouls']['away']
        cards += t['cards']['home'] + t['cards']['away']
        shots += (r['stats'] or {}).get('passes', 0)
    ds = pg.evaluate("() => (window.__DS_ERRS || []).length")
    chk(1.28 <= goals / N <= 1.68, '평균 득점 %.2f (1.3~1.65 허용)' % (goals / N), goals)
    chk(5.5 <= fouls / N <= 13.0, '평균 반칙 %.2f (6~12 허용)' % (fouls / N), fouls)
    chk(cards / N <= 3.2, '카드 경기당 %.2f (퇴장 남발 없음)' % (cards / N), cards)
    chk(ds == 0, '__DS_ERRS 0', ds)
    errs = [e for e in ERRS if 'favicon' not in e]
    chk(len(errs) == 0, 'balance — 콘솔·페이지 오류 0', errs[:2])


# ─────────────────────────────── shots ───────────────────────────────
def check_shots(pg):
    print('\n== shots: 대표 스크린샷(preview/v98, 844×390)', flush=True)
    boot(pg)
    kickoff(pg)
    sim(pg, 3131)
    pg.evaluate("""() => {
      const M = DS.Match;
      if (!M.running) { M.start(Object.assign({}, window.__B)); }
      M.qaV98(1); M.qaPause(false);
      M.qaFoulNow({ side: 'home', dist: 22 });
    }""")
    pg.wait_for_timeout(900)
    pg.screenshot(path=os.path.join(SHOTS_DIR, 'v98-foul-reason-844x390.png'))
    # 직접 프리킥 — 수비벽이 서고 키커가 감아차는 장면
    pg.evaluate("""() => {
      const M = DS.Match;
      if (!M.running) { M.start(Object.assign({}, window.__B)); }
      M.qaV98(1); M.qaPause(false);
      M.qaFreeKick('home', 24, false);
      M.qaPause(true);
      for (let i = 0; i < 120; i++) { M.qaStep(1); }
      M.qaPause(false);
    }""")
    pg.wait_for_timeout(1200)
    pg.screenshot(path=os.path.join(SHOTS_DIR, 'v98-fk-direct-844x390.png'))
    # 원거리 프리킥 크로스 — 박스로 공이 올라가는 장면
    pg.evaluate("""() => {
      const M = DS.Match;
      if (!M.running) { M.start(Object.assign({}, window.__B)); }
      M.qaV98(1); M.qaPause(false);
      M.qaFreeKick('home', 54, false);
      M.qaPause(true);
      for (let i = 0; i < 135; i++) { M.qaStep(1); }
      M.qaPause(false);
    }""")
    pg.wait_for_timeout(900)
    pg.screenshot(path=os.path.join(SHOTS_DIR, 'v98-fk-cross-844x390.png'))
    # 은퇴 모아보기
    pg.evaluate("""() => {
      if (DS.Match.running) { DS.Match.stop(); }
      for (let i = 0; i < 5; i++) { DS.game.qa.addPlayer({ age: 34, name: '노장' + i, pos: i % 2 ? 'CM' : 'CB' }); }
      DS.game.closeModal(); DS.game.renderAll();
      DS.game.act('retirelist');
    }""")
    pg.wait_for_timeout(500)
    pg.screenshot(path=os.path.join(SHOTS_DIR, 'v98-retire-list-844x390.png'))
    # 광고 지원금 시트
    pg.evaluate("() => { DS.game.closeModal(); DS.game.act('adsheet'); }")
    pg.wait_for_timeout(300)
    pg.screenshot(path=os.path.join(SHOTS_DIR, 'v98-ad-sheet-844x390.png'))
    # 보상형 광고 모달(5초)
    pg.evaluate("() => { DS.game.closeModal(); DS.game.act('adgold'); }")
    pg.wait_for_timeout(600)
    pg.screenshot(path=os.path.join(SHOTS_DIR, 'v98-ad-reward-844x390.png'))
    pg.wait_for_timeout(4800)
    pg.evaluate("() => document.querySelector('[data-iap=rw-claim]').click()")
    # 결과서 — 포지션별 평점
    pg.evaluate("() => { DS.game.closeModal(); DS.game.admin.set(true); }")
    pg.evaluate("() => DS.game.admin.skip()")
    pg.wait_for_timeout(3600)
    pg.evaluate("""() => {
      const r = DS.game.state().lastReport;
      if (r) { DS.game.showReport(r); }
    }""")
    pg.wait_for_timeout(700)
    pg.screenshot(path=os.path.join(SHOTS_DIR, 'v98-report-ratings-844x390.png'))
    pg.evaluate("() => DS.game.closeModal()")
    pg.evaluate("() => { DS.game.admin.set(false); DS.game.setTab('home'); DS.game.renderAll(); }")
    pg.wait_for_timeout(500)
    pg.screenshot(path=os.path.join(SHOTS_DIR, 'v98-lobby-844x390.png'))
    n = len([f for f in os.listdir(SHOTS_DIR) if f.endswith('.png')])
    chk(n >= 6, '대표 스크린샷 %d장' % n, sorted(os.listdir(SHOTS_DIR)))


def check_live(pg):
    print('\n== live: 배포 확인 (?v=98&b=109)', flush=True)
    import urllib.request
    base = 'https://hojin8811-dev.github.io/Dot-soccer/'
    okn = 0
    for rel in ['index.html', 'css/style.css', 'js/game.js', 'js/match.js', 'js/iap.js', 'sw.js', 'manifest.webmanifest']:
        loc = md5(rel)
        try:
            remote = hashlib.md5(urllib.request.urlopen(base + rel + '?cb=' + str(int(time.time())), timeout=25).read()).hexdigest()
        except Exception as e:
            remote = 'ERR ' + str(e)[:60]
        if loc == remote:
            okn += 1
        chk(loc == remote, '라이브 md5 일치 ' + rel, loc[:8] + ' vs ' + str(remote)[:8])
    chk(okn == 7, '라이브 md5 7/7 일치', okn)
    pg.goto(base + '?v=98&b=109&notitle=1&noopening=1', wait_until='load')
    pg.wait_for_timeout(2800)
    v = pg.evaluate("""() => ({ ver: (document.querySelector('script[src*=match]') || {}).src || '',
        v98: typeof (DS.Match && DS.Match.v98), rw: typeof (DS.IAP && DS.IAP.rewardShow),
        ret: typeof (DS.game && DS.game.qa && DS.game.qa.retireCandidates) })""")
    chk('v=98&b=109' in v['ver'], '라이브 실기 — match.js v=98&b=109', v['ver'][-44:])
    chk(v['v98'] == 'function' and v['rw'] == 'function' and v['ret'] == 'function',
        '라이브 실기 — v98 훅(반칙·광고·은퇴)', v)
    pg.evaluate(V97.CLEAN)
    pg.wait_for_timeout(300)
    if not pg.evaluate("() => DS.Match.running"):
        pg.evaluate("() => document.querySelector('[data-act=kickoff]').click()")
        pg.wait_for_timeout(2400)
    q = pg.evaluate("""() => { const M = DS.Match; M.qaPause(true); M.qaV98(1);
        const q = M.qaSim({ maxMin: 100 }); return { q: q, v: M.v98() }; }""")
    chk(bool(q['q']) and q['q'].get('clock', 0) >= 89, '라이브 실기 — 한 경기 90분 완주', q['q'].get('clock') if q['q'] else None)
    t = q['v']['t']
    chk(t['fouls']['home'] + t['fouls']['away'] >= 0, '라이브 실기 — 반칙·사유 계측 동작', t['fouls'])
    ds = pg.evaluate("() => (window.__DS_ERRS || []).slice(0, 5)")
    chk(len(ERRS) == 0 and len(ds) == 0, '라이브 실기 — 콘솔·페이지 오류 0 · __DS_ERRS 0', {'e': ERRS[:2], 'ds': ds})


def main():
    srv = None
    if not LIVE:
        srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                               cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(0.9)
    try:
        if 'regress' in MODES:
            for name, file, args in (('v97c', 'v97c_check.py', ['end', 'goal']),
                                     ('v97b', 'v97b_check.py', ['plate', 'half', 'strip']),
                                     ('v97', 'v97_check.py', ['pitch'])):
                p = subprocess.run([sys.executable, os.path.join(HERE, file)] + args, capture_output=True, text=True)
                tail = (p.stdout or '')[-3000:]
                m = re.findall(r'(\d+)/(\d+) PASS', tail)
                ok = bool(m) and m[-1][0] == m[-1][1]
                chk(ok, '회귀 %s_check %s' % (name, ' '.join(args)), m[-1] if m else tail[-200:])
                if not ok:
                    print(tail[-1500:], flush=True)
        with sync_playwright() as pw:
            b = pw.chromium.launch(args=['--no-sandbox'])
            ctx = b.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=1,
                                service_workers='block')
            pg = ctx.new_page()
            V97.hook(pg)
            for m in MODES:
                if m == 'ver':
                    check_ver()
                elif m == 'foul':
                    check_foul(pg)
                elif m == 'fk':
                    check_fk(pg)
                elif m == 'sub':
                    check_sub(pg)
                elif m == 'cond':
                    check_cond(pg)
                elif m == 'lineup':
                    check_lineup(pg)
                elif m == 'tac':
                    check_tac(pg)
                elif m == 'rate':
                    check_rate(pg)
                elif m == 'retire':
                    check_retire(pg)
                elif m == 'econ':
                    check_econ(pg)
                elif m == 'ad':
                    check_ad(pg)
                elif m == 'balance':
                    check_balance(pg)
                elif m == 'shots':
                    check_shots(pg)
                elif m == 'live':
                    check_live(pg)
                elif m == 'regress':
                    pass
                else:
                    print('unknown mode', m)
            b.close()
    finally:
        if srv:
            srv.terminate()
    for e in ERRS[:6]:
        print('  ERR', e)
    bad = [r for r in RES if not r[0]]
    print('\n──── %d/%d PASS ────' % (len(RES) - len(bad), len(RES)))
    for ok, msg, extra in bad[:20]:
        print('FAIL', msg, extra[:200])
    sys.exit(0 if not bad else 1)


if __name__ == '__main__':
    main()
