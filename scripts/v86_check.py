#!/usr/bin/env python3
"""꼬마일레븐 FC v86 검수 — 팀컬러별 골킥(하프라인 롱 골킥 vs 짧은 빌드업).

호진님: "골킥으로 한번에 중앙선까지 가는게 없네" / "그것도 팀컬러 아냐?" /
        "티키타카, 점유율, 빌드업 아닌이상?"

  ver      버전 문자열(index·sw·manifest·README·HANDOFF) + v86 구현 지점
  color    팀컬러 판정 — 티키타카·점유·빌드업 팀 = 짧은 골킥 / 균형·역습·롱볼·압박 = 롱 골킥
  long     롱 골킥 실행 계측: 출발 y · 도착 y · 거리 · longkick 여부 · 공중 아크(z) · 화면 캡처
  short    짧은 골킥(빌드업 팀) — CB/LB/RB/DM 땅볼 유지 · 롱킥 0
  escape   빌드업 팀이 전방 압박에 갇혔을 때의 탈출 롱킥
  mix      주력 + 반대 패턴 혼합 비중(각 48회) — 짧게 75%/롱 25%, 롱 73%/짧게 27%
  balance  62v62 같은 시드 짝짓기 12쌍 A/B — 골·슈팅·xG 가 OFF 대비 그대로인가
  live     배포 후 라이브 md5 일치 · 라이브에서 v86 동작

사용:
  python3 scripts/v86_check.py ver color long short escape mix balance
  python3 scripts/v86_check.py ver live
"""
import os, sys, json, re, time, subprocess, hashlib
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.pw-browsers')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu'
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('PORT', '8896'))
MODES = sys.argv[1:] or ['ver', 'color', 'long', 'short', 'escape', 'mix', 'balance']
LIVE = 'live' in MODES
SHOT = os.path.join(REPO, 'preview/v86')
os.makedirs(SHOT, exist_ok=True)
Q = '?v=86&b=89'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
RES, ERRS = [], []


def chk(ok, msg, extra=''):
    RES.append((bool(ok), msg, str(extra)))
    print(('PASS ' if ok else 'FAIL ') + msg + (('  [' + str(extra)[:340] + ']') if extra != '' else ''), flush=True)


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
        if r.status >= 400 and not re.search(r'/assets/portraits/p\d+\.png$', r.url):
            ERRS.append('http%d %s' % (r.status, r.url))
    pg.on('response', _resp)


HIDE = """() => { ['.m-mission', '.m-cutin', '.m-wcut', '#m-overlay', '#m-cutin', '#m-wcut', '#m-banner']
  .forEach(function (sel) { var e = document.querySelector(sel); if (e) { e.style.setProperty('display', 'none', 'important'); } }); }"""

