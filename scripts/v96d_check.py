#!/usr/bin/env python3
"""꼬마일레븐 FC v96d 검수 — 오픈 찬스·단독 찬스 백패스/엉뚱한 패스 금지 · 자기 진영 백패스 금지 · 종료 휘슬 보류

  ver   : ?v=96&b=105 · sw 캐시 dot-soccer-v96-20261206b · V96D 마커 · v96c 잔재 0
  solo  : 단독 찬스(홈·어웨이) — 뒤·옆 백패스 0 · 슛/골문 앞 킬패스/전진 드라이브로 전환
          (A/B: M.qaV96D(0)/M.qaV96D(1) 같은 조건에서 v96c 동작과 비교)
  open  : 오픈 찬스 — 실제 경기에서 엉뚱한 패스(후진·비스루) 0건 · 킬패스/드라이브/슛으로 해소
  back  : 다경기 시뮬(NBAL, 기본 12) — 공격 전개(진행도 >0.62)에서 자기 진영(<0.48)으로 나가는
          백패스 0건(홈·어웨이) · 평균 골·슈팅 밸런스 · __DS_ERRS 0
  end   : 추가시간 종료 — 슛이 날아가는 중에는 휘슬을 미루고, 극장골이 합산된 뒤 종료(홈·어웨이 · A/B)
  live  : 배포 후 라이브 md5·실기(버전·오류)
  shots : 대표 스크린샷(preview/v96d, 844×390)

사용:
  python3 scripts/v96d_check.py ver solo open back end shots
  NBAL=32 python3 scripts/v96d_check.py back
"""
import os, sys, json, re, time, subprocess, hashlib
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu'
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('PORT', '9070'))
MODES = sys.argv[1:] or ['ver', 'solo', 'open', 'back', 'end']
LIVE = 'live' in MODES
SHOT = os.path.join(REPO, 'preview/v96d')
os.makedirs(SHOT, exist_ok=True)
Q = '?v=97&b=106'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
RES, ERRS = [], []
WH = int(re.search(r'var WORLD_H = (\d+)', open(os.path.join(REPO, 'js/match.js'), encoding='utf-8').read()).group(1))


def chk(ok, msg, extra=''):
    RES.append((bool(ok), msg, str(extra)))
    print(('PASS ' if ok else 'FAIL ') + msg + (('  [' + str(extra)[:340] + ']') if extra != '' else ''), flush=True)


def md5(rel):
    return hashlib.md5(open(os.path.join(REPO, rel), 'rb').read()).hexdigest()


def rd(p):
    return open(os.path.join(REPO, p), encoding='utf-8').read()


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
    ctac: { line: 50, press: 50, wide: 50 }, deck: [], managerFx: {}, roles: {}, kind: 'league',
    tips: false
  };
  return true;
}
"""

SEED = r"""
(seed) => { let a = seed | 0;
  Math.random = function () { a |= 0; a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  return true; }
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

HIDE = """() => { ['.m-mission', '.m-cutin', '.m-wcut', '#m-overlay', '#m-cutin', '#m-wcut', '#m-banner']
  .forEach(function (sel) { var e = document.querySelector(sel); if (e) { e.style.setProperty('display', 'none', 'important'); } }); }"""


def boot(pg, w=844, h=390, wait=1500):
    pg.set_viewport_size({'width': w, 'height': h})
    pg.goto(BASE + Q + '&notitle=1&noopening=1', wait_until='load')
    pg.wait_for_timeout(wait)
    pg.evaluate(CLEAN)
    pg.wait_for_timeout(300)


def kickoff(pg):
    if pg.evaluate("() => !DS.Match.running"):
        pg.evaluate("() => document.querySelector('[data-act=kickoff]').click()")
        pg.wait_for_timeout(2200)


def start(pg, seed=4242, hovr=62, aovr=62, hform='4-4-2', aform='4-3-3', on=1):
    pg.evaluate(SEED, seed)
    pg.evaluate(BUILD, {'hform': hform, 'htac': 'balanced', 'aform': aform, 'atac': 'balanced',
                        'hovr': hovr, 'aovr': aovr})
    pg.evaluate("""(on) => { const M = DS.Match; if (M.running) { M.stop(); }
        M.start(Object.assign({}, window.__B)); M.speed = 1;
        M.qaV96D(on); M.qaPause(true); M.qaV82Fix(true); M.qaV81(true); M.qaV82(true);
        M.qaStep(90); }""", on)
    pg.wait_for_timeout(200)


# ─────────────────────────────── ver ───────────────────────────────
def check_ver():
    print('\n== ver: ?v=96&b=105 · sw dot-soccer-v96-20261206b · V96D', flush=True)
    ih, sw, mf, mt, gm, hd, rdme = (rd('index.html'), rd('sw.js'), rd('manifest.webmanifest'),
                                    rd('js/match.js'), rd('js/game.js'), rd('HANDOFF.md'), rd('README.md'))
    chk(ih.count('v=96&b=105') >= 10, 'index.html 캐시 버스터 v=96&b=105', ih.count('v=96&b=105'))
    chk('b=104' not in ih and 'b=104' not in sw and 'b=104' not in mf, 'b=104 잔재 0',
        (ih.count('b=104'), sw.count('b=104'), mf.count('b=104')))
    chk("var CACHE = 'dot-soccer-v96-20261206b'" in sw, 'sw 캐시 이름 dot-soccer-v96-20261206b', '')
    chk("'dot-soccer-v96-20261206'" not in sw.replace("'dot-soccer-v96-20261206b'", ''), 'sw 옛 캐시 이름 0', '')
    chk('v=96&b=105' in mf, 'manifest start_url·아이콘 v=96&b=105', '')
    chk('var V96D = {' in mt and 'M.qaV96D' in mt and 'M.v96d' in mt, 'match.js — V96D 설정·QA 훅', '')
    chk('function v96dHoldEnd' in mt, 'match.js — 종료 보류(v96dHoldEnd)', '')
    chk('ownBackFrom: 0.62' in mt and 'ownBackTo: 0.48' in mt, '자기 진영 백패스 기준 0.62/0.48', '')
    chk('v96d' in hd and 'v96d' in rdme, 'HANDOFF·README v96d 기록', '')
    # 게임 로직(js/game.js)은 이번에 손대지 않았다 — v96c와 같은 파일이어야 한다
    chk('v=96&b=105' not in gm, 'js/game.js 무변경(버전 문자열 없음)', '')


# ─────────────────────────────── solo ───────────────────────────────
SOLO_PROBE = r"""
(a) => {
  const M = DS.Match;
  M.qaV96D(a.on);
  M.qaPause(true);
  const snap = () => {
    const v = M.v96d().t, g = M.v84().t, p39 = M.v39().passDir[a.side] || {};
    return { solo: v.solo, soloShot: g.soloShot, soloDrive: v.soloDrive, soloKill: v.soloKill,
      soloNone: v.soloNone, soloPass: v.soloPass, soloSkip: v.soloSkip,
      back: (p39.back || 0), backHard: (p39.backHard || 0), flat: (p39.flat || 0),
      fwd: (p39.fwd || 0), ownBack: v.ownBack, soloBad: v.soloBadPass };
  };
  const act0 = M.v39().act[a.side] || {};
  const a0 = snap();
  let held = 0;
  for (let i = 0; i < a.n; i++) {
    if (M.qaHoldBall(a.side, a.x, a.y)) { held += 1; }
    M.qaStep(1);
  }
  const a1 = snap();
  const d = {};
  for (const k in a1) { if (typeof a1[k] === 'number' && typeof a0[k] === 'number') { d[k] = a1[k] - a0[k]; } }
  const act1 = M.v39().act[a.side] || {};
  d.act = { pass: (act1.pass || 0) - (act0.pass || 0), shot: (act1.shot || 0) - (act0.shot || 0),
            back: (act1.back || 0) - (act0.back || 0), drib: (act1.drib || 0) - (act0.drib || 0) };
  d.held = held;
  d.phase = M.phase;
  d.clock = Math.round(M.clock * 10) / 10;
  return d;
}
"""


def _solo_rows(tag, side, label, d):
    print('  %s %s %s — solo %d · 슛 %d · 드라이브 %d · 킬패스 %d · 단독 후진패스 %d · 몫없음 %d · phase %s'
          % (tag, side, label, d['solo'], d['soloShot'], d['soloDrive'], d['soloKill'],
             d['soloBad'], d['soloNone'], d.get('phase')), flush=True)


def check_solo(pg):
    print('\n== solo: 단독 찬스 — 백패스 0 · 슛/킬패스/전진 드라이브 (홈·어웨이 · A/B)', flush=True)
    boot(pg)
    kickoff(pg)
    for side in ('home', 'away'):
        gy = 0 if side == 'home' else WH
        dr = -1 if side == 'home' else 1
        for label, d0 in (('골문 22', 22), ('골문 31', 31)):
            y = gy - dr * d0
            res = {}
            for on in (0, 1):
                start(pg, seed=4300 + (7 if side == 'away' else 0), on=on)
                res[on] = pg.evaluate(SOLO_PROBE, {'side': side, 'on': on, 'x': 50, 'y': y, 'n': 320})
            _solo_rows('A/B 끔', side, label, res[0])
            _solo_rows('v96d', side, label, res[1])
            d = res[1]
            chk(d['solo'] > 0, '%s %s — 단독 찬스 판정 발동' % (side, label), d['solo'])
            chk(d['soloBad'] == 0, '%s %s — 단독 찬스에서 뒤·옆 패스 0' % (side, label), d['soloBad'])
            chk(d['soloPass'] == d['soloKill'], '%s %s — 단독 찬스 패스는 킬패스뿐' % (side, label),
                {'pass': d['soloPass'], 'kill': d['soloKill']})
            chk(d['ownBack'] == 0, '%s %s — 자기 진영 백패스 0' % (side, label), d['ownBack'])
            chk(d['soloShot'] + d['soloDrive'] + d['soloKill'] > 0,
                '%s %s — 슛·전진 드라이브·킬패스 중 하나로 해소' % (side, label),
                {'shot': d['soloShot'], 'drive': d['soloDrive'], 'kill': d['soloKill']})
    errs = [e for e in ERRS if 'favicon' not in e]
    chk(len(errs) == 0, 'solo — 콘솔·페이지 오류 0', errs[:2])


# ─────────────────────────────── open ───────────────────────────────
OPEN_PROBE = r"""
(a) => {
  const M = DS.Match;
  M.qaV96D(a.on);
  const v0 = M.v96d().t;
  /* 오픈 찬스 대역(골문 20, 중앙) — 수비가 붙기 전에 여러 번 잡는다 */
  for (let i = 0; i < 900; i++) { M.qaHoldBall(a.side, 50, a.side === 'home' ? 20 : (a.wh - 20)); M.qaStep(1); }
  const v1 = M.v96d().t;
  const d = {};
  for (const k in v1) { if (typeof v1[k] === 'number' && typeof v0[k] === 'number') { d[k] = v1[k] - v0[k]; } }
  const p39 = M.v39().passDir[a.side] || {};
  return { d: d, passDir: p39, act: M.v39().act[a.side], openShots: M.v39().openShots };
}
"""


def check_open(pg):
    print('\n== open: 오픈 찬스 — 엉뚱한 패스 0 · 킬패스/드라이브/슛', flush=True)
    boot(pg)
    kickoff(pg)
    for side in ('home', 'away'):
        start(pg, seed=5100 + (9 if side == 'away' else 0), on=1)
        r = pg.evaluate(OPEN_PROBE, {'side': side, 'on': 1, 'wh': WH})
        d = r['d']
        print('  %s — 오픈 %d · 슛 %d · 드라이브 %d · 킬패스 %d · 킬패스없음(드라이브 전환) %d · 후보차단 %d'
              % (side, d['open'], d['openShot'], d['openDrive'], d['openKill'],
                 d['openNone'] if 'openNone' in d else d['openSkip'], d['openSkip']), flush=True)
        print('    passDir %s · act %s' % (r['passDir'], r['act']), flush=True)
        chk(d['open'] > 0, '%s — 오픈 찬스 판정 발동' % side, d['open'])
        chk((r['passDir'].get('back', 0) + r['passDir'].get('backHard', 0)) == 0,
            '%s — 오픈 찬스 900프레임 백패스 0' % side, r['passDir'])
        chk(d['ownBack'] == 0, '%s — 오픈 찬스 자기 진영 백패스 0' % side, d['ownBack'])
        chk(r['act'].get('shot', 0) + d['openDrive'] + d['openKill'] > 0,
            '%s — 슛·드라이브·킬패스로 해소' % side,
            {'shot': r['act'].get('shot', 0), 'floor': d['openShot'], 'drive': d['openDrive'], 'kill': d['openKill']})


# ─────────────────────────────── back (다경기) ───────────────────────────────
SIM = r"""
(a) => {
  const M = DS.Match;
  if (M.running) { M.stop(); }
  M.start(Object.assign({}, window.__B));
  M.speed = 3;
  M.qaV96D(a.on);
  M.qaV82Fix(true); M.qaV82(false); M.qaV82(true); M.qaV81(true);
  const r = M.qaSim({ maxMin: 100 });
  if (!r) { return null; }
  r.v96d = M.v96d();
  r.v84 = M.v84().t;
  r.passDir = M.v39().passDir;
  r.act = M.v39().act;
  return r;
}
"""


def check_back(pg):
    print('\n== back: 다경기 시뮬 — 공격 전개에서 자기 진영 백패스 0건 · 밸런스', flush=True)
    boot(pg)
    kickoff(pg)
    N = int(os.environ.get('NBAL', '12'))
    ON = int(os.environ.get('ON', '1'))
    print('  V96D %s (ON=0 이면 v96c 동작 그대로 — 밸런스 A/B)' % ('ON' if ON else 'OFF'), flush=True)
    goals, shots, xgs, z = [], [], [], 0
    ob = {'home': 0, 'away': 0}
    obc = 0
    soloShot = 0
    soloDrive = 0
    openN = 0
    for i in range(N):
        if i and i % 6 == 0:
            pg.evaluate("() => localStorage.clear()")
            pg.reload(wait_until='load')
            pg.wait_for_timeout(1500)
            pg.evaluate(CLEAN)
            pg.wait_for_timeout(250)
            kickoff(pg)
        pg.evaluate(SEED, 7300 + i * 17)
        pg.evaluate(BUILD, {'hform': '4-4-2' if i % 2 == 0 else '4-3-3',
                            'htac': 'balanced', 'aform': '4-3-3' if i % 2 == 0 else '4-4-2',
                            'atac': 'balanced', 'hovr': 62, 'aovr': 62})
        r = pg.evaluate(SIM, {'on': ON})
        if not r:
            continue
        g = r['home'] + r['away']
        goals.append(g)
        shots.append(r['shots']['home'] + r['shots']['away'])
        xgs.append(r['xg']['home'] + r['xg']['away'])
        if g == 0:
            z += 1
        t = r['v96d']['t']
        soloShot += r['v84']['soloShot']
        soloDrive += t['soloDrive']
        openN += t['open']
        obc += t['ownBackCand']
        # 팀별 자기 진영 백패스 — last 추적은 40건 한도라 전체 카운터(ownBack)로 본다
        print('  #%d %d-%d 슈팅 %d xG %.2f | 단독 %d 슛 %d 드라이브 %d · 오픈 %d · 자기진영 후보차단 %d · 백패스 %d'
              % (i, r['home'], r['away'], shots[-1], xgs[-1], t['solo'], r['v84']['soloShot'],
                 t['soloDrive'], t['open'], t['ownBackCand'], t['ownBack']), flush=True)
        chk(t['ownBack'] == 0, '#%d 공격 전개→자기 진영 백패스 0' % i, t['ownBack'])
        for e in [x for x in t['last'] if x.get('k') == 'ownBack']:
            print('    ownBack %s' % json.dumps(e, ensure_ascii=False)[:400], flush=True)
        per = [x['side'] for x in t['last'] if x.get('k') == 'ownBack']
        for sd in ('home', 'away'):
            ob[sd] += per.count(sd)
    n = max(1, len(goals))
    avg = sum(goals) / n
    print('  평균 골 %.2f · 슈팅 %.1f · xG %.2f · 0:0 %d/%d · 단독 슛 %d · 드라이브 %d · 오픈 %d'
          % (avg, sum(shots) / n, sum(xgs) / n, z, len(goals), soloShot, soloDrive, openN), flush=True)
    chk(ob['home'] == 0 and ob['away'] == 0, '홈·어웨이 모두 공격 전개→자기 진영 백패스 0건', ob)
    chk(obc > 0, '자기 진영 백패스 후보 차단이 실제로 발동', obc)
    chk(1.2 <= avg <= 2.6, '평균 골 1.2~2.6 (v82 기준 1.53)', round(avg, 2))
    chk(7 <= sum(shots) / n <= 28, '경기당 슈팅 7~28', round(sum(shots) / n, 1))
    chk(soloShot > 0, '다경기에서 단독 찬스 슛이 실제로 나간다', soloShot)
    errs = [e for e in ERRS if 'favicon' not in e]
    ds = pg.evaluate("() => (window.__DS_ERRS || []).slice(0, 5)")
    chk(len(errs) == 0 and len(ds) == 0, '다경기 — 콘솔·페이지 오류 0 · __DS_ERRS 0', {'console': errs[:2], 'ds': ds})


# ─────────────────────────────── end (종료 휘슬) ───────────────────────────────
END_PROBE = r"""
(a) => {
  const M = DS.Match;
  M.qaV96D(a.on);
  M.qaPause(true);
  const out = { theater: [], cap: null };
  /* ① 극장골 — 종료 0.02분 전에 '날아가는 슛'(0.6초 뒤 골)을 놓는다 */
  for (let k = 0; k < a.tries; k++) {
    M.stop(); M.start(Object.assign({}, window.__B));
    M.qaV96D(a.on); M.qaPause(true); M.qaStep(60);
    M.qaClockSet(90 + 2 - 0.02, 2);
    const s0 = a.side === 'home' ? M.homeScore : M.awayScore;
    const sh = M.qaTheater(a.side, 0.6);
    if (!sh) { out.theater.push({ bad: 'no-shooter' }); continue; }
    let held = 0, done = false, frames = 0;
    for (let i = 0; i < 900; i++) {
      M.qaStep(1); frames += 1;
      const w = M.qaEndWatch();
      if (M.phase !== 'ended' && w.hold) { held += 1; }
      if (M.phase === 'ended') { done = true; break; }
    }
    const s1 = a.side === 'home' ? M.homeScore : M.awayScore;
    out.theater.push({ before: s0, after: s1, held: held, frames: frames, ended: done,
      clock: Math.round(M.clock * 100) / 100, t: M.v96d().t });
  }
  /* ② 공격 지속 — 공을 상대 진영 3분의 1에 붙들고 있으면 휘슬을 미루되 +18초 상한에서 끝난다 */
  M.stop(); M.start(Object.assign({}, window.__B));
  M.qaV96D(a.on); M.qaPause(true); M.qaStep(60);
  M.qaClockSet(90 + 2 - 0.02, 2);
  let held2 = 0, done2 = false, secs2 = 0, endedClock = null;
  for (let i = 0; i < 2200; i++) {
    M.qaHoldBall(a.side, 50, a.side === 'home' ? (a.wh - 20) : 20);
    M.qaStep(1);
    const w = M.qaEndWatch();
    if (M.phase !== 'ended' && w.hold) { held2 += 1; secs2 = w.since; }
    if (M.phase === 'ended') { done2 = true; endedClock = Math.round(M.clock * 100) / 100; break; }
  }
  out.cap = { held: held2, ended: done2, clock: endedClock, t: M.v96d().t };
  /* ③ 전반 종료 — 전반 추가시간 종가 직전의 슛도 합산되고 나서 하프타임 */
  M.stop(); M.start(Object.assign({}, window.__B));
  M.qaV96D(a.on); M.qaPause(true); M.qaStep(60);
  M.qaClockSet(45 + 2 - 0.02, 2, 1);
  const h0 = a.side === 'home' ? M.homeScore : M.awayScore;
  M.qaTheater(a.side, 0.6);
  let heldH = 0, half = false, framesH = 0, endedH = false;
  for (let i = 0; i < 900; i++) {
    M.qaStep(1); framesH += 1;
    const w = M.qaEndWatch();
    if (!M.halftime && !endedH && w.hold) { heldH += 1; }
    if (M.halftime === true) { half = true; break; }
    if (M.phase === 'ended') { endedH = true; break; }
  }
  const h1 = a.side === 'home' ? M.homeScore : M.awayScore;
  out.half = { before: h0, after: h1, held: heldH, frames: framesH, half: half, ended: endedH,
    t: M.v96d().t };
  return out;
}
"""


def check_end(pg):
    print('\n== end: 추가시간 종료 휘슬 보류 — 극장골 합산 (홈·어웨이 · A/B)', flush=True)
    boot(pg)
    kickoff(pg)
    for side in ('home', 'away'):
        for on in (0, 1):
            start(pg, seed=6200 + (11 if side == 'away' else 0), on=on)
            pg.evaluate("() => { DS.Match.qaClockSet(85, 2); }")
            r = pg.evaluate(END_PROBE, {'side': side, 'on': on, 'tries': 3, 'wh': WH})
            th = [x for x in r['theater'] if not x.get('bad')]
            held = sum(1 for x in th if x['held'] > 0)
            goals = sum(1 for x in th if x['after'] > x['before'])
            ended = sum(1 for x in th if x['ended'])
            cap = r['cap']
            print('  %s v96d=%d — 극장골 %d/%d 시도 · 휘슬 보류 %d · 합산 %d · 종료 %d · 공격지속 held %d frames · 상한 종료 %s'
                  % (side, on, goals, len(th), held, goals, ended, cap['held'], cap['ended']), flush=True)
            for x in th:
                print('    %s' % json.dumps({k: x[k] for k in ('before', 'after', 'held', 'frames', 'ended')},
                                            ensure_ascii=False), flush=True)
            print('    cap: %s' % json.dumps({'held': cap['held'], 'ended': cap['ended'],
                                              'clock': cap['clock'], 'endHoldMax': cap['t']['endHoldMax']},
                                             ensure_ascii=False), flush=True)
            hf = r['half']
            print('    half: %s' % json.dumps({k: hf[k] for k in ('before', 'after', 'held', 'frames', 'half', 'ended')},
                                              ensure_ascii=False), flush=True)
            if on:
                chk(len(th) == 3, '%s — 극장골 시나리오 3회 모두 슛이 떴다' % side, len(th))
                chk(held == len(th), '%s — 종료 시각에 슛이 떠 있으면 휘슬 보류' % side, held)
                chk(goals == len(th), '%s — 휘슬 직전 슛이 골로 합산' % side, goals)
                chk(ended == len(th), '%s — 합산·세리머니 뒤 정상 종료' % side, ended)
                chk(cap['held'] > 0 and cap['ended'], '%s — 공격 지속 중 휘슬 보류 후 +18초 상한에서 종료' % side,
                    {'held': cap['held'], 'ended': cap['ended'], 'max': cap['t']['endHoldMax']})
                chk(hf['held'] > 0 and hf['after'] > hf['before'] and hf['half'],
                    '%s — 전반 종가 직전 슛도 합산되고 나서 하프타임' % side,
                    {k: hf[k] for k in ('before', 'after', 'held', 'half')})
            else:
                chk(goals == 0, '%s — (A/B) v96c 동작에서는 휘슬 직전 골이 합산되지 않는다' % side, goals)
    errs = [e for e in ERRS if 'favicon' not in e]
    chk(len(errs) == 0, 'end — 콘솔·페이지 오류 0', errs[:2])


# ─────────────────────────────── shots ───────────────────────────────
def check_shots(pg):
    print('\n== shots: 대표 스크린샷 844×390', flush=True)
    boot(pg)
    kickoff(pg)
    start(pg, seed=4242, on=1)
    pg.evaluate("() => { DS.Match.qaPause(false); }")
    pg.wait_for_timeout(2600)
    pg.evaluate(HIDE)
    pg.wait_for_timeout(150)
    pg.screenshot(path=os.path.join(SHOT, 'v96d-match-844x390.png'))
    print('  SHOT preview/v96d/v96d-match-844x390.png', flush=True)
    # 단독 찬스 슛 — 골문 16m, 슈팅 라인 열림 → 슛이 뜨는 프레임
    got = pg.evaluate("""() => { const M = DS.Match; M.qaPause(true);
        for (let k = 0; k < 6; k++) {
          M.qaHoldBall('home', 50, 16);
          for (let i = 0; i < 120; i++) {
            M.qaStep(1);
            const w = M.qaEndWatch();
            if (w.ball.kind === 'shot' || M.phase === 'goal') { return { k: k, kind: w.ball.kind, phase: M.phase }; }
          }
        }
        return { kind: 'none' }; }""")
    pg.evaluate(HIDE)
    pg.wait_for_timeout(120)
    pg.screenshot(path=os.path.join(SHOT, 'v96d-solo-shot-844x390.png'))
    print('  SHOT preview/v96d/v96d-solo-shot-844x390.png  %s' % got, flush=True)
    # 극장골 — 날아가는 슛이 골망에 꽂히고 세리머니
    pg.evaluate("""() => { const M = DS.Match; M.qaPause(true);
        M.qaTheater('home', 0.30);
        for (let i = 0; i < 90; i++) { M.qaStep(1); if (M.phase === 'goal') { break; } }
        M.qaStep(26); }""")
    pg.evaluate(HIDE)
    pg.wait_for_timeout(120)
    pg.screenshot(path=os.path.join(SHOT, 'v96d-goal-844x390.png'))
    print('  SHOT preview/v96d/v96d-goal-844x390.png', flush=True)


# ─────────────────────────────── live ───────────────────────────────
def check_live(pg):
    print('\n== live: 배포 확인', flush=True)
    import urllib.request
    for rel in ['index.html', 'css/style.css', 'js/game.js', 'js/match.js', 'js/data.js', 'sw.js', 'manifest.webmanifest']:
        loc = md5(rel)
        try:
            remote = hashlib.md5(urllib.request.urlopen(BASE + rel + '?cb=' + str(int(time.time())), timeout=25).read()).hexdigest()
        except Exception as e:
            remote = 'ERR ' + str(e)[:60]
        chk(loc == remote, '라이브 md5 일치 ' + rel, loc[:8] + ' vs ' + str(remote)[:8])
    pg.goto(BASE + Q + '&notitle=1&noopening=1', wait_until='load')
    pg.wait_for_timeout(2800)
    v = pg.evaluate("""() => ({ ver: (document.querySelector('script[src*=match]') || {}).src || '',
        v96d: typeof DS.Match.v96d, qa: typeof DS.Match.qaV96D, clock: typeof DS.Match.qaClockSet })""")
    chk('v=96&b=105' in v['ver'], '라이브 실기 — match.js v=96&b=105', v['ver'][-40:])
    chk(v['v96d'] == 'function' and v['qa'] == 'function' and v['clock'] == 'function',
        '라이브 실기 — v96d 훅 존재', v)
    pg.evaluate(CLEAN)
    pg.wait_for_timeout(300)
    if not pg.evaluate("() => DS.Match.running"):
        pg.evaluate("() => document.querySelector('[data-act=kickoff]').click()")
        pg.wait_for_timeout(2400)
    cfg = pg.evaluate("() => { const M = DS.Match; M.qaPause(true); M.qaV96D(1); M.qaStep(120); return M.v96d().cfg; }")
    chk(cfg and cfg.get('on') is True and abs(cfg.get('ownBackFrom', 0) - 0.62) < 1e-6, '라이브 실기 — V96D 기본값', cfg)
    # 라이브 실기 — 실제 경기 한 판: 자기 진영 백패스 0 · 단독 찬스 슛 · 오류 0
    pg.evaluate("() => { const M = DS.Match; M.qaPause(true); M.qaV96TuneProbe = 0; }")
    r = pg.evaluate("""() => { const M = DS.Match; if (M.running) { M.stop(); }
        return { needStart: true }; }""")
    pg.evaluate("""() => { const M = DS.Match;
        M.start(Object.assign({}, {
          homeName: 'H', awayName: 'A', homeShort: 'H', awayShort: 'A',
          homeKit: '#2f8dff', awayKit: '#ff4b4b', homeEmblem: 1, awayEmblem: 2,
          lineup: null
        })); }""") if False else None
    # 실제 로비 라인업으로 한 경기 (kickoff 상태 그대로 시뮬)
    pg.evaluate("() => { const M = DS.Match; if (!M.running) { document.querySelector('[data-act=kickoff]').click(); } }")
    pg.wait_for_timeout(2300)
    sim = pg.evaluate("""() => { const M = DS.Match; if (!M.running) { return null; }
        M.qaPause(true); M.qaV96D(1);
        const r = M.qaSim({ maxMin: 100 });
        if (!r) { return null; }
        return { home: r.home, away: r.away, shots: r.shots, clock: r.clock, phase: r.phase, t: M.v96d().t };
    }""")
    if sim:
        print('  라이브 한 경기 %d-%d 슈팅 %s · 단독 %d 슛 %d 드라이브 %d · 자기진영 백패스 %d'
              % (sim['home'], sim['away'], sim['shots'], sim['t']['solo'], sim['t']['soloShot'] if 'soloShot' in sim['t'] else 0,
                 sim['t']['soloDrive'], sim['t']['ownBack']), flush=True)
        chk(sim['t']['ownBack'] == 0, '라이브 실기 — 공격 전개→자기 진영 백패스 0', sim['t']['ownBack'])
        chk(sim['t']['soloDrive'] + sim['t']['soloKill'] + sim['t']['soloPass'] + sim['t']['soloNone'] > 0,
            '라이브 실기 — 단독 찬스가 슛/드라이브/킬패스로 해소', {k: sim['t'][k] for k in ('solo', 'soloDrive', 'soloKill', 'soloPass', 'soloNone')})
        chk(sim['phase'] == 'ended', '라이브 실기 — 90분 완주', sim['phase'])
    else:
        chk(False, '라이브 실기 — 한 경기 시뮬', 'not running')
    errs = [e for e in ERRS if 'favicon' not in e]
    ds = pg.evaluate("() => (window.__DS_ERRS || []).slice(0, 5)")
    chk(len(errs) == 0 and len(ds) == 0, '라이브 실기 — 콘솔·페이지 오류 0 · __DS_ERRS 0', {'c': errs[:2], 'ds': ds})
    # 라이브 캡처 — 저장을 비우고 새로 열어 로비(라이브 빌드 화면)
    pg.evaluate("() => { try { localStorage.clear(); } catch (e) {} }")
    pg.goto(BASE + Q + '&notitle=1&noopening=1', wait_until='load')
    pg.wait_for_timeout(2600)
    pg.evaluate(CLEAN)
    pg.wait_for_timeout(600)
    pg.evaluate(HIDE)
    pg.wait_for_timeout(200)
    pg.screenshot(path=os.path.join(SHOT, 'v96d-live-lobby-844x390.png'))
    print('  SHOT preview/v96d/v96d-live-lobby-844x390.png', flush=True)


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
                                service_workers='block')   # SW 캐시가 옛 js 를 물고 오지 않게
            pg = ctx.new_page()
            hook(pg)
            for m in MODES:
                if m == 'ver':
                    check_ver()
                elif m == 'solo':
                    check_solo(pg)
                elif m == 'open':
                    check_open(pg)
                elif m == 'back':
                    check_back(pg)
                elif m == 'end':
                    check_end(pg)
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
        print('FAIL', msg, extra[:200])
    sys.exit(0 if not bad else 1)


if __name__ == '__main__':
    main()