# 홈/원정 감독의 전술 철학 + 3축(압박·루트·대형)을 직접 지정하는 cfg 빌더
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
  const AX = (press, route, shape) => ({ press: press, route: route || 'center', shape: shape || 'flat',
    roles: [], cards: [] });
  window.__B = {
    homeName: 'H', awayName: 'A', homeShort: 'H', awayShort: 'A',
    homeKit: '#2f8dff', awayKit: '#ff4b4b', homeEmblem: 1, awayEmblem: 2,
    lineup: home, bench: [], homeFormation: a.hform, awayPlayers: awayP, awayFormation: a.aform,
    homeTacticStyle: a.htac, awayTacticStyle: a.atac, homePower: a.hovr, awayPower: a.aovr,
    homeAxes: AX(a.hpress, a.hroute, a.hshape), awayAxes: AX(a.apress, a.aroute, a.ashape),
    tactics: 'balanced', condition: 80, morale: 66,
    ctac: a.ctac || { line: 50, press: 50, wide: 50 }, deck: a.deck || [], managerFx: {}, roles: {}, kind: 'league'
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


def boot(pg, w=844, h=390, fresh=True):
    pg.set_viewport_size({'width': w, 'height': h})
    pg.goto(BASE + Q + '&notitle=1', wait_until='load')
    pg.wait_for_timeout(1500 if not LIVE else 2800)
    if fresh:
        pg.evaluate("""() => { localStorage.clear(); DS.game.defaultState();
            const S = DS.game.state(); S.tut = {done:true, step:0, runs:1};
            DS.game.save(); DS.game.renderAll(); DS.game.closeModal(); }""")
        pg.wait_for_timeout(300)


def start(pg, seed=4242, hovr=62, aovr=62, hform='4-4-2', aform='4-3-3',
          htac='balanced', atac='balanced', hpress='possession', apress='possession',
          hroute='center', aroute='center', hshape='flat', ashape='flat', deck=None, ctac=None):
    pg.evaluate(SEED, seed)
    cfg = {'hform': hform, 'htac': htac, 'aform': aform, 'atac': atac, 'hovr': hovr, 'aovr': aovr,
           'hpress': hpress, 'apress': apress, 'hroute': hroute, 'aroute': aroute,
           'hshape': hshape, 'ashape': ashape, 'deck': deck or [],
           'ctac': ctac or {'line': 50, 'press': 50, 'wide': 50}}
    pg.evaluate(BUILD, cfg)
    pg.evaluate("""() => { const M = DS.Match; if (M.running) { M.stop(); }
        M.start(Object.assign({}, window.__B)); M.speed = 1; M.qaPause(true);
        M.qaV82Fix(true); M.qaV81(true); M.qaV82(true); M.qaStep(220); }""")
    pg.wait_for_timeout(200)


def gk_fly(pg, side, frames=60, shot=None):
    """골킥을 열고, 킥이 실제로 나간 뒤 frames 만큼 더 돌려 궤적을 계측한다."""
    r = pg.evaluate("""(o) => { const M = DS.Match;
        const base = M.v86().count.total;
        const st = M.qaGoalKick(o.side); M.qaTrace(true);
        let n = 0;
        while (n < 320 && M.v86().count.total < base + 1) { M.qaStep(1); n += 1; }
        const kickedAt = n;
        for (let i = 0; i < o.after; i++) { M.qaStep(1); }
        return { st: st, kickedAt: kickedAt, trace: M.qaTraceOut(), v: M.v86() }; }""",
                       {'side': side, 'after': frames})
    return r


def check_long(pg):
    print('\n== long: 롱 골킥 궤적·도착 계측 ==', flush=True)
    boot(pg)
    pg.evaluate("() => document.querySelector('[data-act=kickoff]').click()")
    pg.wait_for_timeout(2400)
    for side, tag in (('home', '홈'), ('away', '원정')):
        start(pg, htac='balanced', hpress='counter', atac='direct', apress='direct')
        pg.evaluate("() => DS.Match.qaV86Tune({ mixLongShort: 0, mixLongShortOpen: 0 })")
        pg.evaluate(HIDE)
        r = gk_fly(pg, side, frames=70)
        st, last, trace = r['st'], r['v']['last'], r['trace']
        print('  %s 판정 %s | kick=%s' % (tag, st, last), flush=True)
        chk(last is not None and last['type'] == 'longkick', '%s 골킥이 longkick 포물선' % tag, last)
        chk(st['build'] is False, '%s 팀은 롱 골킥 팀으로 판정' % tag, st)
        ys = [f['y'] for f in trace]
        zs = [f['z'] for f in trace]
        # 홈은 y가 줄어드는 방향(상대 골문), 원정은 늘어나는 방향
        far = min(ys) if side == 'home' else max(ys)
        chk(max(zs) >= 4.0, '%s 롱 골킥이 공중 아크를 그린다(z 정점 4+)' % tag, round(max(zs), 2))
        chk(abs(far - 60) <= 16, '%s 공이 하프라인 부근(y 44~76)까지 간다' % tag, round(far, 1))
        chk(last['dist'] >= 45, '%s 한 번의 킥으로 45월드+ 전진' % tag, last['dist'])
        print('  %s 킥 %d프레임 뒤 출발 · 궤적 y %s→%s · z %s' % (
            tag, r['kickedAt'], round(ys[0], 1), round(far, 1), round(max(zs), 2)), flush=True)
        pg.evaluate("() => { const M = DS.Match; M.qaPause(true); M.qaCam(); }")
        pg.wait_for_timeout(120)
        pg.screenshot(path=os.path.join(SHOT, 'v86-gk-long-%s-844x390.png' % side))
    # 정점 장면 캡처
    start(pg, htac='balanced', hpress='counter')
    pg.evaluate(HIDE)
    r = pg.evaluate("""() => { const M = DS.Match; const base = M.v86().count.total; M.qaGoalKick('home');
        let n = 0; while (n < 320 && M.v86().count.total < base + 1) { M.qaStep(1); n += 1; }
        for (let i = 0; i < 24; i++) { M.qaStep(1); }
        M.qaCam(); return { v: M.v86() }; }""")
    pg.wait_for_timeout(150)
    pg.screenshot(path=os.path.join(SHOT, 'v86-gk-long-apex-844x390.png'))
    bs = pg.evaluate("() => DS.Match.ballScreen()")
    print('  정점 부근 공 화면', bs, flush=True)
    chk(bs['z'] >= 3.0, '정점에서 공이 화면 위로 떠 있다(z 3+)', bs['z'])
def check_ver():
    print('\n== ver: 버전 문자열 ==', flush=True)
    ih = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    mf = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
    rd = open(os.path.join(REPO, 'README.md'), encoding='utf-8').read()
    hd = open(os.path.join(REPO, 'HANDOFF.md'), encoding='utf-8').read()
    src = open(os.path.join(REPO, 'js/match.js'), encoding='utf-8').read()
    chk(ih.count('v=86&b=89') >= 10, 'index.html 캐시 버스터 v=86&b=89', ih.count('v=86&b=89'))
    chk('v=85&b=88' not in ih and 'v=85&b=88' not in sw and 'v=85&b=88' not in mf, 'v=85&b=88 잔재 0',
        (ih.count('v=85&b=88'), sw.count('v=85&b=88'), mf.count('v=85&b=88')))
    chk('dot-soccer-v86' in sw, 'sw 캐시 이름 v86', re.findall(r'dot-soccer-v[\w-]+', sw)[:1])
    chk('index.html?v=86&b=89' in mf, 'manifest start_url v86', re.findall(r'index\.html\?[^"]+', mf)[:1])
    chk('v86' in ih.split('<title>')[1].split('</title>')[0], 'index.html 제목 v86',
        ih.split('<title>')[1].split('</title>')[0][:90])
    chk('v86' in hd[:1800], 'HANDOFF 상단 기준 v86', hd.split('\n')[2][:90])
    chk('v86' in rd[:2500], 'README 최신 항목 v86', rd[:120].replace('\n', ' ')[:90])
    for k in ['var V86', 'goalKickProfile', 'v86LongGoalKick', 'v86TrapEscape', 'ball.v86gk']:
        chk(k in src, 'match.js v86 구현: ' + k, src.count(k))


# ─────────────────────────── color ───────────────────────────
CASES = [
    # (이름, 홈 전술철학, 홈 3축 압박, 기대 build?)
    ('티키타카 · 점유', 'tikitaka', 'possession', True),
    ('티키타카 · 압박', 'tikitaka', 'press', True),
    ('하이브리드 · 점유', 'hybrid3241', 'possession', True),
    ('균형 · 점유(철학이 균형)', 'balanced', 'possession', False),
    ('균형 · 역습', 'balanced', 'counter', False),
    ('균형 · 압박', 'balanced', 'press', False),
    ('역습 블록', 'counter', 'counter', False),
    ('직선 롱볼', 'direct', 'direct', False),
    ('측면 오버래핑', 'wingplay', 'press', False),
    ('게겐프레싱', 'gegenpress', 'press', False),
]


def check_color(pg):
    print('\n== color: 팀컬러 판정 ==', flush=True)
    boot(pg)
    pg.evaluate("() => document.querySelector('[data-act=kickoff]').click()")
    pg.wait_for_timeout(2400)
    for name, tac, press, want in CASES:
        start(pg, htac=tac, hpress=press)
        v = pg.evaluate("() => DS.Match.v86()")
        h = v['home']
        chk(h['build'] == want, '%s → %s' % (name, '짧은 골킥' if want else '롱 골킥'),
            'score=%s why=%s style=%s press=%s' % (h['score'], h['why'], h['style'], h['press']))
    # 덱 카드는 이미 짧은 패스 팀(티키타카·하이브리드)의 확인용 가산일 뿐 — 기본 덱만으로 갈리지 않는다
    start(pg, htac='tikitaka', hpress='press', deck=['build', 'tikitaka'])
    h = pg.evaluate("() => DS.Match.v86().home")
    chk('카드' in h['why'], '짧은 패스 팀이면 덱의 빌드업 카드가 가산', h['why'])
    start(pg, htac='balanced', hpress='counter', deck=['build', 'tikitaka'])
    h = pg.evaluate("() => DS.Match.v86().home")
    chk('카드' not in h['why'], '역습 팀의 기본 덱 카드는 판정을 뒤집지 않는다', h['why'])
    start(pg, htac='tikitaka', hpress='possession', ctac={'line': 50, 'press': 90, 'wide': 50})
    h = pg.evaluate("() => DS.Match.v86().home")
    chk('압박지시' in h['why'], '커스텀 전술 지시(압박 90)가 감점으로 반영', h['why'])


# ─────────────────────────── ver ───────────────────────────
def check_short(pg):
    print('\n== short: 빌드업 팀의 짧은 골킥 유지 ==', flush=True)
    boot(pg)
    pg.evaluate("() => document.querySelector('[data-act=kickoff]').click()")
    pg.wait_for_timeout(2400)
    start(pg, htac='tikitaka', hpress='possession')
    pg.evaluate("() => DS.Match.qaV86Tune({ mixBuildLong: 0, mixBuildLongHot: 0 })")
    pg.evaluate(HIDE)
    r = gk_fly(pg, 'home', frames=40)
    st, last, trace = r['st'], r['v']['last'], r['trace']
    print('  판정', st, '| last', last, flush=True)
    chk(st['build'] is True, '티키타카·점유 팀 = 짧은 골킥 팀', st)
    chk(last and last['type'] == 'progressive', '짧은 골킥 = 땅볼 progressive', last)
    chk(last and last['dist'] <= 46, '짧은 골킥 거리 46 이하', last and last['dist'])
    chk(not any(f['z'] > 3.0 for f in trace), '짧은 골킥은 땅볼(공중 z 3 미만)',
        round(max([f['z'] for f in trace] or [0]), 2))
    pg.evaluate("() => { const M = DS.Match; M.qaPause(true); M.qaCam(); }")
    pg.wait_for_timeout(120)
    pg.screenshot(path=os.path.join(SHOT, 'v86-gk-short-844x390.png'))


# ─────────────────────────── escape ───────────────────────────
def check_escape(pg):
    print('\n== escape: 압박에 갇힌 빌드업 팀의 탈출 롱킥 ==', flush=True)
    boot(pg)
    pg.evaluate("() => document.querySelector('[data-act=kickoff]').click()")
    pg.wait_for_timeout(2400)
    start(pg, htac='tikitaka', hpress='possession')
    pg.evaluate("() => DS.Match.qaV86Tune({ mixBuildLong: 0, mixBuildLongHot: 0 })")
    # 정상: 갇히지 않았으니 짧은 골킥
    r1 = pg.evaluate("""() => { const M = DS.Match; const base = M.v86().count.total;
        M.qaGoalKick('home');
        let n = 0; while (n < 320 && M.v86().count.total < base + 1) { M.qaStep(1); n += 1; }
        return { last: M.v86().last }; }""")
    chk(r1['last'] and r1['last']['type'] == 'progressive', '갇히지 않은 빌드업 팀은 짧게', r1['last'])
    # 압박 임계를 낮춰 '완전히 갇힘'을 재현 → 탈출 롱킥
    r2 = pg.evaluate("""() => { const M = DS.Match; M.qaV86Tune({ trapN: 0, trapOpen: 99 });
        const base = M.v86().count.total;
        M.qaGoalKick('home');
        let n = 0; while (n < 320 && M.v86().count.total < base + 1) { M.qaStep(1); n += 1; }
        return { last: M.v86().last, cnt: M.v86().count }; }""")
    chk(r2['last'] and r2['last']['type'] == 'longkick', '압박에 갇히면 탈출 롱킥', r2['last'])
    chk(r2['last'] and r2['last']['escape'] is True, '탈출 롱킥 표식', r2['last'])
    pg.evaluate("() => { DS.Match.qaV86Tune({ trapN: 3, trapOpen: 4.2 }); }")


# ─────────────────────────── mix ───────────────────────────
def _mix_run(pg, side, n=48):
    return pg.evaluate("""(o) => { const M = DS.Match;
        M.qaV86Tune({ mixLongShort: 0.18, mixLongShortOpen: 0.25, mixBuildLong: 0.15, mixBuildLongHot: 0.26 });
        const out = { long: 0, short: 0, escape: 0, main: 0, mix: 0, n: 0, kick: [] };
        for (let i = 0; i < o.n; i++) {
          const base = M.v86().count.total;
          M.qaGoalKick(o.side);
          let g = 0;
          while (g < 340 && M.v86().count.total < base + 1) { M.qaStep(1); g += 1; }
          const v = M.v86(), L = v.last;
          if (!L) { break; }
          out.n += 1;
          if (L.type === 'longkick') { out.long += 1; } else { out.short += 1; }
          if (L.escape) { out.escape += 1; }
          if (L.main) { out.main += 1; } else { out.mix += 1; }
          if (out.kick.length < 12) { out.kick.push({ type: L.type, mix: L.mix, p: L.pLong, dist: L.dist, aimY: L.aimY }); }
          for (let k = 0; k < 40; k++) { M.qaStep(1); }   /* 다음 골킥 전에 흐름을 조금 돌린다 */
        }
        return out; }""", {'side': side, 'n': n})


def check_mix(pg):
    print('\n== mix: 주력 + 반대 패턴이 실제로 섞이는가 ==', flush=True)
    boot(pg)
    pg.evaluate("() => document.querySelector('[data-act=kickoff]').click()")
    pg.wait_for_timeout(2400)
    # ① 티키타카·점유(빌드업) 팀 — 짧게 위주 + 롱 섞임
    start(pg, htac='tikitaka', hpress='possession', atac='direct', apress='counter')
    b = _mix_run(pg, 'home', 48)
    bs = b['short'] / max(1, b['n'])
    print('  빌드업 팀 %d회: 짧게 %d · 롱 %d (짧게 %.0f%%) · 주력 %d/섞음 %d' % (
        b['n'], b['short'], b['long'], bs * 100, b['main'], b['mix']), flush=True)
    print('   예시', b['kick'][:6], flush=True)
    chk(0.55 <= bs <= 0.95, '빌드업 팀은 짧은 골킥이 주력(55~95%)', round(bs, 2))
    lo = b['long'] / max(1, b['n'])
    chk(0.06 <= lo <= 0.40, '빌드업 팀의 롱 골킥 섞임 비중 6~40%', round(lo, 2))
    chk(b['mix'] >= 2, '주력/섞음 구분이 기록된다', '주력 %d · 섞음 %d' % (b['main'], b['mix']))
    # ② 직선 롱볼·역습 팀 — 롱 위주 + 짧게 섞임
    start(pg, htac='direct', hpress='counter', atac='tikitaka', apress='possession')
    l = _mix_run(pg, 'home', 48)
    ls = l['long'] / max(1, l['n'])
    print('  롱볼 팀 %d회: 롱 %d · 짧게 %d (롱 %.0f%%) · 주력 %d/섞음 %d' % (
        l['n'], l['long'], l['short'], ls * 100, l['main'], l['mix']), flush=True)
    print('   예시', l['kick'][:6], flush=True)
    chk(0.55 <= ls <= 0.95, '롱볼 팀은 롱 골킥이 주력(55~95%)', round(ls, 2))
    sh = l['short'] / max(1, l['n'])
    chk(0.06 <= sh <= 0.40, '롱볼 팀의 짧은 골킥 섞임 비중 6~40%', round(sh, 2))
    # ③ 롱 골킥의 낙하 지점은 섞여도 하프라인 부근을 유지
    aims = [k['aimY'] for k in l['kick'] if k['type'] == 'longkick']
    if aims:
        chk(all(40 <= y <= 80 for y in aims), '섞인 롱 골킥도 하프라인 부근(y 40~80)', aims[:6])


# ─────────────────────────── balance ───────────────────────────
def check_balance(pg):
    """같은 시드를 V86 OFF(예전 골킥) / ON(팀컬러 골킥) 으로 짝지어 돌려 차이를 본다.
    시드 분산을 상쇄하려고 '짝지은 차이'의 평균을 쓴다(비짝 표본은 12경기에서 0.5골씩 흔들린다)."""
    print('\n== balance: v86 A/B — 같은 시드 짝짓기 12쌍 ==', flush=True)
    boot(pg)
    pg.evaluate("() => document.querySelector('[data-act=kickoff]').click()")
    pg.wait_for_timeout(2400)
    pairs = []
    for i in range(12):
        seed = 7000 + i * 37
        start(pg, seed=seed)
        pg.evaluate("() => DS.Match.qaV86(0)")
        off = pg.evaluate("() => DS.Match.qaSim({ maxMin: 110 })")
        start(pg, seed=seed)
        pg.evaluate("() => DS.Match.qaV86(1)")
        on = pg.evaluate("() => DS.Match.qaSim({ maxMin: 110 })")
        pairs.append((off, on))
        print('  #%02d OFF %d:%d (슛 %d/%d xG %.2f) | ON %d:%d (슛 %d/%d xG %.2f)' % (
            i + 1, off['home'], off['away'], off['shots']['home'], off['shots']['away'],
            off['xg']['home'] + off['xg']['away'], on['home'], on['away'],
            on['shots']['home'], on['shots']['away'], on['xg']['home'] + on['xg']['away']), flush=True)
    n = len(pairs)
    go = sum(o['home'] + o['away'] for o, _ in pairs) / n
    gn = sum(o['home'] + o['away'] for _, o in pairs) / n
    so = sum(o['shots']['home'] + o['shots']['away'] for o, _ in pairs) / n / 2
    sn = sum(o['shots']['home'] + o['shots']['away'] for _, o in pairs) / n / 2
    xo = sum(o['xg']['home'] + o['xg']['away'] for o, _ in pairs) / n / 2
    xn = sum(o['xg']['home'] + o['xg']['away'] for _, o in pairs) / n / 2
    dg = sum((o['home'] + o['away']) - (f['home'] + f['away']) for f, o in pairs) / n
    print('  OFF %.2f골 · 슈팅 %.1f · xG %.2f' % (go, so, xo), flush=True)
    print('  ON  %.2f골 · 슈팅 %.1f · xG %.2f' % (gn, sn, xn), flush=True)
    print('  짝지은 골 차 평균 %+.2f' % dg, flush=True)
    chk(abs(dg) <= 0.45, '짝지은 골 차 평균 0.45 이내', round(dg, 2))
    chk(sn >= so * 0.8 and sn <= so * 1.25, '슈팅 수 OFF 대비 -20~+25%', '%.1f → %.1f' % (so, sn))
    chk(xn >= xo * 0.8 and xn <= xo * 1.25, 'xG OFF 대비 -20~+25%', '%.2f → %.2f' % (xo, xn))
    chk(gn >= 1.1, 'v86 ON 62v62 골 1.1 이상', round(gn, 2))


# ─────────────────────────── live ───────────────────────────
def check_live(pg):
    print('\n== live: 배포 확인 ==', flush=True)
    pg.set_viewport_size({'width': 844, 'height': 390})
    pg.goto(BASE + Q, wait_until='load')
    pg.wait_for_timeout(3000)
    for rel in ['js/match.js', 'index.html', 'sw.js']:
        try:
            r = pg.request.get(BASE + rel + (Q if rel != 'sw.js' else ''))
            body = r.body()
            h = hashlib.md5(body).hexdigest()
            chk(h == md5(rel), '라이브 md5 일치 ' + rel, h[:8] + ' vs ' + md5(rel)[:8])
        except Exception as e:  # noqa: BLE001
            chk(False, '라이브 ' + rel, str(e)[:120])
    v = pg.evaluate("() => ({ v86: typeof DS.Match.v86, prof: typeof DS.Match.qaGoalKick ? 'y' : 'n' })")
    chk(v['v86'] == 'function', '라이브에 v86 훅 배포', v)
    pg.screenshot(path=os.path.join(SHOT, 'v86-live-home.png'))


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
            pg = br.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                             is_mobile=True, has_touch=True)
            hook(pg)
            for mode, fn in (('color', check_color), ('long', check_long), ('short', check_short),
                             ('escape', check_escape), ('mix', check_mix), ('balance', check_balance),
                             ('live', check_live)):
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
    print('\n===== v86 CHECK: %d/%d PASS =====' % (len(RES) - len(fails), len(RES)), flush=True)
    if fails:
        for f in fails:
            print('  FAIL:', f[1], '|', f[2][:260])
        sys.exit(1)


if __name__ == '__main__':
    main()
